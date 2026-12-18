"""Small deterministic tests. All test audio is generated in temporary folders."""

import io
import json
import shutil
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path

import numpy as np

from ink.booth import build
from ink.grid import Grid, tween
from ink.raster import render
from ink.sound import RATE, load_takes, mix, prepare, samples
from ink.timeline import Cue, Director, Film
from studio import paperwork, story


def tone(d=0.38):
    t = np.arange(samples(d)) / RATE
    return (0.1 * np.sin(2 * np.pi * 240 * t)).astype("f")


def wav():
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", "NONE"))
        w.writeframes((tone() * 32000).astype("<i2").tobytes())
    return b.getvalue()


class Tests(unittest.TestCase):
    def test_cells(self):
        g = Grid(6, 3)
        g.text(-3, 0, "0123456789", "ffffff")
        g.text(4, 1, "X X", "999999", True)
        self.assertEqual(g.dump().splitlines()[:2], ["345678", "    X"])
        with self.assertRaises(ValueError):
            g.text(0, 0, "\u2605", "ffffff")
        with self.assertRaises(ValueError):
            g.text(0, 0, "\t", "ffffff")

    def test_timing(self):
        f = story("starter")
        self.assertEqual(tween(3, (1, 0), (5, 10)), 5)
        self.assertEqual(tween(6, (1, 0), (5, 10)), 10)
        with self.assertRaises(ValueError):
            f.frame(f.duration)
        with self.assertRaises(ValueError):
            Film(
                "bad",
                "oops",
                5,
                {"A": "ffffff"},
                [("a", 1, 3, "A", "one", ""), ("b", 2, 4, "A", "two", "")],
                [(0, None)],
                "000000",
                None,
            )

    def test_grid_repeatable(self):
        for story_id, t in [("starter", 2.2), ("starter", 5.2), ("lab", 9.4), ("lab", 13.0)]:
            f = story(story_id)
            a = f.frame(t)
            f.frame(0.5)
            b = f.frame(t)
            self.assertEqual(a.dump(), b.dump())
            np.testing.assert_array_equal(a.ink, b.ink)
            self.assertTrue(a.dump().isascii())
            self.assertEqual(render(a, 6 * a.w).size, (a.w * 6, a.h * 12))

    def test_silence_and_overrun(self):
        c = Cue("a", 0, 1, "A", "Hi", "")
        with self.assertRaises(ValueError):
            prepare(np.zeros(RATE), c)
        with self.assertRaisesRegex(ValueError, "shorter"):
            prepare(tone(2), c)

    def test_jaw_and_mix(self):
        f = story("starter")
        c = f.cues[0]
        take = prepare(np.r_[tone(), np.zeros(samples(0.4)), tone()], c)
        self.assertGreater(take.jaw(0.32), 0)
        self.assertEqual(take.jaw(0.75), 0)
        self.assertEqual(Director(c.start + 0.32, c, {c.id: take}).mouth("Other"), 0)
        x = mix(f, {c.id: take}, False)
        self.assertEqual(x.shape, (samples(f.duration), 2))
        self.assertFalse(x[: samples(c.start)].any())
        self.assertTrue(x[samples(c.start) : samples(c.end)].any())
        self.assertFalse(x[samples(c.end) :].any())

    def test_timed_dialogue(self):
        f = story("starter")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            paperwork(f, folder)
            txt = (folder / "starter.srt").read_text()
            self.assertEqual(txt.count("-->"), len(f.cues))
            for c in f.cues:
                self.assertIn(c.line, " ".join(f.frame((c.start + c.end) / 2).dump().split()))
                self.assertLessEqual(max(map(len, c.lines)), 27)

    @unittest.skipUnless(shutil.which("ffmpeg"), "Voice import requires FFmpeg")
    def test_zip_recordings(self):
        f = story("starter")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with zipfile.ZipFile(folder / "role.zip", "w") as archive:
                archive.writestr("starter__t01.wav", wav())
                archive.writestr("other__t02.wav", wav())
            self.assertEqual(set(load_takes(f, folder)), {"t01"})
            with self.assertRaisesRegex(ValueError, "Missing recordings"):
                load_takes(f, folder, True)
            (folder / "t02.wav").write_bytes(wav())
            self.assertEqual(len(load_takes(f, folder, True)), 2)
            (folder / "t01.wav").write_bytes(wav())
            with self.assertRaisesRegex(ValueError, "Two clips"):
                load_takes(f, folder)

    def test_booth_has_current_dialogue(self):
        with tempfile.TemporaryDirectory() as tmp:
            html = Path(tmp) / "test.html"
            film = story("starter")
            build([film], html)
            payload = html.read_text(encoding="utf-8").split("const stories=", 1)[1]
            stories, _ = json.JSONDecoder().raw_decode(payload)
            self.assertEqual([s["slug"] for s in stories], [film.slug])
            self.assertEqual([c["line"] for c in stories[0]["cues"]], [c.line for c in film.cues])


if __name__ == "__main__":
    unittest.main()
