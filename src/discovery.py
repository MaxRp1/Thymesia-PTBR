"""Locate a local Steam library without account data or Steam APIs."""

import os
import re
from pathlib import Path

RELATIVE = Path("PlagueProject/Content/Paks/PlagueProject-WindowsNoEditor.pak")


def candidates():
    if os.getenv("THYMESIA_DIR"):
        yield Path(os.environ["THYMESIA_DIR"])
        return
    yield Path.cwd()
    if os.name != "nt":
        return
    import winreg

    roots = [Path(os.environ.get("ProgramFiles(x86)", ".")) / "Steam"]
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            roots.insert(0, Path(winreg.QueryValueEx(key, "SteamPath")[0]))
    except OSError:
        pass
    for root in roots:
        yield root / "steamapps/common/Thymesia"
        vdf = root / "steamapps/libraryfolders.vdf"
        if vdf.is_file():
            for path in re.findall(r'"path"\s+"([^"]+)"', vdf.read_text("utf-8-sig")):
                yield Path(path.replace("\\\\", "\\")) / "steamapps/common/Thymesia"


def locate(game=None):
    for root in [Path(game)] if game else candidates():
        path = root / RELATIVE
        if path.is_file():
            return path.resolve()
    raise FileNotFoundError("Set --game to the folder containing PlagueProject.")
