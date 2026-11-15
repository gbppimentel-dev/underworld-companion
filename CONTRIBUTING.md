# Contributing

Start with a [bug, enhancement or compatibility report](https://github.com/gbppimentel-dev/underworld-companion/issues/new/choose). For a compatibility issue, include the exact firmware, Android, GameNative and game versions. Do not upload original game binaries or private saves.

## Local checks

```sh
python3 -m pip install -r requirements-test.txt
node tests/ui-state.cjs
python3 tests/asset-audit.py
python3 tests/exporter-state.py
python3 tests/portable-setup.py
python3 tests/portable-metadata.py
python3 tests/publication-audit.py
```

With the Android SDK/JDK configured, run `python3 build.py` for an unsigned compile check. See [Building](docs/BUILDING.md).

## Changes

- Keep game integration read-only with respect to source saves and progression.
- Preserve setup hash checks, running-game guards, verified backups and rollback behavior.
- Add a meaningful fixture or regression for changed state/rules. Use synthetic data; never commit a personal snapshot or save.
- Test layout changes at the Thor bottom-screen viewport of 538×468 CSS pixels.
- Keep hidden content clearly labelled and separate from actual discovery/ownership.
- Describe the user-visible behavior, validation and any compatibility limit in a pull request.

Core-file compatibility changes require actual device/game validation before they are marked supported. CI compilation alone does not certify a new firmware or game build.

Original-code contributions are submitted under this project's MIT License. Preserve all third-party notices and keep game content outside that license's scope.
