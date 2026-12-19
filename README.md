<div align="center">

<img src="docs/images/logo.svg" alt="Netatmo Schedules for Home Assistant" width="460">

**Leggi e modifica i programmi settimanali Netatmo da Home Assistant, e lascia che il riscaldamento segua il meteo.**<br>
*Read and edit your Netatmo weekly heating schedules from Home Assistant, and let the heating follow the weather.*

[![HACS Custom](https://img.shields.io/badge/HACS-custom-41BDF5?logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/docs/faq/custom_repositories/)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.1%2B-18BCF2?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Validate](https://img.shields.io/github/actions/workflow/status/emanueletech/ha-netatmo-schedules/validate.yml?branch=main&label=hassfest&logo=githubactions&logoColor=white)](https://github.com/emanueletech/ha-netatmo-schedules/actions/workflows/validate.yml)
[![Lingue](https://img.shields.io/badge/lingue%20%2F%20languages-IT%20·%20EN-9b7bff)](#)
[![Licenza MIT](https://img.shields.io/badge/licenza%20%2F%20license-MIT-43d17a)](LICENSE)
[![Stelle](https://img.shields.io/github/stars/emanueletech/ha-netatmo-schedules?label=stelle%20%2F%20stars&color=ffb347&style=flat)](https://github.com/emanueletech/ha-netatmo-schedules/stargazers)

[![Apri in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=emanueletech&repository=ha-netatmo-schedules&category=integration)

[Funzioni / Features](#-cosa-fa--what-it-does) · [Installazione / Install](#-installazione--install) · [Blueprint](#-blueprint) · [Servizi / Services](#-servizi--services) · [Contribuire / Contributing](#-contribuire--contributing) · [Licenza / License](#-licenza--license)

<br>

<img src="docs/images/how-it-works.svg" alt="How the weather correction works: forecast, correction, new Comfort temperatures" width="860"><br>
<sub>Come funziona la correzione meteo · <i>How the weather correction works</i></sub>

</div>

## ✨ Cosa fa / What it does

L'integrazione ufficiale Netatmo sa **scegliere** un programma, ma non sa **leggerlo né modificarlo**. Questa integrazione colma il buco e lascia il cloud Netatmo come unica fonte: quello che cambi nell'app Netatmo compare in Home Assistant, e viceversa. Nessun programmatore parallelo in HA.<br>
*The official Netatmo integration can **switch** schedules, but it can't **read or edit** them. This integration fills that gap and keeps the Netatmo cloud as the single source of truth: changes in the Netatmo app show up in Home Assistant and the other way round. No parallel scheduler in HA.*

| | 🇮🇹 Italiano | 🇺🇸 English |
|:-:|---|---|
| 📅 | Legge tutti i programmi: fasce orarie, zone (Comfort, Notte, Eco…) e temperature per stanza | Reads every schedule: time slots, zones (Comfort, Night, Eco…) and per-room temperatures |
| ✏️ | Li modifica da automazioni e script, con controlli prima di salvare | Edits them from automations and scripts, with checks before saving |
| 💾 | Backup JSON di tutti i programmi prima di ogni salvataggio | JSON backup of every schedule before each save |
| 🌦️ | Blueprint: la temperatura Comfort segue le previsioni (freddo, mite, vento) | Blueprint: the Comfort temperature follows the forecast (cold, mild, wind) |
| 🏃 | Blueprint: modalità Assente quando la casa resta vuota | Blueprint: Away mode when the house is empty |
| 🚗 | Blueprint: torna al programma quando qualcuno sta rientrando | Blueprint: back to schedule when someone is on the way home |
| 🔁 | Si riallinea da solo, e se il cloud Netatmo dà errore aspetta e riprova | Re-syncs by itself, and backs off when the Netatmo cloud returns errors |
| 🔑 | Nessun login in più: usa la sessione dell'integrazione Netatmo ufficiale | No extra login: it reuses the official Netatmo integration's session |

<div align="center">
<img src="docs/images/weekly-schedule.svg" alt="Weekly schedule with different weekdays and weekend, read from sensor.netatmo_schedules" width="860"><br>
<sub>Settimana e weekend diversi, scritti da uno script di esempio · <i>Different weekdays and weekend, written by an example script</i></sub>
</div>

## 📥 Installazione / Install

**Requisiti / Requirements:** Home Assistant 2025.1+ · integrazione [Netatmo](https://www.home-assistant.io/integrations/netatmo/) ufficiale già configurata con valvole o termostato Netatmo Energy · *official Netatmo integration already set up with Netatmo Energy valves or thermostat*.

<details open>
<summary><b>🧩 HACS</b> (consigliato / recommended)</summary>
<br>

**IT**
1. Premi il pulsante **Apri in HACS** qui sopra, oppure HACS → ⋮ → **Repository personalizzati** → `https://github.com/emanueletech/ha-netatmo-schedules`, categoria **Integrazione**.
2. Installa **Netatmo Schedules** e riavvia Home Assistant.
3. Aggiungi a `configuration.yaml` e riavvia di nuovo:

**EN**
1. Press the **Open in HACS** button above, or HACS → ⋮ → **Custom repositories** → `https://github.com/emanueletech/ha-netatmo-schedules`, category **Integration**.
2. Install **Netatmo Schedules** and restart Home Assistant.
3. Add to `configuration.yaml` and restart again:

```yaml
netatmo_schedules:
```

</details>

<details>
<summary><b>📁 Manuale / Manual</b></summary>
<br>

Copia / *copy* `custom_components/netatmo_schedules` in / *into* `<config>/custom_components/`, aggiungi / *add* `netatmo_schedules:` a / *to* `configuration.yaml` e riavvia / *and restart*.

</details>

<details>
<summary><b>⚙️ Opzioni / Options</b></summary>
<br>

```yaml
netatmo_schedules:
  home_id: "5a1b2c3d4e5f60718293a4b5"  # solo con più case Netatmo / only with several Netatmo homes
  scan_interval: "00:30:00"             # rilettura dal cloud (min 5 min) / cloud refresh (min 5 min)
  backups: true                         # backup JSON prima di ogni salvataggio / JSON backup before every save
  keep_backups: 50                      # quanti backup tenere / how many backups to keep
```

</details>

## 🧭 Blueprint

| | Blueprint | 🇮🇹 Cosa fa | 🇺🇸 What it does | Importa / Import |
|:-:|---|---|---|:-:|
| 🌦️ | **Comfort follows the weather** | Alza o abbassa il Comfort in base alla media delle prossime ore | Raises or lowers Comfort from the average of the next hours | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Femanueletech%2Fha-netatmo-schedules%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fnetatmo_schedules%2Fweather_adaptive_comfort.yaml) |
| 🏃 | **Away when nobody is home** | Assente dopo X ore di casa vuota, solo in una fascia oraria | Away after X hours of empty house, only within a time window | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Femanueletech%2Fha-netatmo-schedules%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fnetatmo_schedules%2Faway_when_home_empty.yaml) |
| 🚗 | **Back to schedule on the way home** | Torna al programma quando ti avvicini o il navigatore dice che manca poco | Back to schedule when you get close or your navigation says you're almost home | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Femanueletech%2Fha-netatmo-schedules%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fnetatmo_schedules%2Fback_to_schedule.yaml) |

Il primo richiede questa integrazione; gli altri due funzionano anche solo con l'integrazione Netatmo ufficiale.<br>
*The first one needs this integration; the other two work with the official Netatmo integration alone.*

<details>
<summary><b>🌦️ Comfort segue il meteo / Comfort follows the weather</b></summary>
<br>

**IT** — Tre volte al giorno (predefinito 04:45, 11:00, 16:15, poco prima delle fasce Comfort) fa la media delle prossime 6 ore di previsioni orarie e corregge tutte le zone Comfort del programma scelto. La correzione attuale è salvata in un `input_number`: prima di applicare la nuova viene tolta la vecchia, così **le modifiche fatte a mano nell'app Netatmo restano**, e se la correzione non cambia non scrive niente.

**EN** — Three times a day (defaults 04:45, 11:00, 16:15, just before the Comfort periods) it averages the next 6 hours of the hourly forecast and corrects every Comfort zone of the chosen schedule. The current correction is stored in an `input_number`: the old one is removed before the new one is applied, so **manual edits made in the Netatmo app are kept**, and nothing is written when the correction doesn't change.

| Media esterna / Outdoor average | Correzione / Correction |
|---|:-:|
| sotto / below 3 °C | **+1 °C** |
| sotto / below 7 °C | **+0.5 °C** |
| 7 – 16 °C | 0 |
| da / from 16 °C | **−0.5 °C** |
| da / from 19 °C | **−1 °C** |
| vento / wind ≥ 25 km/h | **+0.5 °C** extra |

Totale massimo ±1 °C, temperature sempre tra 15 e 25 °C: è tutto regolabile. / *Total capped at ±1 °C, setpoints always between 15 and 25 °C: everything is configurable.*

Crea prima l'helper / *create the helper first* (Impostazioni → Dispositivi e servizi → Aiutanti → Numero / *Settings → Devices & services → Helpers → Number*, min −3, max 3, step 0.5) oppure / *or*:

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

</details>

<details>
<summary><b>🏃 Assente con casa vuota / Away when nobody is home</b></summary>
<br>

**IT** — Mette Netatmo in **Assente** quando la casa è vuota da un certo tempo (predefinito 2 ore). La presenza può essere `zone.home` (0 persone), una `person`, un `group`, un `device_tracker` o un `binary_sensor` acceso quando c'è qualcuno. Agisce solo dentro una fascia oraria (predefinito 06:00–23:00), solo se Netatmo sta seguendo il programma (non tocca mai Antigelo o un Assente manuale) e mai se l'interruttore facoltativo "ospiti" è acceso.

**EN** — Puts Netatmo in **Away** when the house has been empty for a while (default 2 hours). Occupancy can be `zone.home` (0 people), a `person`, a `group`, a `device_tracker` or a `binary_sensor` that is on when someone is home. It only acts within a time window (default 06:00–23:00), only while Netatmo follows its schedule (it never overrides Frost guard or a manual Away) and never while the optional "guests" toggle is on.

</details>

<details>
<summary><b>🚗 Ritorno al programma / Back to schedule on the way home</b></summary>
<br>

**IT** — Se Netatmo è in Assente, torna al programma quando:
- una delle persone scelte entra in una **zona "vicino a casa"** (raggio adatto al tempo che serve a scaldare, es. 10 km ≈ 20 minuti);
- un **sensore di arrivo** facoltativo (navigatore dell'auto, Waze, Google) dice che mancano N minuti o meno, eventualmente solo se la destinazione è "Casa";
- qualcuno è già in casa.

**EN** — If Netatmo is in Away mode, it goes back to the schedule when:
- one of the chosen people enters a **"near home" zone** (radius matching your warm-up time, e.g. 10 km ≈ 20 minutes);
- an optional **ETA sensor** (car navigation, Waze, Google travel time) reports N minutes or less, optionally only when the destination is "Home";
- someone is already home.

</details>

## 🛠️ Servizi / Services

<details>
<summary><b><code>sensor.netatmo_schedules</code></b> — stato e attributi / state and attributes</summary>
<br>

Stato: nome del programma attivo. Attributi: `home_id`, `rooms`, `schedules`. / *State: active schedule name. Attributes: `home_id`, `rooms`, `schedules`.*

```yaml
- id: "5f1e2d3c4b5a69788f6e5d4c"
  name: Default
  selected: true
  hg_temp: 7
  away_temp: 12
  timetable:            # m_offset = minuti da lunedì 00:00 / minutes since Monday 00:00
    - {m_offset: 0, zone_id: 1}
    - {m_offset: 330, zone_id: 0}   # lunedì / Monday 05:30 → Comfort
  zones:
    - id: 0
      name: Comfort
      type: 0                       # 0 Comfort, 1 Night, 5 Eco, 8 Comfort+, 4 custom
      rooms:
        - {id: "1234567890", therm_setpoint_temperature: 21}
```

</details>

<details>
<summary><b><code>netatmo_schedules.save</code></b> — scrive un programma / writes a schedule</summary>
<br>

Parti dall'attributo del sensore, cambia quello che serve e rimandalo. / *Start from the sensor attribute, change what you need and send it back.*

```yaml
action: netatmo_schedules.save
data:
  schedule_id: "{{ schedule.id }}"
  timetable: "{{ schedule.timetable }}"
  zones: "{{ zones }}"
  # hg_temp / away_temp facoltativi / optional
```

**Controlli / Checks:** il programma deve iniziare a `m_offset: 0`, ogni fascia deve puntare a una zona esistente, e prima di salvare viene scritto un backup in `<config>/netatmo_schedules_backups/`. Il servizio risponde `{status, backup}`. / *The timetable must start at `m_offset: 0`, every slot must point to an existing zone, and a backup is written to `<config>/netatmo_schedules_backups/` before saving. The service returns `{status, backup}`.*

Esempi completi in / *full examples in* [`examples/scripts.yaml`](examples/scripts.yaml): alzare o abbassare tutto il Comfort di ±0,5 °C, e orari diversi tra settimana e weekend. / *shift every Comfort setpoint by ±0.5 °C, and different weekday/weekend timetables.*

</details>

<details>
<summary><b><code>netatmo_schedules.refresh</code></b> — rilegge dal cloud / re-reads from the cloud</summary>
<br>

Rilegge subito i programmi. Se il cloud Netatmo risponde con errori (capita, es. HTTP 503), le letture automatiche si diradano da 15 minuti fino a 4 ore; quella manuale prova sempre. / *Re-reads the schedules now. When the Netatmo cloud returns errors (it happens, e.g. HTTP 503) automatic reads back off from 15 minutes up to 4 hours; a manual refresh always tries.*

</details>

## 💡 Note / Notes

- **IT** — Assente e Antigelo valgono per tutta la casa Netatmo: nei blueprint va bene l'entità `climate` di qualsiasi stanza. Se un salvataggio fallisce per un errore del cloud, riprova dopo una ventina di secondi.
- *EN — Away and Frost guard apply to the whole Netatmo home: any room's `climate` entity works in the blueprints. If a save fails because of a cloud error, retry after about 20 seconds.*

## 🤝 Contribuire / Contributing

**IT** — Segnalazioni, idee e pull request sono benvenute: trovi la guida in [CONTRIBUTING.md](CONTRIBUTING.md) e i [modelli di issue](https://github.com/emanueletech/ha-netatmo-schedules/issues/new/choose). Sono utili soprattutto le soglie meteo che funzionano bene nel tuo clima.<br>
*EN — Bug reports, ideas and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md) and the [issue templates](https://github.com/emanueletech/ha-netatmo-schedules/issues/new/choose). Weather thresholds that work well in your climate are especially useful.*

## ⚖️ Licenza / License

[MIT](LICENSE). Progetto indipendente, non affiliato a Netatmo né a Home Assistant. / *Independent project, not affiliated with Netatmo or Home Assistant.*
