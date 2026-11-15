# Underworld Companion

[![Release](https://img.shields.io/github/v/release/gbppimentel-dev/underworld-companion)](https://github.com/gbppimentel-dev/underworld-companion/releases/latest)
[![Checks](https://github.com/gbppimentel-dev/underworld-companion/actions/workflows/ci.yml/badge.svg)](https://github.com/gbppimentel-dev/underworld-companion/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)

An offline, second-screen companion for **Hades I on AYN Thor**, running through GameNative. Follow your run, discover boon routes and track completion while the game stays on the other screen.

**[Download the signed APK](https://github.com/gbppimentel-dev/underworld-companion/releases/latest)** · [Setup](docs/SETUP.md) · [Compatibility](docs/COMPATIBILITY.md) · [Report a bug](https://github.com/gbppimentel-dev/underworld-companion/issues/new/choose)

## What it does

- **Live run dashboard:** health, chamber, timer, resources, weapon/aspect, keepsake, revives and God Mode resistance.
- **Build assistance:** automatic Duo/Legendary routes that prioritize missing discoveries and adapt to your current boons and occupied slots.
- **Contextual offers:** switches to boon, Pom, hammer and reward guidance when choices appear in the game.
- **People and gifts:** large transparent character art, relationship goals, gift costs, keepsakes and Codex progress during conversations.
- **Completion tracking:** Fated List, weapons and hidden aspects, Mirror, Contractor, keepsakes, companions, bounties, Codex, fish and shopping goals.
- **Run-aware phases:** distinct loading, save selection, House, run and pause states. A fresh launch does not display the previous run as current.
- **Controller support:** physical navigation and a passive live input display with Thor button colors.
- **Local setup:** the APK includes game-link installation, verified backups, repair and removal. No separate desktop setup is required.

Run data refreshes about twice per second; completion data refreshes about every four seconds while the game is running. The app has **no internet permission**, account requirement, analytics or online updater.

## Preview

| Conversation context | Progress research |
| --- | --- |
| ![Conversation view with character art and relationship progress](docs/images/conversation.png) | ![Compact Codex page with balanced category filters](docs/images/codex.png) |

Preview screens use demonstration data. Some views contain progression spoilers.

## Install

1. Install your own **Windows x64 Steam copy of Hades I** in GameNative. Open the game once, then close it.
2. Download and install `UnderworldCompanion-v1.12.apk` from [Releases](https://github.com/gbppimentel-dev/underworld-companion/releases/latest).
3. Open Underworld Companion and choose **Set Up Link**. Keep Hades closed during setup.
4. In Cocoon, use Hades's GameNative launch shortcut. Open its options, choose **Use Companion**, select **Underworld Companion**, and choose the bottom screen.
5. Launch Hades normally and select your save.

The link works offline after installation. No PC, USB debugging or Shizuku session is needed on supported firmware. GameNative and Steam's own game-access requirements are separate.

See [Setup and maintenance](docs/SETUP.md) for updates, repair and removal.

## Supported build

| Component | Validated configuration |
| --- | --- |
| Device | AYN Thor, primary Android user |
| Android | 13 / API 33 |
| Firmware | `1.0.0.377` — full build recorded in [compatibility.json](compatibility.json) |
| GameNative | `1.4.0` / version code `24` |
| Game | Hades I, Steam Windows x64, `1.38290` |
| Firmware access | Stock **Force SELinux: Off** configuration; the app does not change it |

The installer checks the original executable and `RoomManager.lua` against known hashes before changing them. Other firmware/game builds are **unverified**, and Hades II, GOG builds, emulated console editions and unrecognized core-file modifications are not supported by this release. There is no force-install override.

Only one physical Thor configuration has been validated. The [compatibility matrix](docs/COMPATIBILITY.md) distinguishes tested, unverified and unsupported configurations.

## How the game link works

The installer preserves the original game executable and room script, adds a local Lua exporter, and places a small stdout-capture launcher in front of the original executable. A fixed-purpose AYN firmware bridge copies the current frame/checkpoint into the companion's private storage.

It does not edit saves, unlock achievements, change gameplay values or write to Cocoon's database. Controller observation is passive. [Architecture](docs/ARCHITECTURE.md) and [Privacy](docs/PRIVACY.md) describe the files and permissions involved.

## Development

The Android app uses Java and a bundled HTML/CSS/JavaScript interface. No Gradle dependency download is needed for the app build.

```sh
python3 -m pip install -r requirements-test.txt
node tests/ui-state.cjs
python3 tests/asset-audit.py
python3 tests/exporter-state.py
python3 tests/portable-setup.py
python3 tests/portable-metadata.py
python3 build.py
```

Set `JAVA_HOME` to JDK 21 and `ANDROID_HOME` to an SDK containing Android platform 36 and build-tools 36.0.0. The default build produces an **unsigned development artifact**. Installable, signed packages are distributed through Releases.

[Build and signing instructions](docs/BUILDING.md) · [Contributing](CONTRIBUTING.md) · [Release history](CHANGELOG.md)

## Credits and license

Created by **[gbppimentel-dev](https://github.com/gbppimentel-dev)**.

Original companion code is available under the [MIT License](LICENSE). Hades game art, branding and derived catalog content remain third-party material and are **not** relicensed under MIT. Font licenses and other notices are listed in [Third-party notices](THIRD_PARTY_NOTICES.md).

This is an unofficial fan companion, independent of [Supergiant Games](https://www.supergiantgames.com/games/hades/), AYN, GameNative and Cocoon. A separately installed, compatible copy of Hades is required.
