"""Exercise the actual installer in isolated directories, without a game or device.

Only Android paths, stock hashes and procfs are substituted. Game/save bytes are
fixture data. No service, installed package or real game directory is accessed.
"""
from pathlib import Path
import hashlib,os,shutil,subprocess,tempfile

B=Path(__file__).resolve().parents[1]
digest=lambda data:hashlib.sha256(data).hexdigest()
STOCK=b'fixture Windows x64 Hades executable\0'
ROOM=b'function FixtureRoom()\r\nend\r\n'
LAUNCHER=(B/'live/HadesLauncher.exe').read_bytes()
LIVE=(B/'live/ThorLive.lua').read_bytes()
CATALOG=(B/'live/ThorCatalog.lua').read_bytes()

class Fixture:
 def __init__(self,folder="Hades Test's Build"):
  self.temp=tempfile.TemporaryDirectory(prefix='underworld-setup-');self.root=Path(self.temp.name)
  self.link=self.root/'app/files/link';self.link.mkdir(parents=True)
  self.native=self.root/'app.gamenative';self.game=self.native/'Steam/steamapps/common'/folder
  self.proc=self.root/'proc';self.proc.mkdir()
  self.backup=self.game/'Content/Mods/UnderworldCompanionBackup'
  self.mod=self.game/'Content/Mods/ThorLive'
  self.exe=self.game/'x64/Hades.exe';self.room=self.game/'Content/Scripts/RoomManager.lua'
  self.bin=self.root/'bin';self.bin.mkdir()
  # macOS stat uses different options; provide only the Android fields used here.
  stat=self.bin/'stat';stat.write_text('#!/usr/bin/env python3\nimport os,sys\ns=os.stat(sys.argv[3]);v=sys.argv[2]\nfor k,n in {"%u":s.st_uid,"%g":s.st_gid,"%s":s.st_size,"%Y":int(s.st_mtime)}.items():v=v.replace(k,str(n))\nprint(v)\n');stat.chmod(0o755)
  source=(B/'packaging/setup.sh').read_text().replace('/data/user/0/dev.gbppimentel.hades/files/link',str(self.link)).replace('/data/user/0/app.gamenative',str(self.native)).replace('/proc/[0-9]*/cmdline',str(self.proc/'[0-9]*/cmdline'))
  (self.link/'setup.sh').write_text(source)
  for name,data in [('HadesLauncher.exe',LAUNCHER),('ThorLive.lua',LIVE),('ThorCatalog.lua',CATALOG)]: (self.link/name).write_bytes(data)
  conf={'GAME_SHA':digest(STOCK),'ROOM_SHA':digest(ROOM),'LAUNCHER_SHA':digest(LAUNCHER),'LIVE_SHA':digest(LIVE),'CATALOG_SHA':digest(CATALOG)}
  (self.link/'release.conf').write_text(''.join(k+'='+v+'\n' for k,v in conf.items()))
  # Android mksh predefines hash as a tracked-command alias. Preserve that
  # namespace in fixtures so an installer function cannot accidentally use it.
  aliases=self.root/'android-shell-aliases';aliases.write_text("shopt -s expand_aliases\nalias hash='alias -t'\n")
  self.env=dict(os.environ,PATH=str(self.bin)+':'+os.environ['PATH'],BASH_ENV=str(aliases))
 def stock(self):
  self.exe.parent.mkdir(parents=True,exist_ok=True);self.room.parent.mkdir(parents=True,exist_ok=True)
  self.exe.write_bytes(STOCK);self.room.write_bytes(ROOM)
  self.acf=self.native/'Steam/steamapps/appmanifest_1145360.acf';self.acf.write_text('"AppState"\n{\n "installdir" "'+self.game.name+'"\n}\n')
  self.save=self.native/'files/imagefs_shared/home/owner-STEAM_1145360/.wine/drive_c/users/someone/Documents/Saved Games/Hades'
  self.save.mkdir(parents=True,exist_ok=True);(self.save/'activeProfile').write_bytes(b'12345678Profile3');(self.save/'Profile3.sav').write_bytes(b'untouched private save');(self.save/'Profile3_Temp.sav').write_bytes(b'untouched newer temporary save')
 def run(self,action,expected):
  r=subprocess.run(['bash',str(self.link/'setup.sh'),action],env=self.env,capture_output=True,text=True)
  status=(self.link/'status.txt').read_text().splitlines();assert status[0]==expected,(action,expected,status,r.stderr)
  assert not r.stderr.strip(),r.stderr
  return status
 def saves(self):return {p.name:p.read_bytes() for p in self.save.iterdir()}
 def running(self,yes):
  p=self.proc/'123/cmdline';p.parent.mkdir(exist_ok=True)
  if yes:p.write_bytes(b'C:\\Program Files (x86)\\Steam\\steamapps\\common\\Hades\\x64\\Hades.exe\0')
  elif p.exists():p.unlink()
 def close(self):self.temp.cleanup()

