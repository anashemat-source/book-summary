"""Try print spacings in seconds, before a full build. Usage: python try_print.py <book-folder> "<css>" ["<css>" ...]
Each css is added to the print rules of the built summary.html; all versions are printed side by side.
Shows for each: pages, nearly empty pages, and pages with a stray mark at the foot (a title cut off at the top of the next page).
Nothing in the book is changed: put the version you choose in design/style.css, then build."""
import sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def one(job):
    book, css = job
    import numpy as np
    import pymupdf
    from PIL import Image
    from playwright.sync_api import sync_playwright
    grey = lambda p, dpi: np.asarray(Image.frombytes("RGB", ((x := p.get_pixmap(dpi=dpi)).width, x.height), x.samples).convert("L"))
    with tempfile.TemporaryDirectory() as tmp:
        page, pdf = Path(tmp) / "t.html", Path(tmp) / "t.pdf"
        page.write_text((Path(book) / "summary.html").read_text(encoding="utf-8").replace("</head>", f"<style>@media print{{{css}}}</style></head>", 1), encoding="utf-8")
        with sync_playwright() as p:
            b = p.chromium.launch(channel="msedge")
            g = b.new_page()
            g.goto(page.as_uri())
            g.evaluate("document.fonts.ready.then(() => 1)")
            g.pdf(path=pdf, prefer_css_page_size=True, print_background=True)
            b.close()
        low, marks = [], []
        with pymupdf.open(pdf) as d:
            for i, p in enumerate(d, 1):
                a = grey(p, 40)
                rows = np.where((a[:int(len(a) * .94)] < 200).any(1))[0]
                full = int(100 * rows.max() / len(a)) if len(rows) else 0
                if full < 35:
                    low.append(f"{i} ({full}%)")
                c = grey(p, 100)
                n, dark = len(c), (c[:int(len(c) * .953)] < 150).any(1)
                last = int(np.where(dark)[0].max()) if dark.any() else 0
                if last > n * .94 and not dark[last - int(n * .012):last - int(n * .004)].any():
                    marks.append(i)
            return len(d), low, marks


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    tries = ["", *sys.argv[2:]]
    with ProcessPoolExecutor(min(4, len(tries))) as ex:
        for css, (pages, low, marks) in zip(tries, ex.map(one, [(str(Path(sys.argv[1]).resolve()), c) for c in tries])):
            print(f"{css or 'as it is now'}\n  {pages} pages | nearly empty: {', '.join(low) or 'none'} | stray marks: {marks or 'none'}")
