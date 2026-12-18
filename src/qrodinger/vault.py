"""QRodinger Vault: encrypt a photo with AES-256-GCM, where the key is
derived from your passphrase AND the photo's own quantum fingerprint
(the quantised probability-current field of its PipeSchrod-TD
scattering, exactly as the QRodinger App computes it in the browser).
The scattering artwork is the lock's public face; this container is
the safe. Decryption restores the photo byte-for-byte (SHA-256 proof).

Container (.qrvault, JSON, format QRV1 — the same format the App
seals and opens, so containers are interchangeable): public header
{fingerprint, salt, iv, kdf iterations, mime, name} + base64
ciphertext (ciphertext || 16-byte GCM tag). The fingerprint is a
photo-bound salt, not a secret; the passphrase is the secret.
Losing the passphrase = losing the photo."""
import base64
import hashlib
import json
import mimetypes
import os
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .fingerprint import quantum_fingerprint

ITER = 600_000  # OWASP-current for PBKDF2-HMAC-SHA256 (was 310_000);
# the count is stored per container and read back at decrypt, so
# raising it never strands older containers.
MIN_ITER, MAX_ITER = 100_000, 5_000_000  # sanity bounds vs crafted boxes


class VaultError(Exception):
    """A clean, user-facing vault failure (never a raw traceback)."""

def derive(passphrase, fingerprint_hex, salt, iterations=ITER):
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32,
                     salt=salt, iterations=iterations)
    return kdf.derive(f"{passphrase}\0{fingerprint_hex}".encode())

def encrypt(photo, passphrase, out):
    with open(photo, "rb") as f:
        data = f.read()
    sha = hashlib.sha256(data).hexdigest()
    fp = quantum_fingerprint(photo)
    salt = os.urandom(16); iv = os.urandom(12)
    key = derive(passphrase, fp, salt)
    ct = AESGCM(key).encrypt(iv, data, f"QRV1:{fp}".encode())
    box = {"magic": "QRV1", "version": 1, "cipher": "AES-256-GCM",
           "kdf": "PBKDF2-SHA256", "iterations": ITER,
           "fingerprint": fp,
           "salt": base64.b64encode(salt).decode(),
           "iv": base64.b64encode(iv).decode(),
           "mime": mimetypes.guess_type(photo)[0] or "application/octet-stream",
           "name": os.path.basename(photo),
           "ciphertext": base64.b64encode(ct).decode()}
    with open(out, "w") as f:
        json.dump(box, f, indent=2)
    return fp, sha, len(ct)

def decrypt(box_path, passphrase, out):
    try:
        with open(box_path) as f:
            box = json.load(f)
    except (OSError, ValueError) as e:
        raise VaultError(f"cannot read container: {e}") from None
    if box.get("magic") == "QRV1":
        from cryptography.exceptions import InvalidTag
        try:
            iterations = int(box.get("iterations", ITER))
            salt = base64.b64decode(box["salt"], validate=True)
            iv = base64.b64decode(box["iv"], validate=True)
            ct = base64.b64decode(box["ciphertext"], validate=True)
            fp = str(box["fingerprint"])
        except (KeyError, ValueError) as e:
            raise VaultError(f"malformed QRV1 container: {e}") from None
        if not MIN_ITER <= iterations <= MAX_ITER:
            raise VaultError(
                f"refusing KDF iteration count {iterations} "
                f"(outside {MIN_ITER}–{MAX_ITER}); the container may be crafted")
        key = derive(passphrase, fp, salt, iterations)
        try:
            data = AESGCM(key).decrypt(iv, ct, f"QRV1:{fp}".encode())
        except InvalidTag:
            raise VaultError(
                "cannot open: wrong passphrase or corrupted container") from None
        with open(out, "wb") as f:
            f.write(data)
        return hashlib.sha256(data).hexdigest(), None
    if box.get("format") == "QRVAULT1":  # pre-unification reference format
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32,
                         salt=bytes.fromhex(box["fingerprint"])
                              + bytes.fromhex(box["salt"]),
                         iterations=box["kdf_iterations"])
        key = kdf.derive(passphrase.encode())
        from cryptography.exceptions import InvalidTag
        try:
            data = AESGCM(key).decrypt(bytes.fromhex(box["nonce"]),
                                        base64.b64decode(box["ciphertext"]), None)
        except InvalidTag:
            raise VaultError(
                "cannot open: wrong passphrase or corrupted container") from None
        with open(out, "wb") as f:
            f.write(data)
        return hashlib.sha256(data).hexdigest(), box["original_sha256"]
    raise VaultError("not a QRodinger Vault container")

def main(argv=None):
    """CLI: ``qrodinger-vault encrypt|decrypt ...`` (also ``vault/vault.py``)."""
    import getpass

    argv = sys.argv[1:] if argv is None else argv

    def _pass(arg):
        # "-" reads the passphrase interactively so it never lands in
        # shell history or the process list.
        return getpass.getpass("Vault passphrase: ") if arg == "-" else arg

    try:
        if not argv:
            raise VaultError("usage: qrodinger-vault encrypt|decrypt ...")
        cmd = argv[0]
        if cmd == "encrypt":
            fp, sha, n = encrypt(argv[1], _pass(argv[2]), argv[3])
            print(f"fingerprint: {fp[:16]}…  original sha256: {sha[:16]}…  ciphertext bytes: {n}")
        elif cmd == "decrypt":
            got, want = decrypt(argv[1], _pass(argv[2]), argv[3])
            print(f"decrypted sha256: {got}")
            if want:
                print(f"expected  sha256: {want}")
                print("MATCH — photo restored byte-for-byte" if got == want else "MISMATCH!")
        else:
            raise VaultError("usage: vault.py encrypt|decrypt ...")
    except VaultError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
