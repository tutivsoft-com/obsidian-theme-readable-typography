"""Offline theme checks. Pass the installed Obsidian archive and an optional evidence folder."""
import io
import json
import struct
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def app_css(path):
    # Read only the packaged stylesheet. Never start the app or open a vault.
    with open(path, "rb") as archive:
        _, size, _, length = struct.unpack("<IIII", archive.read(16))
        css = json.loads(archive.read(length))["files"]["app.css"]
        archive.seek(8 + size + int(css["offset"]))
        return archive.read(css["size"]).decode()


NOTE = """
<h2>Field journal</h2>
<p>At first light the tide left a narrow line of shells along the shore.
We followed the <a href="#map" class="internal-link">coastal path</a> back to camp.</p>
<ul><li>North beach<ul><li>Sketch the tide pools</li></ul></li>
<li>Check the <a class="external-link" href="#weather">forecast</a></li></ul>
<p><mark>Low tide</mark> at 06:15</p>
"""
LAYOUT = """
body {font-family:Arial,sans-serif; background:var(--background-primary);
      color:var(--text-normal); overflow:auto}
nav {display:flex; gap:8px; padding:12px; background:var(--background-secondary)}
main {margin:16px auto; padding:0 18px; max-width:var(--file-line-width);
      font-size:var(--font-text-size); line-height:var(--line-height-normal)}
/* Stand in for the editor layout normally supplied by CodeMirror. */
main .markdown-source-view.mod-cm6 .cm-contentContainer,
main .markdown-source-view.mod-cm6 .cm-contentContainer > .cm-content {
    width:100%; max-width:100%; white-space:pre-wrap; min-height:160px;
}
* {transition:none !important; animation:none !important}
.menu, .modal {position:static; transform:none; width:fit-content; max-width:100%}
"""


def check(page, mobile, theme, output):
    page.set_viewport_size({"width": 390 if mobile else 760, "height": 600 if mobile else 480})
    page.set_content('<nav><button>Journal</button><button>Map</button></nav>'
                     '<main class="workspace-leaf-content"><article></article></main>')
    page.add_style_tag(content=base)
    page.add_style_tag(content=theme)
    page.add_style_tag(content=LAYOUT)
    article = page.locator("article")

    def show(mode, html, classes="markdown-rendered"):
        page.evaluate("""([mode, html, classes, mobile]) => {
            document.body.className = 'theme-' + mode + (mobile ? ' is-mobile' : '');
            const article = document.querySelector('article');
            article.className = classes;
            article.innerHTML = html;
            document.body.scrollTop = 0;
        }""", [mode, html, classes, mobile])

    def capture(name):
        assert page.evaluate("document.body.scrollWidth <= innerWidth"), name
        if output:
            path = output / ("mobile" if mobile else "desktop")
            path.mkdir(parents=True, exist_ok=True)
            Image.open(io.BytesIO(page.screenshot())).save(path / (name + ".webp"), quality=85)

    def style(selector, prop):
        return page.locator(selector).first.evaluate(
            "(el, prop) => getComputedStyle(el).getPropertyValue(prop).trim()", prop)

    def focus(selector):
        page.keyboard.press("Tab")
        assert page.locator(selector).first.evaluate("el => el.matches(':focus-visible')")
        assert style(selector, "outline-width") == "2px"

    for mode in ("dark", "light"):
        show(mode, NOTE)
        assert style("body", "--file-line-width") == "65ch"
        assert style("a", "text-decoration-line") == "underline"
        assert style("body", "--list-marker-color") == style("body", "--text-muted")
        page.locator("nav button").last.focus()
        focus("a")
        if mode == "dark":
            capture("01-reading")
        page.keyboard.press("Enter")
        assert page.evaluate("location.hash") == "#map"
        page.locator(".external-link").click()
        assert page.evaluate("location.hash") == "#weather"
        page.evaluate("document.body.style.setProperty('--font-text-size','22px')")
        assert style("article", "font-size") == "22px"
        if mode == "light":
            capture("02-large")
        page.evaluate("document.body.style.setProperty('--font-text-size','16px')")
        show(mode, "<h2>Place names</h2><p>Island &middot; Νησί &middot; جزيرة</p>"
             "<blockquote>Île de la lune</blockquote><pre><code>depth = 4.2</code></pre>")
        if mode == "light":
            capture("03-scripts")
        show(mode, "".join(f"<h{i}>Section {i}</h{i}>" for i in range(1, 7)))
        for i in range(1, 7):
            assert style("article", f"--h{i}-line-height") == "1.25"
        if mode == "dark":
            capture("04-headings")
        for preview in (False, True):
            content = "<strong>Walk log</strong>" if preview else "**Walk log**"
            show(mode, '<div class="cm-contentContainer"><div class="cm-content" '
                 'contenteditable="true">' + content + '\nEast trail</div></div>',
                 "markdown-source-view mod-cm6" + (" is-live-preview" if preview else ""))
            editor = page.locator(".cm-content")
            page.locator("nav button").last.focus()
            focus(".cm-content")
            assert style(".cm-content", "padding-left") == "8px"
            assert style("article", "--h1-line-height") == "1.25"
            assert editor.bounding_box()["width"] >= 300
            original = editor.inner_text()
            page.keyboard.press("Control+End")
            page.keyboard.type(" at noon")
            assert editor.inner_text().endswith(" at noon")
            page.keyboard.press("Control+Shift+ArrowLeft")
            if mode == "light":
                capture("06-preview" if preview else "05-source")
            page.keyboard.press("Control+z")
            assert editor.inner_text() == original
        show(mode, '<h2>Accent sample</h2><a href="#map">Trail map</a> '
             '<button class="mod-cta">Open</button>')
        default = style("a", "color")
        for color in ("#ffff00", "#000080", "#c83838"):
            page.evaluate("""color => {
                document.body.style.setProperty('--accent-h','0');
                document.body.style.setProperty('--color-accent',color);
            }""", color)
            assert style("a", "color") != default
            assert style("a", "color") == style(".mod-cta", "background-color")
        if mode == "dark":
            capture("07-accent")
        page.evaluate("""() => ['--accent-h','--color-accent'].forEach(
            key => document.body.style.removeProperty(key))""")
        assert style("a", "color") == default
        for surface in ("menu", "modal"):
            show(mode, f'<div class="{surface}"><button>Copy link</button> '
                 '<button>Close</button></div>', "")
            page.locator("nav button").last.focus()
            focus("article button")
            if mode == "dark":
                capture("08-menu" if surface == "menu" else "09-modal")
            page.keyboard.press("Tab")
            assert page.locator("article button").last.evaluate("el => el.matches(':focus-visible')")
        show(mode, '<h2>Find a note</h2><input type="search" required><p>Field journal</p>')
        field = page.locator("input")
        assert not field.evaluate("el => el.checkValidity()")
        field.fill("Field")
        assert field.evaluate("el => el.checkValidity()")
        if mode == "light":
            capture("10-search")
        field.press("Escape")
        assert field.input_value() == ""


if __name__ == "__main__":
    base = app_css(sys.argv[1])
    with sync_playwright() as runner:
        browser = runner.chromium.launch()
        for folder in (ROOT, ROOT / "next-release"):
            for small in (False, True):
                tab = browser.new_page(offline=True)
                check(tab, small, (folder / "theme.css").read_text(encoding="utf8"),
                      Path(sys.argv[2]) if len(sys.argv) > 2 and folder != ROOT else None)
                tab.close()
                print(folder.name, "mobile" if small else "desktop", "both modes passed")
        browser.close()
