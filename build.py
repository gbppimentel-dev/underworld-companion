"""Build the Android APK with Android SDK tools and a JDK.

Unsigned builds need no credentials. Signing reads passwords from environment
variables; private keys and passwords never belong in the repository.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

BASE = Path(__file__).resolve().parent
ANDROID = '{http://schemas.android.com/apk/res/android}'


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keystore', type=Path, default=os.getenv('UNDERWORLD_KEYSTORE'))
    parser.add_argument('--key-alias', default=os.getenv('UNDERWORLD_KEY_ALIAS'))
    args = parser.parse_args()
    os.chdir(BASE)
    compatibility = json.loads((BASE / 'compatibility.json').read_text())
    toolchain = compatibility['toolchain']
    tested = compatibility['validatedConfigurations'][0]
    default_sdk = (Path.home() / 'Library/Android/sdk' if sys.platform == 'darwin'
                   else Path.home() / 'Android/Sdk')
    sdk = Path(os.getenv('ANDROID_HOME') or os.getenv('ANDROID_SDK_ROOT') or default_sdk)
    tools = sdk / 'build-tools' / toolchain['androidBuildTools']
    android_jar = sdk / 'platforms' / f"android-{toolchain['androidPlatform']}" / 'android.jar'
    if not android_jar.is_file() or not tools.is_dir():
        parser.error('Install Android platform 36 and build-tools 36.0.0; set ANDROID_HOME.')
    java_home = os.getenv('JAVA_HOME')
    javac = Path(java_home) / 'bin/javac' if java_home else shutil.which('javac')
    if not javac:
        parser.error('A JDK is required. Set JAVA_HOME to a JDK 21 installation.')
    if args.keystore and not os.getenv('UNDERWORLD_KEYSTORE_PASSWORD'):
        parser.error('Set UNDERWORLD_KEYSTORE_PASSWORD to sign the APK.')
    if args.keystore and not args.keystore.is_file():
        parser.error('The supplied signing keystore does not exist.')
    env = dict(os.environ)
    if java_home:
        env['PATH'] = str(Path(java_home) / 'bin') + os.pathsep + env['PATH']

    def run(*command):
        subprocess.run([str(value) for value in command], check=True, env=env)

    if (BASE / 'build').exists():
        shutil.rmtree(BASE / 'build')
    for directory in ['build/classes', 'build/dex', 'dist', 'assets/link']:
        (BASE / directory).mkdir(parents=True, exist_ok=True)
    payload = {
        'setup.sh': 'packaging/setup.sh',
        'bridge.sh': 'packaging/bridge.sh',
        'ThorLive.lua': 'live/ThorLive.lua',
        'ThorCatalog.lua': 'live/ThorCatalog.lua',
        'HadesLauncher.exe': 'live/HadesLauncher.exe',
    }
    launcher = BASE / 'live/HadesLauncher.exe'
    if sha256(launcher) != compatibility['payload']['launcherSha256']:
        parser.error('Launcher checksum differs from compatibility.json; verify the build first.')
    for name, source in payload.items():
        shutil.copy2(BASE / source, BASE / 'assets/link' / name)
    hashes = {
        'ROOM_SHA': tested['originalRoomManagerSha256'],
        'LAUNCHER_SHA': sha256(launcher),
        'LIVE_SHA': sha256(BASE / 'live/ThorLive.lua'),
        'CATALOG_SHA': sha256(BASE / 'live/ThorCatalog.lua'),
        'GAME_SHA': tested['originalExecutableSha256'],
    }
    (BASE / 'assets/link/release.conf').write_text(
        ''.join(f'{key}={value}\n' for key, value in hashes.items()))
    run(tools / 'aapt', 'package', '-f', '-M', 'AndroidManifest.xml', '-S', 'res',
        '-A', 'assets', '-I', android_jar, '-F', 'build/resources.apk')
    boot = str(android_jar) + os.pathsep + str(tools / 'core-lambda-stubs.jar')
    run(javac, '-source', '8', '-target', '8', '-bootclasspath', boot,
        '-d', 'build/classes', *Path('src').rglob('*.java'))
    run(tools / 'd8', '--lib', android_jar, '--min-api', '30', '--output', 'build/dex',
        *Path('build/classes').rglob('*.class'))
    shutil.copy2('build/resources.apk', 'build/unsigned.apk')
    with zipfile.ZipFile('build/unsigned.apk', 'a') as archive:
        archive.write('build/dex/classes.dex', 'classes.dex')
    run(tools / 'zipalign', '-f', '4', 'build/unsigned.apk', 'build/aligned.apk')
    version = ET.parse('AndroidManifest.xml').getroot().attrib[ANDROID + 'versionName']
    if args.keystore:
        output = BASE / 'dist' / f'UnderworldCompanion-v{version}.apk'
        command = [tools / 'apksigner', 'sign', '--ks', args.keystore,
                   '--ks-pass', 'env:UNDERWORLD_KEYSTORE_PASSWORD']
        if args.key_alias:
            command.extend(['--ks-key-alias', args.key_alias])
        if os.getenv('UNDERWORLD_KEY_PASSWORD'):
            command.extend(['--key-pass', 'env:UNDERWORLD_KEY_PASSWORD'])
        run(*command, '--out', output, 'build/aligned.apk')
        run(tools / 'apksigner', 'verify', output)
    else:
        output = BASE / 'dist' / f'UnderworldCompanion-v{version}-unsigned.apk'
        shutil.copy2('build/aligned.apk', output)
    print(f'Built {output.relative_to(BASE)}')
    if not args.keystore:
        print('Unsigned development artifact. Use the signed GitHub release APK for installation.')


if __name__ == '__main__':
    main()
