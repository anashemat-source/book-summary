"""Page design of «...»: the lead idea in one line.
Starter from templates/design-kit. mechanics.css and script.js work as they are; the rest gets this book's own look."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from figures import F  # noqa: E402,F401

# One display face with character and one text face that stays readable for 40 pages, both with full Arabic.
# '<link href="https://fonts.googleapis.com/css2?family=Display+Face&family=Text+Face:wght@400;700&display=swap" rel="stylesheet">'
# The build stores them inside the HTML, so it looks right on a phone without internet.
FONTS = ""
CSS = "\n".join((HERE / f).read_text(encoding="utf-8") for f in ("mechanics.css", "style.css"))
SCRIPT = SHEET_SCRIPT = f"<script>{(HERE / 'script.js').read_text(encoding='utf-8')}</script>\n"


def cover(title, author):
    """Rich on screen, light on paper. With the title hidden it must still show what the book is about."""
    return f'<header class="cover"><div><h1>{title}</h1><p class="by">{author}</p></div></header>'


def intro():
    """What the book is, in two or three sentences, and how to use this summary."""
    return '<section class="lead"><p>...</p><a id="resume" class="screen" href="#toc" hidden></a></section>'


def contents(chs):
    """chs = [(number, name, page numbers as html)]. The build adds the line that explains the two page numbers after </h2>."""
    rows = "".join(f'<li><a href="#ch{n}"><span class="tt">{name}</span><span class="pg">{pg}</span></a></li>' for n, name, pg in chs)
    return f'<nav class="toc" id="toc" aria-label="المحتويات"><h2>المحتويات</h2><ol>{rows}</ol></nav>'


def opener(n, name, pg, law):
    """Top of a section. It should show the book's subject and change as the book moves on."""
    if not law:
        return f'<header class="plain"><h2>{name}</h2><span class="pg">{pg}</span></header>'
    return (f'<header class="open"><div class="in"><h2>{name}</h2><span class="pg">{pg}</span>'
            f'<div class="law">{law}</div></div></header>')


def ending():
    return '<footer class="end"><p>...</p></footer><a class="totoc" href="#toc">المحتويات</a>'
