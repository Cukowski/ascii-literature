"""Check the first-run workflow without using any local productions."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from studio import ROOT


class WorkspaceTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("git"), "Requires Git")
    def test_new_project_stays_local(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in (".gitignore", "studio.py", "stories/__init__.py", "stories/starter.py"):
                (root / name).parent.mkdir(exist_ok=True)
                shutil.copyfile(ROOT / name, root / name)
            shutil.copytree(
                ROOT / "ink", root / "ink", ignore=shutil.ignore_patterns("__pycache__")
            )

            def run(*cmd):
                return subprocess.check_output(cmd, cwd=root, text=True)

            run("git", "init", "-q")
            for action in ("new", "script", "booth"):
                run(sys.executable, "studio.py", action, "sample")
            self.assertTrue((root / "recordings/sample").is_dir())
            for name in ("scripts/sample.md", "scripts/sample.srt", "export/sample-booth.html"):
                self.assertTrue((root / name).is_file(), name)

            private = [
                "stories/sample.py",
                "scripts/sample.md",
                "scripts/sample.srt",
                "export/sample-booth.html",
                "recordings/sample/take.wav",
                "examples/project/notes.md",
                "films/finished.mp4",
                "role.zip",
            ]
            self.assertEqual(run("git", "check-ignore", "--", *private).splitlines(), private)
