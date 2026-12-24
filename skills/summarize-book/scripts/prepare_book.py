"""Get a book ready for summarizing. Runs on this computer only, nothing is sent out.

1. python prepare_book.py scan <book.pdf|.epub|.html> <slug> [ar|en] [split|swap6]
   An e-book or web page is first printed to Inbox/<slug>/book.pdf. split = every sheet of the scan holds two book pages.
   swap6 = from PDF page 6 on, the pages were scanned two by two in the wrong order (page 3 before page 2).
   Inbox/<slug>/text/    the text of each page: the PDF's own, or read by Tesseract when the page is a scan
   Inbox/<slug>/sheets/  the pages as pictures, four on a sheet in reading order: this is what to read
   Memory/Books/<slug>/notes/  the note files, started
   Stopped half-way? Run it again: finished pages are kept.
2. python prepare_book.py sections <slug> <offset> 0=pdf1-pdf7 1=1-16 2=17-32 ...
   offset = PDF page minus printed page. When it changes inside the book (pictures without a number, a new volume that
   starts again at 1): 4,150:8,500:359 = 4 at first, 8 from PDF page 150 on, 359 from PDF page 500 on. Writes source/NN.md with one heading per page (a searchable copy).
3. python prepare_book.py pages <slug> 45 46 198
   Joins those printed pages into Inbox/<slug>/check-N.jpg, large, to compare facts with. pdf12 = PDF page 12.
4. python prepare_book.py design <slug>
   Copies templates/design-kit/ into the book's design/ folder: the starting point of session 2."""
import hashlib, json, os, re, shutil, subprocess, sys, unicodedata, urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
# The folder that holds Inbox/ and Memory/: the vault around the scripts, or (scripts in a plugin) the folder they are run from.
ROOT = HERE.parents[1] if (HERE.parents[1] / "Memory").is_dir() else Path.cwd()
TESSERACT = shutil.which("tesseract") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
ARABIC = Path.home() / ".cache/book-summary/tessdata"  # ara.traineddata: the installed Tesseract has English only
ARABIC_URL = "https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/9ddc24e750eec0994223a9edc3fcb434a2244f3b/ara.traineddata"
ARABIC_SHA = "ab9d157d8e38ca00e7e39c7d5363a5239e053f5b0dbdb3167dde9d8124335896"


def arabic_data():
    """Fetches Tesseract's Arabic data once (12 MB, Apache 2.0) and keeps it only if it is exactly the known file."""
    to = ARABIC / "ara.traineddata"
    if to.exists():
        return
    print("Fetching the Arabic data for Tesseract, once (12 MB, from github.com/tesseract-ocr/tessdata_best) ...", flush=True)
    try:
        with urllib.request.urlopen(ARABIC_URL, timeout=60) as r:
            got = r.read()
    except OSError as e:
        sys.exit(f"Could not fetch it ({e}). Go online and run this again, or save {ARABIC_URL} as {to}")
    if hashlib.sha256(got).hexdigest() != ARABIC_SHA:
        sys.exit("The fetched Arabic data is not the expected file, so it was not kept. Run this again.")
    ARABIC.mkdir(parents=True, exist_ok=True)
    part = to.with_suffix(".part")
    part.write_bytes(got)
    part.replace(to)
WORKERS = max(1, (os.cpu_count() or 2) // 2)


def folders(slug):
    return ROOT / "Inbox" / slug, ROOT / "Memory/Books" / slug


def info_of(slug, **new):
    """What is known about the book: Inbox/<slug>/book.json."""
    p = folders(slug)[0] / "book.json"
    if not p.exists() and not new:
        sys.exit(f"No {p}. Run 'scan' for this book first.")
    info = {**(json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}), **new}
    if new:
        p.write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    return info


def words(text):
    return len(re.findall(r"[^\W\d_]{2,}", text))


def backwards(text):
    """Some PDFs store Arabic in the order it is drawn: the punctuation then stands before its word, not after it."""
    before = len(re.findall(r"(?:^|\s)[.،؛:؟!]+[^\W\d_]", text))
    return before > len(re.findall(r"[^\W\d_][.،؛:؟!]+(?:\s|$)", text))


