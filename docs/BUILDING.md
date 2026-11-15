# Build and release

## Toolchain

- macOS or Linux; Windows developers can use a Linux environment such as WSL.
- JDK 21, with `JAVA_HOME` set.
- Android SDK platform 36 and build-tools 36.0.0, with `ANDROID_HOME` set.
- Python 3.10 or newer; CI uses 3.12.
- Node.js 22 or newer; CI uses 24.

Build the APK:

```sh
python3 build.py
```

The output is `dist/UnderworldCompanion-v1.12-unsigned.apk`. It is a compile-check artifact, not an installable release. The builder stages its bundled link payload from `live/` and `packaging/`; original game executables/scripts are not needed for a normal source build.

## Sign a local build

Keep the keystore outside the checkout. Supply passwords through environment variables rather than command-line values or source files:

```sh
export UNDERWORLD_KEYSTORE=/path/outside/the/repository/release.jks
export UNDERWORLD_KEY_ALIAS=your-key-alias
read -rs UNDERWORLD_KEYSTORE_PASSWORD
export UNDERWORLD_KEYSTORE_PASSWORD
python3 build.py --keystore "$UNDERWORLD_KEYSTORE"
```

`UNDERWORLD_KEY_PASSWORD` is optional when the key password differs from the store password. The builder invokes `apksigner` with environment-variable password references and verifies the signed APK.

Custom signing keys cannot update the official APK. Official updates must retain the existing release signing certificate. The private official key is not stored in GitHub or CI.

## Tests

```sh
python3 -m pip install -r requirements-test.txt
node tests/ui-state.cjs
python3 tests/asset-audit.py
python3 tests/exporter-state.py
python3 tests/portable-setup.py
python3 tests/portable-metadata.py
python3 tests/publication-audit.py
```

The installer tests substitute isolated directories, fixture bytes and procfs. They never connect to a device. The Lua tests use Lupa's Lua 5.2 runtime.

Optional visual checks use a local Chrome DevTools endpoint and an assets HTTP server:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory assets
# In another terminal, start a separate Chrome profile with remote debugging.
node tests/setup-ui.cjs 9222 8000
```

The visual script sets a 538×468 viewport and writes screenshots under `build/review/`.

## Rebuild the Windows capture launcher

The repository includes the companion's small prebuilt launcher and its source. To rebuild it with Zig:

```sh
python3 live/build_launcher.py /path/to/zig
```

Confirm the resulting binary, update its hash in `compatibility.json`, run the tests and validate the game integration before distributing it. The launcher is not the original Hades executable.

## Refresh game-derived catalog/art

Committed catalog/art files allow a normal source build without extracting the game. Regeneration tools read a compatible local installation exported into the ignored `reference/` directory:

```sh
python3 -m pip install -r requirements-art.txt
python3 prepare_data.py
python3 extract_art.py
python3 prepare_data.py
```

`reference/` contains the relevant original Lua/SJSON data files and `GUI.pkg`; those originals are deliberately not committed. Catalog preparation creates the portrait-source lookup used by extraction; the final preparation step links the extracted images. Review game-derived changes and retain their separate third-party notices.

## Prepare a public release

1. Run the tests and Android build.
2. Validate changed runtime code/assets on the supported Thor/game configuration. Update the compatibility record and hardware-validation data only for checks actually performed.
3. Produce and verify a signed APK with the official key.
4. Package the validated APK:

   ```sh
   python3 packaging/package_release.py --apk dist/UnderworldCompanion-v1.12.apk
   ```

5. Review `CHANGELOG.md`, `docs/releases/v1.12.md`, the compatibility matrix and generated checksums.
6. Tag the reviewed source commit and publish the signed APK, ZIP, compatibility JSON and checksum list using GitHub Releases.

The release packager verifies the complete signed-APK hash and its runtime payload against the recorded validation. It does not certify arbitrary new builds. CI has read-only repository permissions, runs tests and compiles an unsigned APK; it does not hold signing credentials or publish releases automatically.
