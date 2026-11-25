# security

**supported release:** v1.12 icon refresh on the configuration in [compatibility](docs/COMPATIBILITY.md).

## reporting a vulnerability

- **private report:** use this repository's **Security → Report a vulnerability** feature where available.
- **public issues:** keep secrets, private saves and working destructive exploits out of them.
- **compatibility problems:** use the normal [issue tracker](https://github.com/gbppimentel-dev/underworld-companion/issues/new/choose).

## areas to review carefully

- **firmware access:** the game link uses privileged AYN access for predefined operations.
- **file handling:** changes to command boundaries, paths, verification and backup/rollback behavior need careful review.
- **network:** the app has no internet permission.
- **signing:** official keys and credentials aren't in the repository or CI. official APKs are signed locally; CI only produces unsigned development artifacts.
