#!/usr/bin/env python3
"""QRodinger Vault: encrypt a photo with AES-256-GCM, where the key is
derived from your passphrase AND the photo's own quantum fingerprint
(its harmonic-revival mode spectrum, computed by PipeSchrod-TD).
The scattering artwork is the lock's public face; this container is
the safe. Decryption restores the photo byte-for-byte (SHA-256 proof).

Container (.qrvault, JSON): public header {fingerprint, salt, nonce,
kdf iterations, original sha256, filename} + base64 ciphertext.
The fingerprint is a photo-bound salt, not a secret; the passphrase
is the secret. Losing the passphrase = losing the photo."""
import sys, os, json, base64, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from pipeschrod_td.revival import HarmonicRevival

ITER = 200_000

def quantum_fingerprint(path):
    img = Image.open(path).convert("RGB").resize((128, 128), Image.LANCZOS)
    lum = np.asarray(img).astype(float).mean(axis=2) / 255.0
    hr = HarmonicRevival(lum, modes=56)
    top = np.sort(np.abs(hr.C).ravel() ** 2)[::-1][:128]
    spec = ",".join(f"{v:.6f}" for v in top)
    return hashlib.sha256(spec.encode()).hexdigest(), spec

def derive(passphrase, fingerprint_hex, salt):
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32,
                     salt=bytes.fromhex(fingerprint_hex) + salt, iterations=ITER)
    return kdf.derive(passphrase.encode())

def encrypt(photo, passphrase, out):
    data = open(photo, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    fp, _ = quantum_fingerprint(photo)
    salt = os.urandom(16); nonce = os.urandom(12)
    key = derive(passphrase, fp, salt)
    ct = AESGCM(key).encrypt(nonce, data, None)
    box = {"format": "QRVAULT1", "fingerprint": fp, "salt": salt.hex(),
           "nonce": nonce.hex(), "kdf_iterations": ITER,
           "original_sha256": sha, "filename": os.path.basename(photo),
           "ciphertext": base64.b64encode(ct).decode()}
    json.dump(box, open(out, "w"), indent=2)
    return fp, sha, len(ct)

def decrypt(box_path, passphrase, out):
    box = json.load(open(box_path))
    key = derive(passphrase, box["fingerprint"], bytes.fromhex(box["salt"]))
    data = AESGCM(key).decrypt(bytes.fromhex(box["nonce"]),
                                base64.b64decode(box["ciphertext"]), None)
    open(out, "wb").write(data)
    return hashlib.sha256(data).hexdigest(), box["original_sha256"]

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "encrypt":
        fp, sha, n = encrypt(sys.argv[2], sys.argv[3], sys.argv[4])
        print(f"fingerprint: {fp[:16]}…  original sha256: {sha[:16]}…  ciphertext bytes: {n}")
    elif cmd == "decrypt":
        got, want = decrypt(sys.argv[2], sys.argv[3], sys.argv[4])
        print(f"decrypted sha256: {got}")
        print(f"expected  sha256: {want}")
        print("MATCH — photo restored byte-for-byte" if got == want else "MISMATCH!")
