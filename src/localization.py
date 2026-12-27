"""Preserve original key hashes, remapping only string pool indices."""

import collections
import hashlib
import re
import unicodedata

from .pak import Reader, extract, files, i32

KEY = "PlagueProject/Content/Localization/Game/en/Game.locres"
EN = "00f41a0b844d110fc567a0ab32c78e6da2b605e12549d7e94d2bca0f0f9effd5"
NATIVE = "66feae8a9daa9bd0976dab9630aad1d32c4f7dc3f943eadf89baa7b2d2aa169b"
MARKUP = r"<[^>]+>|\[[^\]\r\n]+\]|\{[^{}]+\}|\\.|\r\n|\n|\r|%[sdif]"


def validate(source, text):
    if not isinstance(text, str) or not unicodedata.is_normalized("NFC", text):
        raise ValueError("Expected NFC text")
    if re.search(r"[\x00\ufffd\ufeff]", text) or (source.strip() and not text.strip()):
        raise ValueError("Invalid text")
    for rule in (MARKUP, r"\d+%?"):
        if re.findall(rule, source) != re.findall(rule, text):
            raise ValueError("Formatting or numbers changed")


def parse(b):
    a = Reader(b)
    a.seek(16)
    if a.u("B") != 3:
        raise ValueError("Unsupported LocRes version")
    offset = a.u("q")
    total = a.u()
    ns = a.u()
    rows = []

    def hashed():
        a.read(4)
        return a.st()

    for i in range(ns):
        namespace = hashed()
        for j in range(a.u()):
            ident = hashed()
            rows.append([namespace, ident, a.u("I"), a.u()])
    assert a.tell() == offset and total == len(rows)
    strings = [(a.st(), a.u()) for i in range(a.u())]
    assert a.tell() == len(b)
    return b[:offset], rows, strings


def pool(native, english):
    head, rows, values = parse(native)
    _, other, translated = parse(english)
    lookup = {tuple(row[:3]): row[3] for row in other}
    if len(lookup) != len(other) or not set(lookup) <= {tuple(row[:3]) for row in rows}:
        raise ValueError("Unexpected localization keys")
    sources = [s for s, _ in translated]
    extra = {}
    indices = []
    for ns, key, crc, old in rows:
        idx = lookup.get((ns, key, crc))
        if idx is None:
            source = values[old][0]
            if source not in extra:
                extra[source] = len(sources)
                sources.append(source)
            idx = extra[source]
        indices.append(idx)
    counts = collections.Counter(indices)
    assert len(counts) == len(sources) and all(
        counts[i] == n for i, (_, n) in enumerate(translated)
    )
    return head, rows, sources, indices


def inputs():
    en = extract(KEY)
    native = extract(KEY.replace("/en/", "/zh-Hant-TW/"))
    if [hashlib.sha256(b).hexdigest() for b in (en, native)] != [EN, NATIVE]:
        raise ValueError("Unsupported localization release")
    result = pool(native, en)
    keys = {(a, b) for a, b, _, _ in result[1]}
    tables = {}
    for k in files:
        if "StringTables/" in k and k.endswith(".uexp"):
            a = Reader(extract(k))
            a.seek(12)
            ns = a.st()
            tables[ns] = {a.st(): a.st() for _ in range(a.u())}
    assert (
        len(keys) == 1604
        and len(tables) == 21
        and sum(map(len, tables.values())) == 1528
    )
    assert all((ns, k) in keys for ns in tables for k in tables[ns])
    return result


def resource(layout, texts):
    head, rows, sources, indices = layout
    if type(texts) != list or len(texts) != len(sources):
        raise ValueError(f"Expected {len(sources)} translations in a JSON array")
    a = Reader(head)
    a.seek(29)
    out = bytearray(head)
    counts = collections.Counter(indices)
    ids = iter(indices)
    for _ in range(a.u()):
        a.read(4)
        a.st()
        for _ in range(a.u()):
            a.read(4)
            a.st()
            a.read(4)
            pos = a.tell()
            a.read(4)
            out[pos : pos + 4] = i32(next(ids))
    out += i32(len(texts))
    for i, text in enumerate(texts):
        try:
            validate(sources[i], text)
        except ValueError as exc:
            raise ValueError(f"Index {i}: {exc}") from exc
        encoded = (text + "\0").encode("utf-16le")
        out += i32(-len(encoded) // 2) + encoded + i32(counts[i])
    _, check, values = parse(bytes(out))
    assert check == [row[:3] + [idx] for row, idx in zip(rows, indices)]
    assert values == [(t, counts[i]) for i, t in enumerate(texts)]
    return bytes(out)


def glyphs(data):
    import struct

    def u(off):
        return struct.unpack_from(">H", data, off)[0]

    def w(off):
        return struct.unpack_from(">I", data, off)[0]

    base = next(
        w(o + 8) for o in range(12, 12 + 16 * u(4), 16) if data[o : o + 4] == b"cmap"
    )
    q = next(
        base + w(o + 4)
        for o in range(base + 4, base + 4 + 8 * u(base + 2), 8)
        if u(base + w(o + 4)) == 4
    )
    n = u(q + 6) // 2
    for i in range(n):
        end = q + 14 + 2 * i
        start = end + 2 * n + 2
        delta = start + 2 * n
        addr = delta + 2 * n
        for c in range(u(start), u(end) + 1):
            g = u(addr + u(addr) + 2 * (c - u(start))) if u(addr) else c
            if g and (g + u(delta)) % 65536:
                yield chr(c)


def check_fonts(texts):
    required = set("".join(texts)) - set("\r\n")
    for k in files:
        if k.endswith(".ufont") and "Droid" not in k:
            missing = required - set(glyphs(extract(k)))
            if missing:
                raise ValueError(f"Unsupported glyphs: {sorted(missing)}")
