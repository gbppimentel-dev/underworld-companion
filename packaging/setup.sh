#!/system/bin/sh
# Fixed-purpose installer. Never modifies a save or a GameNative/Cocoon database.
set -u
link="${0%/*}"
case "$link" in /data/user/0/dev.gbppimentel.hades/files/link|/data/data/dev.gbppimentel.hades/files/link) ;; *) exit 2;; esac
. "$link/release.conf"
native_root='/data/user/0/app.gamenative'
game_root=''
save_dir=''
status() {
    managed=legacy;[ -f "${backup:-}/installed.conf" ] && managed=managed
    printf '%s\n%s\n%s\n%s\n%s\n' "$1" "$2" "$game_root" "$save_dir" "$managed" > "$link/status.next"
    chmod 644 "$link/status.next" && mv "$link/status.next" "$link/status.txt"
}
fail() { status "$1" "$2";exit 0; }
file_sha256() { sha256sum "$1" 2>/dev/null | cut -d ' ' -f 1; }
matches() { [ -f "$1" ] && [ "$(file_sha256 "$1")" = "$2" ]; }
record_value() { grep -E "^$1=[a-f0-9]{64}$" "$backup/installed.conf" | cut -d '=' -f 2; }
load_record() {
    INSTALLED_EXE_SHA="$(record_value INSTALLED_EXE_SHA)";INSTALLED_ROOM_SHA="$(record_value INSTALLED_ROOM_SHA)"
    INSTALLED_LIVE_SHA="$(record_value INSTALLED_LIVE_SHA)";INSTALLED_CATALOG_SHA="$(record_value INSTALLED_CATALOG_SHA)"
    [ "${#INSTALLED_EXE_SHA}" = 64 ] && [ "${#INSTALLED_ROOM_SHA}" = 64 ] && [ "${#INSTALLED_LIVE_SHA}" = 64 ] && [ "${#INSTALLED_CATALOG_SHA}" = 64 ]
}
running() {
    for proc in /proc/[0-9]*/cmdline; do
        [ -r "$proc" ] || continue
        name="$(tr '\000' '\n' 2>/dev/null < "$proc" | head -n 1)"
        case "$name" in *\\Hades.exe|*\\Hades_ThorOriginal.exe|*/Hades.exe|*/Hades_ThorOriginal.exe) return 0;; esac
    done
    return 1
}
quote() { printf "'%s'" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"; }
runtime() {
    { printf 'native_root=';quote "$native_root";printf '\ngame_root=';quote "$game_root";printf '\nsave_dir=';quote "$save_dir";printf '\n'; } > "$link/runtime.next"
    chmod 644 "$link/runtime.next" && mv "$link/runtime.next" "$link/runtime.conf"
}
[ -d "$native_root" ] || fail missing-game 'Install Hades for Windows in GameNative, then return here.'
# Steam's appmanifest identifies the library directory, independent of account IDs.
count=0
for library in "$native_root/Steam" "$native_root/Steam/steamapps"; do
    case "$library" in */steamapps) steamapps="$library";; *) steamapps="$library/steamapps";; esac
    manifest="$steamapps/appmanifest_1145360.acf"
    [ -f "$manifest" ] || continue
    folder="$(awk -F '"' 'tolower($2)=="installdir" {print $4;exit}' "$manifest")"
    case "$folder" in ''|*/*|*\\*|.|..) continue;; esac
    candidate="$steamapps/common/$folder"
    [ -f "$candidate/x64/Hades.exe" ] || continue
    [ "$candidate" = "$game_root" ] && continue
    game_root="$candidate";count=$((count+1))
done
# This is also the location used by GameNative when no ACF remains after download.
if [ "$count" = 0 ] && [ -f "$native_root/Steam/steamapps/common/Hades/x64/Hades.exe" ]; then
    game_root="$native_root/Steam/steamapps/common/Hades";count=1
fi
[ "$count" = 1 ] || fail missing-game 'A supported GameNative Hades install was not found. Open Hades in GameNative once, close it, then Check Again.'
for base in "$native_root/files/imagefs_shared/home" "$native_root/files/imagefs/home"; do
    [ -d "$base" ] || continue
    for wine_home in "$base"/*STEAM_1145360; do
        for user in "$wine_home/.wine/drive_c/users/"*; do
            candidate="$user/Documents/Saved Games/Hades"
            [ -f "$candidate/activeProfile" ] && save_dir="$candidate" && break 3
        done
    done
done
exe="$game_root/x64/Hades.exe"
original="$game_root/x64/Hades_ThorOriginal.exe"
room="$game_root/Content/Scripts/RoomManager.lua"
mod="$game_root/Content/Mods/ThorLive"
backup="$game_root/Content/Mods/UnderworldCompanionBackup"
import='Import "../Mods/ThorLive/ThorLive.lua"'
ready=0
if matches "$exe" "$LAUNCHER_SHA" && matches "$original" "$GAME_SHA" &&
   matches "$mod/ThorLive.lua" "$LIVE_SHA" && matches "$mod/ThorCatalog.lua" "$CATALOG_SHA" &&
   grep -Fqx "$import" "$room"; then ready=1;fi
if [ -f "$backup/installed.conf" ];then
    load_record || fail unsupported 'The recorded installation cannot be verified. No game files were changed.'
    matches "$room" "$INSTALLED_ROOM_SHA" || ready=0
fi
runtime || fail error 'Could not prepare the private game connection.'
action="${1:-probe}"
case "$action" in
probe)
    if [ "$ready" = 1 ];then status ready 'Hades is linked. Choose Underworld Companion as its companion in Cocoon.';exit 0;fi
    if [ -f "$backup/installed.conf" ];then fail repair 'The game link needs repair. Close Hades before choosing Repair Link.';fi
    matches "$exe" "$GAME_SHA" || fail unsupported 'This Hades executable differs from the supported Windows x64 build. No game files were changed.'
    matches "$room" "$ROOM_SHA" || fail unsupported 'RoomManager.lua differs from the supported original. No game files were changed.'
    running && fail close-game 'Close Hades in GameNative, then return here to set up the link.'
    fail needs-setup 'Hades was found. Set Up Link installs the local live-data connection and backs up the original game files.'
    ;;
install)
    [ "$ready" = 0 ] || fail ready 'Hades is already linked.'
    running && fail close-game 'Close Hades in GameNative before installing or repairing the game link.'
    # Reapply only over stock files or our recorded, unmodified installation.
    if [ -f "$backup/installed.conf" ];then
        load_record || fail unsupported 'The recorded installation cannot be verified.'
        matches "$backup/Hades.exe" "$GAME_SHA" && matches "$backup/RoomManager.lua" "$ROOM_SHA" || fail unsupported 'The original backup cannot be verified. No game files were changed.'
        if ! matches "$exe" "$GAME_SHA" && ! matches "$exe" "$INSTALLED_EXE_SHA";then fail unsupported 'Another change was made to Hades.exe. Verify the game in Steam before setting up again.';fi
        if ! matches "$room" "$ROOM_SHA" && ! matches "$room" "$INSTALLED_ROOM_SHA";then fail unsupported 'Another mod changed RoomManager.lua. No game files were changed.';fi
        [ ! -f "$mod/ThorLive.lua" ] || matches "$mod/ThorLive.lua" "$INSTALLED_LIVE_SHA" || fail unsupported 'ThorLive.lua has an unrecognized change. No game files were changed.'
        [ ! -f "$mod/ThorCatalog.lua" ] || matches "$mod/ThorCatalog.lua" "$INSTALLED_CATALOG_SHA" || fail unsupported 'ThorCatalog.lua has an unrecognized change. No game files were changed.'
    else
        matches "$exe" "$GAME_SHA" && matches "$room" "$ROOM_SHA" || fail unsupported 'The original Hades files do not match this installer. No game files were changed.'
        if [ -d "$backup" ];then
            matches "$backup/Hades.exe" "$GAME_SHA" && matches "$backup/RoomManager.lua" "$ROOM_SHA" || fail unsupported 'An existing backup could not be verified. It was left untouched.'
            [ ! -f "$original" ] || matches "$original" "$GAME_SHA" || fail unsupported 'An unrecognized backup executable was found.'
            [ ! -f "$mod/ThorLive.lua" ] || matches "$mod/ThorLive.lua" "$LIVE_SHA" || fail unsupported 'An unrecognized live-data mod was found.'
            [ ! -f "$mod/ThorCatalog.lua" ] || matches "$mod/ThorCatalog.lua" "$CATALOG_SHA" || fail unsupported 'An unrecognized catalog mod was found.'
        else
            [ ! -e "$original" ] && [ ! -e "$mod" ] || fail unsupported 'An existing custom game integration was found. It was left untouched.'
            pending="$backup.uc-next"
            [ ! -e "$pending" ] || fail error 'An interrupted backup needs to be checked before setup can continue. The original game files are unchanged.'
            mkdir -p "$pending" || fail error 'Could not create the game backup.'
            if ! { cp -p "$exe" "$pending/Hades.exe" && cp -p "$room" "$pending/RoomManager.lua" && mv "$pending" "$backup"; };then
                rm -f "$pending/Hades.exe" "$pending/RoomManager.lua";rmdir "$pending" 2>/dev/null
                fail error 'Could not back up the original game files. The game was left untouched.'
            fi
        fi
    fi
    matches "$backup/Hades.exe" "$GAME_SHA" && matches "$backup/RoomManager.lua" "$ROOM_SHA" || fail error 'Backup verification failed. The game was left untouched.'
    mkdir -p "$mod" || fail error 'Could not create the game link directory.'
    game_uid="$(stat -c %u "$exe")";game_gid="$(stat -c %g "$exe")"
    # The Windows launcher must be able to create live.json as GameNative's UID.
    chown "$game_uid:$game_gid" "$game_root/Content/Mods" "$mod" "$backup" "$backup/Hades.exe" "$backup/RoomManager.lua" || fail error 'Could not set game-file ownership.'
    rollback() {
        cp -p "$backup/Hades.exe" "$exe";cp -p "$backup/RoomManager.lua" "$room"
        status error 'Setup did not complete. Original game files were restored. Use Check Again.'
    }
    trap 'rollback;exit 1' HUP INT TERM
    cp "$link/HadesLauncher.exe" "$exe.uc-next" &&
    cp "$backup/Hades.exe" "$original.uc-next" &&
    cp "$backup/RoomManager.lua" "$room.uc-next" &&
    printf '\n-- Underworld Companion: local live data\n%s\n' "$import" >> "$room.uc-next" &&
    cp "$link/ThorLive.lua" "$mod/ThorLive.lua.uc-next" &&
    cp "$link/ThorCatalog.lua" "$mod/ThorCatalog.lua.uc-next" || { rollback;exit 1; }
    for f in "$exe.uc-next" "$original.uc-next" "$room.uc-next" "$mod/ThorLive.lua.uc-next" "$mod/ThorCatalog.lua.uc-next";do
        chown "$game_uid:$game_gid" "$f" && chmod 644 "$f" || { rollback;exit 1; }
    done
    { printf 'INSTALLED_EXE_SHA=%s\nINSTALLED_ROOM_SHA=%s\nINSTALLED_LIVE_SHA=%s\nINSTALLED_CATALOG_SHA=%s\n' "$LAUNCHER_SHA" "$(file_sha256 "$room.uc-next")" "$LIVE_SHA" "$CATALOG_SHA"; } > "$backup/installed.conf.next"
    chown "$game_uid:$game_gid" "$backup/installed.conf.next" && chmod 600 "$backup/installed.conf.next" && mv "$backup/installed.conf.next" "$backup/installed.conf" || { rollback;exit 1; }
    mv "$original.uc-next" "$original" && mv "$mod/ThorCatalog.lua.uc-next" "$mod/ThorCatalog.lua" &&
    mv "$mod/ThorLive.lua.uc-next" "$mod/ThorLive.lua" && mv "$room.uc-next" "$room" && mv "$exe.uc-next" "$exe" || { rollback;exit 1; }
    restorecon "$game_root/Content/Mods" "$mod" "$exe" "$original" "$room" "$mod/ThorLive.lua" "$mod/ThorCatalog.lua" "$backup" "$backup/Hades.exe" "$backup/RoomManager.lua" "$backup/installed.conf" 2>/dev/null || :
    trap - HUP INT TERM
    fail ready 'Link installed. Open Hades normally in GameNative and choose this app as its companion in Cocoon.'
    ;;
remove)
    running && fail close-game 'Close Hades in GameNative before removing its game link.'
    [ -f "$backup/installed.conf" ] || fail unsupported 'This link was installed by an earlier manual setup. Its original files were left untouched.'
    load_record || fail unsupported 'The recorded installation cannot be verified.'
    matches "$backup/Hades.exe" "$GAME_SHA" && matches "$backup/RoomManager.lua" "$ROOM_SHA" &&
    matches "$exe" "$INSTALLED_EXE_SHA" && matches "$room" "$INSTALLED_ROOM_SHA" &&
    matches "$mod/ThorLive.lua" "$INSTALLED_LIVE_SHA" && matches "$mod/ThorCatalog.lua" "$INSTALLED_CATALOG_SHA" || fail unsupported 'Game files have changed since setup. Nothing was removed.'
    cp -p "$backup/Hades.exe" "$exe.uc-next" && cp -p "$backup/RoomManager.lua" "$room.uc-next" &&
    mv "$room.uc-next" "$room" && mv "$exe.uc-next" "$exe" || fail error 'Could not restore the game files. Backups are retained.'
    rm -f "$mod/ThorLive.lua" "$mod/ThorCatalog.lua" "$mod/live.json" "$mod/live.json.next" "$backup/installed.conf"
    matches "$original" "$GAME_SHA" && rm -f "$original"
    # Keep the original backups as a recovery copy, with no game hook remaining.
    fail removed 'The original game files are restored. Your saves and companion plans were kept.'
    ;;
*) fail error 'Unknown setup action.';;
esac
