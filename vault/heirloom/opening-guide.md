# How to Open Your QRödinger Vault 🔐

*One page, printed with every Heirloom Edition.*

1. Open the QRödinger app, or any tool that implements the open **QRV1** format published at [website]/vault-format.html (that page includes a short script that opens a vault with standard Python tools).
2. Choose **Open a Vault** and select your `____.qrvault` file.
3. If asked, check that the fingerprint matches the one on your certificate and in the Registry.
4. Type your passphrase. A wrong passphrase leaves the vault shut. There is no reset and no recovery, by design.
5. Your photograph is restored byte for byte, with a SHA-256 match against the value sealed at creation.

**Keep safe:** the container file (with backups), your passphrase (offline,
like a real key), and this certificate.
