# How to open your QRodinger Vault (one page)

1. Open the QRodinger App (or any tool implementing the open
   QRVAULT1 format documented in the QRodinger repository).
2. Choose "Open a Vault" and select your ____.qrvault container.
3. If asked, confirm the quantum fingerprint matches the one on
   your certificate / Registry record.
4. Type your passphrase. (Wrong passphrase = the vault stays shut.
   There is no reset and no recovery — by design.)
5. Your photograph is restored byte-for-byte; the app shows the
   SHA-256 match proof against the value sealed at creation.

Keep: the container file (with backups), your passphrase (offline,
like a real key), and this certificate.
