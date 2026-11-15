# setup & maintenance

[download the APK](https://github.com/gbppimentel-dev/underworld-companion/releases/latest) · [tested builds](COMPATIBILITY.md) · [back to the README](../README.md)

## first-time setup

1. **install Hades.** check the [supported build](COMPATIBILITY.md), install Hades I through GameNative's standard Steam library, and launch it once.
2. **close the game.** quit Hades normally, then install the signed APK from [releases](https://github.com/gbppimentel-dev/underworld-companion/releases/latest).
3. **link the companion.** open Underworld Companion and choose **Set Up Link**. it detects the supported game, verifies the files, creates backups and installs the local integration.
4. **add Hades to Cocoon.** add or pin its GameNative launch shortcut if it isn't listed yet.
5. **choose the bottom screen.** open that **Hades entry's** options → **Use Companion → Underworld Companion**, then choose the bottom screen with Cocoon's display controls. use the individual Hades shortcut so the pairing belongs to this game.
6. **start playing.** launch Hades from Cocoon and select your save. your run, build and progress will appear automatically.

**Android install prompt:** you may need to allow APK installation from the app used to open the download. that's the usual Android sideloading step.

**after setup:** the companion works offline. no desktop installer, USB debugging, Shizuku session or companion account needed on supported firmware. GameNative/Steam game access has its own requirements.

## updating the app

**install over the existing app.** use the newer official APK to keep your plans and preferences. official updates use the same signing certificate; uninstalling first removes Android's private app data.

**if the game link changes:** close Hades and follow the repair prompt. the app won't replace game files during an active session.

## checking or repairing the link

open **Progress → Options → Game Link & Setup**.

- **Check Again:** repeats local detection.
- **Repair Link:** reapplies the managed integration after original game files have been restored, such as by Steam verification. keep Hades closed.
- **unknown modifications:** changes to the executable, room script or exporter aren't overwritten. resolve the conflicting modification before retrying.
- **different game build:** the installer accepts the exact hashes in [compatibility.json](../compatibility.json). other builds need a separately tested compatibility update; there is no bypass.

## removing the link

1. **close Hades.** file changes are blocked while the game is running.
2. **choose Remove Game Link** from the maintenance screen above. it restores the verified original executable/script and removes the managed hook.
3. **uninstall the companion** afterward if you no longer want it.

**what stays:** source saves, companion plans and recovery copies of original game files remain after removing the link. uninstalling the Android app afterward removes its private plans/preferences.

**older manual installs:** known files can be recognized, but aren't silently removed or adopted without this installer's verified backup record.

## controls

| input | companion action |
| --- | --- |
| **L1 / R1** | previous / next main tab |
| **Arrows** | move through controls |
| **left stick** | scroll |
| **A** | activate the selected control |
| **B** | return to Run / leave a ready setup screen |
| **X** | refresh / repeat the setup check |

**live input display:** observes the built-in controller without grabbing it. switching input focus between Thor screens still uses the device/launcher's normal controls.

## what the status means

| app status | what's happening |
| --- | --- |
| **Finding Your Way** | checking the local installation |
| **Ready to Set Up** | supported original game files found |
| **The Way Is Open** | managed game link installed |
| **Close Hades First** | a file-changing action was blocked while Hades is open |
| **Compatibility Check** | firmware access or game files don't match this release |
| **The Underworld Awaits** | the game process isn't running |
| **Choose Your Save** | Hades is in its pre-save menu; old personalized data stays hidden |
| **Game Paused** | the game reported its pause menu; build/progress research remains available |

**updates while paused:** Hades can pause its Lua thread, so new frames may stop until you resume. retained values are labelled accordingly.
