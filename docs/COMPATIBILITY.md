# compatibility

[setup](SETUP.md) · [download](https://github.com/gbppimentel-dev/underworld-companion/releases/latest) · [back to the README](../README.md)

## available builds

| release | APK | status |
| --- | --- | --- |
| **[v1.12 icon refresh](https://github.com/gbppimentel-dev/underworld-companion/releases/tag/v1.12-icon-refresh)** | `UnderworldCompanion-v1.12-icon-refresh.apk` | current icon revision, matched to the installed Thor build |
| **[v1.12](https://github.com/gbppimentel-dev/underworld-companion/releases/tag/v1.12)** | `UnderworldCompanion-v1.12.apk` | tested on the configuration below |

**other builds:** there aren't verified APK variants for other firmware or game distributions yet. renaming the APK won't change compatibility.

## tested configuration

| component | version / requirement |
| --- | --- |
| **device** | AYN Thor |
| **Android** | 13 / API 33, primary Android user |
| **firmware** | `Thor_V1.0.0.377_20260206_165408_user` |
| **firmware access** | supported AYN service; stock Force SELinux default Off |
| **GameNative** | `1.4.0`, version code `24` |
| **Hades** | I, Windows x64 Steam build `1.38290`, Steam app `1145360` |
| **library location** | standard GameNative Steam installation |
| **companion pairing** | Cocoon's per-game **Use Companion** setting |

**SELinux:** the app doesn't change this setting. enforcing mode and other firmware builds are unverified. setup shows a compatibility message if the required connection isn't available.

## original game-file hashes

| original file | SHA-256 |
| --- | --- |
| `x64/Hades.exe` | `fd13c422e2001145a30411630b7f5399d37e3c0f38e8f7e7eed22ff38f7ea97f` |
| `Content/Scripts/RoomManager.lua` | `ca379fe0708af778007aef929822e4cfe8cf3a47dd2a3d37bf57e582ddb1b924` |

**fresh setup:** checks the original files before making changes.

**repair and removal:** also check the managed backup record and installed-file hashes.

## what was checked

**icon refresh:** the installed Thor had newer launcher artwork under the same Android version (v1.12 / code 17). this release syncs that icon and keeps the existing code, signing certificate and Android version. see the [icon revision checks](validation-v1.12-icon-refresh.json).

**baseline checks:** the following integration checks were performed for v1.12 and apply to the unchanged code:

- **installer:** cleared companion data, restored original files, APK-native setup, verified backups, removal, reinstall and repair.
- **file protection:** changes blocked while Hades is running; source save/profile files unchanged during installer operations.
- **live connection:** actual Hades room, health, timer, profile/menu and pause state compared with companion frames.
- **device features:** passive controller observation, Cocoon playtime and existing preferences retained after the final signed update.
- **independent setup:** the private bundled bridge was tested while the old global helper files were isolated.

**scope:** one physical Thor was tested. this wasn't a factory reset or a second-device test. Cocoon pairing is still a normal one-time user step. the detailed record is in [validation-v1.12.json](validation-v1.12.json).

## other configurations

| configuration | status |
| --- | --- |
| **other Thor firmware / GameNative versions** | unverified; report the exact versions and result |
| **enforcing SELinux mode** | unverified |
| **GOG / different executable hash** | unsupported by v1.12 |
| **Hades II** | unsupported |
| **Switch / other emulated console versions** | unsupported |
| **secondary Android users / work profiles** | unsupported |
| **unrecognized core game/link changes** | setup/repair refused |

**tried another setup?** send a [compatibility report](https://github.com/gbppimentel-dev/underworld-companion/issues/new?template=compatibility.yml) with your versions and result. keep original game executables and private saves out of the report.
