"""Commission-builder smoke tests (Phase 5).

Builds a complete small delivery and verifies its structure: the
six scattering variants, the twelve revival files, the vault
container (which must open), traits.json hashes that match the
files on disk, and the honest DELIVERY.md wording.
"""
import hashlib
import importlib.util
import json

from PIL import Image

_spec = importlib.util.spec_from_file_location(
    "qrodinger_commissions",
    __file__.rsplit("/tests/", 1)[0] + "/commissions.py")
comm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(comm)


def _sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def test_full_delivery(tmp_path):
    photo = tmp_path / "photo.png"
    Image.new("RGB", (64, 64), (200, 120, 40)).save(photo)
    out = tmp_path / "delivery"
    traits = comm.build_delivery(str(photo), "test-slug", str(out),
                                 size=200, nlines=120,
                                 vault_passphrase="four random words test")

    assert len(list((out / "scattering").glob("*.png"))) == 6
    assert len(list((out / "revival").glob("*.png"))) == 12
    assert (out / "vault" / "test-slug.qrvault").exists()

    # traits.json hashes match the files on disk
    recorded = json.loads((out / "traits.json").read_text())
    assert recorded == traits
    for rel, digest in recorded["files"].items():
        assert _sha256(out / rel) == digest
    assert recorded["revival"]["capture"] > 0.8
    assert recorded["scattering"]["fingerprint"] == recorded["vault"]["fingerprint"]

    # the sealed vault opens with the same passphrase
    vspec = importlib.util.spec_from_file_location(
        "qrodinger_vault",
        __file__.rsplit("/tests/", 1)[0] + "/vault/vault.py")
    vmod = importlib.util.module_from_spec(vspec)
    vspec.loader.exec_module(vmod)
    restored = tmp_path / "restored.png"
    sha, _ = vmod.decrypt(str(out / "vault" / "test-slug.qrvault"),
                          "four random words test", str(restored))
    assert sha == recorded["source_sha256"]

    delivery = (out / "DELIVERY.md").read_text()
    assert "no quantum hardware" in delivery
    assert "point-reflected" in delivery
