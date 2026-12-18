"""Commission-builder smoke tests (Phase 5).

Builds a complete small delivery and verifies its structure: the
six scattering variants, the twelve revival files, the vault
container (which must open), traits.json hashes that match the
files on disk, and the honest DELIVERY.md wording.
"""
import hashlib
import json

from PIL import Image

from qrodinger import commissions as comm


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
    from qrodinger import vault as vmod
    restored = tmp_path / "restored.png"
    sha, _ = vmod.decrypt(str(out / "vault" / "test-slug.qrvault"),
                          "four random words test", str(restored))
    assert sha == recorded["source_sha256"]

    delivery = (out / "DELIVERY.md").read_text()
    assert "no quantum hardware" in delivery
    assert "point-reflected" in delivery


def test_scattering_delivery_does_not_need_vault_extra(tmp_path):
    """Regression: the scattering fingerprint used to be imported from the
    vault module, so a plain install (no cryptography) crashed on the core
    product. The fingerprint now lives in qrodinger.fingerprint."""
    import subprocess
    import sys

    photo = tmp_path / "photo.png"
    Image.new("RGB", (48, 48), (20, 140, 90)).save(photo)
    code = (
        "import sys; sys.modules['cryptography'] = None\n"
        "from qrodinger.commissions import build_delivery\n"
        f"t = build_delivery({str(photo)!r}, 's', {str(tmp_path / 'd')!r}, "
        "products=('scattering',), size=96, nlines=20)\n"
        "assert len(t['scattering']['fingerprint']) == 64\n"
    )
    subprocess.run([sys.executable, "-c", code], check=True)
