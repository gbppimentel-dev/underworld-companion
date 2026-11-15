# Compatibility

## Available release builds

| Release | APK | Status |
| --- | --- | --- |
| [v1.12](https://github.com/gbppimentel-dev/underworld-companion/releases/tag/v1.12) | `UnderworldCompanion-v1.12.apk` | Device-tested on the configuration below |

There are no verified APK variants for other firmware or game distributions yet. Renaming the current APK does not make it compatible with another build.

## Validated configuration

| Component | Version / requirement |
| --- | --- |
| Hardware | AYN Thor |
| Android | 13 / API 33, primary Android user |
| Firmware | `Thor_V1.0.0.377_20260206_165408_user` |
| Firmware access | Supported AYN service; stock Force SELinux default Off |
| GameNative | `1.4.0`, version code `24` |
| Hades | I, Windows x64 Steam build `1.38290`, Steam app `1145360` |
| Library location | Standard GameNative Steam installation |
| Launcher pairing | Cocoon's per-game Use Companion setting |

The app does not change the device's SELinux setting. Enforcing mode and other firmware builds remain unverified. Runtime detection stops with a compatibility message when the required connection is unavailable.

## Supported original-file hashes

| Original file | SHA-256 |
| --- | --- |
| `x64/Hades.exe` | `fd13c422e2001145a30411630b7f5399d37e3c0f38e8f7e7eed22ff38f7ea97f` |
| `Content/Scripts/RoomManager.lua` | `ca379fe0708af778007aef929822e4cfe8cf3a47dd2a3d37bf57e582ddb1b924` |

The installer compares originals before a fresh installation. Repair/removal additionally verify the managed backup record and installed-file hashes.

## Verification scope

Validation used one Thor with cleared companion data and restored original game files. It covered APK-native setup, managed backups, removal, reinstall, repair, running-game protection, unchanged save/profile files during installation, live Hades data, controller observation and Cocoon playtime.

The private bundled bridge was tested while the old global helper files were isolated. A real profile was loaded and the game/companion frames were compared across resume and pause. The final signed release retained the current run and existing preferences.

This was not a factory reset or a second physical device. Cocoon pairing is a normal user step; a new-user pairing wizard is not automated by this APK. See [validation-v1.12.json](validation-v1.12.json) for the machine-readable record.

## Unverified or unsupported

| Configuration | Status |
| --- | --- |
| Other Thor firmware or GameNative versions | Unverified; report the exact versions and result |
| Enforcing SELinux mode | Unverified |
| GOG or another executable with a different hash | Unsupported by v1.12 |
| Hades II | Unsupported |
| Switch/other emulated console versions | Unsupported |
| Secondary Android users/work profiles | Unsupported |
| Unrecognized changes to core game/link files | Setup/repair refused |

Use the [compatibility report](https://github.com/gbppimentel-dev/underworld-companion/issues/new?template=compatibility.yml) to document another configuration. Do not attach original game executables or private saves.
