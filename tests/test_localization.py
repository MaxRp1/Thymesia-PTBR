import struct
import unittest

from src.localization import parse, pool, resource, validate
from src.pak import i32, string_bytes


def fixture(rows):
    body = i32(1) + i32(0) + string_bytes("Sample") + i32(len(rows))
    for i, (key, value) in enumerate(rows):
        body += i32(0) + string_bytes(key) + i32(123) + i32(i)
    return (
        bytes(16)
        + bytes([3])
        + struct.pack("<q", 29 + len(body))
        + i32(len(rows))
        + body
        + i32(len(rows))
        + b"".join(string_bytes(text) + i32(1) for key, text in rows)
    )


class LayoutTests(unittest.TestCase):
    def test_index_aliases_and_supplements(self):
        layout = pool(
            fixture([("x", "a"), ("y", "b"), ("z", "b")]), fixture([("x", "a")])
        )
        result = resource(layout, ["ação", "café"])
        self.assertEqual(parse(result)[2], [("ação", 1), ("café", 2)])
        with self.assertRaises(ValueError):
            resource(layout, ["a"])

    def test_markup_numbers_and_unicode(self):
        validate("A {x} 12%\n[y]", "B {x} 12%\n[y]")
        for value in [
            "B 12%\n[y]",
            "B {x} 11%\n[y]",
            "B {x} 12%[y]",
            "e\u0301 {x} 12%\n[y]",
        ]:
            with self.assertRaises(ValueError):
                validate("A {x} 12%\n[y]", value)

    def test_unknown_key(self):
        with self.assertRaises(ValueError):
            pool(fixture([("x", "a")]), fixture([("y", "a")]))

    def test_surrogate_pair_and_reference_counts(self):
        raw = fixture([("one", "test")])
        translated = resource(pool(raw, raw), ["á 📘"])
        self.assertEqual(parse(translated)[2], [("á 📘", 1)])

    def test_invalid_text(self):
        for text in ["", " ", chr(0), chr(0xFFFD), chr(0xFEFF)]:
            with self.assertRaises(ValueError):
                validate("sample", text)

    def test_reject_unknown_version(self):
        with self.assertRaises(ValueError):
            parse(bytes(17))