f=Fixture()
try:
 f.run('probe','missing-game');f.stock();original_saves=f.saves();f.run('probe','needs-setup')
 # Shell quoting preserves an apostrophe and spaces in the detected library folder.
 cmd='. "$1/runtime.conf"; printf "%s" "$game_root"'
 assert subprocess.check_output(['bash','-c',cmd,'bash',str(f.link)],text=True)==str(f.game)
 f.running(True);f.run('install','close-game');assert f.exe.read_bytes()==STOCK;f.running(False)
 status=f.run('install','ready');assert status[4]=='managed';assert f.exe.read_bytes()==LAUNCHER
 assert (f.backup/'Hades.exe').read_bytes()==STOCK;assert (f.backup/'RoomManager.lua').read_bytes()==ROOM
 assert f.room.read_text().count('Import "../Mods/ThorLive/ThorLive.lua"')==1
 assert f.saves()==original_saves
 # Treat installed records as data; extra shell content must never execute.
 with (f.backup/'installed.conf').open('a') as out:out.write('touch '+str(f.root/'must-not-exist')+'\n')
 f.run('probe','ready');assert not (f.root/'must-not-exist').exists()
 before=f.room.read_bytes();f.run('install','ready');assert f.room.read_bytes()==before
 # Steam verification can restore stock engine files while keeping our sidecar.
 f.exe.write_bytes(STOCK);f.room.write_bytes(ROOM);f.run('probe','repair');f.run('install','ready')
 f.running(True);f.run('remove','close-game');assert f.exe.read_bytes()==LAUNCHER;f.running(False)
 f.run('remove','removed');assert f.exe.read_bytes()==STOCK and f.room.read_bytes()==ROOM;assert f.saves()==original_saves
 f.run('install','ready') # Retained backups must not prevent reinstallation.
 custom=f.room.read_bytes()+b'\n-- another mod\n';f.room.write_bytes(custom)
 f.run('remove','unsupported');f.run('install','unsupported');assert f.room.read_bytes()==custom
 assert f.saves()==original_saves
 print('PASS: fresh setup, spaces/apostrophe, active-game guard, verified backups, idempotence, repair, removal, reinstall, custom-mod protection and unchanged saves')
finally:f.close()

f=Fixture()
try:
 f.stock();f.run('probe','needs-setup');initial=f.saves()
 bridge=(B/'packaging/bridge.sh').read_text().replace('/proc/[0-9]*/cmdline',str(f.proc/'[0-9]*/cmdline'))
 (f.link/'bridge.sh').write_text(bridge)
 live=f.mod/'live.json';live.parent.mkdir(parents=True);live.write_text('{"thorLive":1,"sequence":1}')
 normal=f.save/'Profile3.sav';temp=f.save/'Profile3_Temp.sav'
 os.utime(normal,(1700000000,1700000000));os.utime(temp,(1700000002,1700000002))
 def sample():
  r=subprocess.run(['bash',str(f.link/'bridge.sh')],env=f.env,capture_output=True,text=True);assert r.returncode==0 and not r.stderr.strip(),(r.returncode,r.stderr)
 sample();dest=f.link.parent
 assert (dest/'snapshot.sav').read_bytes()==initial['Profile3_Temp.sav'];assert (dest/'live.json').read_bytes()==live.read_bytes()
 first=(dest/'snapshot.sav').stat().st_mtime_ns;sample();assert (dest/'snapshot.sav').stat().st_mtime_ns==first
 os.utime(normal,(1700000004,1700000004));sample();assert (dest/'snapshot.sav').read_bytes()==initial['Profile3.sav']
 assert f.saves()==initial
 (f.save/'activeProfile').write_bytes(b'12345678../../other');sample();assert (dest/'snapshot.sav').read_bytes()==initial['Profile3.sav']
 print('PASS: portable bridge discovers another Wine username/Profile3, chooses the newer checkpoint, avoids redundant copying, rejects unsafe profile names and never changes source saves')
finally:f.close()

f=Fixture()
try:
 f.stock();f.exe.write_bytes(b'another executable');f.run('probe','unsupported');f.run('install','unsupported');assert not f.backup.exists()
 f.exe.write_bytes(STOCK);f.room.write_bytes(b'another room script');f.run('install','unsupported');assert not f.backup.exists()
 print('PASS: unsupported executable/script rejected before any game backup or patch')
finally:f.close()

f=Fixture()
try:
 f.stock();f.run('install','ready');shutil.rmtree(f.backup)
 assert f.run('probe','ready')[4]=='legacy';f.run('install','ready');f.run('remove','unsupported')
 print('PASS: existing manual integration is usable and is never removed without verified managed backups')
finally:f.close()

f=Fixture()
try:
 f.stock();original_saves=f.saves()
 # Fail exactly once during the final executable rename, after the other staged files.
 real_mv=shutil.which('mv');flag=f.root/'failed-once';shim=f.bin/'mv'
 shim.write_text('#!/usr/bin/env python3\nimport os,sys\nfrom pathlib import Path\nflag=Path('+repr(str(flag))+')\nif sys.argv[1].endswith("Hades.exe.uc-next") and not flag.exists():\n flag.touch();sys.exit(1)\nos.execv('+repr(real_mv)+',["mv",*sys.argv[1:]])\n');shim.chmod(0o755)
 f.run('install','error');assert f.exe.read_bytes()==STOCK and f.room.read_bytes()==ROOM
 f.run('probe','repair');f.run('install','ready');assert f.saves()==original_saves
 print('PASS: failed partial commit restores original game files and can be repaired on retry')
finally:f.close()
