# how it works

[building](BUILDING.md) · [privacy](PRIVACY.md) · [back to the README](../README.md)

```mermaid
flowchart LR
  H[original Hades executable] -->|Lua stdout frames| L[capture launcher]
  L --> F[latest local JSON frame]
  F --> B[private firmware bridge]
  S[active checkpoint] -->|read-only copy| B
  B --> A[Android companion]
  C[controller / Cocoon playtime] -->|passive / read-only| A
```

## Android app

- **interface:** `MainActivity` hosts an offline WebView with bundled assets. network loads are blocked, and the manifest requests no internet permission.
- **preferences:** private storage holds build targets, tracked goals and display options.
- **game link:** `GameLink` stages fixed installer/runtime files into private storage. its native interface accepts predefined probe, install and remove actions; no user-supplied command or path.
- **firmware access:** AYN's `PServerBinder` service provides the device-specific privileged connection. setup checks its availability and the primary Android user requirement.

## game integration

- **live exporter:** `live/ThorLive.lua` samples actual run state about twice per second and completion catalogs about every four seconds.
- **progression rules:** `live/ThorCatalog.lua` contains generated metadata used by the exporter.
- **capture launcher:** `live/launcher.c` starts the preserved original executable with its original arguments. it captures complete `THORLIVE` frames and atomically replaces one bounded JSON file, without accumulating a general stdout log.
- **game hook:** setup adds one importer to the supported `RoomManager.lua`, preserving the original files. there is no DLL injection or game-memory scanner.

## local bridge & readers

- **bridge:** `packaging/bridge.sh` binds frames to the actual game PID/start time. it copies the current frame and the active profile's newer valid checkpoint.
- **checkpoint decoder:** verifies the supported SGB1/checksum/LZ4/Luabins structure in Java.
- **controller:** `ControllerReader` finds the built-in controller by name and observes events without grabbing or writing its input device.
- **playtime:** `PlaytimeReader` opens Cocoon's database read-only, finds a unique Hades entry and declines ambiguous matches.

**after installation:** no desktop-installed bridge, external metadata JAR or Shizuku activation needed on supported firmware.

## session state & freshness

- **before save selection:** menu frames exclude personalized build/progress data.
- **opening the companion:** starts in a waiting state, then accepts data for the current launch.
- **game context:** distinguishes loading, pre-save menus, House, run, offers, conversations and pause menus.
- **reader lifetime:** readers run while the companion is resumed; the controller reader exits when its heartbeat ends.
- **paused game:** Hades menus can suspend Lua timers. retained state stays labelled until sampling resumes.

## installer checks

- **fresh setup:** verifies known original hashes.
- **managed changes:** require verified backups and recorded installed hashes.
- **active game:** file changes are blocked while Hades is running.
- **unknown modifications:** aren't overwritten.
- **save data:** source saves and Cocoon's database aren't written by the integration.