def rebuilt(page):
    """Arabic text of a page in reading order, from where each letter stands: exact, where a picture can only be guessed at."""
    found = []

    def word(cs, y, size):
        if not cs:
            return
        t = [c for c in cs]
        if any("\u0621" <= c[0] <= "\u064a" for c in t) and not any(c[0].isdigit() or c[0].isascii() and c[0].isalpha() for c in t):
            t.sort(key=lambda c: -c[2])  # right to left, so a comma stored before its word goes behind it
        elif any(c[0].isdigit() for c in t) and not any(c[0].isalpha() for c in t):
            t.sort(key=lambda c: c[1])  # numbers run left to right, also inside Arabic
        found.append((y, min(c[1] for c in t), max(c[2] for c in t), "".join(c[0] for c in t), size))
    spans = [s for b in page.get_text("rawdict")["blocks"] for l in b.get("lines", []) for s in l["spans"]]
    edges = {}  # per line: where each letter and space begins on its left side
    for c in (c for s in spans for c in s["chars"]):
        if c["bbox"][2] - c["bbox"][0] > .05:
            edges.setdefault(round(c["origin"][1]), []).append(c["bbox"][0])
    margin = max((c["bbox"][2] for s in spans for c in s["chars"]), default=0)
    for s in spans:
        cs, cur, i = [(c["c"], c["bbox"][0], c["bbox"][2]) for c in s["chars"]], [], 0
        while i < len(cs):
            c, x0, x1 = cs[i]
            if c.isspace():
                word(cur, s["bbox"][3], s["size"])
                cur = []
            elif i + 1 < len(cs) and x1 - x0 < .05 and c in "اأإآ" and cs[i + 1][0] == "ل":  # the joined لا, stored the wrong way round
                a, b = cs[i + 1][1:]
                y = round(s["chars"][i]["origin"][1])
                gap = min((e for e in [*edges.get(y, []), margin] if e > b - .3 and e - b > -.3), default=b) - b
                if c == "ا" and .06 * s["size"] < gap < .32 * s["size"]:  # «الا»: the first alef was dropped as a double of the second
                    cur.append(("ا", b, b + gap))
                cur += [("ل", a, b), (c, a, b - .01)]
                i += 1
            else:
                cur.append((c, x0, x1))
            i += 1
        word(cur, s["bbox"][3], s["size"])
    lines = {}
    for y, x0, x1, t, size in found:
        lines.setdefault(next((q for q in lines if abs(q - y) < size * .45), y), []).append((x0, x1, t))
    out = []
    for y in sorted(lines):
        s, last = "", None
        for x0, x1, t in sorted(lines[y], key=lambda w: -w[1]):
            s += ("" if last is None or last - x1 < 1 else " ") + t
            last = x0
        out.append(s)
    return unicodedata.normalize("NFKC", "\n".join(out)).strip()


def picture(pdf, n, height):
    with pymupdf.open(pdf) as d:
        p = d[n - 1]
        z = height / p.rect.height
        x = p.get_pixmap(matrix=pymupdf.Matrix(z, z), colorspace=pymupdf.csGRAY)
        return Image.frombytes("L", (x.width, x.height), x.samples)


def ocr(im, lang, tmp):
    im.save(tmp)
    data = ["--tessdata-dir", str(ARABIC), "-l", "ara"] if lang == "ar" else ["-l", "eng"]
    r = subprocess.run([TESSERACT, str(tmp), "stdout", *data, "--psm", "6"], capture_output=True,
                       encoding="utf-8", errors="replace", env={**os.environ, "OMP_THREAD_LIMIT": "1"})
    tmp.unlink()
    return r.stdout.strip()


def read_page(job):
    """Text of one page, where its ink is, whether it holds a shaded area, and whether it is blank."""
    pdf, n, lang, work = job
    out = work / f"text/{n:03}.txt"
    im = picture(pdf, n, 2800)
    if not out.exists():
        with pymupdf.open(pdf) as d:
            text = unicodedata.normalize("NFKC", d[n - 1].get_text()).strip()
            if lang == "ar" and backwards(text):
                text = rebuilt(d[n - 1])
                if backwards(text):
                    text = ""  # read the picture instead
        if words(text) < 40:  # a scan, perhaps with a website's watermark as its only text
            tmp = work / f"text/{n:03}.png"
            # Dropping everything lighter than dark ink removes watermarks and grey printing dots.
            read = ocr(im.point(lambda v: 255 if v > 120 else v), lang, tmp)
            if words(read) < 40:
                read = max(read, ocr(im, lang, tmp), key=words)
            text = "[ocr]\n" + max(text, read, key=words)
        out.write_text(text, encoding="utf-8")
    small = im.resize((400, 600), Image.BOX)
    box = small.point(lambda v: 255 if v < 130 else 0).getbbox()
    grey = np.asarray(small.filter(ImageFilter.BoxBlur(6)))[40:560, 40:360]
    run = best = 0
    for shaded in ((grey > 90) & (grey < 225)).mean(1) > .55:
        run = run + 1 if shaded else 0
        best = max(best, run)
    text = out.read_text(encoding="utf-8")
    blank = words(text) < 3 and (np.asarray(im) < 110).mean() < .0002  # dust only: one short line of print is about .002
    return n, [box[0] / 400, box[1] / 600, box[2] / 400, box[3] / 600] if box else None, best > 22, words(text), text.startswith("[ocr]"), blank


