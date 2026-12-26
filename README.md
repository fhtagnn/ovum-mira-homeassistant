# OVUM MIRA for Home Assistant

[![Latest release](https://img.shields.io/github/v/release/fhtagnn/ovum-mira-homeassistant)](https://github.com/fhtagnn/ovum-mira-homeassistant/releases/latest)
[![Tests](https://github.com/fhtagnn/ovum-mira-homeassistant/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/fhtagnn/ovum-mira-homeassistant/actions/workflows/tests.yml)
[![Validate](https://github.com/fhtagnn/ovum-mira-homeassistant/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/fhtagnn/ovum-mira-homeassistant/actions/workflows/validate.yml)
[![License](https://img.shields.io/github/license/fhtagnn/ovum-mira-homeassistant)](LICENSE)

<p align="center">
  <img src="custom_components/ovum_mira/brand/logo@2x.png" alt="OVUM MIRA integration logo" width="384">
</p>

Community Home Assistant integration for OVUM heat pumps using the MIRA controller and Modbus TCP.

> **Release status:** `0.2.1` is the current stable release. Real-device validation covers Home Assistant 2026.12.2 and the MIRA environment listed below.

## Disclaimer

This is an independent community project. It is **not affiliated with, maintained by, sponsored by, or endorsed by OVUM Heiztechnik GmbH**. OVUM and MIRA product names are used only to identify compatible equipment.

The integration can change heat-pump settings. Review your installation and controller documentation before enabling writable entities. Thermal-energy values derived from MIRA power data are intended for monitoring and are not metering-grade.

## Compatibility and tested environment

- Home Assistant 2026.12.2 or newer
- MIRA 1.1.6
- Modbus TCP
- HSM Unit ID 110
- One WPM unit, Unit ID 111

The automated regression matrix covers Home Assistant 2026.10.0, 2026.10.4, 2026.11.0 and 2026.12.2, including the central Modbus connection path. The older environments are retained for regression checks; the minimum supported version is Home Assistant 2026.12.2. Extended real-device testing on Home Assistant 2026.12.2 passed restart, integration reload, parameter writes, diagnostics download, existing automations and log review. Deliberate Modbus disconnection and automatic recovery remain unverified on the real device.

Other compatible MIRA 1.1.x systems may work, but should be treated as unverified until reported by users. Multiple WPM units and WPM Unit IDs other than 111 are supported by the configuration but have not been tested on real hardware.

## Features

- Local Modbus TCP communication through Home Assistant's shared Modbus connection; no cloud service required
- Automatic detection of domestic hot water, heating buffer, and heating circuits
- Optional one-/two-sensor DHW and heating-buffer configuration
- Multiple WPM support
- Domestic-hot-water control and main switch
- Heating-circuit operating mode and room target controls
- Temperature, power, status, runtime, and diagnostic sensors
- Semantic Modbus-connectivity, WPM-problem, and WPM-running binary sensors
- Importable automation blueprints for health, run-cycle, and status notifications
- Derived electrical and thermal energy statistics
- COP / work-factor monitoring
- Operating-mode energy and work factors for domestic hot water and heating
- Compressor cycling metrics and average completed-cycle runtime
- DHW start detection, average heating interval, and diagnostic median interval
- Transparent linear prediction of the next DHW heating start
- Home Assistant diagnostics with synchronized analysis history
- Safe change-only writes for persistent MIRA `P_*` parameters

## Installation

### HACS custom repository

[![Open your Home Assistant instance and add this repository to HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=fhtagnn&repository=ovum-mira-homeassistant&category=integration)

Until the project is accepted into the HACS default list:

1. Use the button above, or open HACS manually.
2. Open **Custom repositories**.
3. Add `https://github.com/fhtagnn/ovum-mira-homeassistant` as an **Integration**.
4. Install **OVUM MIRA**.
5. Restart Home Assistant.
6. Add **OVUM MIRA** under **Settings → Devices & services**.

### Manual installation

Copy `custom_components/ovum_mira` into your Home Assistant configuration directory:

```text
/config/custom_components/ovum_mira/
```

Restart Home Assistant and add the integration from **Settings → Devices & services**.

## MIRA preparation

Enable Modbus TCP on the MIRA controller and note whether a Modbus login code is configured. The integration supports a login code, but it can also connect when login is disabled.

Do not expose Modbus TCP directly to the internet. Keep the controller on a trusted local network.

## Connection parameters

The initial setup asks for the values needed to reach the existing MIRA installation:

- **Host / IP address** — hostname or local IP address of the MIRA controller.
- **Port** — Modbus TCP port. MIRA normally uses port `502`.
- **Number of WPM units** — number of installed WPM units from `1` to `8`. WPM 1 uses Unit ID 111 and additional WPMs use the following Unit IDs up to 118.
- **Modbus login code** — optional numeric login configured on MIRA. Leave the field empty when Modbus login is disabled on the controller.

The connection is tested before the config entry is created. Later changes to host, port, WPM count, or the Modbus login code should be made with Home Assistant's **Reconfigure** flow. The stored code is shown as a masked field; an empty value is valid only when controller login is disabled. Immediately before each controller write, the integration checks login status register 100 on every configured OVUM unit. An expired session is renewed with the stored code; a rejected stored code starts Home Assistant's **Reauthenticate** flow. Both reconfiguration flows validate the complete connection before saving and keep the existing config entry, preserving the integration's data association. Changing the code on MIRA may leave an already-open Modbus session readable; reconfigure the integration immediately so the stored code is updated before the next write.

Home Assistant 2026.10 or newer owns the underlying Modbus connection, reconnects it when needed, and serializes requests from integrations that use the same host and port. OVUM MIRA still stores its own host, port, WPM count, and login code; no separate `modbus:` YAML configuration is required.

## Installation options

Physical installation details that cannot be inferred safely from register values are stored as Home Assistant config-entry options and can be changed later from the integration options flow:

- **Heating-buffer sensor count** — choose `1` or `2` according to the temperature sensors physically installed. The upper-buffer-temperature entity is exposed only for a two-sensor setup.
- **Domestic-hot-water sensor count** — choose `1` or `2`. With one sensor, the MIRA `WW_ACTUALTEMPO` input is used as the primary DHW temperature; with two sensors, the additional lower-temperature value is exposed separately.
- **Heating circuit 1 room sensor** — enable only when a real MIRA room-temperature sensor is installed. When enabled, Home Assistant can expose a room climate entity; without it, the circuit water temperature is not presented as room temperature.

Changing these installation options reloads the config entry but does not create a new one.

## Automation blueprints

The repository includes optional Home Assistant blueprints for permanent system-health monitoring, run start/end notifications, and detailed WPM status observation. Their entity selectors show only compatible OVUM MIRA entities. Installing the integration does not create an automation or send notifications automatically.

See [Automation blueprints](docs/AUTOMATION_BLUEPRINTS.md) for one-click import buttons, behavior, defaults, and notification options.

## Persistent parameter writes

MIRA parameter types prefixed with `P_` are persistent controller parameters. The integration writes them only when the requested value differs from the current value and performs read-back verification. They are never intentionally rewritten on every polling cycle.

Write failures from Home Assistant entity actions are reported to the user rather than silently ignored.

## Energy, efficiency, and cycling

The integration integrates reported electrical and thermal power over time to produce kWh sensors. It also provides instantaneous COP and accumulated work-factor values. Communication gaps longer than two minutes are not backfilled using stale power values.

Energy is additionally classified into domestic-hot-water, heating, cooling, and unclassified/other buckets from WPM operating-state transitions. Domestic-hot-water and heating mode-energy/work-factor sensors are enabled by default. Cooling metrics are initially disabled by default; ambiguous or unreconstructable energy stays explicitly unclassified rather than being guessed.

Compressor starts are derived conservatively from observed inactive-to-active state transitions. Internal active-state changes, including normal defrost within one run, do not count as new starts. A Home Assistant restart while the compressor is already active establishes a baseline and does not invent a start.

Thermal power reported by MIRA is not a calibrated heat meter, so derived thermal energy and work-factor values are suitable for monitoring and optimization rather than billing.

## DHW analytics

A DHW heating start is detected when a WPM enters the MIRA `HOT_WATER` status. The integration stores recent observed start temperatures and estimates the typical trigger temperature.

It also derives the average interval between recent valid DHW starts. Intervals below 2 hours, above 72 hours, or crossing an analysis-history gap longer than 2 minutes are excluded. The normal sensor uses the arithmetic mean of up to 10 valid intervals; a median interval is available as a diagnostic entity.

While DHW heating is inactive, the integration calculates the current cooling slope from recent synchronized temperature samples and linearly extrapolates when the observed trigger temperature will be reached. This produces a transparent estimate of the next DHW heating start and can help evaluate circulation-pump behavior.

The analytics are informational only and are not used to control the heat pump.

An optional **holiday-mode heuristic** can pause the next-start forecast when the effective DHW target is at or below a user-configured threshold. OVUM does not expose a holiday-mode register in the supported interface, so this is an inferred condition, not a controller-reported status. Enable it in the integration's **Configure** options and adjust the suggested 15 °C threshold to your installation; detection is disabled by default. The comparison uses the effective target, not the actual tank temperature. Other setbacks can trigger it as well, and the end of holiday mode cannot be predicted. Forecasting resumes above the threshold when sufficient data is available; measurements, energy accounting and controller settings remain unaffected. See [DHW analytics](docs/DHW_ANALYTICS.md#optional-holiday-mode-heuristic) for configuration, examples and diagnostic attributes.

## Diagnostics and privacy

Home Assistant's standard diagnostics export contains controller state and a compact synchronized analysis history. Credentials such as the Modbus login code are excluded. Review diagnostics before sharing them publicly because they may still reveal details about your home's operation.

## Support and feedback

- Report reproducible problems with the [bug-report form](https://github.com/fhtagnn/ovum-mira-homeassistant/issues/new?template=bug_report.yml).
- Propose new entities or controller features with the [feature-request form](https://github.com/fhtagnn/ovum-mira-homeassistant/issues/new?template=feature_request.yml).
- Include the Home Assistant, integration, and MIRA versions as well as the affected Unit ID when known.
- Never publish login codes, credentials, private network addresses, serial numbers, or unreviewed diagnostics.
- Follow the [security policy](SECURITY.md) for a potentially sensitive vulnerability.

## Updating and removing the integration

For updates, keep the existing OVUM MIRA config entry and update the custom integration in place. Do **not** delete and recreate the config entry merely to install a new version. The integration's energy, analysis-history, and DHW-analytics stores are associated with Home Assistant's config-entry ID; a newly created entry receives a different ID and will not automatically attach itself to the previous stores. See [Upgrade and data compatibility](docs/UPGRADES.md) for the supported migration path.

To permanently remove the integration, open **Settings → Devices & services**, select **OVUM MIRA**, and remove its config entry. Then uninstall the custom integration from HACS, or remove `/config/custom_components/ovum_mira/` for a manual installation, and restart Home Assistant if required. Take a Home Assistant backup first if historical data or the integration-managed stores may be needed later. Reinstalling as a new config entry is not a supported method for reconnecting old integration-managed storage.

## Documentation

Additional technical notes are included in:

- [Energy and efficiency statistics](docs/ENERGY_STATISTICS.md)
- [DHW analytics](docs/DHW_ANALYTICS.md)
- [Analysis history and diagnostics export](docs/ANALYSIS_EXPORT.md)
- [Automation blueprints](docs/AUTOMATION_BLUEPRINTS.md)
- [Upgrade and data compatibility](docs/UPGRADES.md)
- [Release setup notes](docs/RELEASE_SETUP.md)
- [Contributing](CONTRIBUTING.md)
- [AI-assisted development policy](AI_POLICY.md)

Original OVUM protocol PDFs/XLS files are intentionally **not distributed** by this repository.

## AI-assisted development

Development of this project has been **AI-assisted using OpenAI ChatGPT**, including help with implementation, tests, documentation, and review. A human maintainer reviews changes and is responsible for release decisions and published code. See `AI_POLICY.md` for the project policy.

## License

Licensed under the Apache License 2.0. See `LICENSE` and `NOTICE`.
