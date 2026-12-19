"""Read and write Netatmo Energy weekly heating schedules from Home Assistant.

The official Netatmo integration can switch between schedules, but it cannot
read or edit their content. This integration reuses the official integration's
OAuth session and exposes:

* ``sensor.netatmo_schedules``: state is the active schedule name, attributes
  hold every heating schedule (timetable, zones, room setpoints) and the rooms.
* ``netatmo_schedules.refresh``: re-read the schedules from the cloud.
* ``netatmo_schedules.save``: write a schedule back (Netatmo ``synchomeschedule``).

The Netatmo cloud stays the single source of truth: schedules are re-read after
every save and periodically, so edits made in the Netatmo app show up here too.
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timedelta
from typing import Any

import voluptuous as vol

from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.start import async_at_started

_LOGGER = logging.getLogger(__name__)

DOMAIN = "netatmo_schedules"
ENTITY_ID = "sensor.netatmo_schedules"
BACKUP_DIR = "netatmo_schedules_backups"

CONF_HOME_ID = "home_id"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_BACKUPS = "backups"
CONF_KEEP_BACKUPS = "keep_backups"

CONFIG_SCHEMA = vol.Schema(
    {
        DOMAIN: vol.Schema(
            {
                vol.Optional(CONF_HOME_ID): cv.string,
                vol.Optional(CONF_SCAN_INTERVAL, default=timedelta(minutes=30)): vol.All(
                    cv.time_period, vol.Range(min=timedelta(minutes=5))
                ),
                vol.Optional(CONF_BACKUPS, default=True): cv.boolean,
                vol.Optional(CONF_KEEP_BACKUPS, default=50): vol.All(int, vol.Range(min=1)),
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)

SAVE_SCHEMA = vol.Schema(
    {
        vol.Required("schedule_id"): cv.string,
        vol.Required("timetable"): [
            vol.Schema(
                {
                    vol.Required("m_offset"): vol.All(vol.Coerce(int), vol.Range(0, 10079)),
                    vol.Required("zone_id"): vol.Coerce(int),
                },
                extra=vol.REMOVE_EXTRA,
            )
        ],
        vol.Required("zones"): [dict],
        vol.Optional("hg_temp"): vol.Coerce(float),
        vol.Optional("away_temp"): vol.Coerce(float),
    }
)

# Back-off after cloud errors (e.g. HTTP 503): 15 min, doubling up to 4 h.
BACKOFF_START = timedelta(minutes=15)
BACKOFF_MAX = timedelta(hours=4)


def _data_handler(hass: HomeAssistant) -> Any:
    """Return the official Netatmo integration's data handler (holds the OAuth session)."""
    for entry in hass.config_entries.async_entries("netatmo"):
        handler = getattr(entry, "runtime_data", None)
        if handler is not None and getattr(handler, "auth", None) is not None:
            return handler
    raise HomeAssistantError("The official Netatmo integration is not loaded")


async def _read_home(hass: HomeAssistant, home_id: str | None) -> dict:
    handler = _data_handler(hass)
    resp = await handler.auth.async_post_api_request(endpoint="api/homesdata")
    body = await resp.json()
    homes = [
        h
        for h in body["body"]["homes"]
        if any(s.get("type", "therm") == "therm" for s in h.get("schedules", []))
    ]
    if home_id:
        homes = [h for h in homes if h["id"] == home_id]
    if not homes:
        raise HomeAssistantError("No Netatmo home with heating schedules found")
    if len(homes) > 1 and not home_id:
        _LOGGER.info(
            "Several Netatmo homes found, using %s. Set home_id to choose another one",
            homes[0].get("name", homes[0]["id"]),
        )
    return homes[0]


def _publish(hass: HomeAssistant, home: dict) -> None:
    rooms = [
        {"id": r["id"], "name": r.get("name", r["id"])}
        for r in home.get("rooms", [])
        if r.get("module_ids")
    ]
    schedules = []
    for s in home.get("schedules", []):
        if s.get("type", "therm") != "therm":
            continue
        schedules.append(
            {
                "id": s["id"],
                "name": s.get("name", ""),
                "selected": bool(s.get("selected")),
                "default": bool(s.get("default")),
                "hg_temp": s.get("hg_temp"),
                "away_temp": s.get("away_temp"),
                "timetable": [
                    {"m_offset": t["m_offset"], "zone_id": t["zone_id"]}
                    for t in s.get("timetable", [])
                ],
                "zones": [
                    {
                        "id": z["id"],
                        "name": z.get("name", ""),
                        "type": z.get("type", 0),
                        "rooms": [
                            {
                                "id": r["id"],
                                "therm_setpoint_temperature": r.get("therm_setpoint_temperature"),
                            }
                            for r in z.get("rooms", [])
                        ],
                    }
                    for z in s.get("zones", [])
                ],
            }
        )
    active = next((s["name"] for s in schedules if s["selected"]), "none")
    hass.states.async_set(
        ENTITY_ID,
        active,
        {
            "friendly_name": "Netatmo heating schedule",
            "icon": "mdi:calendar-clock",
            "home_id": home["id"],
            "rooms": rooms,
            "schedules": schedules,
            "last_update": datetime.now().isoformat(timespec="seconds"),
        },
    )


