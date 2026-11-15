# Architecture

```mermaid
flowchart LR
  H[Original Hades executable] -->|Lua stdout frames| L[Capture launcher]
  L --> F[Latest local JSON frame]
  F --> B[Private firmware bridge]
  S[Active checkpoint] -->|read-only copy| B
  B --> A[Android companion]
  C[Controller / Cocoon playtime] -->|passive / read-only| A
```

## Android application

`MainActivity` hosts an offline WebView. The interface loads only bundled assets; network loads are blocked and the manifest requests no internet permission. Private preferences contain build targets, tracked goals and display options.

`GameLink` stages a fixed set of bundled installer/runtime files into private app storage. Its native interface accepts only the predefined probe, install and remove actions, with no user-supplied shell command or filesystem path.

The AYN `PServerBinder` firmware service provides the access needed for the local game link. This is device-specific privileged access, not a general Android storage permission. Firmware availability and the primary-user requirement are checked during setup.

## Game integration

- `live/ThorLive.lua` samples actual game state. Run fields are sampled about twice per second; completion catalogs about every four seconds.
- `live/ThorCatalog.lua` contains generated progression-rule metadata used by the exporter.
- `live/launcher.c` starts the preserved original executable with its original arguments and captures only complete `THORLIVE` stdout frames. It atomically replaces one bounded JSON file; it does not accumulate a general stdout log.
- Setup adds one importer to the supported `RoomManager.lua` and preserves the original files. There is no DLL injection or game-memory scanner.

## Private bridge and readers

`packaging/bridge.sh` binds accepted frames to the actual game PID/start time. It copies the current frame and the active profile's newer valid checkpoint. The Java decoder verifies the supported SGB1/checksum/LZ4/Luabins structure.

`ControllerReader` identifies the built-in controller by name and observes events without grabbing or writing the input device. `PlaytimeReader` opens Cocoon's database read-only, discovers a unique Hades entry and declines ambiguous matches.

No desktop-installed bridge, external metadata JAR or Shizuku activation is needed after installing the APK on supported firmware.

## Lifecycle and data freshness

Pre-save menu frames do not contain personalized build/progress data. New app resumes begin in a waiting state, then accept data for the current launch. The interface distinguishes loading, pre-save menus, House, run, offers, conversations and pause menus.

Readers run while the companion is resumed. The controller reader exits when its heartbeat ends. Hades pause menus can suspend Lua timers; the companion retains labelled state until sampling resumes.

## Installer boundaries

Fresh setup verifies known original hashes. Managed operations use verified backups and recorded installed hashes. File changes are blocked while Hades is running; unknown modifications are not overwritten. Source saves and Cocoon's database are never written by the integration.
