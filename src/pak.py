"""Uncompressed Steam PAK v11 subset. Open one read-only index per CLI run."""

import hashlib
import io
import struct
from pathlib import Path

if not __debug__:
    raise RuntimeError("Integrity checks require Python without -O.")
files = {}
mount = "../../../"
count = 0
seed = 0
h = io.BytesIO()


class Reader(io.BytesIO):
    """Little-endian reader for the subset of serialized strings used here."""

    def u(self, s="i"):
        return struct.unpack("<" + s, self.read(struct.calcsize("<" + s)))[0]

    def st(self):
        n = self.u()
        return (
            self.read(n).decode("utf8")
            if n >= 0
            else self.read(-2 * n).decode("utf-16le")
        ).rstrip("\0")


def block(f, r):
    f.seek(r.u("q"))
    b = f.read(r.u("q"))
    assert hashlib.sha1(b).digest() == r.read(20)
    return Reader(b)


def load(path):
    """Read directory and encoded offsets. Payloads stay on disk until requested."""
    global pak, mount, count, seed, h, e
    pak = Path(path)
    files.clear()
    with pak.open("rb") as f:
        f.seek(-204, 2)
        assert f.read(8) == struct.pack("<II", 0x5A6F12E1, 11), "Unsupported archive"
        r = block(f, Reader(f.read(36)))
        mount = r.st()
        count = r.u()
        seed = r.u("Q")
        assert r.u()
        h = block(f, r)
        assert r.u()
        d = block(f, r)
        e = Reader(r.read(r.u()))
        for _ in range(d.u()):
            folder = d.st()
            for j in range(d.u()):
                name = d.st()
                files[folder.lstrip("/") + name] = d.u()


def extract(k):
    with pak.open("rb") as f:
        e.seek(files[k])
        flags = e.u("I")
        assert flags in (0x60000000, 0xE0000000)
        f.seek(e.u("I" if flags >> 31 else "Q"))
        n = e.u()
        header = f.read(53)
        b = f.read(n)
        assert hashlib.sha1(b).digest() == header[28:48]
        return b


def pack_le(fmt, *args):
    return struct.pack("<" + fmt, *args)


def i32(v):
    return pack_le("i", v)


def string_bytes(s):
    return i32(len(s) + 1) + s.encode("ascii") + bytes(1)


def digest(b):
    return hashlib.sha1(b).digest()


def path_hash(s):
    x = 14695981039346656037 + seed
    for byte in s.lower().encode("utf-16le"):
        x = ((x ^ byte) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return x


def ref(offset, b):
    return i32(1) + pack_le("qq", offset, len(b)) + digest(b)


def build(entries):
    """Encode sibling files with a deterministic directory and hash index."""
    if not __debug__:
        raise RuntimeError("Use Python sem -O")
    src = {v: k for k, v in struct.iter_unpack("<Qi", h.getvalue()[4 : 4 + 12 * count])}
    data = bytearray()
    encoded = bytearray()
    hashes = i32(len(entries))
    (folder,) = {k.rsplit("/", 1)[0] for k in entries}
    parts = folder.split("/")
    folders = ["/"] + ["/".join(parts[: i + 1]) + "/" for i in range(len(parts))]
    tree = (
        i32(len(folders))
        + b"".join(string_bytes(p) + i32(0) for p in folders[:-1])
        + string_bytes(folders[-1])
        + i32(len(entries))
    )
    for key, b in sorted(entries.items()):
        assert src[files[key]] == path_hash(key)
        tree += string_bytes(key.split("/")[-1]) + i32(len(encoded))
        hashes += pack_le("Qi", path_hash(key), len(encoded))
        encoded += pack_le("III", 0xE0000000, len(data), len(b))
        data += pack_le("qqqI", 0, len(b), len(b), 0) + digest(b) + bytes(5) + b
    hashes += tree
    start = string_bytes(mount) + i32(len(entries)) + pack_le("Q", seed)
    end = i32(len(encoded)) + encoded + i32(0)
    at = len(data) + len(start) + 80 + len(end)
    idx = start + ref(at, hashes) + ref(at + len(hashes), tree) + end
    footer = (
        bytes(17)
        + pack_le("IIqq", 0x5A6F12E1, 11, len(data), len(idx))
        + digest(idx)
        + bytes(160)
    )
    return bytes(data) + idx + hashes + tree + footer


def verify(data, expected):
    """Re-read the produced archive and compare every payload to its source."""
    f = Reader(data)
    f.seek(-221, 2)
    assert f.read(17) == bytes(17) and f.u("I") == 0x5A6F12E1 and f.u() == 11
    root = Reader(f.read(36))
    assert f.read() == bytes(160)
    idx = block(f, root)
    assert idx.st() == "../../../" and idx.u() == len(expected) and idx.u("Q") == seed
    assert idx.u() == 1
    path = block(f, idx)
    assert idx.u() == 1
    dirs = block(f, idx)
    assert f.tell() == len(data) - 221
    n = path.u()
    offsets = {path.u("Q"): path.u() for _ in range(n)}
    assert len(offsets) == n == len(expected) and path.read() == dirs.getvalue()
    encoded = Reader(idx.read(idx.u()))
    assert idx.u() == 0 and not idx.read()
    result = {}
    for _ in range(dirs.u()):
        base = dirs.st()
        for _ in range(dirs.u()):
            k = base + dirs.st()
            off = dirs.u()
            assert k in expected and k not in result and offsets[path_hash(k)] == off
            encoded.seek(off)
            assert encoded.u("I") == 0xE0000000
            f.seek(encoded.u())
            size = encoded.u()
            assert f.u("q") == 0 and f.u("q") == size == f.u("q") and f.u() == 0
            sha = f.read(20)
            assert f.read(5) == bytes(5)
            b = f.read(size)
            assert digest(b) == sha and len(b) == size
            result[k] = b
    assert not dirs.read() and result == expected
    return result
