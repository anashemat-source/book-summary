"""Build summary.md/.html/.pdf, worksheet.html/.pdf and figures/*.svg for one book.
Usage: python build_book.py <book-folder> "<title>" "<author>" <lang> [--sample N]
--sample N builds only the cover, contents, section N and its worksheet into sample.html/.pdf, with no gate and no copy.
Reads <book>/chapters/NN.md and <book>/design/design.py (each book has its own design).
In a chapter: {{fig:key}} places a drawing, %%WORKSHEET%% starts a worksheet (as many as the section needs),
{{write}} leaves empty lines to write an answer on,
and the first [!tip] callout is the law / key idea shown in the chapter opener.
The PDFs are for printing, the HTML for a PC or a phone: it is one file with its fonts inside, so it needs no internet."""
import base64, json, os, re, sys, html, shutil, subprocess, tempfile, importlib.util, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import markdown

book, title, author, lang = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], sys.argv[4]
sample = int(sys.argv[6]) if sys.argv[5:6] == ["--sample"] else None
spec = importlib.util.spec_from_file_location("design", book / "design/design.py")
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
WS = "أوراق العمل" if lang == "ar" else "Worksheets"
BK = "في الكتاب" if lang == "ar" else "In the book"
SUM = "في الملخص" if lang == "ar" else "In this summary"
KEY = (f'<p class="key"><b>الأرقام في الفهرس:</b> الرقم الغامق <span class="sp">5</span> هو رقم الصفحة <b>في الملخص ده</b> (المطبوع أسفل الورقة). '
       f'والرقم المظلَّل <span class="bk">{BK}: ص 7–34</span> هو رقم الصفحة <b>في الكتاب الأصلي نفسه</b>.</p>' if lang == "ar" else
       f'<p class="key"><b>Page numbers:</b> the bold number <span class="sp">5</span> is the page <b>in this summary</b> (printed at the bottom of each sheet). '
       f'The highlighted <span class="bk">{BK}: pp. 7–34</span> is the page number <b>in the original book</b>.</p>')

