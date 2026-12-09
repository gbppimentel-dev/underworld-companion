# Underworld Companion

<img src="res/drawable/icon.png" alt="Companion app icon" width="112">

[![release](https://img.shields.io/github/v/release/gbppimentel-dev/underworld-companion)](https://github.com/gbppimentel-dev/underworld-companion/releases/latest)
[![checks](https://github.com/gbppimentel-dev/underworld-companion/actions/workflows/ci.yml/badge.svg)](https://github.com/gbppimentel-dev/underworld-companion/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)

**A second-screen companion for Hades I on AYN Thor**, running through GameNative. Follow your run, find boon routes and track completion while the game stays on the top screen. Everything runs locally, including offline.

[download the APK](https://github.com/gbppimentel-dev/underworld-companion/releases/latest) · [setup](docs/SETUP.md) · [compatibility](docs/COMPATIBILITY.md) · [report a bug](https://github.com/gbppimentel-dev/underworld-companion/issues/new/choose)

## What It Does

- **live run dashboard:** health, chamber, timer, resources, weapon/aspect, keepsake, revives and God Mode resistance.
- **build help:** automatic Duo/Legendary routes that prioritize missing discoveries and adapt to your current boons and occupied slots.
- **boon choices:** switches to boon, Pom, hammer and reward guidance when choices appear in the game.
- **people and gifts:** large transparent character art, relationship goals, gift costs, keepsakes and Codex progress during conversations.
- **completion tracking:** Fated List, weapons and hidden aspects, Mirror, Contractor, keepsakes, companions, bounties, Codex, fish and shopping goals.
- **different game states:** loading, save selection, House, run and pause views. opening the game again won't show the previous run as current.
- **controller support:** physical navigation and a passive live input display with Thor button colors.
- **setup from the app:** game-link installation, verified backups, repair and removal are included in the APK. no separate desktop setup needed.

**updates:** run data about twice per second; completion data about every four seconds while the game is running.

**offline:** no internet permission, companion account, analytics or online updater.

## Screenshots

Hades on top, companion on the bottom. click any mockup to see both screens at full size. some views contain progression spoilers.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/images/thor-run.png"><img src="docs/images/thor-run.png" width="460" alt="AYN Thor mockup with a Hades fountain chamber above the companion run dashboard"></a><br>
      <b>during a run</b> · <a href="docs/images/run.png">companion view</a><br>
      health, chamber, loadout, resources and your next boon route, all in one view.
    </td>
    <td width="50%" valign="top">
      <a href="docs/images/thor-boon-choice.png"><img src="docs/images/thor-boon-choice.png" width="460" alt="AYN Thor mockup comparing Demeter's three boon offers with matching companion guidance"></a><br>
      <b>when a boon appears</b> · <a href="docs/images/boon-choice.png">companion view</a><br>
      the same choices and rarities below, with possible Duo/Legendary routes and a Details button.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/images/thor-conversation.png"><img src="docs/images/thor-conversation.png" width="460" alt="AYN Thor mockup with Poseidon speaking in Hades and his relationship and gift goals in the companion"></a><br>
      <b>while talking to someone</b> · <a href="docs/images/conversation.png">companion view</a><br>
      what they need next, gift goals, bond requirements, keepsake and Codex progress.
    </td>
    <td width="50%" valign="top">
      <a href="docs/images/thor-codex.png"><img src="docs/images/thor-codex.png" width="460" alt="AYN Thor mockup with Hades above the companion's Codex completion tracker"></a><br>
      <b>checking your progress</b> · <a href="docs/images/codex.png">companion view</a><br>
      browse the Codex and other completion trackers without leaving the game.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/images/thor-paused.png"><img src="docs/images/thor-paused.png" width="460" alt="AYN Thor mockup showing the Hades pause menu and matching Game Paused companion view"></a><br>
      <b>taking a break</b> · <a href="docs/images/paused.png">companion view</a><br>
      the companion recognizes the pause menu and keeps your build and research within reach.
    </td>
    <td width="50%" valign="top">
      <a href="docs/images/thor-save-selection.png"><img src="docs/images/thor-save-selection.png" width="460" alt="AYN Thor mockup with the Hades main menu above the companion's Choose Your Save state"></a><br>
      <b>before choosing a save</b> · <a href="docs/images/save-selection.png">companion view</a><br>
      a waiting state instead of old run data. your build and progress appear after selecting a save.
    </td>
  </tr>
</table>

**about the mockups:** these use AYN’s actual Thor product photo with screen content placed over its displays. run screens were captured in the same fountain chamber about a minute apart; pause and pre-save views are device captures. conversation and Codex views use saved game data rendered in the current UI. the boon-choice view is a UI preview with the captured offers and rarities; its route advice is illustrative.

## Install

1. **install Hades.** install your own Windows x64 Steam copy of Hades I in GameNative. open the game once, then close it.
2. **install the companion.** download and install `UnderworldCompanion-v1.12-icon-refresh.apk` from [releases](https://github.com/gbppimentel-dev/underworld-companion/releases/latest).
3. **link the game.** open Underworld Companion and choose **Set Up Link**. keep Hades closed during setup.
4. **pair it in Cocoon.** use Hades's GameNative launch shortcut. open its options, choose **Use Companion**, select **Underworld Companion**, and choose the bottom screen.
5. **start playing.** launch Hades normally and select your save.

**after setup:** the link works offline. no PC, USB debugging or Shizuku session needed on supported firmware. GameNative and Steam's own game-access requirements are separate.

[setup and maintenance](docs/SETUP.md) covers updates, repair and removal.

## Tested Build

| component | tested with |
| --- | --- |
| **device** | AYN Thor, primary Android user |
| **Android** | 13 / API 33 |
| **firmware** | `1.0.0.377` — full build in [compatibility.json](compatibility.json) |
| **GameNative** | `1.4.0` / version code `24` |
| **game** | Hades I, Steam Windows x64, `1.38290` |
| **firmware access** | stock **Force SELinux: Off** configuration; the app does not change it |

**file checks:** the installer checks the original executable and `RoomManager.lua` against known hashes before changing them. other firmware/game builds are unverified. Hades II, GOG builds, emulated console editions and unrecognized core-file modifications aren't supported by this release. there is no force-install override.

**test scope:** so far, this has been tested on one physical Thor configuration. the [compatibility matrix](docs/COMPATIBILITY.md) separates tested, unverified and unsupported configurations.

## Docs

- **[setup & maintenance](docs/SETUP.md):** installation, updates, repair, removal and controls.
- **[compatibility](docs/COMPATIBILITY.md):** tested versions, file hashes and other builds.
- **[how it works](docs/ARCHITECTURE.md):** the local game link and data flow.
- **[privacy](docs/PRIVACY.md):** what the app reads and stores.
- **[building](docs/BUILDING.md):** source builds, signing, tests and release packaging.
- **[release notes](docs/releases/v1.12-icon-refresh.md):** downloads and checks for the current v1.12 icon refresh.

## How The Game Link Works

the installer keeps the original game executable and room script, adds a local Lua exporter, and puts a small stdout-capture launcher in front of the original executable. a fixed-purpose AYN firmware bridge copies the current frame/checkpoint into the companion's private storage.

it doesn't edit saves, unlock achievements, change gameplay values or write to Cocoon's database. controller observation is passive. [architecture](docs/ARCHITECTURE.md) and [privacy](docs/PRIVACY.md) cover the files and permissions involved.

## Building

the Android app uses Java and a bundled HTML/CSS/JavaScript interface. no Gradle dependency download needed for the app build.

```sh
python3 -m pip install -r requirements-test.txt
node tests/ui-state.cjs
python3 tests/asset-audit.py
python3 tests/exporter-state.py
python3 tests/portable-setup.py
python3 tests/portable-metadata.py
python3 build.py
```

**toolchain:** set `JAVA_HOME` to JDK 21 and `ANDROID_HOME` to an SDK containing Android platform 36 and build-tools 36.0.0. the default build produces an unsigned development artifact. installable, signed packages are in releases.

[build and signing instructions](docs/BUILDING.md) · [contributing](CONTRIBUTING.md) · [release history](CHANGELOG.md)

## Credits & License

**made by:** [gbppimentel-dev](https://github.com/gbppimentel-dev).

original companion code is under the [MIT license](LICENSE). Hades game art, branding and derived catalog content remain third-party material and aren't relicensed under MIT. font licenses and other notices are in [third-party notices](THIRD_PARTY_NOTICES.md).

this is an unofficial fan companion, independent of [Supergiant Games](https://www.supergiantgames.com/games/hades/), AYN, GameNative and Cocoon. you'll need your own compatible copy of Hades.

## Artwork Updates

**Icon refresh:** [download build 18](https://github.com/gbppimentel-dev/underworld-companion/releases/tag/v1.12-icons.1) · [details](docs/ICON_REFRESH.md). Original game artwork with a rounded teal frame and bottom-left document badge.

## Repository Guide

| Path | Purpose |
| --- | --- |
| [src/](src/) | Native Android host |
| [assets/](assets/) | Bundled companion UI and reference data |
| [live/](live/) | Game-link exporter and setup components |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Architecture and local data flow |
| [docs/PRIVACY.md](docs/PRIVACY.md) | Permissions and data handling |

## AI-Assisted Development

I use AI agents and coding assistants to help build, debug, and document parts of this project. My workflow includes setting requirements, providing context and prompts, reviewing changes, and iterating on the results. Existing upstream and third-party credits still apply.
