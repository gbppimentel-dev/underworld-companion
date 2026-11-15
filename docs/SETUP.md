# Setup and maintenance

## First installation

1. Check the [supported build](COMPATIBILITY.md). Install Hades I through GameNative's standard Steam library and launch it once.
2. Close Hades normally. Install the signed APK from this repository's [Releases](https://github.com/gbppimentel-dev/underworld-companion/releases).
3. Open Underworld Companion. **Set Up Link** detects the supported game, verifies its files, creates backups and installs the local integration.
4. Add or pin Hades's GameNative launch shortcut in Cocoon if it is not already listed.
5. Open that **Hades entry's** options and choose **Use Companion → Underworld Companion**. Choose the bottom screen using Cocoon's display controls. Assigning a companion to the general GameNative app would apply to that app instead of this specific game.
6. Start Hades normally from Cocoon. Select your save to enable personalized run/build/progress information.

Android may ask you to permit APK installation from the app used to open the download. That is the normal Android sideloading step. The companion does not require a desktop installer, a Shizuku session or a companion account.

## Update

Install the newer official APK in place. Keep the existing installation so Android preserves private plans and preferences. Official updates use the same signing certificate.

If the bundled game link changes, close Hades and follow the repair prompt. The app does not replace game files during an active session.

## Repair

Open **Progress → Options → Game Link & Setup**.

- **Check Again** repeats local detection.
- **Repair Link** reapplies the managed integration after the original game files have been restored, such as by Steam verification. Hades must be closed.
- Unknown changes to the executable, room script or exporter are not overwritten. Resolve conflicting modifications before retrying.

The installer accepts the exact game hashes listed in [compatibility.json](../compatibility.json). A different game build needs a separately validated compatibility update; it cannot be enabled by bypassing the check.

## Remove

With Hades closed, choose **Remove Game Link** from the same maintenance screen. This restores the verified original executable/script and removes the managed game hook. Saves, companion plans and recovery copies of the original files are retained.

Remove the link before uninstalling the companion. Older manual installations without this installer's verified backup record are recognized when their known files match, but are not silently removed or adopted.

## Controls

| Input | Companion |
| --- | --- |
| L1 / R1 | Previous / next main tab |
| Arrows | Move through controls |
| Left stick | Scroll |
| A | Activate selected control |
| B | Return to Run / leave a ready setup screen |
| X | Refresh / repeat the setup check |

The live input display observes the built-in controller without grabbing it. Input focus between Thor screens remains under the device/launcher's normal controls.

## Common states

| State | Meaning |
| --- | --- |
| Finding Your Way | Local installation check is running |
| Ready to Set Up | Supported original files were found |
| The Way Is Open | The managed game link is installed |
| Close Hades First | A requested file-changing operation was blocked while the game is open |
| Compatibility Check | Firmware access or game files do not match this release |
| The Underworld Awaits | The game process is not running |
| Choose Your Save | Hades is in its pre-save menu; old personalized data stays hidden |
| Game Paused | The game reported its pause menu; build/progress research remains available |

The APK works offline. A paused Hades Lua thread may stop producing new frames until the game resumes; retained values are labelled accordingly.
