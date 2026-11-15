#!/system/bin/sh
# Installed in this app's private files/link directory. Source saves are read-only.
link="${0%/*}"
[ -r "$link/runtime.conf" ] || exit 1
. "$link/runtime.conf"
dest="${link%/*}"
metadata="$link/metadata.apk"
game_pid=''
# Wine uses a Windows path as its process name; do not assume a Cocoon game ID.
for proc in /proc/[0-9]*/cmdline; do
    [ -r "$proc" ] || continue
    name='';IFS= read -r -d '' name 2>/dev/null < "$proc" || :
    case "$name" in *\\Hades_ThorOriginal.exe|*/Hades_ThorOriginal.exe) game_pid="${proc%/cmdline}";game_pid="${game_pid##*/}";break;; esac
done
if [ -n "$game_pid" ] && [ -r "/proc/$game_pid/stat" ]; then
    start_tick="$(sed 's/^.*) //' "/proc/$game_pid/stat" | cut -d ' ' -f 20)"
    now_ms="$(date +%s%3N)"
    uptime_ms="$(awk '{printf "%.0f",$1*1000}' /proc/uptime)"
    started_ms="$(awk -v now="$now_ms" -v up="$uptime_ms" -v tick="$start_tick" 'BEGIN {printf "%.0f",now-up+tick*10}')"
    printf '{"running":true,"launch":"%s:%s","startedAt":%s}' "$game_pid" "$start_tick" "$started_ms" > "$dest/session.next"
else
    printf '{"running":false}' > "$dest/session.next"
fi
chmod 644 "$dest/session.next" && mv "$dest/session.next" "$dest/session.json"
if [ -r "$metadata" ] && [ -f "$dest/controller.watch" ]; then
    reader_pid="$(cat "$dest/controller.pid" 2>/dev/null)"
    reader_alive=0
    case "$reader_pid" in ''|*[!0-9]*) ;; *)
        kill -0 "$reader_pid" 2>/dev/null && grep -q ControllerReader "/proc/$reader_pid/cmdline" 2>/dev/null && reader_alive=1;; esac
    failed_at="$(stat -c %Y "$dest/controller.error" 2>/dev/null)"
    case "$failed_at" in ''|*[!0-9]*) failed_at=0;; esac
    if [ "$reader_alive" = 0 ] && [ "$(($(date +%s)-failed_at))" -ge 30 ]; then
        CLASSPATH="$metadata" app_process /system/bin dev.gbppimentel.hades.ControllerReader >/dev/null 2>&1 &
    fi
fi
now="$(date +%s)"
played_at="$(stat -c %Y "$dest/playtime.json" 2>/dev/null)"
case "$played_at" in ''|*[!0-9]*) played_at=0;; esac
if [ "$((now-played_at))" -ge 60 ] && [ -r "$metadata" ]; then
    CLASSPATH="$metadata" app_process /system/bin dev.gbppimentel.hades.PlaytimeReader > "$dest/playtime.next" 2>/dev/null &&
    chmod 644 "$dest/playtime.next" && mv "$dest/playtime.next" "$dest/playtime.json"
fi
live_source="$game_root/Content/Mods/ThorLive/live.json"
if [ -s "$live_source" ]; then
    cp -p "$live_source" "$dest/live.next" &&
    chmod 644 "$dest/live.next" && mv "$dest/live.next" "$dest/live.json"
fi
# Search only Wine home directories, and only if no active profile is cached.
if [ ! -f "$save_dir/activeProfile" ]; then
    save_dir=''
    for base in "$native_root/files/imagefs_shared/home" "$native_root/files/imagefs/home"; do
        [ -d "$base" ] || continue
        for wine_home in "$base"/*STEAM_1145360; do
            for user in "$wine_home/.wine/drive_c/users/"*; do
                candidate="$user/Documents/Saved Games/Hades"
                [ -f "$candidate/activeProfile" ] && save_dir="$candidate" && break 3
            done
        done
    done
fi
profile="$(tail -c +9 "$save_dir/activeProfile" 2>/dev/null)"
case "$profile" in Profile1|Profile2|Profile3|Profile4) ;; *) exit 0 ;; esac
source="$save_dir/$profile.sav"
temp="$save_dir/${profile}_Temp.sav"
[ -f "$temp" ] && [ "$temp" -nt "$source" ] && source="$temp"
[ -f "$source" ] || exit 0
stamp="$(stat -c '%Y:%s' "$source"):$source"
old="$(cat "$dest/snapshot.stamp" 2>/dev/null)"
[ "$old" = "$stamp" ] && [ -s "$dest/snapshot.sav" ] && exit 0
cp -p "$source" "$dest/snapshot.next" || exit 1
chmod 644 "$dest/snapshot.next"
mv "$dest/snapshot.next" "$dest/snapshot.sav" || exit 1
printf '%s' "$stamp" > "$dest/snapshot.stamp"
chmod 644 "$dest/snapshot.stamp"
