import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

import qrodinger


class VCardTests(unittest.TestCase):
    def test_build_vcard_escapes_reserved_characters(self):
        vcard = qrodinger.build_vcard(
            name=r"A\ Person",
            title="R&D; Lead",
            org="Example, Inc.",
            email="person@example.com",
            phone="+44 1234 567890",
            location="Main; St\nLondon",
        )

        self.assertIn(r"FN:A\\ Person", vcard)
        self.assertIn(r"N:Person;A\\;;;", vcard)
        self.assertIn(r"TITLE:R&D\; Lead", vcard)
        self.assertIn(r"ORG:Example\, Inc.", vcard)
        self.assertIn(r"ADR;TYPE=WORK:;;Main\; St\nLondon;;;;", vcard)
        self.assertIn("TEL;TYPE=CELL:+44 1234 567890", vcard)
        self.assertTrue(vcard.startswith("BEGIN:VCARD\r\nVERSION:3.0"))
        self.assertTrue(vcard.endswith("END:VCARD"))

    def test_fold_vcard_line_uses_continuation_limit(self):
        line = "PHOTO;ENCODING=b;TYPE=JPEG:" + ("A" * 100)
        lines = qrodinger.fold_vcard_line(line)

        self.assertEqual(len(lines), 2)
        for continuation in lines[1:]:
            self.assertTrue(continuation.startswith(" "))
        self.assertLessEqual(len(lines[0].encode("utf-8")), 75)
        self.assertTrue(all(len(item.encode("utf-8")) <= 75 for item in lines))

    def test_empty_card_is_still_valid_vcard(self):
        vcard = qrodinger.build_vcard()
        self.assertEqual(
            vcard,
            "BEGIN:VCARD\r\nVERSION:3.0\r\nEND:VCARD",
        )

    def test_build_vcard_folds_long_unicode_properties_by_octets(self):
        title = "研究者" * 30
        vcard = qrodinger.build_vcard(title=title)
        physical_lines = vcard.splitlines()

        self.assertTrue(all(len(line.encode("utf-8")) <= 75 for line in physical_lines))
        self.assertTrue(all(line.startswith(" ") for line in physical_lines[3:-1]))

        unfolded = []
        for line in physical_lines:
            if line.startswith(" "):
                unfolded[-1] += line[1:]
            else:
                unfolded.append(line)
        self.assertIn(f"TITLE:{title}", unfolded)

    def test_build_vcard_uses_crlf_line_endings(self):
        vcard = qrodinger.build_vcard(name="Jane Doe")

        self.assertIn("\r\n", vcard)
        self.assertNotIn("\n", vcard.replace("\r\n", ""))


class QuantumTests(unittest.TestCase):
    def test_hash_to_potential_is_deterministic_and_bounded(self):
        vcard = "BEGIN:VCARD\nVERSION:3.0\nFN:Test\nEND:VCARD"
        first = qrodinger.hash_to_potential(vcard)
        second = qrodinger.hash_to_potential(vcard)

        self.assertEqual(first, second)
        alpha, b, mass = first
        self.assertGreaterEqual(alpha, 0.30)
        self.assertLessEqual(alpha, 0.70)
        self.assertGreaterEqual(b, 0.10)
        self.assertLessEqual(b, 0.25)
        self.assertGreaterEqual(mass, 1.00)
        self.assertLessEqual(mass, 5.00)

    def test_solving_ground_state_returns_normalized_density(self):
        r_grid, density, energies = qrodinger.solve_schrodinger(
            0.50, 0.18, 3.0, n_grid=100, rmax=12.0, state=0
        )

        self.assertEqual(r_grid.shape, density.shape)
        self.assertAlmostEqual(float(density.max()), 1.0)
        self.assertGreater(len(energies), 0)

    def test_invalid_state_is_reported(self):
        with self.assertRaises(ValueError):
            qrodinger.solve_schrodinger(
                0.50, 0.18, 3.0, n_grid=100, rmax=12.0, state=999
            )


