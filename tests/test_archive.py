import io
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import pak
from src.discovery import RELATIVE, locate


class ArchiveTests(unittest.TestCase):
    def test_synthetic_round_trip_and_corruption(self):
        items = {
            "Example/Folder/x.bin": b"sample",
            "Example/Folder/y.bin": b"synthetic",
        }
        index = struct.pack("<i", len(items)) + b"".join(
            struct.pack("<Qi", pak.path_hash(k), i) for i, k in enumerate(items)
        )
        with patch.multiple(
            pak,
            h=io.BytesIO(index),
            count=len(items),
            files={k: i for i, k in enumerate(items)},
        ):
            blob = pak.build(items)
            self.assertEqual(pak.verify(blob, items), items)
            self.assertEqual(blob, pak.build(items))
            for index in [0, 54, -1, -200, -227]:
                bad = bytearray(blob)
                bad[index] ^= 1
                with self.assertRaises((AssertionError, struct.error)):
                    pak.verify(bad, items)

    def test_explicit_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                locate(tmp)
            path = Path(tmp) / RELATIVE
            path.parent.mkdir(parents=True)
            path.touch()
            self.assertEqual(locate(tmp), path.resolve())
