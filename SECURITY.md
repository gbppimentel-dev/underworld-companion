# Security

The current supported release is v1.12 on the configuration listed in [Compatibility](docs/COMPATIBILITY.md).

The game link uses privileged AYN firmware access. Changes to its command boundary, path handling, file verification and backup/rollback behavior need careful review. The app accepts predefined operations rather than arbitrary commands and has no network permission.

Report a vulnerability using this repository's **Security → Report a vulnerability** feature where available. Do not post secrets, private saves or a working destructive exploit in a public issue. General compatibility problems belong in the issue tracker.

Signing keys and credentials are not part of the repository or CI. Official APKs are signed locally; CI produces unsigned development artifacts only.
