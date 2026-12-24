"""Keyword search over the notes (SQLite FTS5, English and Arabic). Usage: python search.py <words>"""
import pathlib, re, sqlite3, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
if not (ROOT / "Memory").is_dir():  # the scripts are in a plugin: search the folder they are run from
    ROOT = pathlib.Path.cwd()
MARKS = re.compile("[\u064b-\u0652\u0640]")

def norm(s):
    return MARKS.sub("", s).translate(str.maketrans("أإآىة", "اااية"))

def search(query, limit=8):
    db = sqlite3.connect(":memory:")
    db.execute("create virtual table n using fts5(path unindexed, line unindexed, body, tokenize='porter unicode61 remove_diacritics 2')")
    for p in (ROOT / "Memory").rglob("*.md"):
        line = 1
        for chunk in re.split(r"\n(?=#)", p.read_text(encoding="utf-8", errors="replace")):
            db.execute("insert into n values(?,?,?)", (p.relative_to(ROOT).as_posix(), line, norm(chunk)))
            line += chunk.count("\n") + 1
    words = re.findall(r"\w+", norm(query))
    if not words:
        return []
    q = " OR ".join(f'"{w}"' for w in words)
    return db.execute("select path,line,snippet(n,2,'[',']','...',20) from n where n match ? order by rank limit ?", (q, limit)).fetchall()

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for path, line, text in search(" ".join(sys.argv[1:])) or [("no match", 0, "")]:
        print(f"{path}:{line}  {' '.join(text.split())}")
