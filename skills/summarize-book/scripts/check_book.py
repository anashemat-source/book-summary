"""Content, print and use checks for one book. Usage: python check_book.py <book-folder> [content|layout], or <text the user wrote> voice
content: needs only chapters/ and notes/ (run it at the end of the writing session).
layout: needs the built html and pdf files. No mode = both (build_book.py runs it that way).
voice: measures a sample of the user's own writing and prints the «Voice check» line for their writing-style.md.
Exit 1 = something is missing or broken. Page sheets for a look by eye go to design/qa/pages-*.png.

notes/expected.json, started by prepare_book.py and completed while reading the book:
  {"pdf_pages": 270,                      every PDF page must be in notes/coverage.md: | 1-27 | read | |
   "items": {"chapters": {"pattern": "^### (\\\\d+)\\\\. ", "count": 61}},   distinct matches in chapters/*.md
   "extra": [0, 17],                      sections that are not chapters of the book: the checks below skip them
   "parts": ["key idea", ...],            what each section must have (PARTS below), as notes/plan.md decided for this book
   "without": {"worksheet": [3]},         sections that go without a part on purpose; the reason is in notes/plan.md
   "facts_per_section": 3,
   "plan": true,                          notes/plan.md (templates/book-plan-prompt.md) must have a row for every section
   "max_share": 50,                       the summary is at most this % of the book's words (source/*.md)
   "voice": true,                         every section explains in full sentences: measured against «Voice check» in writing-style.md
   "learning": 3,                         at least this many questions per section in notes/learning-test.md
   "learning_points": 2,                  each expected answer has at least this many points, separated by ؛ or ;
   "terms": true,                         every row of "## Terms" in notes/analysis.md must be found in its section
   "review": true,                        the unbiased review and learning test are done (templates/review-prompts.md): needed for the full build
   "topics": true}                        every row of notes/topics.md must be found in its section
notes/topics.md, one row per idea, technique, story and caution of the book (printed page numbers):
  | section | topic | pages | words that prove it is in the text, or: left out: why (a story the idea does not need: left out: story) |
  A topic with several points (a list, a pair, a cause and its effect) has one proof for each, separated by ; and all are looked up.
notes/analysis.md, "## Terms", one row per named technique, term or person (other forms of the name after " / "):
  | section | term | whose | page | left out: why, or empty |
notes/facts.md, one row per detail compared with the page picture while writing:
  | section | detail | page | what the picture says | ok / fixed |
notes/learning-test.md, questions made from the BOOK before the section is written; can the summary alone answer them?
  | section | question | the answer must say | pages | words in our text that answer it | reader: ok, or points 3/3, 2/3: what is missing; then fixed |

Long is fine, half the book is the limit: what counts is that nothing of the book is missing."""
import json, re, sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
book = Path(sys.argv[1]).resolve()
mode = sys.argv[2] if len(sys.argv) > 2 else "all"
fail, warn, info = [], [], []


MARKS = re.compile("[\u064b-\u0652\u0670\u0640]")
PARTS = {"key idea": r"^> \[!tip\]", "map": r"^### (الخريطة|The map)", "in plain words": r"^### (الفكرة ببساطة|In plain words)",
         "how to apply": r"^### (إزاي تطبق|How to use)", "study card": r"^> \[!study\]", "closing summary": r"^> \[!study\]|^### (الخلاصة|Recap)", "recall": r"^> \[!recall\]",
         "recap": r"^### (الخلاصة|Recap)", "worksheet": r"%%WORKSHEET%%[\s\S]*(\{\{write\}\}|\|[ \t]*\|)"}  # lines to write on, or a table with empty cells


