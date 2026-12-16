# QRodinger Vault

**Encrypt your photo with quantum mechanics. Hang the encryption on
your wall as art. Open it whenever you choose — byte for byte.**

A commission's artwork is one-way by design: the scattering destroys
the original's information, and no one can reverse the art back into
the photo. The Vault is the honest way to have both:

1. **The safe** — the photo's bytes are sealed with **AES-256-GCM**.
2. **The key** — derived (PBKDF2, 200,000 iterations) from the
   owner's **passphrase** plus the photo's **quantum fingerprint**:
   the top of its harmonic-revival mode spectrum, computed by
   [PipeSchrod-TD](../pipeschrod_td/). The same fingerprint is
   printed on the certificate and recorded in the
   [Registry](../registry/), so artwork ↔ fingerprint ↔ container
   form one verifiable chain.
3. **The face** — the scattering artwork is the lock's public face.
   It reveals nothing about the photo.

Decryption restores the photo **byte-for-byte**, proven by SHA-256
against the value sealed at creation. A wrong passphrase or a single
flipped ciphertext byte is rejected (GCM authentication).

## Format — QRVAULT1 (open)

A `.qrvault` file is JSON: a public header (`fingerprint`, `salt`,
`nonce`, `kdf_iterations`, `original_sha256`, `filename`) plus the
base64 ciphertext. The fingerprint is a photo-bound salt, **not** a
secret; the passphrase is the secret. The format is documented here
so a vault never depends on QRodinger's existence.

## Honest limits

- The artwork alone can **never** restore the photo — keep the
  container file, with backups.
- A forgotten passphrase means a lost photo. **There is no
  recovery**, and we never see your photo, container or key: sealing
  and opening run entirely in your browser (WebCrypto + the
  PipeSchrod-TD JS engines) or with the reference `vault.py`.
- This is a keepsake vault built on a standard cipher — not a
  substitute for dedicated security tooling for high-risk secrets.

## Packaging (decided 16 Dec 2026)

- **[price removed]** add-on to any commission; **included** in the [price removed] Full
  Experience bundle; **free during the launch trial** for framed and
  bundle customers.
- **Heirloom Edition, [price removed]** — framed print, printed certificate
  (fingerprint QRodinger QR on the back), container and a one-page
  opening guide. Texts in [`heirloom/`](heirloom/).

## Reference implementation

`vault.py` — `encrypt <photo> <passphrase> <out.qrvault>` /
`decrypt <box.qrvault> <passphrase> <out>`, printing the SHA-256
match proof. The QRodinger App implements the same format in the
browser.