class RenderingTests(unittest.TestCase):
    def test_protected_mask_covers_function_patterns(self):
        n = 45  # Version 7 includes both alignment and version information.
        mask = qrodinger.protected_mask(n)

        self.assertTrue(mask[0, 0])
        self.assertTrue(mask[0, n - 1])
        self.assertTrue(mask[n - 1, 0])
        self.assertTrue(mask[6, 20])
        self.assertTrue(mask[20, 6])
        self.assertTrue(mask[22, 22])  # Alignment pattern centered at (22, 22).
        self.assertTrue(mask[0, n - 11])  # Version information.
        self.assertTrue(mask[n - 11, 0])
        self.assertTrue(mask[4 * 7 + 9, 8])  # Dark module.

    def test_protected_mask_rejects_non_qr_matrix_size(self):
        with self.assertRaises(ValueError):
            qrodinger.protected_mask(44)

    def test_plain_render_is_a_small_square(self):
        matrix, _ = qrodinger.build_matrix(
            "BEGIN:VCARD\nVERSION:3.0\nFN:Test\nEND:VCARD"
        )
        r_grid = np.linspace(0.0, 20.0, 200)
        density = np.ones(200)

        image = qrodinger.render_qr(matrix, r_grid, density, 0.0, cell=12)

        size = (len(matrix) + 8) * 12
        self.assertEqual(image.size, (size, size))
        self.assertEqual(image.mode, "RGB")

    def test_styled_qr_decodes_across_versions_and_error_levels(self):
        from qrcode.constants import ERROR_CORRECT_H, ERROR_CORRECT_M

        payloads = (
            ("HELLO", ERROR_CORRECT_H, 1),
            # qrcode encodes a run of "Q" in alphanumeric mode, so 140
            # characters fit version 6 at level M (not byte-mode v9).
            ("Q" * 140, ERROR_CORRECT_M, 6),
        )
        r_grid = np.linspace(0.0, 20.0, 200)
        density = np.linspace(0.0, 1.0, 200)

        for payload, error_correction, expected_version in payloads:
            with self.subTest(version=expected_version):
                matrix, version = qrodinger.build_matrix(
                    payload, error_correction=error_correction
                )
                self.assertEqual(version, expected_version)
                image = qrodinger.render_qr(matrix, r_grid, density, 0.4, cell=12)
                self.assertEqual(qrodinger.decode_png(image), payload)


    def test_build_matrix_preserves_explicit_error_correction_levels(self):
        from unittest.mock import patch

        import qrcode
        from qrcode.constants import (
            ERROR_CORRECT_H,
            ERROR_CORRECT_L,
            ERROR_CORRECT_M,
            ERROR_CORRECT_Q,
        )

        cases = (
            (ERROR_CORRECT_L, ERROR_CORRECT_L),
            (ERROR_CORRECT_M, ERROR_CORRECT_M),
            (ERROR_CORRECT_Q, ERROR_CORRECT_Q),
            (ERROR_CORRECT_H, ERROR_CORRECT_H),
            (None, ERROR_CORRECT_H),
        )
        for requested, expected in cases:
            with self.subTest(requested=requested):
                from unittest.mock import MagicMock
                fake_qr = MagicMock()
                fake_qr.get_matrix.return_value = [[True]]
                fake_qr.version = 1
                with patch.object(qrcode, "QRCode", return_value=fake_qr) as factory:
                    matrix, version = qrodinger.build_matrix(
                        "payload", error_correction=requested
                    )
                factory.assert_called_once_with(
                    error_correction=expected, border=0
                )
                self.assertEqual(matrix, [[True]])
                self.assertEqual(version, 1)

    def test_encoded_format_bits_match_requested_error_level(self):
        # Read the EC-level indicator out of the matrix's own format
        # information (first copy, unmasked) -- this verifies the level
        # actually encoded, not just the argument passed to qrcode.
        from qrcode.constants import (
            ERROR_CORRECT_H,
            ERROR_CORRECT_L,
            ERROR_CORRECT_M,
            ERROR_CORRECT_Q,
        )

        indicator = {
            ERROR_CORRECT_L: 0b01,
            ERROR_CORRECT_M: 0b00,
            ERROR_CORRECT_Q: 0b11,
            ERROR_CORRECT_H: 0b10,
        }
        positions = (
            (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
            (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
        )
        for level, expected in indicator.items():
            with self.subTest(level=level):
                matrix, _ = qrodinger.build_matrix(
                    "format-bits-check", error_correction=level
                )
                bits = 0
                for row, col in positions:
                    bits = (bits << 1) | (1 if matrix[row][col] else 0)
                self.assertEqual((bits ^ 0x5412) >> 13, expected)

    def test_crlf_vcard_decodes_from_rendered_qr(self):
        vcard = qrodinger.build_vcard(name="Jane Doe", phone="+44 1234 567890")
        matrix, _ = qrodinger.build_matrix(vcard)
        r_grid = np.linspace(0.0, 20.0, 200)
        density = np.ones(200)
        image = qrodinger.render_qr(matrix, r_grid, density, 0.0, cell=12)

        self.assertEqual(
            qrodinger._norm(qrodinger.decode_png(image)), qrodinger._norm(vcard)
        )


class PhotoProfileTests(unittest.TestCase):
    def test_profile_handles_heights_not_divisible_by_band_count(self):
        rows = np.broadcast_to((np.arange(19, dtype=np.uint8) * 10)[:, None], (19, 13))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "photo.png"
            Image.fromarray(rows).save(path)

            actual = qrodinger.photo_brightness_profile(path, bands=4)

        raw_profile = np.array_split(rows.astype(float) / 255.0, 4, axis=0)
        expected = np.array([band.mean() for band in raw_profile])
        expected = np.convolve(
            np.pad(expected, 1, mode="edge"),
            np.array([0.25, 0.5, 0.25]),
            mode="valid",
        )
        np.testing.assert_allclose(actual, expected)

    def test_profile_uses_single_band_for_short_images(self):
        rows = np.full((3, 7), 128, dtype=np.uint8)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "photo.png"
            Image.fromarray(rows).save(path)

            actual = qrodinger.photo_brightness_profile(path, bands=16)

        np.testing.assert_allclose(actual, [128 / 255])

    def test_profile_rejects_nonpositive_band_count(self):
        with self.assertRaises(ValueError):
            qrodinger.photo_brightness_profile("unused.png", bands=0)


if __name__ == "__main__":
    unittest.main()


class BusinessFeatureTests(unittest.TestCase):
    """Colour, SVG and batch output (B2B enablers)."""

    def test_colour_render_is_verified_and_svg_matches_geometry(self):
        with tempfile.TemporaryDirectory() as d:
            png, svg = Path(d, "c.png"), Path(d, "c.svg")
            vcard = qrodinger.build_vcard(name="Ada Lovelace", email="ada@example.org")
            ok, _strength, _ = qrodinger.generate(
                vcard, None, str(png), colour=(30, 58, 95), svg_output=str(svg)
            )
            self.assertTrue(ok)
            img = np.asarray(Image.open(png).convert("RGB"))
            self.assertIn((30, 58, 95), {tuple(p) for p in img.reshape(-1, 3)[::97]})
            text = svg.read_text()
            self.assertTrue(text.startswith("<?xml"))
            self.assertIn('fill="#1e3a5f"', text)
            matrix, _ = qrodinger.build_matrix(vcard)
            dark = sum(sum(1 for v in row if v) for row in matrix)
            self.assertEqual(text.count("<rect ") - 1, dark)  # minus background

    def test_batch_writes_manifest(self):
        from qrodinger.cli import main

        with tempfile.TemporaryDirectory() as d:
            csv_path = Path(d, "cards.csv")
            csv_path.write_text(
                "name,email,title\nAda Lovelace,ada@example.org,Analyst\n"
                "Alan Turing,alan@example.org,\n"
            )
            out = Path(d, "out")
            rc = main(["--batch", str(csv_path), "--output", str(out), "--svg"])
            self.assertEqual(rc, 0)
            manifest = (out / "manifest.csv").read_text().splitlines()
            self.assertEqual(len(manifest), 3)
            self.assertTrue((out / "ada-lovelace.png").exists())
            self.assertTrue((out / "alan-turing.svg").exists())
            self.assertIn(",yes,", manifest[1])
