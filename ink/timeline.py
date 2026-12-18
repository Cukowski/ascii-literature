"""Dialogue, motion and rendering all consult the same clock, measured in seconds."""

import re
import textwrap
from dataclasses import dataclass

from .grid import Grid, ascii_text, clamp, mix, span, step


@dataclass(frozen=True)
class Cue:
    id: str
    start: float
    end: float
    who: str
    line: str
    direction: str

    @property
    def length(self):
        return self.end - self.start

    @property
    def lines(self):
        lines = textwrap.wrap(self.line, 27, break_long_words=False, break_on_hyphens=False)
        if len(lines) == 2:
            words = self.line.split()
            options = [[" ".join(words[:j]), " ".join(words[j:])] for j in range(1, len(words))]

            def cost(pair):
                a, b = pair
                return abs(len(a) - len(b)) - 11 * int(a[-1] in ".,!?")

            return min((p for p in options if max(map(len, p)) <= 27), key=cost, default=lines)
        return lines


class Scene:
    """A scene draws the stage at local time u, with absolute time available on ctx."""

    def __init__(self, start, draw):
        self.start, self.draw = start, draw


class Director:
    def __init__(self, t, cue, audio):
        self.t, self.cue, self.audio = t, cue, audio

    def mouth(self, who):
        """Drive jaws from a recording, or rehearse with a changing syllable rhythm."""
        import math

        c = self.cue
        if not c or c.who != who:
            return 0
        u = self.t - c.start
        if self.audio and c.id in self.audio:
            return self.audio[c.id].jaw(u)
        if u < 0.15 or u > c.length - 0.32:
            return 0
        return int(clamp(1.3 + 1.23 * math.sin(21 * u) + 0.96 * math.sin(12 * u), 0, 3))


class Film:
    def __init__(
        self, slug, title, duration, roles, cues, shots, paper, accent, columns=90, rows=80
    ):
        self.slug, self.title, self.duration = slug, ascii_text(title), duration
        self.show_title = True
        self.roles = roles
        self.cues = [Cue(*row) for row in cues]
        self.shots = [Scene(*row) for row in shots]
        self.paper, self.accent = paper, accent
        self.size = columns, rows
        self.validate()

    def validate(self):
        if not self.shots or self.shots[0].start != 0:
            raise ValueError("Provide a first shot at t=0")
        times = [s.start for s in self.shots]
        if sorted(set(times)) != times or times[-1] >= self.duration:
            raise ValueError("Invalid shot order")
        ids = set()
        prev = 0
        for c in self.cues:
            ascii_text(c.line)
            if not (prev <= c.start < c.end <= self.duration):
                raise ValueError("Invalid timing " + c.id)
            if c.who not in self.roles or c.id in ids or not re.fullmatch("[a-z0-9_]+", c.id):
                raise ValueError("Bad role or duplicate cue ID " + c.id)
            if not c.line.strip() or len(c.lines) > 3 or max(map(len, c.lines)) > 27:
                raise ValueError("Caption too long " + c.id)
            ids.add(c.id)
            prev = c.end

    def frame(self, t, audio=None, captions=True):
        if not 0 <= t < self.duration:
            raise ValueError("Time outside film")
        g = Grid(*self.size, self.paper)
        c = next((c for c in self.cues if c.start <= t < c.end), None)
        shot = next(s for s in reversed(self.shots) if s.start <= t)
        shot.draw(g, t - shot.start, Director(t, c, audio))
        if c and captions:
            x = g.w * 0.46
            y = g.h * 0.732
            alpha = span(t, c.start, c.end, 0.125)
            g.label(x, y, "- " + c.who.upper() + " -", mix(g.bg, self.roles[c.who], alpha), 36)
            for i, line in enumerate(c.lines):
                size = min(56, int(884 / (0.6 * len(line))))
                g.label(x, y + 3.1 + i * 2.7, line, mix(g.bg, "fff4de", alpha), size)
        if self.show_title and t < 3.36:
            v = 1 - step(t, 2.85, 3.36)
            g.label(g.w * 0.46, 4.7, self.title.upper(), mix(g.bg, "fff1cb", v), 75)
        if self.accent and t > self.duration - 2.85:
            y = g.h * 0.772
            a = step(t, self.duration - 2.85, self.duration - 2.2)
            g.label(g.w * 0.46, y, "A S C I I   L I T E R A T U R E", mix(g.bg, self.accent, a), 39)
        if t > self.duration - 0.72:
            g.dim(1 - step(t, self.duration - 0.72, self.duration))
        return g
