"""One page over all the books: how each looks and what each section says. Usage: python books_index.py
Writes Memory/Books/INDEX.md from the books themselves (build_book.py runs it after every build), so never edit that file by hand.
Use it to connect a new book to earlier ones, and to keep its design different from theirs."""
import re, sys
from pathlib import Path

VAULT = Path(__file__).resolve().parents[2]
BOOKS = (VAULT if (VAULT / "Memory").is_dir() else Path.cwd()) / "Memory/Books"


def first(pattern, text):
    m = re.search(pattern, text, re.M | re.S)
    return " ".join(m[1].split()) if m else ""


def short(text, n):
    text = re.sub(r"<[^>]+>|\*\*|\[\[|\]\]", "", text)
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + "…"


def read(p):
    return p.read_text(encoding="utf-8") if p.exists() else ""


out = ["# All books", "", "Written by `books_index.py` after each build. Do not edit by hand.", ""]
for book in sorted(p for p in BOOKS.iterdir() if (p / "summary.md").exists()):
    head, brief = read(book / "summary.md")[:600], read(book / "design/brief.md")
    code = read(book / "design/design.py") + read(book / "design/style.css")
    # New briefs have a **Look:** line; the first three books name their lead idea in other ways.
    look = first(r"^\*\*Look:\*\*(.*?)\n\n", brief) or first(r"\*\*(Metaphor: .*?)\n\n", brief) or first(r"(?:^\d\. )?\*\*([^*\n]+\(lead\).*?)(?:\n\n|\n\d\. )", brief)
    fonts = sorted(set(re.findall(r"family=([A-Za-z+]+)", code)))
    colours = list(dict.fromkeys(c.upper() for c in re.findall(r"#[0-9A-Fa-f]{6}\b", read(book / "design/style.css"))))[:7]
    out += [f"## {first(r'^title: (.*?)$', head)} ({first(r'^author: (.*?)$', head)})", "", f"Folder: `{book.name}`", "",
            f"- **Look:** {short(look, 260) or 'not written in brief.md'}",
            f"- **Fonts:** {', '.join(f.replace('+', ' ') for f in fonts)}. **Colours:** {' '.join(colours)}", ""]
    for f in sorted((book / "chapters").glob("*.md")):
        t = read(f)
        idea = re.sub(r"(?m)^> ?", "", (re.search(r"(?m)^> \[!tip\].*\n((?:>.*\n?)*)", t) or ["", ""])[1])
        name = re.sub(r"\s*<span.*", "", first(r"^## (.*?)$", t))
        if idea:
            out.append(f"- [{f.stem}. {name}]({book.name}/chapters/{f.name}): {short(' '.join(idea.split()), 170)}")
    out.append("")
(BOOKS / "INDEX.md").write_text("\n".join(out), encoding="utf-8")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("index of all books:", BOOKS / "INDEX.md")
