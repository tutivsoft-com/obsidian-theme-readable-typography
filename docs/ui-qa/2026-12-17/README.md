# Offline rendering checks, 17 December 2026

Both the root theme (3.6.2) and the next source (3.6.3) passed in light and dark modes at 760 x 480 and 390 x 600. Screenshots show 3.6.3.

The [fixture](../../../tests/render_theme.py) runs in offline headless Chromium. It reads app.css from a local Obsidian 1.15.1 archive and adds synthetic HTML, layout rules and the theme. The narrow view uses the is-mobile class. Transitions are disabled to compare final colors. The editor uses an editable element in place of CodeMirror.

With Python, Playwright Chromium and Pillow installed, run from the repository root.

```text
python -B tests/render_theme.py PATH_TO_OBSIDIAN_ASAR
```

An optional second argument names the screenshot output directory. Use a fresh folder to keep this record intact.

Checks cover keyboard focus, local fragment navigation, underlines, list marker color, heading variables, enlarged text, editor padding and width, typing, selection and undo. Yellow, navy and red accents were applied and the default restored. Links and primary buttons matched after each change. The required search field rejected empty input, accepted text and cleared on Escape. Each captured state passed the horizontal overflow check.

Native Obsidian navigation, settings persistence, touch input and device font rendering were outside this run. The [earlier Windows checks](../2026-11-24/README.md) used the desktop app.

| Sample | Desktop | Mobile layout |
| --- | --- | --- |
| Reading | [View](desktop/01-reading.webp) | [View](mobile/01-reading.webp) |
| Large | [View](desktop/02-large.webp) | [View](mobile/02-large.webp) |
| Scripts | [View](desktop/03-scripts.webp) | [View](mobile/03-scripts.webp) |
| Headings | [View](desktop/04-headings.webp) | [View](mobile/04-headings.webp) |
| Source | [View](desktop/05-source.webp) | [View](mobile/05-source.webp) |
| Preview | [View](desktop/06-preview.webp) | [View](mobile/06-preview.webp) |
| Accent | [View](desktop/07-accent.webp) | [View](mobile/07-accent.webp) |
| Menu | [View](desktop/08-menu.webp) | [View](mobile/08-menu.webp) |
| Modal | [View](desktop/09-modal.webp) | [View](mobile/09-modal.webp) |
| Search | [View](desktop/10-search.webp) | [View](mobile/10-search.webp) |