def _write_backup(hass: HomeAssistant, home: dict, reason: str, keep: int) -> str:
    folder = hass.config.path(BACKUP_DIR)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"schedules_{datetime.now():%Y%m%d_%H%M%S}_{reason}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(home.get("schedules", []), f, ensure_ascii=False, indent=1)
    files = sorted(n for n in os.listdir(folder) if n.startswith("schedules_") and n.endswith(".json"))
    for old in files[:-keep]:
        os.remove(os.path.join(folder, old))
    return path


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    conf = config.get(DOMAIN, {})
    home_id: str | None = conf.get(CONF_HOME_ID)
    scan_interval: timedelta = conf.get(CONF_SCAN_INTERVAL, timedelta(minutes=30))
    backups: bool = conf.get(CONF_BACKUPS, True)
    keep: int = conf.get(CONF_KEEP_BACKUPS, 50)

    backoff: dict[str, Any] = {"until": None, "step": BACKOFF_START}

    async def refresh(_now: Any = None, force: bool = False) -> None:
        if not force and backoff["until"] and datetime.now() < backoff["until"]:
            return
        try:
            home = await _read_home(hass, home_id)
        except Exception as err:  # noqa: BLE001
            backoff["until"] = datetime.now() + backoff["step"]
            backoff["step"] = min(backoff["step"] * 2, BACKOFF_MAX)
            if force:
                raise HomeAssistantError(f"Could not read Netatmo schedules: {err}") from err
            _LOGGER.warning("Could not read Netatmo schedules, retrying after %s: %s", backoff["until"], err)
            return
        backoff["until"] = None
        backoff["step"] = BACKOFF_START
        _publish(hass, home)

    async def svc_refresh(call: ServiceCall) -> None:
        await refresh(force=True)

    async def svc_save(call: ServiceCall) -> ServiceResponse:
        data = call.data
        timetable = sorted(data["timetable"], key=lambda t: t["m_offset"])
        if not timetable or timetable[0]["m_offset"] != 0:
            raise HomeAssistantError("The timetable must start on Monday at 00:00 (m_offset 0)")

        home = await _read_home(hass, home_id)
        original = next((s for s in home["schedules"] if s["id"] == data["schedule_id"]), None)
        if original is None:
            raise HomeAssistantError(f"Schedule {data['schedule_id']} not found")

        zone_ids = {z["id"] for z in data["zones"]}
        if any(t["zone_id"] not in zone_ids for t in timetable):
            raise HomeAssistantError("The timetable references a zone that is not in zones")

        backup = None
        if backups:
            backup = await hass.async_add_executor_job(_write_backup, hass, home, "before_save", keep)

        zones = [
            {
                "id": z["id"],
                "name": z.get("name", ""),
                "type": z.get("type", 0),
                "rooms": [
                    {"id": r["id"], "therm_setpoint_temperature": float(r["therm_setpoint_temperature"])}
                    for r in z.get("rooms", [])
                ],
            }
            for z in data["zones"]
        ]
        request = {
            "away_temp": data.get("away_temp", original.get("away_temp")),
            "hg_temp": data.get("hg_temp", original.get("hg_temp")),
            "timetable": [{"m_offset": t["m_offset"], "zone_id": t["zone_id"]} for t in timetable],
            "zones": zones,
        }

        handler = _data_handler(hass)
        resp = await handler.auth.async_post_api_request(
            endpoint="api/synchomeschedule",
            params={
                "params": {"home_id": home["id"], "schedule_id": original["id"], "name": original.get("name", "")},
                "json": request,
            },
        )
        result = await resp.json()
        if result.get("status") != "ok":
            raise HomeAssistantError(f"Netatmo rejected the schedule: {result}")

        await refresh(force=True)
        try:  # let the official integration pick up the new setpoints too
            handler.async_force_update("account")
        except Exception:  # noqa: BLE001
            pass
        return {"status": "ok", "backup": os.path.basename(backup) if backup else None}

    hass.services.async_register(DOMAIN, "refresh", svc_refresh)
    hass.services.async_register(
        DOMAIN, "save", svc_save, schema=SAVE_SCHEMA, supports_response=SupportsResponse.OPTIONAL
    )

    async def at_start(_hass: HomeAssistant) -> None:
        try:
            home = await _read_home(hass, home_id)
            if backups:
                folder = hass.config.path(BACKUP_DIR)
                exists = await hass.async_add_executor_job(os.path.isdir, folder)
                if not exists:
                    await hass.async_add_executor_job(_write_backup, hass, home, "initial", keep)
            _publish(hass, home)
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Initial read of Netatmo schedules failed: %s", err)

    async_at_started(hass, at_start)
    async_track_time_interval(hass, refresh, scan_interval)
    return True
