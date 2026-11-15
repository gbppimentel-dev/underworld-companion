# Changelog

## [1.12] — 2026-11-15

First public release of Underworld Companion for the validated AYN Thor / GameNative / Hades I configuration.

### Included

- Live Run dashboard, adaptive boon routes and contextual offer guidance.
- People, gifts, keepsakes, companions and completion/progression trackers.
- Distinct loading, pre-save menu, House, run, dialogue and pause states.
- Offline library, local plans, controller navigation and live input display.
- APK-native detection, verified setup, repair, removal and original-file backups.
- Dynamic Wine-user path, controller-device and Cocoon Hades-entry discovery.

### Installer fixes

- Avoid the Android shell's predefined `hash` alias during file verification.
- Exclude closed Maintenance controls from controller selection.
- Preserve GameNative ownership for writable mod/live-data directories.
- Parse recorded installation hashes as data and retain protections for unknown changes.

### Validation

Clean companion data/original-file setup, removal, reinstall, repair and active-game protection were checked on the development Thor. Installer operations left the source save/profile files unchanged. The private bridge, actual Hades live frames, controller reader, playtime and preference preservation were checked independently of the old global helpers.

The signed APK's runtime payload matches the device-tested candidate. Other firmware/game builds remain unverified; see [Compatibility](docs/COMPATIBILITY.md).

[1.12]: https://github.com/gbppimentel-dev/underworld-companion/releases/tag/v1.12
