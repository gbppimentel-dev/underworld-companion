"""Package an already signed and device-validated APK for GitHub Releases."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile

BASE = Path(__file__).resolve().parents[1]
ANDROID = '{http://schemas.android.com/apk/res/android}'


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def runtime_digest(apk):
    digest = hashlib.sha256()
    with zipfile.ZipFile(apk) as archive:
        for name in sorted(archive.namelist()):
            if name == 'AndroidManifest.xml' or name.startswith('META-INF/'):
                continue
            digest.update(name.encode())
            digest.update(b'\0')
            digest.update(hashlib.sha256(archive.read(name)).digest())
    return digest.hexdigest()


def write_checksums(destination, paths):
    destination.write_text(''.join(f'{sha256(path)}  {path.name}\n' for path in paths))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apk', required=True, type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--release-tag', help='Optional distribution revision, such as v1.12-icon-refresh.')
    args = parser.parse_args()
    manifest = ET.parse(BASE / 'AndroidManifest.xml').getroot()
    version = manifest.attrib[ANDROID + 'versionName']
    release_tag = args.release_tag or f'v{version}'
    if not re.fullmatch(r'v' + re.escape(version) + r'(?:-[a-z0-9][a-z0-9.-]*)?', release_tag):
        parser.error('Release tag must match the APK version, optionally followed by a revision suffix.')
    name = f'UnderworldCompanion-{release_tag}'
    apk = args.apk.resolve()
    validation = json.loads((BASE / 'packaging/hardware-validation.json').read_text())
    compatibility = json.loads((BASE / 'compatibility.json').read_text())
    if validation.get('releaseTag') and validation['releaseTag'] != release_tag:
        parser.error('Release tag must match the validated distribution revision.')
    assert validation['status'].startswith('passed'), 'Hardware validation is required.'
    assert sha256(apk) == validation['finalApkSha256'], 'APK differs from the validated signed release.'
    assert runtime_digest(apk) == validation['runtimePayloadSha256'], 'Runtime payload has not been validated.'
    with zipfile.ZipFile(apk) as archive:
        assert archive.testzip() is None
        for path in archive.namelist():
            assert not any(value in path.lower() for value in
                           ['.keystore', '.sav', 'snapshot.json', 'live.json',
                            'dashboard.xml', 'runtime.conf']), path
        release_conf = dict(line.split('=', 1) for line in
                            archive.read('assets/link/release.conf').decode().splitlines())
        for filename, key in [('HadesLauncher.exe', 'LAUNCHER_SHA'),
                              ('ThorLive.lua', 'LIVE_SHA'), ('ThorCatalog.lua', 'CATALOG_SHA')]:
            assert hashlib.sha256(archive.read('assets/link/' + filename)).hexdigest() == release_conf[key]
    destination = (args.output or BASE / 'dist' / f'release-{release_tag}').resolve()
    destination.mkdir(parents=True, exist_ok=True)
    stage = destination / name
    stage.mkdir(exist_ok=True)
    signed = destination / (name + '.apk')
    if signed != apk:
        shutil.copy2(apk, signed)
    shutil.copy2(signed, stage / signed.name)
    shutil.copy2(BASE / 'packaging/QUICK-START.md', stage / 'READ-ME-FIRST.md')
    shutil.copy2(BASE / 'packaging/QUICK-START.txt', stage / 'READ-ME-FIRST.txt')
    for filename in ['LICENSE', 'THIRD_PARTY_NOTICES.md']:
        shutil.copy2(BASE / filename, stage / filename)
    (stage / 'compatibility.json').write_text(json.dumps(compatibility, indent=2) + '\n')
    (stage / 'validation.json').write_text(json.dumps(validation, indent=2) + '\n')
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=BASE, capture_output=True, text=True)
    release = {
        'name': 'Underworld Companion', 'version': version, 'releaseTag': release_tag,
        'versionCode': int(manifest.attrib[ANDROID + 'versionCode']),
        'package': manifest.attrib['package'],
        'sourceRepository': 'https://github.com/gbppimentel-dev/underworld-companion',
        'sourceCommit': commit.stdout.strip() if commit.returncode == 0 else None,
        'apkSha256': sha256(signed), 'validation': validation['status'],
        'validatedConfiguration': compatibility['validatedConfigurations'][0],
        'internetPermission': False, 'includesPersonalData': False,
    }
    release_manifest = destination / f'release-manifest-{release_tag}.json'
    release_manifest.write_text(json.dumps(release, indent=2) + '\n')
    shutil.copy2(release_manifest, stage / 'release-manifest.json')
    contents = sorted(path for path in stage.iterdir() if path.name != 'SHA256SUMS.txt')
    write_checksums(stage / 'SHA256SUMS.txt', contents)
    bundle = destination / (name + '.zip')
    with zipfile.ZipFile(bundle, 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(stage.iterdir()):
            archive.write(path, arcname=name + '/' + path.name)
    matrix = destination / f'compatibility-{release_tag}.json'
    shutil.copy2(stage / 'compatibility.json', matrix)
    write_checksums(destination / f'SHA256SUMS-{release_tag}.txt',
                    [signed, bundle, matrix, release_manifest])
    print(f'Verified release assets: {destination}')


if __name__ == '__main__':
    main()
