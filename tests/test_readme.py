"""Keep the copyable scene and the recording instructions in sync with the engine."""

import re
import runpy
import tempfile
import unittest
from pathlib import Path

from ink.booth import build
from studio import ROOT, paperwork


class ReadmeTests(unittest.TestCase):
    def test_story_and_recorder(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        scene = re.search(r"~~~python\n(.+?)\n~~~", readme, re.S)
        self.assertIsNotNone(scene)
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            module = folder / "lighthouse.py"
            module.write_text(scene[1], encoding="utf-8")
            film = runpy.run_path(str(module))["build"]()
            self.assertEqual(film.slug, "lighthouse")
            self.assertIn("*", film.frame(2.75).dump())
            self.assertNotIn("*", film.frame(3.1).dump())
            self.assertIn("Hello, Dad.", film.frame(5.5).dump())
            booth = folder / "export/lighthouse-recorder.html"
            build([film], booth)
            self.assertIn("Twice if you hear me.", booth.read_text(encoding="utf-8"))
            paperwork(film, folder)
            script = (folder / "lighthouse.md").read_text(encoding="utf-8")
            self.assertIn("lighthouse__k01.wav", script)
            self.assertEqual((folder / "lighthouse.srt").read_text().count("-->"), 2)