def join(pdf, pages, cell, rtl, crops, label, out):
    """Pages side by side in reading order, each with its number on top."""
    W, H = cell
    ims = []
    for n in pages:
        im = picture(pdf, n, 2000)
        a, b, c, d = crops.get(n, (0, 0, 1, 1))
        im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
        im.thumbnail((W - 14, H), Image.LANCZOS)
        ims.append(im)
    sheet = Image.new("L", (W * len(pages), max(im.height for im in ims) + 26), 255)
    for k, (n, im) in enumerate(zip(pages, ims)):
        x = W * (len(pages) - 1 - k if rtl else k)
        sheet.paste(im, (x + (W - im.width) // 2, 26))
        ImageDraw.Draw(sheet).text((x + W // 2 - 40, 4), label(n), fill=0, font_size=18)
    sheet.save(out, quality=84)


def reading_sheet(job):
    pdf, pages, rtl, crops, out = job
    join(pdf, pages, (640, 1060), rtl, crops, lambda n: f"PDF {n}", out)


def start_notes(slug, pdf, total, lang):
    notes = folders(slug)[1] / "notes"
    notes.mkdir(parents=True, exist_ok=True)
    first = {
        "progress.md": f"# Progress: {slug}\n\n- Book: {pdf}\n- Stage: 1, reading\n- Done:\n- Next:\n- Open doubts:\n",
        "coverage.md": "# Coverage\n\nOne row for each run of PDF pages, e.g. `| 1-27 | read | |`. The check fails while a page is missing here.\n\n"
                       "| PDF pages | read / unreadable / empty | note |\n|---|---|---|\n",
        "analysis.md": "# Analysis\n\n## Terms\n\nEvery named technique, term or person of the book; other forms of the name after ` / `.\n\n"
                       "| section | term | whose | page | left out: why, or empty |\n|---|---|---|---|---|\n",
        "facts.md": "# Facts compared with the page pictures\n\n| section | detail | page | what the picture says | ok / fixed |\n|---|---|---|---|---|\n",
        "topics.md": "# Topics\n\nEvery idea, technique, story and caution of the book, with its printed pages. The last column is a few words that are in our section's text "
                     "(a topic with several points: one proof for each, separated by `;`), "
                     "or `left out: why`. `check_book.py` looks each one up and fails for a page without a topic.\n\n| section | topic | pages | found by |\n|---|---|---|---|\n",
        "learning-test.md": "# Learning test\n\nQuestions made from the book before a section is written: every concept and skill it teaches. A reader who has only the summary must be able to answer them. Kinds: why, tell apart, a case. The answer is two or more points, separated by `؛`. Last column: points found, `3/3` or `2/3: what is missing`, then `fixed`.\n\n| section | question | the answer must say | pages | words in our text that answer it | cold reader |\n|---|---|---|---|---|---|\n",
        "expected.json": json.dumps({"pdf_pages": total, "items": {}, "extra": [0], "facts_per_section": 3, "topics": True, "plan": True, "learning": 3, "learning_points": 2, "terms": True, "review": True, "max_share": 50, "voice": True, "tags": [], "without": {},
                                     "parts": ["key idea", "map", "closing summary", "recall", "worksheet"]}, indent=1),
    }
    for name, text in first.items():
        if not (notes / name).exists():
            (notes / name).write_text(text, encoding="utf-8")


def to_pdf(src, work):
    """An e-book (.epub) or a saved web page as a PDF, so that every later step works the same. No scripts, no internet."""
    import posixpath, tempfile, zipfile
    from urllib.parse import unquote
    from xml.etree import ElementTree
    from playwright.sync_api import sync_playwright
    out = work / "book.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        files = [src]
        if src.suffix.lower() == ".epub":
            with zipfile.ZipFile(src) as z:
                z.extractall(tmp)
                opf = next(e.get("full-path") for e in ElementTree.fromstring(z.read("META-INF/container.xml")).iter() if e.tag.endswith("rootfile"))
                tree = list(ElementTree.fromstring(z.read(opf)).iter())
            where = {e.get("id"): unquote(e.get("href")) for e in tree if e.tag.endswith("}item")}
            files = [Path(tmp) / posixpath.normpath(posixpath.join(posixpath.dirname(opf), where[e.get("idref")])) for e in tree if e.tag.endswith("}itemref")]
        with sync_playwright() as p, pymupdf.open() as book:
            b = p.chromium.launch(channel="msedge")
            g = b.new_context(java_script_enabled=False, offline=True).new_page()
            for f in files:
                g.goto(f.as_uri())
                with pymupdf.open("pdf", g.pdf(format="A5", margin=dict.fromkeys(("top", "bottom", "left", "right"), "14mm"))) as part:
                    book.insert_pdf(part)
            b.close()
            book.save(out, garbage=4, deflate=True)
    print(f"printed to {out}. Its page numbers are ours, not the book's: in the summary cite chapter names, and use these numbers only in notes/.\n"
          "Arabic: read the sheets. In the text copy the letters of «لا» and «لأ» may have changed places.")
    return out


def halves(src, work, rtl):
    """A scan with two book pages on each sheet, cut into single pages in reading order."""
    out = work / "book.pdf"
    with pymupdf.open(src) as s, pymupdf.open() as d:
        for p in s:
            r = p.rect
            mid = r.width / 2
            sides = [pymupdf.Rect(0, 0, mid, r.height), pymupdf.Rect(mid, 0, r.width, r.height)] if r.width > r.height else [r]
            for clip in reversed(sides) if rtl else sides:
                n = d.new_page(width=clip.width, height=clip.height)
                n.show_pdf_page(n.rect, s, p.number, clip=clip)
        d.save(out, garbage=4, deflate=True)
    return out


def swapped(src, work, first):
    """A scan whose pages come two by two in the wrong order, put right from PDF page `first` on."""
    out = work / "book.pdf"
    with pymupdf.open(src) as d:
        order = list(range(len(d)))
        for i in range(first - 1, len(d) - 1, 2):
            order[i], order[i + 1] = order[i + 1], order[i]
        d.select(order)
        d.save(out, garbage=1)
    return out


def scan(pdf, slug, lang="ar", how=""):
    pdf = Path(pdf).resolve()
    work, book = folders(slug)
    if not pdf.exists():
        sys.exit(f"No such file: {pdf}")
    if pdf.suffix.lower() not in (".pdf", ".epub", ".html", ".htm", ".xhtml"):
        sys.exit(f"Cannot read {pdf.suffix} files. Save the book as PDF first (Word: File, Save as, PDF).")
    work.mkdir(parents=True, exist_ok=True)
    if pdf.suffix.lower() != ".pdf":
        pdf = to_pdf(pdf, work)
    elif how == "split":
        pdf = halves(pdf, work, lang == "ar")
    elif re.fullmatch(r"swap\d+", how):
        pdf = swapped(pdf, work, int(how[4:]))
    elif how:
        sys.exit(f"Not known: {how}. Use split or swap<first PDF page>.")
    with pymupdf.open(pdf) as d:
        total = len(d)
        wide = sum(p.rect.width > 1.2 * p.rect.height for p in d)
    start_notes(slug, pdf, total, lang)
    shutil.rmtree(work / "sheets", ignore_errors=True)
    for f in ("text", "sheets"):
        (work / f).mkdir(parents=True, exist_ok=True)
    info_of(slug, pdf=str(pdf), pages=total, lang=lang)
    if lang == "ar":
        arabic_data()
    with ProcessPoolExecutor(WORKERS) as ex:
        rows = list(ex.map(read_page, [(str(pdf), n, lang, work) for n in range(1, total + 1)]))
        # One crop for all pages, widened for a page whose ink goes beyond it, so nothing is cut off.
        ink = np.array([r[1] for r in rows if r[1]] or [[0, 0, 1, 1]])
        lo, hi = np.quantile(ink[:, :2], .05, axis=0), np.quantile(ink[:, 2:], .95, axis=0)
        crops = {}
        for n, box, *_ in rows:
            a, b, c, e = box or (*lo, *hi)
            crops[n] = (max(0, min(a, lo[0]) - .015), max(0, min(b, lo[1]) - .01), min(1, max(c, hi[0]) + .015), min(1, max(e, hi[1]) + .01))
        info_of(slug, crops={n: [round(float(v), 3) for v in c] for n, c in crops.items()})
        blank = [r[0] for r in rows if r[5]]
        shown = [n for n in range(1, total + 1) if n not in blank]
        groups = [shown[i:i + 4] for i in range(0, len(shown), 4)]
        list(ex.map(reading_sheet, [(str(pdf), g, lang == "ar", {n: crops[n] for n in g}, work / f"sheets/{g[0]:03}.jpg") for g in groups]))
    scans, few, grey = [r[0] for r in rows if r[4]], [r[0] for r in rows if r[3] < 40 and r[0] not in blank], [r[0] for r in rows if r[2]]
    print(f"{total} pages: {total - len(scans)} with usable text of their own, {len(scans)} read from the picture by Tesseract (not corrected)")
    if wide > total / 2:
        print("WARN most pages are wider than high. If each holds two book pages, delete", work, "and run again with 'split' at the end.")
    print("blank, left out of the sheets:", *blank or ["none"])
    print("little text (pictures, title pages, faint print):", *few or ["none"])
    print("shaded box or picture likely, look closely:", *(grey if len(grey) < total * .6 else ["the paper itself is grey, no hint"]) or ["none"])
    print(f"read: {work / 'sheets'} ({len(groups)} sheets, {'right to left' if lang == 'ar' else 'left to right'})")


def offsets(text):
    """'4,150:8' -> a function that gives the printed number of a PDF page (0 or less = before page 1)."""
    steps = sorted((int(a or 0), int(b)) for a, _, b in (("0:" + s if ":" not in s else s).partition(":") for s in str(text).split(",")))
    return lambda i: i - [off for start, off in steps if start <= i][-1]


def page_number(token, info):
    if token.startswith("pdf"):
        return int(token[3:])
    if info.get("offset") is None:
        sys.exit("Run 'sections' first, so that printed page numbers are known, or write pdf12 for PDF page 12.")
    printed = offsets(info["offset"])
    found = [i for i in range(1, info["pages"] + 1) if printed(i) == int(token)]
    if len(found) != 1:
        sys.exit(f"Printed page {token} is " + (f"PDF page {' and '.join(map(str, found))} (several volumes?): write pdf{found[0]}." if found else "not in this book."))
    return found[0]


def sections(slug, offset, *parts):
    work, book = folders(slug)
    info_of(slug)
    info = info_of(slug, offset=offset)
    printed = offsets(offset)
    (book / "source").mkdir(exist_ok=True)
    p, seen = "ص" if info["lang"] == "ar" else "p.", set()
    for part in parts:
        n, _, span = part.partition("=")
        a, _, b = span.partition("-")
        out = ["> Text taken by script and not corrected: for searching only. The page pictures are the authority.", ""]
        for i in range(page_number(a, info), page_number(b or a, info) + 1):
            seen.add(i)
            text = (work / f"text/{i:03}.txt").read_text(encoding="utf-8").removeprefix("[ocr]\n")
            out += [f"### {p} {printed(i)}" if printed(i) > 0 else f"### PDF {i}", "", text or "-", ""]
        (book / f"source/{int(n):02}.md").write_text("\n".join(out), encoding="utf-8")
    left = sorted(set(range(1, info["pages"] + 1)) - seen)
    print(len(parts), "source files. PDF pages in no section:", *left or ["none"])


def pages(slug, *tokens):
    work, _ = folders(slug)
    info = info_of(slug)
    crops = {int(n): c for n, c in info["crops"].items()}
    printed = offsets(info["offset"]) if info.get("offset") is not None else lambda i: 0
    for old in work.glob("check-*.jpg"):
        old.unlink()
    nums = [page_number(t, info) for t in tokens]
    for k in range(0, len(nums), 3):
        out = work / f"check-{k // 3 + 1}.jpg"
        join(info["pdf"], nums[k:k + 3], (850, 1390), info["lang"] == "ar", crops,
             lambda n: f"PDF {n}" + (f" = p. {printed(n)}" if printed(n) > 0 else ""), out)
        print(out)


def design(slug):
    out = folders(slug)[1] / "design"
    out.mkdir(parents=True, exist_ok=True)
    kit = next(p for p in (HERE.parents[1] / "templates/design-kit", HERE.parent / "templates/design-kit") if p.is_dir())
    for f in kit.iterdir():
        if f.is_file() and not (out / f.name).exists():
            shutil.copy2(f, out / f.name)
            if info_of(slug)["lang"] != "ar" and f.suffix == ".py":  # the kit is written in Arabic, from right to left
                t = (out / f.name).read_text(encoding="utf-8")
                for old, new in (("المحتويات", "Contents"), ("رسمة الملخِّص", "Summarizer's drawing"), ('direction="rtl"', 'direction="ltr"'),
                                 ("clockwise=False", "clockwise=True"), ("both with full Arabic", "both easy to read"),
                                 ("going the way Arabic is read unless clockwise", "clockwise unless clockwise=False")):
                    t = t.replace(old, new)
                (out / f.name).write_text(t, encoding="utf-8")
            print("copied", out / f.name)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    commands = {"scan": scan, "sections": sections, "pages": pages, "design": design}
    if len(sys.argv) < 3 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]](*sys.argv[2:])
