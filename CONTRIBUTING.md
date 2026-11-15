# contributing

start with a [bug, enhancement or compatibility report](https://github.com/gbppimentel-dev/underworld-companion/issues/new/choose).

- **compatibility issue:** include exact Thor firmware, Android, GameNative and Hades versions.
- **attachments:** screenshots help; original game binaries and private saves don't belong in the repository.

## local checks

```sh
python3 -m pip install -r requirements-test.txt
node tests/ui-state.cjs
python3 tests/asset-audit.py
python3 tests/exporter-state.py
python3 tests/portable-setup.py
python3 tests/portable-metadata.py
python3 tests/publication-audit.py
```

**Android build:** configure the SDK/JDK, then run `python3 build.py` for an unsigned compile check. see [building](docs/BUILDING.md).

## making changes

- **source data:** keep source saves and progression read-only.
- **installer:** preserve hash checks, running-game guards, verified backups and rollback behavior.
- **regressions:** add a meaningful fixture or test for changed state/rules. use synthetic data; keep personal snapshots and saves out of commits.
- **layout:** check at 538×468 CSS pixels, the Thor bottom-screen viewport.
- **hidden content:** keep it clearly labelled and distinct from actual discovery/ownership.
- **pull request:** describe the user-visible behavior, checks performed and compatibility limits.

**new compatibility support:** core-file changes need actual device/game testing before they're marked supported. a successful CI build alone doesn't certify new firmware or game builds.

## license

**original code:** contributions are submitted under this project's MIT license.

**third-party content:** preserve the notices and keep game content outside the MIT license's scope.
