# Netatmo Schedules for Home Assistant

Read **and edit** your Netatmo Energy weekly heating schedules from Home Assistant, plus three ready-made blueprints:

| Blueprint | What it does | Needs the custom integration? |
|---|---|---|
| **Comfort follows the weather** | Raises or lowers the Comfort temperature of a schedule based on the hourly forecast (cold, mild, windy) | Yes |
| **Away when nobody is home** | Puts Netatmo in Away mode after the house has been empty for a while | No |
| **Back to schedule on the way home** | Leaves Away mode when someone enters a "near home" zone, an ETA sensor says you are close, or someone is home | No |

The official Netatmo integration can switch between schedules, but it cannot see or change what is inside them (time slots, zone temperatures). This integration fills that gap while keeping the **Netatmo cloud as the single source of truth**: changes made in the Netatmo app show up in Home Assistant, and changes made from Home Assistant show up in the app. There is no parallel scheduler in Home Assistant.

## Requirements

- Home Assistant 2025.1 or newer
- The official [Netatmo integration](https://www.home-assistant.io/integrations/netatmo/) set up with a Netatmo Energy home (Smart Thermostat and/or Smart Radiator Valves)

The integration reuses the OAuth session of the official integration, so there is nothing else to log in to.

## Installation

### HACS (custom repository)

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/emanueletech/ha-netatmo-schedules`, category **Integration**.
2. Install **Netatmo Schedules** and restart Home Assistant.
3. Add to `configuration.yaml` and restart again:

   ```yaml
   netatmo_schedules:
   ```

### Manual

Copy `custom_components/netatmo_schedules` into `<config>/custom_components/`, add `netatmo_schedules:` to `configuration.yaml` and restart.

### Options

```yaml
netatmo_schedules:
  home_id: "5a1b2c3d4e5f60718293a4b5"  # only if your account has several Netatmo homes
  scan_interval: "00:30:00"             # cloud refresh interval (minimum 5 minutes)
  backups: true                         # JSON backup before every save
  keep_backups: 50                      # number of backup files to keep
```

## What you get

### `sensor.netatmo_schedules`

- **State:** name of the active schedule.
- **Attributes:**
  - `home_id`
  - `rooms`: `[{id, name}]` for rooms that have a device
  - `schedules`: every heating schedule, for example:

```yaml
- id: "5f1e2d3c4b5a69788f6e5d4c"
  name: Default
  selected: true
  hg_temp: 7
  away_temp: 12
  timetable:            # m_offset = minutes since Monday 00:00
    - {m_offset: 0, zone_id: 1}
    - {m_offset: 330, zone_id: 0}   # Monday 05:30 -> Comfort
  zones:
    - id: 0
      name: Comfort
      type: 0                       # 0 Comfort, 1 Night, 5 Eco, 8 Comfort+, 4 custom
      rooms:
        - {id: "1234567890", therm_setpoint_temperature: 21}
```

### `netatmo_schedules.refresh`

Re-reads the schedules from the cloud now. After a cloud error (Netatmo sometimes answers HTTP 503) periodic refreshes back off from 15 minutes up to 4 hours; a manual refresh always tries.

### `netatmo_schedules.save`

Writes a complete schedule back to Netatmo (`synchomeschedule`). The easiest way is to start from the sensor attribute, change what you need and send it back:

```yaml
action: netatmo_schedules.save
data:
  schedule_id: "{{ schedule.id }}"
  timetable: "{{ schedule.timetable }}"
  zones: "{{ zones }}"
  # hg_temp / away_temp are optional, current values are kept if omitted
```

Safety checks: the timetable must start at `m_offset: 0`, every slot must point to an existing zone, and a JSON backup of **all** schedules is written to `<config>/netatmo_schedules_backups/` before saving. The service returns `{status, backup}`.

See [`examples/scripts.yaml`](examples/scripts.yaml) for two complete scripts: shifting every Comfort setpoint by ±0.5 °C, and writing a different weekday/weekend timetable.

## Blueprints

Import them from **Settings → Automations & scenes → Blueprints → Import blueprint** using these URLs:

- `https://github.com/emanueletech/ha-netatmo-schedules/blob/main/blueprints/automation/netatmo_schedules/weather_adaptive_comfort.yaml`
- `https://github.com/emanueletech/ha-netatmo-schedules/blob/main/blueprints/automation/netatmo_schedules/away_when_home_empty.yaml`
- `https://github.com/emanueletech/ha-netatmo-schedules/blob/main/blueprints/automation/netatmo_schedules/back_to_schedule.yaml`

### Comfort follows the weather

At three times a day (defaults 04:45, 11:00, 16:15, just before the Comfort periods) it averages the next 6 hours of the hourly forecast and applies a correction to every Comfort zone of the chosen schedule:

| Outdoor average | Default correction |
|---|---|
| below 3 °C | +1 °C |
| below 7 °C | +0.5 °C |
| 7 – 16 °C | 0 |
| from 16 °C | −0.5 °C |
| from 19 °C | −1 °C |
| wind ≥ 25 (weather unit, usually km/h) | +0.5 °C extra |

The total is capped at ±1 °C and setpoints stay between 15 and 25 °C; all values are configurable. The correction currently applied is stored in an `input_number` helper, so the old correction is removed before the new one is added. That means **manual changes made in the Netatmo app are preserved**, and nothing is written to Netatmo when the correction does not change.

Create the helper first (UI: Settings → Devices & services → Helpers → Number, min −3, max 3, step 0.5) or in YAML:

```yaml
input_number:
  heating_weather_correction:
    name: Heating weather correction
    min: -3
    max: 3
    step: 0.5
    initial: 0
    unit_of_measurement: "°C"
```

Tip: if you change the schedule by hand while a correction is active, the correction is still included in the new values. Set the helper to 0 only if you also remove the correction yourself.

### Away when nobody is home

Triggers when the occupancy entity has been "empty" for the chosen time (default 2 hours). Occupancy can be `zone.home` (0 people), a `person`, a `group` of persons, a `device_tracker` or a `binary_sensor` that is on when someone is home. It only acts:

- between two times (default 06:00 – 23:00, so it never fights the night schedule),
- when Netatmo is following its schedule (never overrides Frost guard or a manual Away),
- when the optional "guests" `input_boolean` is off.

### Back to schedule on the way home

If Netatmo is in Away mode, it goes back to the schedule when:

- one of the chosen persons/trackers enters a **near-home zone** (create one with a radius that matches how long your home takes to warm up, e.g. 10 km ≈ 20 minutes),
- an optional **ETA sensor** reports N minutes or less (works with car navigation sensors, Waze or Google travel time; optionally filtered by a destination sensor, e.g. only when the car is navigating to "Home"),
- someone is already home.

## Notes

- Netatmo applies Away / Frost guard to the whole home, so any room's climate entity works in the blueprints.
- Netatmo's cloud API occasionally returns 503 errors for a few minutes. If a save fails, retry after ~20 seconds.
- The sensor is created by the integration at start-up and is not tied to a config entry (no UI configuration yet).

## License

[MIT](LICENSE)
