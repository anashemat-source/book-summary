"""Drawings of «...». Place one in a chapter with {{fig:key}}, followed by a sentence on how to read it.
A drawing taken from the book keeps the book's words, with its page in the caption. My own are captioned «رسمة الملخِّص»."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from draw import Pen, around, svg  # noqa: E402,F401

MINE = "رسمة الملخِّص. "
pen = Pen(ink="#000000", line="#000000", face="Tahoma")  # this book's colours and text face
F = {}


def add(key, h, body, caption, w=640):
    F[key] = (svg(w, h, body, caption.replace(MINE, "")), caption)
