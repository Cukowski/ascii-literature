# Two Knocks

A father, a child and a wall. This 92-second silent pilot predates the shared engine. You can [read it](Two-Knocks.txt), [download the film](../../films/Two-Knocks.mp4), or watch the characters appear in a terminal. The pilot has its own timing and renderer. For a new production, start with [the engine tutorial](../../README.md#write-a-story).

## Play in a terminal

From the repository root, use Python 3 and a terminal with a monospaced font. No packages are needed for this version.

~~~bash
python examples/two-knocks/Two-Knocks.py
python examples/two-knocks/Two-Knocks.py --small
python examples/two-knocks/Two-Knocks.py --frame 30.25
~~~

Use Ctrl+C to stop playback. The compact layout uses 56 columns by 20 rows. Try `--mono` for terminal colors or `--text` for the illustrated story.

## Render a close-up

With the main project's dependencies installed, run these from the project root.

~~~bash
python examples/two-knocks/render.py --frame 30.25
python examples/two-knocks/render.py --start 28 --end 35.5 --output wall.mp4
~~~

The first command writes a PNG and a plain-text stage in the current folder. The second renders the exchange through the wall. Omit the range to export all 92 seconds. [art.py](art.py) draws the stage, then the camera selects a region of it. [Two-Knocks.srt](Two-Knocks.srt) contains the timed lines.

The default rasterizer uses NumPy. For the optional C path on Linux or WSL, compile [raster.c](raster.c) next to the renderer.

~~~bash
cc -O3 -shared -fPIC examples/two-knocks/raster.c -o examples/two-knocks/raster.so
~~~

## Sound

The public film is silent. The renderer can mix your own synchronized full-length tracks from this example's `audio/` folder. Name them `voice.flac`, `knocks.flac`, `piano.flac` and `foley.flac`. It skips absent tracks. Use `--silent` to skip them all or `--instrumental` to skip narration. The knock pairs begin at 29.5, 32, 77 and 80.5 seconds.

[The piano score](score/piano.py) is an optional standalone experiment. It requires SciPy, the FluidSynth shared library and a local piano SoundFont. Pass the SoundFont path as its argument to write `score.wav` in the current folder. The original synthesized narration and standalone sound recordings are excluded.
