# Privacy

Underworld Companion has no companion account, analytics, advertising SDK, remote server or internet permission. The WebView blocks network loads.

## Local data used

- The latest Hades telemetry frame and active profile/checkpoint.
- Your run/build/progression values needed to display the companion.
- Built-in controller events for the live input display.
- The matching Hades entry and active-session duration from Cocoon, opened read-only.
- Private companion preferences such as build targets, gift/shopping plans, tracked prophecies and hidden-content options.

The bridge has privileged access through a supported AYN firmware service, but the bundled operations are fixed-purpose. The interface does not accept arbitrary commands or file paths. It does not request or read Steam credentials.

## Files changed

Setup modifies the supported game executable/room-script entry points and adds the local exporter/launcher, retaining verified original backups. Runtime frames and companion copies are stored locally. The integration does not write source saves, change achievements or edit Cocoon's database.

GameNative, Steam, Cocoon and Android have their own separate data handling and network behavior.

## Bug reports

Issue reports on this public repository are public. Share the version, exact message and relevant screenshot. Avoid account details, passwords, private save files and signing keys. There is no automatic diagnostic upload.
