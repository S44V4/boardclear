"""Offline checks for the Stage 1 measurement protocol."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import fetch_samples as f
import measure_occlusion as m
from degrade import phone_frame


class Protocol(unittest.TestCase):
    def setUp(self):
        self.row = json.loads(f.MANIFEST.read_text(encoding="utf-8"))["approved"][0]

    def test_approval(self):
        for change in [{"license": "copyright reserved"}, {"end": 901}, {"id": "../x"},
                       {"license_evidence": ""}, {"url": "https://other.example"},
                       {"attribution": ""}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                f.approved({**self.row, "board_verified": True, **change})

    def test_reject_tamper_before_decode(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(f, "RAW", Path(tmp)):
            path = Path(tmp) / (self.row["id"] + ".mp4")
            path.write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
                f.fetch({**self.row, "board_verified": True, "sha256": "a" * 64})

    def test_board_denominator_and_strict_threshold(self):
        board = np.zeros((10, 12), np.uint8)
        board[:, :10] = 1
        person = np.ones_like(board)
        person[:, :8] = 0
        self.assertEqual(m.coverage(person, board), 20)
        person[0, 0] = 1
        self.assertEqual(m.coverage(person, board), 21)
        with self.assertRaises(ValueError):
            m.coverage(person, board * 0)

    def test_corners(self):
        frame = np.full((40, 80, 3), [40, 120, 40], np.uint8)
        np.testing.assert_equal(m.polygon(frame, None),
                                m.polygon(frame, [[0, 0], [1, 0], [1, 1], [0, 1]]))
        with self.assertRaises(ValueError):
            m.polygon(frame, [[0, 0]] * 4)

    def test_persistent_reveal_and_censoring(self):
        mask = np.array([0, 0, 1, 1, 1, 0, 0], float)[:, None, None]
        writing = np.zeros_like(mask)
        writing[-2:] = .2
        self.assertEqual(m.reveals(mask, writing), [(2, 5, 0, 0)])
        self.assertEqual(m.reveals(mask[:-1], writing[:-1]), [])
        self.assertEqual(m.reveals(mask[2:], writing[2:]), [])
        self.assertEqual(m.reveals(mask, 1 - writing), [])
        self.assertEqual(m.reveals(mask, writing * 0), [])

    def test_moving_camera_abstention(self):
        frame = np.zeros((80, 160, 3), np.uint8)
        self.assertIsNone(m.green_panel(frame))
        frame[:, 40:140] = [70, 140, 55]
        self.assertIsNotNone(m.green_panel(frame))

    def test_numeric_export(self):
        value = m.coverage(np.ones((5, 5), np.uint8), np.ones((5, 5), np.uint8))
        self.assertEqual(json.dumps(sum(v > 20 for v in [value, 20.])), "1")

    def test_seed_and_downsampling(self):
        frame = np.full((100, 160, 3), 126, np.uint8)
        def simulate(seed):
            return phone_frame(frame, 4, np.random.default_rng(seed), 80)
        self.assertEqual(simulate(3).shape, (50, 80, 3))
        np.testing.assert_equal(simulate(3), simulate(3))
        self.assertFalse(np.array_equal(simulate(3), simulate(4)))


if __name__ == "__main__":
    unittest.main()
