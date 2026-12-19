# 🤝 Contribuire / Contributing

## 🇮🇹 Italiano

Grazie! Ogni aiuto è benvenuto, anche senza scrivere codice.

- **Hai trovato un problema?** Apri una [segnalazione](https://github.com/emanueletech/ha-netatmo-schedules/issues/new/choose) con la versione di Home Assistant, il modello Netatmo (valvole, termostato, relè) e il log di `custom_components.netatmo_schedules`.
- **Soglie meteo:** se nel tuo clima funzionano meglio altri valori per il blueprint "Comfort follows the weather", raccontacelo in una issue: zona climatica, tipo di casa e valori usati.
- **Pull request:** una modifica per PR, con una riga nel README se cambia il comportamento. I controlli automatici (hassfest) devono passare.
- **Privacy:** prima di incollare log o YAML togli ID della casa, nomi delle stanze, coordinate e token.

## 🇺🇸 English

Thank you! Every bit of help is welcome, even without writing code.

- **Found a bug?** Open an [issue](https://github.com/emanueletech/ha-netatmo-schedules/issues/new/choose) with your Home Assistant version, Netatmo hardware (valves, thermostat, relay) and the `custom_components.netatmo_schedules` log.
- **Weather thresholds:** if other values work better in your climate for the "Comfort follows the weather" blueprint, tell us in an issue: climate zone, type of home and values used.
- **Pull requests:** one change per PR, with a README line if behaviour changes. The automatic checks (hassfest) must pass.
- **Privacy:** before pasting logs or YAML, remove home IDs, room names, coordinates and tokens.

### Debug log

```yaml
logger:
  logs:
    custom_components.netatmo_schedules: debug
```
