# Readable Typography

A typography-focused Obsidian theme for comfortable reading and writing.

Source version 3.6.2. Supports light and dark modes. Requires Obsidian 1.15.1 or later.

Adjust the accent color, text font and size in Obsidian Appearance. The theme adjusts custom accent lightness for each mode. Lexend and Atkinson Hyperlegible are optional local fonts.

## Preview

![Dark mode](screenshot.png)

![Light mode](screenshot-light.png)

## Install manually

1. Download `manifest.json` and `theme.css` from the [latest published release](https://github.com/tutivsoft-com/obsidian-theme-readable-typography/releases/latest). To install the source version, take both files from the same checkout.
2. Put both files in `.obsidian/themes/Readable Typography/` in your vault.
3. Open **Settings > Appearance** and select **Readable Typography**. Choose a supported base colour scheme.

## Check the source

With Python 3 and `tinycss2` installed, run `python -B -m unittest discover -s tests -v` from the repository root. The tests check stylesheet declarations, note text and list marker contrast in both modes, and source version consistency.

See the [Windows UI verification and screenshots](docs/ui-qa/2026-11-24/README.md).

See the [November 2026 design plan](PLAN.md). [MIT license](LICENSE).

## Next source version

Source version 3.6.3. Warning fixes and smoke checks use the next source [manifest](next-release/manifest.json) and [stylesheet](next-release/theme.css). The root installation files remain at published version 3.6.2. This next version is not published.