def plain(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>|[*`]", "", MARKS.sub("", t))).lower()  # "Closing the door" at the start of a sentence is still "closing the door"


def topics(chapters):
    """Every idea, technique and caution of the book is in its section, and every page of the section has at least one topic."""
    p = book / "notes/topics.md"
    rows = re.findall(r"(?m)^\|\s*(\d+)\s*\|(.+?)\|\s*([\d,\s–-]+?)\s*\|(.+?)\|\s*$", p.read_text(encoding="utf-8") if p.exists() else "")
    out, total, stories = [], 0, 0
    for n, t in chapters:
        mine, body, pages = [r for r in rows if int(r[0]) == n], plain(t), set()
        for _, topic, where, find in mine:
            for a, b in re.findall(r"(\d+)(?:\s*[–-]\s*(\d+))?", where):
                pages |= set(range(int(a), int(b or a) + 1))
            if find.strip().startswith("left out: story"):
                stories += 1
            elif find.strip().startswith("left out"):
                out.append(f"{n:02} {topic.strip()}")
            elif lost := [w.strip() for w in find.split(";") if plain(w).strip() not in body]:
                fail.append(f"section {n:02}: not found in the text: {topic.strip()} («{'; '.join(lost)}»)")
        total += len(mine)
        r = re.search(r"(?m)^## .*?(\d+)(?:\s*[–-]\s*(\d+))?\s*</span>", t)
        src = book / f"source/{n:02}.md"  # a book without page numbers of its own: the pages of our copy
        own = set(range(int(r[1]), int(r[2] or r[1]) + 1)) if r else set(map(int, re.findall(r"(?m)^### (?:ص|p\.) (\d+)", src.read_text(encoding="utf-8")))) if src.exists() else set()
        lost = sorted(own - pages)
        if not mine or lost:
            fail.append(f"section {n:02}: no topic in notes/topics.md for " + (f"pages {', '.join(map(str, lost))}" if mine else "this section"))
    info.append(f"topics: {total} listed, {len(out)} left out, {stories} stories not needed")
    if out:
        warn.append(f"topics left out on purpose, tell the user: {'; '.join(out)}")


def terms(chapters):
    """Every named technique, term or person of the book is in its section, or left out on purpose."""
    p, texts = book / "notes/analysis.md", {n: plain(t) for n, t in chapters}
    part = re.search(r"(?ms)^## Terms[ \t]*$(.*?)(?=^## |\Z)", p.read_text(encoding="utf-8") if p.exists() else "")
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in (part[1] if part else "").splitlines() if re.match(r"\|\s*\d+\s*\|", l)]
    if not rows:
        fail.append('no table "## Terms" in notes/analysis.md: every named technique, term or person of the book')
        return
    out = 0
    for r in rows:
        r += [""] * (5 - len(r))
        if r[4].startswith("left out"):
            out += 1
        elif not any(plain(w).strip() in texts.get(int(r[0]), "") for w in r[1].split(" / ")):
            fail.append(f"section {int(r[0]):02}: a term of the book is not in the text: {r[1]}")
    info.append(f"terms: {len(rows)} listed, {out} left out")


def planned_stories(p):
    """A plan written from memory names stories the book does not have, so each one must be a topic of its section."""
    q, cells = book / "notes/topics.md", lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
    if not p.exists() or not q.exists():
        return
    named = {}
    for n, topic in re.findall(r"(?m)^\|\s*(\d+)\s*\|\s*(.+?)\s*\|", q.read_text(encoding="utf-8")):
        named.setdefault(int(n), []).append(plain(topic))
    col = None
    for l in p.read_text(encoding="utf-8").splitlines():
        c = cells(l) if l.startswith("|") else []
        if "stories needed = why" in c:
            col = c.index("stories needed = why")
        elif col and len(c) > col and c[0].isdigit():
            for s in filter(None, (plain(x) for x in re.split("[;؛]", c[col]))):
                s, _, why = (x.strip() for x in s.partition("="))
                if s in ("none", "مفيش", "…"):
                    continue
                if not why:
                    fail.append(f"section {int(c[0]):02}: the plan does not say why this story is needed: {s}")
                if not any(s in t for t in named.get(int(c[0]), [])):
                    fail.append(f"section {int(c[0]):02}: the plan keeps a story that is not in notes/topics.md: {s}")


def questions(chapters, text):
    for n, t in chapters:
        m = re.search(r"(?m)^> \[!recall\].*\n((?:>.*\n?)*)", t)
        asked = len(re.findall(r"(?m)^> ?\d+\. ", m[1])) if m else 0
        a = re.search(rf"(?m)^\*\*(?:القسم|Section) {n}\.\*\*(.*)", text)
        answered = len(re.findall(r"(?:^|\s)\d+\. ", a[1])) if a else 0
        if asked != answered:
            fail.append(f"section {n:02}: {asked} recall questions, {answered} answers")


def learning(chapters, least, points):
    """The goal itself: someone who has only the summary can answer questions made from the book."""
    p = book / "notes/learning-test.md"
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in (p.read_text(encoding="utf-8") if p.exists() else "").splitlines() if re.match(r"\|\s*\d+\s*\|", l)]
    cold = Counter()
    for n, t in chapters:
        mine, body = [r for r in rows if int(r[0]) == n], plain(t)
        if len(mine) < least:
            fail.append(f"section {n:02}: {len(mine)} questions in notes/learning-test.md, at least {least} needed")
        for r in mine:
            r += [""] * (6 - len(r))
            if not r[4] or plain(r[4]).strip() not in body:
                fail.append(f"section {n:02}: the summary does not answer: {r[1]} («{r[4]}»)")
            if len([x for x in re.split("[؛;]", r[2]) if x.strip()]) < points:
                fail.append(f"section {n:02}: the expected answer needs at least {points} points, separated by ؛: {r[1]}")
            mark = re.match(r"(\d+)\s*/\s*(\d+)", r[5])
            state = ("ok" if mark[1] == mark[2] else "missed") if mark else r[5].split(":")[0].strip() or "not asked yet"
            cold[state] += 1
            if state == "missed":
                fail.append(f"section {n:02}: a cold reader could not answer: {r[1]} ({r[5]})")
    info.append(f"learning test: {len(rows)} questions; cold reader: " + ", ".join(f"{v} {k}" for k, v in cold.items()))
    if cold["not asked yet"]:
        warn.append(f"learning test: {cold['not asked yet']} questions not yet answered by a reader who has not read the book")


def review():
    """Someone other than the writer compared the text with the book, and a reader with only the summary passed an exam on it."""
    d, no = book / "notes/review", warn if mode == "content" else fail  # at the end of the writing session it is not due yet
    lost = [f for f in ("findings.md", "exam-key.md", "answers.md", "exam-marks.md") if not (d / f).exists()]
    if lost:
        no.append(f"unbiased review and learning test not finished, missing in notes/review/: {', '.join(lost)}")
        return
    for l in (d / "findings.md").read_text(encoding="utf-8").splitlines():
        if re.search(r"\|\s*(HIGH|MEDIUM)\s*\|", l) and not re.search(r"\bfixed\b|\bleft:", l):
            no.append(f"review finding still open: {l[:110]}")
    row = re.compile(r"(?m)^\|\s*([A-Z]?\d+)\s*\|[^|]*\|\s*([\d.]+)\s*/\s*(\d+)\s*\|(.*)$")
    exams = sorted(d.glob("exam-marks*.md"), key=lambda p: int((re.search(r"-(\d+)$", p.stem) or [0, 1])[1]))
    for p in exams:
        rows = row.findall(p.read_text(encoding="utf-8"))
        for q, got, of, rest in rows:
            if float(got) * 3 < int(of) * 2 and "fixed" not in rest:
                no.append(f"{p.name}: {q} failed ({got}/{of}) and is not marked fixed")
    got, of = sum(float(r[1]) for r in rows), sum(int(r[2]) for r in rows)
    if not of:
        no.append(f"{exams[-1].name}: no marks found, the table needs | question | marks | total/required | pass | missing |")
    else:
        (info if got >= .9 * of else no).append(f"exam by a reader with only the summary: {got:g}/{of} = {got * 100 / of:.1f}% (goal 90%)")


def share(files, most):
    """Real words, not table bars. Empty worksheets to fill in are not summary; a page that two sections share counts once."""
    words = lambda ts: sum(len(re.findall(r"[^\W_][^\s|]*", plain(t))) for t in ts)
    ours = words(f.read_text(encoding="utf-8").partition("%%WORKSHEET%%")[0] for f in files)
    theirs = words({x.strip() for f in (book / "source").glob("*.md") for x in re.split(r"(?m)^(?=### )", f.read_text(encoding="utf-8"))[1:]})
    if theirs:
        (fail if ours * 100 > theirs * most else info).append(f"length: {ours} words, {ours * 100 / theirs:.0f}% of the book's {theirs} (limit {most}%)")


def measure(t):
    """Of the explaining text: words in the middle sentence, % of sentences of 6 words or fewer, % of the words in lists. Cards, questions, tables, headings and worksheets do not count."""
    t = re.sub(r"(?m)^> \[!(?:study|recall)\].*\n(?:>.*\n?)*", "", t.partition("%%WORKSHEET%%")[0])
    lines = [re.sub(r"^> ?", "", l).strip() for l in t.splitlines()]
    lines = [l for l in lines if l and not re.match(r"#|\||\[!|\{\{", l)]
    lines = [l for l in (re.sub(r"^((?:[-*] |\d+\. )?)\*\*[^*]{1,60}[.:؟?]\*\*\s*", r"\1", l) for l in lines) if l]  # a bold label is not a sentence
    items = [bool(re.match(r"[-*] |\d+\. ", l)) for l in lines]
    said = sorted(len(s.split()) for l in lines for s in re.split(r"(?<=[.؟!?])\s+", re.sub(r"<[^>]+>|\([^()]*\)|^(?:[-*] |\d+\. )", "", plain(l))) if s.split())
    if not said:
        return 0, 100, 0
    return said[len(said) // 2], 100 * sum(x <= 6 for x in said) / len(said), 100 * sum(len(l.split()) for l, i in zip(lines, items) if i) / sum(len(l.split()) for l in lines)


def voice(chapters):
    """Text that explains, not notes: against the line «Voice check» in the user's own Memory/writing-style.md, or else in templates/writing-style.md."""
    p = next((q for q in [book.parents[1] / "writing-style.md"] + [Path(__file__).resolve().parents[i] / "templates/writing-style.md" for i in (1, 2)] if q.exists()), None)
    m = re.search(r"(?m)^Voice check: \D*(\d+)\D+\d+ words or fewer at most (\d+)%\D+(\d+)%", p.read_text(encoding="utf-8")) if p else None
    if not m:
        warn.append("voice not measured: no «Voice check» line in writing-style.md")
        return
    least, short, lists = map(int, m.groups())
    got = [measure(t) for _, t in chapters]
    for (n, _), (mid, few, listed) in zip(chapters, got):
        if mid < least or few > short or listed > lists:
            fail.append(f"section {n:02} reads like notes: middle sentence {mid} words (at least {least}), {few:.0f}% of 6 words or fewer (at most {short}%), {listed:.0f}% of the words in lists (at most {lists}%)")
    info.append(f"voice: middle sentence of a section {sorted(g[0] for g in got)[len(got) // 2]} words, {sum(g[1] for g in got) / len(got):.0f}% of 6 words or fewer")


def coverage(total):
    p = book / "notes/coverage.md"
    rows = re.findall(r"(?m)^\|\s*(\d+)(?:\s*[-–]\s*(\d+))?\s*\|\s*(?:read|unreadable|empty)", p.read_text(encoding="utf-8") if p.exists() else "")
    left = set(range(1, total + 1)) - {i for a, b in rows for i in range(int(a), int(b or a) + 1)}
    if left:
        fail.append(f"{len(left)} PDF pages are not in notes/coverage.md, first: {', '.join(map(str, sorted(left)[:12]))}")
    else:
        info.append(f"coverage: all {total} PDF pages accounted for")


def content():
    files = sorted((book / "chapters").glob("*.md"))
    text = "\n".join(f.read_text(encoding="utf-8") for f in files)
    p = book / "notes/expected.json"
    if not p.exists():
        warn.append("notes/expected.json is missing: content not counted")
        return
    exp = json.loads(p.read_text(encoding="utf-8"))
    for name, it in exp.get("items", {}).items():
        got = len(set(re.findall(it["pattern"], text, re.M)))
        (info if got == it["count"] else fail).append(f"{name}: {got} of {it['count']}")
    extra = exp.get("extra", [0])
    chapters = [(int(f.stem), f.read_text(encoding="utf-8")) for f in files if int(f.stem) not in extra]
    for part in exp.get("parts", []):
        skip = exp.get("without", {}).get(part, [])
        lost = [f"{n:02}" for n, t in chapters if n not in skip and not re.search(PARTS[part], t, re.M)]
        if lost:
            fail.append(f"no {part} in sections: {', '.join(lost)}")
        if skip:
            info.append(f"no {part}, by plan: {', '.join(map(str, skip))}")
    if "recall" in exp.get("parts", []):
        questions(chapters, text)
    if exp.get("pdf_pages"):
        coverage(exp["pdf_pages"])
    if exp.get("topics"):
        topics(chapters)
    if exp.get("terms"):
        terms(chapters)
    if exp.get("learning"):
        learning(chapters, exp["learning"], exp.get("learning_points", 1))
    if exp.get("review"):
        review()
    if exp.get("max_share"):
        share(files, exp["max_share"])
    if exp.get("voice"):
        voice(chapters)
    else:
        warn.append('voice not measured: notes/expected.json has no "voice": true (books made before 2026-12-23)')
    if exp.get("plan"):
        p = book / "notes/plan.md"
        rows = set(re.findall(r"(?m)^\|\s*(\d+)\s*\|", p.read_text(encoding="utf-8") if p.exists() else ""))
        lost = [f"{n:02}" for n, _ in chapters if str(n) not in rows]
        if lost:
            fail.append(f"no row in notes/plan.md for sections: {', '.join(lost)}")
        planned_stories(p)
    need = exp.get("facts_per_section", 3)
    if need:
        p = book / "notes/facts.md"
        rows = Counter(int(n) for n in re.findall(r"(?m)^\|\s*(\d+)\s*\|", p.read_text(encoding="utf-8") if p.exists() else ""))
        low = [f"{n:02}" for n, _ in chapters if rows[n] < need]
        if low:
            fail.append(f"fewer than {need} details checked against the page pictures (notes/facts.md) in sections: {', '.join(low)}")
        else:
            info.append(f"facts checked: {sum(rows.values())}")


JS = """() => {
  const rgb = c => (c.match(/[\\d.]+/g) || [0, 0, 0, 0]).map(Number);
  const lum = m => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 }; return .2126 * f(m[0]) + .7152 * f(m[1]) + .0722 * f(m[2]) };
  // null = a picture or see-through colour lies behind the text: judge that one by eye.
  const back = e => { for (; e; e = e.parentElement) { const s = getComputedStyle(e), m = rgb(s.backgroundColor); if (s.backgroundImage !== 'none') return null; if (m[3] === undefined || m[3] === 1) return m; if (m[3] > 0) return null } return [255, 255, 255] };
  const low = {}, w = document.createTreeWalker(document.body, 4);
  while (w.nextNode()) {
    const e = w.currentNode.parentElement;
    if (!w.currentNode.textContent.trim() || e.closest('svg,script,style') || !e.getClientRects().length) continue;
    const b = back(e), s = getComputedStyle(e); if (!b) continue;
    const x = lum(rgb(s.color)), y = lum(b), r = (Math.max(x, y) + .05) / (Math.min(x, y) + .05), px = parseFloat(s.fontSize);
    if (r < (px >= 24 || (px >= 18.6 && s.fontWeight >= 700) ? 3 : 4.5)) low[e.tagName.toLowerCase() + '.' + e.className] = r.toFixed(1);
  }
  const buttons = [...document.querySelectorAll('button')].filter(e => e.getClientRects().length);
  return { low, unnamed: buttons.filter(e => !(e.innerText.trim() || e.getAttribute('aria-label'))).length,
    small: buttons.filter(e => e.getBoundingClientRect().height < 24).length,
    h1: document.querySelectorAll('h1').length, main: !!document.querySelector('main') };
}"""


def pdfs():
    import numpy as np
    import pymupdf
    from PIL import Image
    qa = book / "design/qa"
    qa.mkdir(parents=True, exist_ok=True)
    for name in ("summary", "worksheet"):
        with pymupdf.open(book / f"{name}.pdf") as d:
            low, thumbs, inky, edge = [], [], [], []
            for i, p in enumerate(d, 1):
                x = p.get_pixmap(dpi=40)
                im = Image.frombytes("RGB", (x.width, x.height), x.samples)
                thumbs.append(im)
                grey = np.asarray(im.convert("L"))
                ink = 100 * (1 - grey.mean() / 255)
                if ink > 35 and not (name == "summary" and i == 1):  # the cover may be in full colour
                    inky.append(f"{i} ({ink:.0f}%)")
                b = 7  # about 4.5 mm: home printers leave it white
                if min(grey[:b].min(), grey[-b:].min(), grey[:, :b].min(), grey[:, -b:].min()) < 225:
                    edge.append(i)
                rows = np.where((grey[:int(im.height * .94)] < 200).any(1))[0]
                full = int(100 * rows.max() / im.height) if len(rows) else 0
                if full < 35:  # only a small box on it: paper wasted at home
                    low.append(f"p. {i} ({full}%)")
            if low:
                warn.append(f"{name}.pdf, nearly empty pages: {', '.join(low)}")
            if inky:
                warn.append(f"{name}.pdf, a lot of ink to print (over 35% of the page): p. {', '.join(inky)}")
            if edge:
                warn.append(f"{name}.pdf, colour runs to the paper's edge, a home printer will cut it: p. {', '.join(map(str, edge))}")
            if name == "worksheet":
                n = (book / "worksheet.html").read_text(encoding="utf-8").count('<section class="sheet"')
                (info if len(d) == n else fail).append(f"worksheets: {n}, printed pages: {len(d)}")
            for old in qa.glob(f"pages-{name}-*.png"):
                old.unlink()
            w, h = thumbs[0].size
            for k in range(0, len(thumbs), 24):
                sheet = Image.new("RGB", (8 * (w + 8), 3 * (h + 8)), (120, 120, 120))
                for j, im in enumerate(thumbs[k:k + 24]):
                    sheet.paste(im, (j % 8 * (w + 8), j // 8 * (h + 8)))
                sheet.save(qa / f"pages-{name}-{k // 24 + 1}.png")


def use():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for name in ("summary", "worksheet"):
            g = b.new_page(viewport={"width": 1280, "height": 900})
            errors, web = [], set()
            g.on("pageerror", lambda e: errors.append(str(e)))
            g.on("request", lambda q: web.add(q.url.split("/")[2]) if q.url.startswith("http") else None)
            g.goto((book / f"{name}.html").as_uri())
            g.wait_for_timeout(600)
            r = g.evaluate(JS)
            if r["low"]:
                fail.append(f"{name}.html, contrast too low: {r['low']}")
            if errors:
                fail.append(f"{name}.html, script errors: {errors}")
            if web:
                warn.append(f"{name}.html needs internet: {', '.join(sorted(web))}")
            if r["unnamed"] or r["small"]:
                fail.append(f"{name}.html, buttons without a name: {r['unnamed']}, under 24px high: {r['small']}")
            if name == "summary" and (r["h1"] != 1 or not r["main"]):
                warn.append(f"summary.html: {r['h1']} h1 headings, main landmark: {r['main']}")
        b.close()


if mode == "voice":
    sample = book.read_text(encoding="utf-8")
    mid, few, listed = measure(sample)
    print(f"{len(sample.split())} words, middle sentence {mid} words, {few:.0f}% of 6 words or fewer, {listed:.0f}% in lists" + ("" if len(sample.split()) >= 300 else " | SHORT: ask for more, at least 300 words"))
    print(f"Voice check: middle sentence at least {max(9, mid - 2)} words; sentences of 6 words or fewer at most {max(20, min(35, round(few) + 5))}%; words in lists at most 35%.")
    sys.exit()
if mode in ("all", "content"):
    content()
if mode in ("all", "layout"):
    pdfs()
    use()
for tag, items in (("ok  ", info), ("WARN", warn), ("FAIL", fail)):
    for i in items:
        print(tag, i)
print("book check:", "failed" if fail else "passed")
sys.exit(bool(fail))
