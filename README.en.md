# Thymesia • PT-BR

[Português brasileiro](README.md)

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/) [![Windows](https://img.shields.io/badge/Windows-x64-0078D4)](docs/architecture.md) [![UE](https://img.shields.io/badge/UE-4.27-343434)](docs/architecture.md) [![Tests](https://github.com/MaxRp1/Thymesia-PTBR/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/MaxRp1/Thymesia-PTBR/actions/workflows/test.yml)

Python tools for building and verifying a **Brazilian Portuguese localization of Thymesia** from an installed copy. The goal was to play the campaign in Portuguese while preserving prompts, skill values and layout markup.

> **Source tools only.** The campaign translation, original text and finished PAK are withheld. Supply authorized translations or write your own. Installing the game alone will not translate it.

## Design

A PAK v11 reader joins English and native resource keys. The writer keeps key hashes, remaps the string pool and verifies a separate override package. The inspected release has 1,604 native keys, including 1,585 English keys, and 1,528 records across 21 string tables. The private input contains 1,448 string positions.

## Build and install

Use Windows x64, a legitimate copy of the supported Steam PC build (Unreal Engine 4.27) and Python 3.11+ without `-O`. Only the standard library is required. Run PowerShell at the repository root.

1. Close the game. Run `python build.py --template` to create `build/source.private.json`. Keep this original text private.
2. Create `private` and copy the template to `private/pt-BR.private.json`. Translate each string in place, preserving order, markup, numbers, line endings and NFC normalization. An existing authorized input in this format can be used directly.
3. Run `python build.py --translations private/pt-BR.private.json`. If Steam library discovery fails, add `--game "<game folder>"` or set `THYMESIA_DIR` to the folder containing `PlagueProject`.
4. Check the printed SHA-256. Add `--reference` only for the exact campaign translation. Independent translations will produce different hashes.
5. Copy only `build/Thymesia_PTBR_999_P.pak` to the game's `PlagueProject/Content/Paks/`. Preserve any previous file of that name outside the directory first. The builder never installs files.
6. Launch from Steam and select **English**. The patch uses that language slot. Check accents and button prompts.

## Removal and troubleshooting

Close the game and remove only `Thymesia_PTBR_999_P.pak` from `Paks`. Restore your earlier override if applicable. Leave the original archive untouched.

- A version mismatch requires checking the installation and supported release. Do not bypass hashes.
- For index errors, compare the zero-based entry with the template, including tokens, numbers and line breaks.
- For untranslated or clipped text, check the active language, conflicting mods and text fitting. Glyph coverage does not guarantee that strings fit every UI element.

The scope is Game.locres for the supported build. Text embedded in images, voice acting and unrelated resources are outside this patch.

## Testing and contributing

Run `python -m unittest discover -s tests -v` at the repository root. The CI workflow runs synthetic tests. Integration checks require local inputs and `--reference`. The maintainer reports an approximately 20-hour campaign with both mods and all achievements. That experience does not establish compatibility with every build or controller.

See [architecture](docs/architecture.md), [contributing](CONTRIBUTING.md), [changes](CHANGELOG.md) and [distribution scope](docs/rights.md). Use invented examples in public reports and tests.

## Credits

An independent maintainer project. OpenAI Codex assisted with analysis, programming, translation, review and documentation. The maintainer directed the work and performed gameplay tests. Thymesia was developed by OverBorder Studio and published by Team17. This project is unofficial and has no endorsement from the rights holders. Original code is available under the [MIT license](LICENSE).
