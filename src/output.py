import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def emit(outputs, reference=False):
    """Write only local build artifacts."""
    target = ROOT / "build"
    if target.resolve() != target:
        raise ValueError("Unexpected build path")
    hashes = {k: hashlib.sha256(v).hexdigest() for k, v in outputs.items()}
    if reference:
        expected = json.loads((ROOT / "tests/reference.json").read_text("utf-8"))
        if hashes != expected:
            raise ValueError(
                "Output differs from the campaign build. Check inputs and configuration."
            )
    target.mkdir(exist_ok=True)
    for name, data in outputs.items():
        dest = target / name
        if dest.resolve().parent != target or dest.is_symlink():
            raise ValueError("Unexpected output path")
        tmp = dest.with_suffix(".tmp")
        with tmp.open("xb") as stream:
            stream.write(data)
        tmp.replace(dest)
        if dest.read_bytes() != data:
            raise OSError(name)
        print(hashes[name], name)
