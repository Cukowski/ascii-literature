"""One text cell is one column by one row. A row is twice as tall as a column."""

from functools import lru_cache
from math import ceil, sqrt

import numpy as np


def clamp(x, low=0.0, high=1.0):
    return min(high, max(low, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def step(t, a, b):
    return ease((t - a) / (b - a))


def span(t, a, b, d=0.35):
    return min(step(t, a, a + d), 1 - step(t, b - d, b))


def tween(t, *keys):
    """Interpolate between (time, value) keyframes, holding the endpoints."""
    for (a, v), (b, w) in zip(keys, keys[1:]):
        if t <= b:
            return v + (w - v) * step(t, a, b)
    return keys[-1][1]


@lru_cache(maxsize=256)
def rgb(code):
    return tuple(bytes.fromhex(code.lstrip("#"))) if isinstance(code, str) else code


def mix(a, b, x):
    x = clamp(x)
    return tuple(int(q + (w - q) * x + 0.5) for q, w in zip(rgb(a), rgb(b)))


def ascii_text(s):
    if not s.isascii() or not s.isprintable():
        raise ValueError(f"Printable ASCII required: {s!r}")
    return s


class Grid:
    """A retained frame with separate printable bytes and ink colors."""

    def __init__(self, width=90, height=80, bg="081220"):
        self.w, self.h, self.bg = width, height, rgb(bg)
        self.ch = np.full((height, width), 32, np.uint8)
        self.ink = np.zeros((height, width, 3), np.uint8)
        self.labels = []

    def put(self, x, y, ch, color):
        x, y = round(x), round(y)
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        self.ch[y, x] = ord(ascii_text(ch))
        self.ink[y, x] = rgb(color)

    def text(self, x, y, s, c, transparent=False):
        """Stamp a line, clipping safely at all four edges."""
        x, y = round(x), round(y)
        ascii_text(s)
        left, right = max(0, x), min(self.w, x + len(s))
        if not (left < right and 0 <= y < self.h):
            return
        vals = np.frombuffer(s[left - x : right - x].encode("ascii"), np.uint8)
        if transparent:
            sel = vals != 32
            self.ch[y, left:right][sel] = vals[sel]
            self.ink[y, left:right][sel] = rgb(c)
        else:
            self.ch[y, left:right] = vals
            self.ink[y, left:right] = rgb(c)

    def center(self, x, y, s, c, transparent=False):
        self.text(x - len(s) // 2, y, s, c, transparent)

    def stamp(self, x, y, art, c, solid=False):
        rows = art.strip("\n").splitlines() if isinstance(art, str) else art
        for i, s in enumerate(rows):
            self.text(x, y + i, s, c, not solid)

    def label(self, x, y, text, c, size):
        """Larger ASCII type in grid coordinates. Size is measured at 1080 wide."""
        self.labels.append((x, y, ascii_text(text), rgb(c), size))

    def rect(self, x, y, w, h, pattern=" ", c="000000"):
        if w <= 0 or h <= 0:
            return
        for j in range(max(0, round(y)), min(self.h, round(y + h))):
            self.text(x, j, (pattern * (round(w) // len(pattern) + 1))[: round(w)], c)

    def stroke(self, a, b, c, char=None, width=1):
        x0, y0 = a
        dx = b[0] - x0
        dy = b[1] - y0
        n = max(1, ceil(max(abs(dx), abs(dy))))
        art = char or (
            "-"
            if abs(dx) > abs(dy) * 3
            else "|"
            if abs(dy) > abs(dx) * 1.6
            else "\\"
            if dx * dy > 0
            else "/"
        )
        for k in range(n + 1):
            self.text(x0 + dx * k / n - width // 2, y0 + dy * k / n, art * width, c)

    def path(self, points, c, char=None, width=1):
        for a, b in zip(points, points[1:]):
            self.stroke(a, b, c, char, width)

    def poly(self, points, pattern, c, edge=None):
        """Scan-convert a polygon into rows of printable characters."""
        pts = list(points) + [points[0]]
        for j in range(
            max(0, round(min(y for x, y in pts))), min(self.h, ceil(max(y for x, y in pts)))
        ):
            xs = sorted(
                a + (j - b) * (x - a) / (y - b)
                for (a, b), (x, y) in zip(pts, pts[1:])
                if min(b, y) <= j < max(b, y)
            )
            for a, b in zip(xs[::2], xs[1::2]):
                w = round(b) - round(a) + 1
                offset = j % len(pattern)
                self.text(a, j, (pattern * (2 + w // len(pattern)))[offset : offset + w], c)
        if edge:
            self.path(pts, edge)

    def oval(self, x, y, rx, ry, pattern, c, edge=None):
        for j in range(-ry, ry + 1):
            n = round(rx * sqrt(1 - (j / (ry + 0.28)) ** 2))
            w = n * 2 + 1
            q = j % len(pattern)
            self.text(round(x) - n, y + j, (pattern * (2 + w // len(pattern)))[q : q + w], c)
            if edge:
                self.put(x - n, y + j, "(", edge)
                self.put(x + n, y + j, ")", edge)

    def glow(self, x, y, r, c, a):
        yy, xx = np.ogrid[: self.h, : self.w]
        f = (a * np.maximum(0, 1 - np.hypot((yy - y) * 2, xx - x) / r))[..., None]
        self.ink[:] = self.ink * (1 - f) + np.array(rgb(c)) * f

    def dim(self, v):
        self.ink[:] = self.ink * v + np.array(self.bg) * (1 - v)
        self.labels = [(x, y, s, mix(self.bg, c, v), size) for x, y, s, c, size in self.labels]

    def dump(self):
        rows = [r.tobytes().decode("ascii").rstrip() for r in self.ch]
        return "\n".join(rows + [""] + [s for x, y, s, c, size in self.labels]) + "\n"
