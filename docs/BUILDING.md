# building & releases

[architecture](ARCHITECTURE.md) · [contributing](../CONTRIBUTING.md) · [back to the README](../README.md)

## what you'll need

- **system:** macOS or Linux. on Windows, use a Linux environment such as WSL.
- **Java:** JDK 21, with `JAVA_HOME` set.
- **Android SDK:** platform 36 and build-tools 36.0.0, with `ANDROID_HOME` set.
- **Python:** 3.10 or newer; CI uses 3.12.
- **Node.js:** 22 or newer; CI uses 24.

## build the APK

```sh
python3 build.py
```

**output:** `dist/UnderworldCompanion-v1.12-unsigned.apk`. this is an unsigned compile-check artifact; sign it before installing.

**included payload:** the builder stages the link from `live/` and `packaging/`. original game executables/scripts aren't needed for a normal source build.

## sign a local build

**keep the keystore outside the checkout.** supply passwords through environment variables instead of command-line values or source files:

```sh
export UNDERWORLD_KEYSTORE=/path/outside/the/repository/release.jks
export UNDERWORLD_KEY_ALIAS=your-key-alias
read -rs UNDERWORLD_KEYSTORE_PASSWORD
export UNDERWORLD_KEYSTORE_PASSWORD
python3 build.py --keystore "$UNDERWORLD_KEYSTORE"
```

- **separate key password:** set `UNDERWORLD_KEY_PASSWORD` if it differs from the store password.
- **verification:** the builder uses environment-variable password references for `apksigner`, then verifies the signed APK.
- **official updates:** require the existing release signing certificate. a custom key can't update the official APK in place. the private official key isn't stored in GitHub or CI.

## run the checks

```sh
python3 -m pip install -r requirements-test.txt
node tests/ui-state.cjs
python3 tests/asset-audit.py
python3 tests/exporter-state.py
python3 tests/portable-setup.py
python3 tests/portable-metadata.py
python3 tests/publication-audit.py
```

**installer tests:** use isolated directories, fixture bytes and procfs substitutes. they don't connect to a device.

**Lua tests:** use Lupa's Lua 5.2 runtime.

### optional visual checks

start an assets server and a separate Chrome profile with remote debugging:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory assets
# in another terminal, start a separate Chrome profile with remote debugging
node tests/setup-ui.cjs 9222 8000
```

**viewport:** 538×468 CSS pixels, matching the Thor bottom-screen layout. screenshots go under `build/review/`.

## rebuild the Windows capture launcher

the companion's small prebuilt launcher and its source are included. to rebuild with Zig:

```sh
python3 live/build_launcher.py /path/to/zig
```

**before sharing:** confirm the binary, update its hash in `compatibility.json`, run the checks and test the game integration. this launcher is the companion's own program, not the original Hades executable.

## refresh the game catalog & art

the committed catalog/art allow a normal source build without extracting the game. regeneration reads a compatible local installation exported into the ignored `reference/` directory:

```sh
python3 -m pip install -r requirements-art.txt
python3 prepare_data.py
python3 extract_art.py
python3 prepare_data.py
```

- **local inputs:** relevant original Lua/SJSON files and `GUI.pkg` belong in `reference/`; those originals aren't committed.
- **preparation order:** the first step creates the portrait-source lookup, extraction writes the images, and the final step links them.
- **review:** check game-derived changes and retain their separate third-party notices.

**distribution revisions:** `--release-tag` can add a revision suffix while retaining the APK’s actual Android version. the current icon refresh publishes the existing signed, installed v1.12 / code 17 APK.

## prepare a release

1. **run checks.** finish the tests and Android build.
2. **test runtime changes.** use the supported Thor/game configuration. update compatibility and hardware-validation records only for checks actually performed.
3. **sign the APK.** use the official key and verify the result.
4. **package the tested APK.**

   ```sh
   python3 packaging/package_release.py --apk dist/UnderworldCompanion-v1.12-icon-refresh.apk --release-tag v1.12-icon-refresh
   ```

5. **review the notes.** check `CHANGELOG.md`, `docs/releases/v1.12.md`, the compatibility matrix, quick start and generated checksums.
6. **publish.** tag the reviewed source commit and attach the signed APK, ZIP, compatibility JSON, release manifest and checksum list to GitHub Releases.

**packaging check:** verifies the complete signed-APK hash and runtime payload against recorded device validation. it doesn't certify arbitrary new builds.

**CI:** has read-only repository permissions, runs tests and compiles an unsigned APK. it doesn't hold signing credentials or publish releases automatically.
