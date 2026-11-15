# privacy

[how it works](ARCHITECTURE.md) · [reporting issues](../CONTRIBUTING.md) · [back to the README](../README.md)

**everything stays local.** no companion account, analytics, advertising SDK, remote server or internet permission. the WebView blocks network loads.

## what the app reads

- **game state:** the latest Hades frame and active profile/checkpoint.
- **progress:** run, build and progression values used by the companion.
- **controller input:** built-in controller events for the live input display.
- **playtime:** the matching Hades entry and active-session duration from Cocoon, opened read-only.
- **your preferences:** build targets, gift/shopping plans, tracked prophecies and hidden-content options in private app storage.

**firmware access:** the local bridge uses a supported privileged AYN service for fixed-purpose operations. the interface doesn't accept arbitrary commands or file paths, and doesn't request or read Steam credentials.

## what setup changes

- **game integration:** setup modifies supported executable/room-script entry points and adds the local exporter/launcher.
- **backups:** verified original files are retained for removal and recovery.
- **local copies:** runtime frames and companion copies stay on the device.
- **source data:** the integration doesn't write source saves, change achievements or edit Cocoon's database.

**other apps:** GameNative, Steam, Cocoon and Android have their own data handling and network behavior.

## sharing a bug report

- **public reports:** issues in this repository are public. share the app version, exact message and a relevant screenshot.
- **private details:** leave out account details, passwords, private saves and signing keys.
- **diagnostics:** there is no automatic upload.