def fonts():
    """The book's Google fonts stored inside the page (Arabic and Latin letters only). Downloaded once per book."""
    m = re.search(r'href="(https://fonts\.googleapis\.com/[^"]+)"', D.FONTS)
    if not m:
        return D.FONTS
    url, kept = html.unescape(m[1]), book / "design/fonts-inside.css"
    if not (kept.exists() and kept.read_text(encoding="utf-8").startswith(f"/* {url} */")):
        def get(u):  # Google sends the small woff2 files only to a browser it knows
            r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"})
            return urllib.request.urlopen(r, timeout=30).read()
        try:
            faces = [f for name, f in re.findall(r"/\* ([\w-]+) \*/\s*(@font-face \{.*?\})", get(url).decode(), re.S) if name in ("arabic", "latin")]
            links = {u for f in faces for u in re.findall(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", f)}
            with ThreadPoolExecutor(8) as ex:
                data = dict(zip(links, ex.map(get, links)))
        except OSError as e:
            print("WARN fonts not stored inside the HTML, it will need internet:", e)
            return D.FONTS
        css = "\n".join(faces)
        for u, b in data.items():
            css = css.replace(u, "data:font/woff2;base64," + base64.b64encode(b).decode())
        kept.write_text(f"/* {url} */\n{css}", encoding="utf-8")
        print(f"fonts stored inside the HTML: {len(data)} files, {sum(map(len, data.values())) // 1024} KB")
    return f"<style>{kept.read_text(encoding='utf-8')}</style>"

def md(t):
    # Markdown needs a blank line before a list or table.
    t = re.sub(r"(?m)^(?![\s>|]|[*\-] |\d+\. )(.+)\n(?=(?:- |\d+\. |\|))", r"\1\n\n", t)
    h = markdown.markdown(t, extensions=["tables", "sane_lists", "fenced_code"])
    return h.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")

def render(text):
    law = []
    def card(m):
        # Inside a box, a line that starts with a bold label («بينفع ليه:») begins on a line of its own.
        text = re.sub(r"(?m)^(\S.*)\n(?=\*\*)", r"\1  \n", re.sub(r"(?m)^> ?", "", m[3]))
        kind, head, body = m[1], m[2].strip(), md(text)
        if kind == "tip" and not law:
            law.append(body)
            return "\n"
        return f'\n<div class="say {kind}{" warn" if kind in ("warning", "danger") else ""}"><b>{head}</b>{body}</div>\n\n'
    def fig(m):
        svg, cap = D.F[m[1]]
        used.add(m[1])
        return f'\n<figure class="tall">{svg}<figcaption>{cap}</figcaption></figure>\n\n'
    text = re.sub(r"(?m)^> \[!(\w+)\](.*)\n((?:>.*\n?)*)", card, text)
    return md(re.sub(r"\{\{fig:([\w-]+)\}\}", fig, text)), "".join(law)

FONTS = fonts()
def page(body, script=""):
    return (f'<!DOCTYPE html>\n<html lang="{lang}" dir="{"rtl" if lang == "ar" else "ltr"}">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{html.escape(title)}</title>\n{FONTS}\n'
            f'<style>{D.CSS}</style>\n</head>\n<body>\n{body}\n{script}</body>\n</html>\n')

used, parts, sheets_md, chapters, sheets, toc = set(), [], [], [], [], []
files = sorted((book / "chapters").glob("*.md"))
# Session 1 names the drawings in the chapters, session 2 makes them: say clearly what is still missing or misspelled.
wrong = [f"{{{{{x}}}}} in {f.name}" for f in files if sample in (None, int(f.stem)) for x in re.findall(r"\{\{(.*?)\}\}", f.read_text(encoding="utf-8"))
         if x != "write" and not (re.fullmatch(r"fig:[\w-]+", x) and x[4:] in D.F)]
wrong += [f"no '## title' line in {f.name}" for f in files if not re.search(r"(?m)^## \S", f.read_text(encoding="utf-8"))]
if wrong:
    sys.exit("Not built. No such drawing in design/figures.py, or a mistake in the chapter: " + ", ".join(wrong))
for f in files:
    n = int(f.stem)
    main, _, ws = f.read_text(encoding="utf-8").replace("{{write}}", '\n<div class="write"></div>\n').partition("%%WORKSHEET%%")
    main, ws = main.strip(), [w.strip() for w in ws.split("%%WORKSHEET%%") if w.strip()]
    if sample in (None, n):
        parts.append(re.sub(r"\{\{fig:([\w-]+)\}\}", lambda m: f"![{D.F[m[1]][1]}](figures/{m[1]}.svg)", main))
    m = re.search(r"(?m)^## (.+?)\s*(?:<span[^>]*>(.*?)</span>)?\s*$", main)
    name, pg = re.sub(r"^القانون [^:]*:\s*", "", m[1]), m[2] or ""
    toc.append((n, name, pg))
    if sample not in (None, n):
        continue
    inner, law = render(main[:m.start()] + main[m.end():])
    inner = D.body(n, inner) if hasattr(D, "body") else inner  # a book may shape its own pages: stories, rules, lists
    for w in ws:
        sheets_md.append(w)
        s = f'<section class="sheet">{render(w)[0]}</section>'
        sheets.append(s)
        inner += s
    chapters.append(f'<article class="ch" id="ch{n}">{D.opener(n, name, f"{BK}: {pg}" if pg else "", law)}<div class="body">{inner}</div></article>')
def summary_html(sp):
    rows = [(n, name, f'<span class="sp" title="{SUM}">{sp.get(n, "00")}</span>' + (f'<span class="bk">{BK}: {pg}</span>' if pg else "")) for n, name, pg in toc]
    c = re.sub(r"(<nav class=\"toc\".*?</h2>)", lambda m: m[1] + (KEY if any(pg for *_, pg in toc) else ""), D.contents(rows), count=1, flags=re.S)
    return page(f"{D.cover(title, author)}<main>{D.intro()}{c}{''.join(chapters)}</main>{D.ending() if sample is None else ''}", D.SCRIPT)

if sample is None:
    if set(D.F) - used:
        print("unused drawings:", set(D.F) - used)
    (book / "figures").mkdir(exist_ok=True)
    for k, (svg, _) in D.F.items():
        (book / f"figures/{k}.svg").write_text(svg, encoding="utf-8")
    exp = book / "notes/expected.json"
    tags = (json.loads(exp.read_text(encoding="utf-8")) if exp.exists() else {}).get("tags", ["psychology", "therapy"])
    (book / "summary.md").write_text(
        f"---\ntitle: {title}\nauthor: {author}\nlanguage: {lang}\ntags: [{', '.join(['book', *tags])}]\n---\n\n# {title}\n\n"
        + "\n\n".join(parts) + f"\n\n---\n\n## {WS}\n\n" + "\n\n".join(sheets_md) + "\n", encoding="utf-8")
    (book / "summary.html").write_text(summary_html({}), encoding="utf-8")
    (book / "worksheet.html").write_text(page(f'<main class="body solo"><h2 style="font-size:40px;margin:30px 0">{WS}: {html.escape(title)}</h2>{"".join(sheets)}</main>',
                                              getattr(D, "SHEET_SCRIPT", "")), encoding="utf-8")

# PDF through Edge (handles Arabic shaping and the web fonts).
edge = next((e for e in (shutil.which("msedge"), r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if e and Path(e).exists()), None)
if not edge:
    sys.exit("Microsoft Edge was not found: it prints the PDFs.")
def print_pdf(name):
    pdf = book / f"{name}.pdf"
    pdf.unlink(missing_ok=True)
    prof = tempfile.mkdtemp()
    subprocess.run([edge, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--no-pdf-header-footer",
                    "--virtual-time-budget=15000", f"--print-to-pdf={pdf}", (book / f"{name}.html").as_uri()],
                   check=True, capture_output=True, timeout=180)
    # While an Edge update is pending, msedge.exe hands off to the new version and returns at once: wait for the file.
    size = -1
    for _ in range(180):
        time.sleep(1)
        now = pdf.stat().st_size if pdf.exists() else -1
        if now > 0 and now == size:
            break
        size = now
    shutil.rmtree(prof, ignore_errors=True)
    assert pdf.exists(), f"{name}.pdf was not written"

def chapter_pages(name="summary"):
    """Page of each chapter in a PDF, from the named destinations (#chN) Edge writes into the PDF."""
    from pypdf import PdfReader
    r = PdfReader(book / f"{name}.pdf")
    out = {}
    for k, d in (r.trailer["/Root"].get("/Dests") or {}).items():
        m = re.fullmatch(r"/ch(\d+)", k)
        if m:
            out[int(m[1])] = r.get_page_number(d[0].get_object()) + 1
    return out, len(r.pages)

def colour_pdf(name, sp):
    """A second PDF in the screen's full colour, for reading on a screen. Only for a book that has design/colour.css."""
    from playwright.sync_api import sync_playwright
    tmp = book / f"{name}.html"
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        g = b.new_page()
        g.emulate_media(media="screen")
        for _ in range(2):  # the second time with its own page numbers in the contents
            tmp.write_text(summary_html(sp).replace("</head>", f"<style>{(book / 'design/colour.css').read_text(encoding='utf-8')}</style></head>"), encoding="utf-8")
            g.goto(tmp.as_uri())
            g.evaluate("document.fonts.ready")
            g.pdf(path=book / f"{name}.pdf", prefer_css_page_size=True, print_background=True, outline=True, tagged=True)
            got, total = chapter_pages(name)
            if sample is not None or sp == {n: str(x) for n, x in got.items()}:
                break
            sp = {n: str(x) for n, x in got.items()}
        b.close()
    tmp.unlink()
    print(f"{name}.pdf (full colour, for a screen):", total, "pages")
    return got

colour = (book / "design/colour.css").exists()
if sample is not None:
    assert chapters, f"chapters/{sample:02}.md not found"
    (book / "sample.html").write_text(summary_html({n: "–" for n, _, _ in toc}), encoding="utf-8")
    print_pdf("sample")
    if colour:
        colour_pdf("sample-colour", {n: "–" for n, _, _ in toc})
    print(f"sample of section {sample}: sample.html, sample.pdf")
    sys.exit()

with ThreadPoolExecutor(1) as side, ThreadPoolExecutor(2) as ex:
    first = side.submit(colour_pdf, "summary-colour", {n: "00" for n, _, _ in toc}) if colour else None  # beside the others, to save time
    list(ex.map(print_pdf, ("summary", "worksheet")))
    first = first and first.result()
pages, total = chapter_pages()
assert set(pages) >= {n for n, _, _ in toc}, "chapter pages not found in the PDF"
(book / "summary.html").write_text(summary_html({n: str(p) for n, p in pages.items()}), encoding="utf-8")
print_pdf("summary")
check, total = chapter_pages()
assert check == pages, "page numbers moved after adding them: run again"
print("summary pages:", total, {n: pages[n] for n in sorted(pages)})

if colour:
    assert chapter_pages("summary-colour")[0] == first and set(first) >= {n for n, _, _ in toc}, "page numbers of the colour PDF moved: run again"

# Design gate and book check, side by side: a failing book is not copied out.
runs = [subprocess.Popen([sys.executable, str(Path(__file__).with_name(s)), str(book)]) for s in ("check_design.py", "check_book.py")]
if any([r.wait() for r in runs]):
    sys.exit("Fix the failures above and run again.")

# One folder per book in the summaries project.
name = re.sub(r'[<>:"/\\|?*]', "", title).strip(" .")
# Where finished books go: BOOK_OUT (for tests), or the path written in output-folder.txt, or "Finished books". Both beside Memory/.
vault = Path(__file__).resolve().parents[2]
vault = vault if (vault / "Memory").is_dir() else Path.cwd()
place = vault / "output-folder.txt"
out = Path(os.environ.get("BOOK_OUT") or (place.read_text(encoding="utf-8").strip() if place.exists() else vault / "Finished books")) / name
out.mkdir(parents=True, exist_ok=True)
for f in ("summary.md", "summary.html", "summary.pdf", "worksheet.html", "worksheet.pdf"):
    # The reading copies carry the book's title.
    shutil.copy2(book / f, out / (f.replace("summary", name) if f in ("summary.html", "summary.pdf") else f))
if colour:
    shutil.copy2(book / "summary-colour.pdf", out / f"{name} ({'ألوان للشاشة' if lang == 'ar' else 'colour, for a screen'}).pdf")
shutil.copytree(book / "figures", out / "figures", dirs_exist_ok=True)
subprocess.run([sys.executable, str(Path(__file__).with_name("books_index.py"))], check=True)
print(len(chapters), "sections,", len(sheets), "worksheets,", len(D.F), "drawings, PDFs written")
