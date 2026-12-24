"""Design gate for one book. Usage: python check_design.py <book-folder>
Exit 1 = do not ship. Also writes screenshots to <book>/design/qa/ for the visual critique:
drawings-N.png (all drawings, 12 to a picture), chapter-NN.png, and the top of each page on a PC and a phone."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
book = Path(sys.argv[1]).resolve()
fail, warn = [], []

brief = book / "design/brief.md"
if not brief.exists():
    fail.append("design/brief.md is missing")
elif "## Skills run" not in brief.read_text(encoding="utf-8"):
    warn.append("brief.md has no '## Skills run' section (templates/design-stack.md)")

def look(folder):
    src = "".join(p.read_text(encoding="utf-8") for p in (folder / "design").glob("*") if p.suffix in (".py", ".css"))
    return set(re.findall(r"family=([A-Za-z+]+)", src)), {h.lower() for h in re.findall(r"#[0-9A-Fa-f]{6}\b", src)}

fonts, colours = look(book)
if not fonts or len(colours - {"#ffffff", "#000000"}) < 3:
    fail.append("no look of its own yet: set the fonts and colours from brief.md in design.py, figures.py and style.css")
for other in book.parent.iterdir():
    if other != book and (other / "design").is_dir():
        f, c = look(other)
        if fonts and fonts == f:
            fail.append(f"same fonts as {other.name}")
        if len(colours & c - {"#ffffff", "#000000"}) >= 4:
            fail.append(f"palette repeats {other.name}")

JS = """() => {
  const small = new Set(), out = [];
  for (const e of document.querySelectorAll('body *:not(svg *)')) {
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (own && e.offsetParent && parseFloat(getComputedStyle(e).fontSize) < 13.3)
      small.add(e.tagName.toLowerCase() + '.' + e.className);
  }
  for (const s of document.querySelectorAll('svg')) {
    const b = s.getBoundingClientRect();
    for (const t of s.querySelectorAll('text')) {
      const r = t.getBoundingClientRect();
      if (r.width && (r.left < b.left - 2 || r.right > b.right + 2 || r.top < b.top - 2 || r.bottom > b.bottom + 2))
        out.push(t.textContent.trim().slice(0, 30));
    }
  }
  return {small: [...small].slice(0, 8), out: out.slice(0, 8),
          wide: document.documentElement.scrollWidth - innerWidth};
}"""

# In one drawing: words that touch each other, and lines that run through words (not lines hidden behind a filled shape).
LABELS = """f => {
  const s = f.querySelector('svg'), hits = new Set(); if (!s) return [];
  f.scrollIntoView({block: 'center', behavior: 'instant'});
  const T = [...s.querySelectorAll('text')].filter(t => t.textContent.trim()).map(t => {
    const r = t.getBoundingClientRect(), k = r.height * .28, m = Math.min(3, r.width * .05);
    return {s: t.textContent.trim().slice(0, 28), l: r.left + m, r: r.right - m, t: r.top + k, b: r.bottom - k}; });
  T.forEach((a, i) => T.slice(i + 1).forEach(b => {
    if (Math.min(a.r, b.r) - Math.max(a.l, b.l) > 3 && Math.min(a.b, b.b) - Math.max(a.t, b.t) > 2) hits.add(`"${a.s}" overlaps "${b.s}"`); }));
  for (const g of s.querySelectorAll('path,line,polyline,polygon,circle,ellipse,rect')) {
    if (getComputedStyle(g).stroke === 'none' || g.closest('defs,clipPath,mask,pattern,marker,.through')) continue;
    const M = g.getScreenCTM();
    for (let d = 0, n = g.getTotalLength(); d <= n; d += 4) {
      const p = g.getPointAtLength(d).matrixTransform(M), t = T.find(t => p.x > t.l && p.x < t.r && p.y > t.t && p.y < t.b);
      if (t && document.elementsFromPoint(p.x, p.y).find(e => e !== s && s.contains(e) && !e.closest('text')) === g) hits.add(`line through "${t.s}"`);
    }
  }
  return [...hits]; }"""

# On a phone: drawings with words too small to read, or that must be pushed sideways.
PHONE = """() => { const small = [], wide = [];
  document.querySelectorAll('figure').forEach((f, i) => { const s = f.querySelector('svg'); if (!s) return;
    const k = s.getScreenCTM().a, z = Math.min(...[...s.querySelectorAll('text')].map(t => k * parseFloat(getComputedStyle(t).fontSize)));
    if (z < 11) small.push(i + ' (' + z.toFixed(0) + 'px)'); if (f.scrollWidth > f.clientWidth + 2) wide.push(i); });
  return {small, wide} }"""

def drawings(files):
    """All drawings on a few pictures, so they can be judged without opening each one."""
    from PIL import Image, ImageDraw
    for old in qa.glob("drawings-*.png"):
        old.unlink()
    for k in range(0, len(files), 12):
        sheet = Image.new("RGB", (840 * 3, 520 * -(-len(files[k:k + 12]) // 3)), "white")
        for j, f in enumerate(files[k:k + 12]):
            im = Image.open(f).convert("RGB")
            im.thumbnail((828, 490))
            sheet.paste(im, (j % 3 * 840 + 6, j // 3 * 520 + 26))
            ImageDraw.Draw(sheet).text((j % 3 * 840 + 6, j // 3 * 520 + 4), f.stem, fill="red", font_size=16)
        sheet.save(qa / f"drawings-{k // 12 + 1}.png")

qa = book / "design/qa"
qa.mkdir(parents=True, exist_ok=True)

# The right-to-left check and impeccable's scanner (line length and other defects the browser pass cannot see) only read
# the finished pages: they run beside the browser pass, and their results are collected after it.
HERE = Path(__file__).resolve()  # in the vault, or in a plugin that carries arabic-ready beside summarize-book
RTL = next((p for p in (HERE.parents[1] / "skills/arabic-ready/scripts/rtl_check.py", HERE.parents[2] / "arabic-ready/scripts/rtl_check.py") if p.exists()), HERE.parents[1] / "skills/arabic-ready/scripts/rtl_check.py")
IMP = Path.home() / ".claude/skills/impeccable/scripts" / ("impeccable.cmd" if os.name == "nt" else "impeccable")
def rtl():
    return subprocess.run([sys.executable, str(RTL), str(book / "summary.html"), str(book / "worksheet.html")], capture_output=True,
                          encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
def scan(name):
    return subprocess.run([str(IMP), "detect", "--json", (book / f"{name}.html").as_uri()], capture_output=True,
                          encoding="utf-8", timeout=180, env={**os.environ, "IMPECCABLE_NO_UPDATE_CHECK": "1"})
beside = ThreadPoolExecutor(3)
arabic = 'lang="ar"' in (book / "summary.html").read_text(encoding="utf-8")[:120]
rtl_run = beside.submit(rtl) if arabic else None
scans = {n: beside.submit(scan, n) for n in ("summary", "worksheet")} if IMP.exists() else {}

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    for name in ("summary", "worksheet"):
        for width, label in ((1280, "desktop"), (390, "mobile")):
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.goto((book / f"{name}.html").as_uri(), wait_until="networkidle")
            page.evaluate("() => document.fonts.ready")
            r = page.evaluate(JS)
            where = f"{name} {label}"
            if r["wide"] > 1:
                fail.append(f"{where}: page scrolls sideways by {r['wide']}px")
            if r["small"]:
                fail.append(f"{where}: text under 10pt in {r['small']}")
            if r["out"]:
                fail.append(f"{where}: diagram text outside its drawing: {r['out']}")
            page.screenshot(path=qa / f"{name}-{label}-top.png")
            if label == "mobile":
                r = page.evaluate(PHONE)
                if r["small"]:
                    fail.append(f"{where}: words under 11px in drawings {', '.join(r['small'])}")
                if r["wide"]:
                    warn.append(f"{where}: {len(r['wide'])} drawings must be pushed sideways to be seen: {r['wide']}")
                for w, to in ((360, fail), (320, warn)):  # common narrow Android phones, and the narrowest one
                    page.set_viewport_size({"width": w, "height": 700})
                    over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if over > 1:
                        to.append(f"{name}: page scrolls sideways by {over}px on a {w}px phone (a long line that does not wrap?)")
            if name == "summary" and label == "desktop":
                for old in qa.glob("figure-*.png"):
                    old.unlink()
                for i, fig in enumerate(page.locator("figure").all()):
                    fig.screenshot(path=qa / f"figure-{i:02}.png")
                    hits = fig.evaluate(LABELS)
                    if hits:
                        fail.append(f'drawing {i:02}: {"; ".join(hits)}' + (' (on purpose? give the line class="through")' if "line" in str(hits) else ""))
                drawings(sorted(qa.glob("figure-*.png")))
                for i, ch in enumerate(page.locator("article").all()[:3]):
                    ch.scroll_into_view_if_needed()
                    page.screenshot(path=qa / f"chapter-{i:02}.png")
            page.close()
    browser.close()

if arabic:
    run = rtl_run.result()
    if run.returncode == 1:
        fail.append("right-to-left problems:\n" + run.stdout.strip())

if not scans:
    warn.append("impeccable is not installed: browser scan skipped")
for name, job in scans.items():
    try:
        run = job.result()
        if run.returncode not in (0, 2):
            raise ValueError(f"exit {run.returncode}")
        found = {}
        for i in json.loads(run.stdout):
            if i["severity"] != "advisory":
                found.setdefault(i["antipattern"], []).append(f'{i.get("selector")}: {i.get("snippet")}')
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        warn.append(f"{name}: impeccable scan did not run ({e})")
        continue
    for rule, hits in found.items():
        fail.append(f"{name}: {rule} x{len(hits)}, first at {hits[0]}")

for w in warn:
    print("WARN", w)
for f in fail:
    print("FAIL", f)
print("design gate:", "failed" if fail else "passed", "| screenshots in", qa)
sys.exit(1 if fail else 0)
