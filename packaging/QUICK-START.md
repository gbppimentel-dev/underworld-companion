# Underworld Companion

**v1.12 icon refresh · gbppimentel-dev**

an offline second-screen companion for Hades I on AYN Thor through GameNative. includes the run dashboard, boon/build help, completion trackers and setup for the local game link.

[full setup guide](https://github.com/gbppimentel-dev/underworld-companion/blob/main/docs/SETUP.md) · [tested builds](https://github.com/gbppimentel-dev/underworld-companion/blob/main/docs/COMPATIBILITY.md) · [screenshots](https://github.com/gbppimentel-dev/underworld-companion#screenshots)

**icon refresh:** this download includes the newer icon already installed on the development Thor. the Android version remains v1.12 / code 17; the app code and game link are unchanged. it can be installed over an existing v1.12 install with the same certificate.

## requirements

- **device:** AYN Thor, primary Android user, supported AYN firmware service. tested with Android 13, firmware `1.0.0.377`, stock **Force SELinux: Off**. the app doesn't change that setting; enforcing mode and other firmware are unverified.
- **game:** your own Windows x64 Steam copy of Hades I `1.38290` in GameNative's standard library. tested with GameNative `1.4.0`. setup checks the exact original executable/script hashes.
- **launcher:** Cocoon's per-game **Use Companion** feature for automatic dual-screen launching.
- **other builds:** GOG, Hades II, different game hashes and unrecognized core-file modifications aren't supported by this release.

## first-time setup

1. **install Hades.** use GameNative's Steam library, launch the game once, then close it normally.
2. **install the companion.** open `UnderworldCompanion-v1.12-icon-refresh.apk` on the Thor. Android may ask you to allow installation from the app used to open the file.
3. **link the game.** open Underworld Companion → **Set Up Link**. it finds the supported installation, verifies original files, creates backups and installs the local link. keep Hades closed.
4. **pair it in Cocoon.** add or pin Hades's GameNative launch shortcut if needed. open that Hades entry's options → **Use Companion → Underworld Companion**, then choose the bottom screen. pair with Hades's individual entry, rather than the general GameNative app.
5. **start playing.** launch Hades from Cocoon and choose your save. the companion detects your run, menus, conversations and rewards automatically.

**offline:** the game link works offline after installation. no PC, USB debugging, Shizuku session or companion account needed on supported firmware. GameNative/Steam game access is separate.

## updates, repair & removal

open **Progress → Options → Game Link & Setup**.

- **Check Again:** repeats local detection.
- **Repair Link:** reapplies the bundled integration after game-file verification. keep Hades closed. unknown modifications by another mod aren't overwritten.
- **Remove Game Link:** with Hades closed, restores the original executable/script from verified backups. use this before uninstalling the companion. source saves, companion plans and recovery copies remain after link removal; uninstalling the app removes its private plans/preferences.
- **app updates:** install newer official APKs over the existing app to keep plans and preferences. updates need the same package/signing key. there is no automatic online updater.
- **older manual installs:** recognized when known files match, but aren't silently adopted or removed without the managed backup record.
- **compatibility message:** unsupported files/firmware stop setup without patching the game. there is no force-install override.

## what was checked

- **installer:** first-launch setup, verified backups, removal, reinstall, repair and running-game protection on the development Thor.
- **source saves:** all 16 save/profile files unchanged by the installer round trip.
- **live features:** actual Hades frames, controller observation and Cocoon playtime checked with legacy helpers isolated.
- **scope:** one physical Thor; other firmware builds still need independent testing.

## privacy & contents

- **local reads:** Hades frames/current checkpoint, built-in controller events and the matching Cocoon Hades playtime entry.
- **local access:** a fixed-purpose installer and bridge using the supported AYN service. the APK has no internet permission.
- **your data:** plans stay in private app storage. the integration doesn't write source saves, unlock achievements, change gameplay values or edit Cocoon's database.
- **included:** the companion's own launcher/exporter and game-derived UI art/catalog for offline use.
- **excluded:** original Hades executables, user saves, personal run snapshots, account details and signing keys.
- **credits:** this is an independent fan companion. Hades branding/art belongs to Supergiant Games and other rights holders. included fonts retain their OFL notices; see `THIRD_PARTY_NOTICES.md`.

## bugs & file checks

- **report a bug:** include the companion version, firmware, GameNative version, exact message and what you were doing. screenshots help. use the [issue tracker](https://github.com/gbppimentel-dev/underworld-companion/issues/new/choose).
- **keep private:** don't share passwords, signing keys or private save files.
- **bundle checksums:** `SHA256SUMS.txt` covers the files inside this bundle.
- **release details:** `release-manifest.json`, `compatibility.json` and `validation.json` record the APK hash, supported configuration and checks performed.
