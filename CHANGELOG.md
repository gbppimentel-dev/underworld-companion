# changelog

## [1.12-icon-refresh] — 2026-11-25

- **app icon:** sync the Hades/Zagreus artwork and guide badge already installed on the development Thor.
- **public source:** replace the older icon wrapper with the exact installed PNG. the Java/WebView code, game link and installer are unchanged.
- **download:** publish the already-signed installed APK with the original certificate. Android still reports v1.12 / code 17; the GitHub tag/filename distinguishes this icon revision.
- **checks:** source rebuild code/resources and decoded icon pixels compared with the installed APK; no installer/removal/gameplay checks repeated for this icon-only change. see the patch validation record and original v1.12 baseline.

## [1.12] — 2026-11-15

first public release for the tested AYN Thor / GameNative / Hades I configuration.

### what's included

- **run dashboard:** live state, adaptive boon routes and contextual offer guidance.
- **completion:** people, gifts, keepsakes, companions and progression trackers.
- **game phases:** loading, pre-save menu, House, run, conversation and pause views.
- **offline tools:** boon library, local plans, controller navigation and live input display.
- **setup:** APK-native detection, verified installation, repair, removal and original-file backups.
- **discovery:** dynamic Wine-user path, controller-device and Cocoon Hades-entry detection.

### installer fixes

- **file verification:** avoid Android's predefined `hash` alias.
- **controller navigation:** exclude closed Maintenance controls.
- **file ownership:** preserve GameNative ownership for writable mod/live-data directories.
- **managed records:** parse installation hashes as data and retain protections for unknown changes.

### what was tested

- **installer round trip:** clean companion data/original-file setup, removal, reinstall, repair and active-game protection on the development Thor.
- **source saves:** unchanged by installer operations.
- **independent link:** private bridge, real Hades frames, controller reader and Cocoon playtime checked with the old global helpers isolated.
- **final update:** existing preferences retained; signed APK runtime payload matches the device-tested candidate.

**compatibility:** other firmware/game builds remain unverified. see [compatibility](docs/COMPATIBILITY.md).

[1.12]: https://github.com/gbppimentel-dev/underworld-companion/releases/tag/v1.12

[1.12-icon-refresh]: https://github.com/gbppimentel-dev/underworld-companion/releases/tag/v1.12-icon-refresh
