"""Build a localization patch from user-supplied, authorized translations."""

import argparse
import json
from pathlib import Path

from src import localization as loc
from src import pak
from src.discovery import locate
from src.output import emit


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--game", type=Path)
    opts = p.add_mutually_exclusive_group(required=True)
    opts.add_argument("--translations", type=Path, help="Private JSON string array")
    opts.add_argument(
        "--template", action="store_true", help="Create local source material in build/"
    )
    p.add_argument(
        "--reference", action="store_true", help="Require exact campaign output"
    )
    args = p.parse_args()
    pak.load(locate(args.game))
    layout = loc.inputs()
    if args.template:
        if args.reference:
            p.error("Use --reference only with --translations")
        emit(
            {
                "source.private.json": json.dumps(
                    layout[2], ensure_ascii=False, indent=2
                ).encode()
            }
        )
        return
    texts = json.loads(args.translations.read_text("utf-8-sig"))
    values = {loc.KEY: loc.resource(layout, texts)}
    loc.check_fonts(texts)
    output = pak.build(values)
    pak.verify(output, values)
    emit({"Thymesia_PTBR_999_P.pak": output}, args.reference)


if __name__ == "__main__":
    main()
