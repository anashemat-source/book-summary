"""Helpers for the drawings of any book. They hold no colours of their own: figures.py gives them the book's.

Draw 640 wide with words of 22 or more: that fits a phone without pushing sideways, the reading column on a PC, and paper.
A process or a cycle is better tall than wide. check_design.py reports a line that runs through a word, words that touch,
and words too small for a phone. A line that crosses a word out on purpose: extra='class="through"'."""
import math


class Pen:
    def __init__(self, ink, line, face, paper="#FFFFFF", size=22, sw=3):
        self.ink, self.line, self.face, self.paper, self.size, self.sw = ink, line, face, paper, size, sw

    def text(self, x, y, s, size=None, weight=400, fill=None, anchor="middle", lead=1.5):
        """One or more lines ("\\n"). y is the baseline of the first line."""
        z = size or self.size
        return "".join(f'<text x="{x}" y="{y + i * z * lead:.0f}" font-size="{z}" font-weight="{weight}" fill="{fill or self.ink}" '
                       f'text-anchor="{anchor}" direction="rtl" font-family="{self.face},Tahoma,sans-serif">{l}</text>'
                       for i, l in enumerate(s.split("\n")) if l)

    def bold(self, x, y, s, size=None, fill=None, anchor="middle"):
        return self.text(x, y, s, size or self.size + 2, 700, fill, anchor, 1.4)

    def path(self, d, color=None, sw=None, fill="none", extra=""):
        return (f'<path d="{d}" fill="{fill}" stroke="{color or self.line}" stroke-width="{sw or self.sw}" '
                f'stroke-linecap="round" stroke-linejoin="round" {extra}/>')

    def circle(self, x, y, r, fill="none", color=None, sw=None, extra=""):
        return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{color or self.line}" stroke-width="{sw or self.sw}" {extra}/>'

    def rect(self, x, y, w, h, fill="none", color=None, sw=None, extra=""):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{color or self.line}" stroke-width="{sw or self.sw}" {extra}/>'

    def tip(self, x, y, angle, color=None, size=12):
        """Arrow head with its point at x, y. angle: 0 = to the right, 90 = down, 180 = to the left."""
        a, b = ((x + size * math.cos(math.radians(angle + d)), y + size * math.sin(math.radians(angle + d))) for d in (150, -150))
        return self.path(f"M{a[0]:.1f} {a[1]:.1f}L{x} {y}L{b[0]:.1f} {b[1]:.1f}", color)

    def arrow(self, x1, y1, x2, y2, color=None, sw=None):
        return self.path(f"M{x1} {y1}L{x2} {y2}", color, sw) + self.tip(x2, y2, math.degrees(math.atan2(y2 - y1, x2 - x1)), color)


def around(n, cx, cy, r, start=-90, clockwise=False):
    """n points on a circle, for a cycle: from the top, going the way Arabic is read unless clockwise."""
    step = 360 / n * (1 if clockwise else -1)
    return [(cx + r * math.cos(math.radians(start + i * step)), cy + r * math.sin(math.radians(start + i * step))) for i in range(n)]


def svg(w, h, body, label):
    label = label.replace('"', "&quot;")
    return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}">{body}</svg>'
