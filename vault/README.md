# QRödinger Vault 🔐

**Seal Your Photo, Hang Its Artwork, Open It Whenever You Choose, Byte for Byte**

A commission's artwork is one-way by design: nobody can turn it back into the
photo. The Vault is the honest way to have both.

---

## 🌟 How It Works

1. **The safe.** The photo's bytes are sealed with **AES-256-GCM**.
2. **The key.** Derived with PBKDF2-SHA256 (600,000 iterations for new containers; the count is stored per container, so older ones sealed at 310,000 still open) from the owner's **passphrase** plus the photo's **scattering fingerprint**, the same field that draws its artwork.
3. **The face.** The artwork is the lock's public face; it reveals nothing about the photo.

Opening restores the photo **byte for byte** (the SHA-256 of the restored file
matches the original). A wrong passphrase, or a single flipped byte, is
rejected.

---

## 🚀 Quick Start

```bash
uv sync --extra vault
uv run qrodinger-vault encrypt photo.jpg - photo.qrvault     # "-" prompts, so the passphrase stays out of shell history
uv run qrodinger-vault decrypt photo.qrvault - restored.jpg
```

`vault/vault.py` in this folder runs the same tool from a plain checkout, for
opening guides that refer to it by that name.

---

## 📚 Format: QRV1

A `.qrvault` file is JSON: a public header (`fingerprint`, `salt`, `iv`,
`iterations`, `mime`, `name`) plus the base64 ciphertext (ciphertext and its
16-byte GCM tag, with the fingerprint bound as additional authenticated
data). The fingerprint is a photo-bound salt, **not** a secret; the passphrase
is the secret. The format is documented here so a vault never depends on
QRödinger's existence, and the browser app and the reference tool open each
other's containers.

---

## ⚖️ Honest Limits

- The artwork alone can **never** restore the photo: keep the container file, with backups.
- A forgotten passphrase means a lost photo. **There is no recovery**, and we never see your photo, container or key.
- **The passphrase is the security.** Anyone holding the container can guess offline, so use at least four random words or 12+ characters. No cipher rescues a weak passphrase.
- A keepsake vault on a standard cipher, not a substitute for dedicated security tooling for high-risk secrets. Security review: [docs/security-review-2026-12-18.md](../docs/security-review-2026-12-18.md).

---

## 💷 Packaging

| Offer | Price |
|------|---------|
| Vault add-on to any commission | [price removed] (included in Full Journey) |
| Heirloom Edition: framed print, printed certificate, container and opening guide | [price removed] |

The Heirloom texts are in [`heirloom/`](heirloom/).

---

*Part of [QRödinger](../README.md) ⚛️ · All rights reserved*
