"""Vault security regression tests (Phase 4).

Pins the properties from docs/security-review-2026-12-18.md:
byte-exact round-trip, clean VaultError (never a raw traceback) for
every failure mode, GCM/AAD tamper evidence on each header field an
attacker could flip, and a hard refusal of crafted KDF iteration
counts (the opener must not hang on a hostile container).
"""
import base64
import importlib.util
import json

import pytest
from PIL import Image

_spec = importlib.util.spec_from_file_location(
    "qrodinger_vault", __file__.rsplit("/tests/", 1)[0] + "/vault/vault.py")
vault = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vault)

PASS = "four random words keep this safe"


@pytest.fixture(scope="module")
def sealed(tmp_path_factory):
    d = tmp_path_factory.mktemp("vault")
    photo = d / "photo.png"
    Image.new("RGB", (24, 24), (120, 40, 200)).save(photo)
    box = d / "photo.qrvault"
    vault.encrypt(str(photo), PASS, str(box))
    return photo, box


def _mutate(box_path, **changes):
    box = json.loads(box_path.read_text())
    box.update(changes)
    out = box_path.with_suffix(".mutated.qrvault")
    out.write_text(json.dumps(box))
    return str(out)


def test_round_trip_restores_bytes(sealed, tmp_path):
    photo, box = sealed
    out = tmp_path / "restored.png"
    sha, _ = vault.decrypt(str(box), PASS, str(out))
    import hashlib
    assert sha == hashlib.sha256(photo.read_bytes()).hexdigest()
    assert out.read_bytes() == photo.read_bytes()


def test_new_containers_use_current_iterations(sealed):
    box = json.loads(sealed[1].read_text())
    assert box["iterations"] == 600_000


def test_wrong_passphrase_is_a_clean_error(sealed, tmp_path):
    with pytest.raises(vault.VaultError, match="wrong passphrase"):
        vault.decrypt(str(sealed[1]), "not the passphrase", str(tmp_path / "x"))


def test_flipped_ciphertext_byte_is_rejected(sealed, tmp_path):
    box = json.loads(sealed[1].read_text())
    raw = bytearray(base64.b64decode(box["ciphertext"]))
    raw[10] ^= 1
    mutated = _mutate(sealed[1], ciphertext=base64.b64encode(bytes(raw)).decode())
    with pytest.raises(vault.VaultError):
        vault.decrypt(mutated, PASS, str(tmp_path / "x"))


def test_tampered_fingerprint_is_rejected(sealed, tmp_path):
    # The fingerprint is bound as GCM additional authenticated data.
    mutated = _mutate(sealed[1], fingerprint="0" * 64)
    with pytest.raises(vault.VaultError):
        vault.decrypt(mutated, PASS, str(tmp_path / "x"))


def test_tampered_salt_is_rejected(sealed, tmp_path):
    mutated = _mutate(sealed[1], salt=base64.b64encode(b"\x00" * 16).decode())
    with pytest.raises(vault.VaultError):
        vault.decrypt(mutated, PASS, str(tmp_path / "x"))


def test_crafted_iteration_count_is_refused_fast(sealed, tmp_path):
    mutated = _mutate(sealed[1], iterations=2_000_000_000)
    with pytest.raises(vault.VaultError, match="iteration"):
        vault.decrypt(mutated, PASS, str(tmp_path / "x"))


def test_non_container_is_a_clean_error(tmp_path):
    junk = tmp_path / "junk.qrvault"
    junk.write_text('{"magic": "NOPE"}')
    with pytest.raises(vault.VaultError):
        vault.decrypt(str(junk), PASS, str(tmp_path / "x"))
