# Changelog

## 0.2.1 - 2026-12-26

### Changed
- Promote 0.2.1-beta.2 to stable without functional changes.
- Set the minimum supported Home Assistant version to 2026.12.2.
- Pin known-compatible Bluetooth test dependencies for CI only.

### Validation
- Extended real-device testing on HA 2026.12.2: restart, reload, writes, diagnostics, automations and log review passed.
- Deliberate Modbus disconnection and automatic recovery remain unverified on the real device.

## 0.2.1-beta.2 - 2026-12-12

### Fixed
- Synchronize diagnostic and manifest versions and keep the release consistency test independent of a hard-coded version.

## 0.2.1-beta.1 - 2026-12-12

### Changed
- Use Home Assistant 2026.11's native climate and water-heater temperature API while retaining compatibility with Home Assistant 2026.10.
- Test every change against Home Assistant 2026.10.0, 2026.10.4, 2026.11.0 and 2026.12.2, including their matching shared Modbus connection versions.
- Use Home Assistant's official `pytest-homeassistant` package for the 2026.11 and 2026.12 test environments.

## 0.2.0 - 2026-10-08

### Added
- Add enabled-by-default semantic binary sensors for installation-wide Modbus communication, per-WPM explicit problems, and per-WPM running state.
- Add importable Home Assistant blueprints for system-health notifications, WPM run start/end messages, and selectable WPM status observation.
- Restrict blueprint entity selectors to the OVUM MIRA integration and the required connectivity, problem, running, or enum device class.

### Changed
- Delegate Modbus TCP connection ownership, reconnection, request serialization, and sharing to Home Assistant's central Modbus integration.
- Use temporary shared Modbus units for setup, reauthentication, and reconfiguration probes without persisting a second connection.

### Fixed
- Apply the existing WPM status translation key to the enum status sensor.

### Compatibility
- Require Home Assistant 2026.10.0 or newer. Existing OVUM config entries, entity identities, and integration-managed history remain unchanged.

## 0.1.1 - 2026-09-30

### Fixed
- Recheck the authenticated-access status of every configured OVUM unit immediately before controller writes. Expired sessions are renewed with the stored login code, and a rejected stored code starts Home Assistant's reauthentication flow.
- Align the Modbus connection library with the version required by current Home Assistant releases.

### Added
- Add a complete typed protocol model for all documented Modbus Plus registers without enabling Plus polling or Home Assistant entities on Start-only installations.

### Documentation
- Add a one-click HACS repository link, public support routes, and visible release/CI status badges for community users.
- Update contributor, release, and private security-reporting instructions for the stable public repository.

### Changed
- Reuse the shared controller-step snapping helper for validated numeric writes.
- Build installation options through one shared config-entry mapping.
- Simplify stable entity object-ID selection without changing public IDs.

### Removed
- Remove the non-functional PV sensor-module configuration option and migrate existing config entries to schema version 6 without it.
- Remove the unreachable EMS runtime switch while retaining the typed EMS register definitions for future features.
- Remove the unused raw-register diagnostics helper and legacy compressor-runtime alias.

## 0.1.0 - 2026-09-21

### Added
- Ship local Home Assistant icon and logo assets based on the louvered OVUM outdoor-unit design, including normal and high-DPI variants.

### Changed
- Promote the tested `0.1.0` beta series to the first stable release.

### Validation
- Confirm login-code authentication and restored Modbus write access on a real MIRA installation with HSM Unit ID 110 and one WPM at Unit ID 111.

## 0.1.0-beta.4 - 2026-09-21

### Fixed
- Authenticate each OVUM unit with one FC16 write to login registers 101/102 and verify only status register 100. The previous implementation incorrectly read the write payload back together with the status, causing real controllers with login enabled to report a connection error.
- Include the failing Unit ID in login communication errors and retain the underlying exception in Home Assistant logs without logging the login code.

## 0.1.0-beta.3 - 2026-09-21

### Added
- Optional, configurable holiday-mode heuristic for the DHW next-start forecast. When enabled, an effective DHW target at or below the threshold pauses the prediction without changing controller settings or interrupting measurements and energy accounting.
- English and German option descriptions and diagnostic attributes explaining the inferred status and forecast suppression reason.

### Changed
- Allow the Modbus login code to be changed and verified through the normal reconfiguration flow.

### Documentation
- Explain that the supported OVUM Modbus interface does not expose holiday mode, including heuristic limitations, configuration and resumption behavior.
- Restrict the real-device tested WPM environment to a single unit with Unit ID 111; multiple units and other WPM IDs remain unverified.

### Fixed
- Prevent PV target-temperature number entities without name placeholders from failing during entity registration.

## 0.1.0-beta.2 - 2026-08-31

### Added
- Operating-mode energy accounting for domestic hot water, heating, cooling, and an unclassified/other bucket.
- Installation-wide domestic-hot-water and heating electrical energy, thermal energy, and work-factor sensors.
- Cooling energy/work-factor sensors, disabled by default until more real installations have been validated.
- Compressor cycling metrics: starts today, starts this week, rolling starts-per-day statistic, and average completed-cycle runtime.
- Domestic-hot-water average heating interval plus a diagnostic median interval sensor.

### Changed
- Energy storage schema moves from version 1 to version 2 with an explicit migration path.
- Version-1 authoritative total, daily, and weekly energy counters remain unchanged during migration. Available analysis history is replayed to reconstruct operating-mode energy; any unreconstructable residual is assigned to the unclassified/other bucket.
- Temporarily unconfigured WPM records continue to be retained in storage and are excluded from live aggregates until re-enabled.
- Diagnostics now report the integration version consistently with the beta.2 code version.
- Added and expanded upgrade/data-compatibility tests for storage migration, entity identity, and energy-statistics metadata.

### Compatibility
- Existing total energy entity unique IDs and long-term-statistics semantics are unchanged.
- The config-entry schema remains version 5; this release changes only the integration-managed energy store schema.
- No legacy Recorder or Powercalc statistics migration is performed.

## 0.1.0-beta.1

Initial public beta.

### Added
- Local Modbus TCP communication with OVUM MIRA.
- Config flow and configurable installation topology.
- Heating circuit and domestic hot water control.
- Buffer, temperature, and WPM monitoring.
- Electrical and thermal energy statistics.
- COP and performance statistics.
- Domestic hot water cycle analytics and linear next-start prediction.
- Diagnostics and synchronized analysis history.
- English and German translations.
- HACS metadata and HACS/Hassfest GitHub Actions.
- Apache-2.0 licensing, contribution and security documentation, and AI-assisted development disclosure.

The earlier development builds were internal prototypes and are not part of the public release history.
