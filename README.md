# ASCII Literature

Write an animated scene in Python, draw it with printable characters and give it a voice. The engine renders stills, plain text and MP4s on your machine. A standalone HTML recorder lets actors send you their lines without installing Python.

**[Watch Inside ASCII Literature](films/Inside-ASCII-Literature.mp4)** · 16 seconds · silent · 1080p

See how a grid of letters becomes a face, an expression and a walk. [Read the scene](stories/lab.py) or run `python studio.py render lab --silent` to recreate it locally.

[First render](#first-render) · [Write a story](#write-a-story) · [Record with friends](#record-with-friends) · [Engine guide](docs/ENGINE.md)

## First render

Install **Python 3.10+** and **FFmpeg** with libx264 and AAC on your PATH. Check `ffmpeg -version` in the same terminal you use for rendering. The fonts are included. Clone the project or use **Code → Download ZIP** and open the extracted folder.

~~~bash
git clone https://github.com/Cukowski/ascii-literature.git
cd ascii-literature
~~~

**Windows PowerShell**

~~~powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
~~~

If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python` for installation and the commands below.

**Linux, WSL or macOS**

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
~~~

Try one frame and a four-second clip from the project root.

~~~bash
python studio.py list
python studio.py frame starter --time 5.2
python studio.py render starter --start 4 --end 8 --width 540 -o export/starter.mp4
~~~

Open `export/starter-5.200.txt` with a monospaced font and word wrap off. Compare it to `export/starter-5.200.png`, then play `export/starter.mp4`. Missing voices are expected during rehearsal. Omit `--width 540` for the full 1080 × 1920 image. Give each cut a fresh output name or use `--replace` to overwrite it.

## Local files

The repository includes the engine, fonts and a [starter template](stories/starter.py). Keep your own work in these Git-ignored locations.

| Folder | What goes there |
| --- | --- |
| `stories/` | New story modules. Only `starter.py`, `lab.py` and `__init__.py` are tracked. |
| `scripts/` | Dialogue sheets and subtitles |
| `recordings/<story>/` | Voice takes and role ZIPs |
| `export/` | Generated recording pages, frames and draft renders |
| `examples/` and `films/` | Standalone projects and finished cuts. Only the demo linked above is tracked. |

Keep a separate private backup. Git ignores these paths when adding new files, but anyone with a copy of the whole working folder can read them.

## Write a story

Start from [A Little Light](stories/starter.py), a ten-second story with a walk, a wave and a close-up.

~~~bash
python studio.py new lighthouse
~~~

This creates `stories/lighthouse.py` and `recordings/lighthouse/`. Try the template as it stands, or replace the **whole Python file** with this scene. The keeper asks the sea a question. Two flashes answer.

~~~python
from ink.actors import TRAVELER, body, portrait
from ink.grid import span, step
from ink.timeline import Film


def shore(g, u, ctx):
    x = 14 + 26 * step(u, 0, 2.4)
    g.text(0, 51, "~" * g.w, "478a9f")
    if 2.65 <= u < 2.95 or 3.35 <= u < 3.65:
        g.stamp(62, 16, ["  |  ", "- * -", "  |  "], "ffd383")
    body(g, x, 50, TRAVELER, ctx.t, walk=span(u, -0.4, 2.5),
         phase=x * 0.4, mouth=ctx.mouth("Keeper"))


def close(g, u, ctx):
    mood = "surprise" if u < 0.8 else "smile"
    portrait(g, 42, 27, TRAVELER, ctx.t, expression=mood,
             gaze=1, mouth=ctx.mouth("Keeper"))


def build():
    return Film(
        "lighthouse", "Two Lights", 10,
        roles={"Keeper": "86e0cb"},
        cues=[
            ("k01", 0.4, 2.5, "Keeper", "Twice if you hear me.", "Call out."),
            ("k02", 4.9, 7.0, "Keeper", "Hello, Dad.", "Almost a whisper."),
        ],
        shots=[(0, shore), (4, close)],
        paper="0b1425", accent="86e0cb",
    )
~~~

- **Cast.** A role maps a name to its caption color. Use that exact name in the cues and `ctx.mouth()`. The drawing style is independent of the role, so the Keeper can borrow the Traveler's coat.
- **Shots.** Each pair gives a start time in seconds and a drawing function. The first shot starts at zero. At film time 4.5, `close` receives `u = 0.5` and `ctx.t = 4.5`. Change `0.8` in `close` to hold the surprised expression longer.
- **Cues.** Each tuple holds a unique ID, start, end, speaker, dialogue and an acting note. Keep IDs stable when retiming. Use lowercase letters, digits and underscores for IDs. Lines run in order, one speaker at a time.
- **Layout.** Use printable ASCII for on-screen text. Captions wrap to at most three lines of 27 characters. Keep the action in the top 54 rows of a vertical scene and leave the final 2.85 seconds clear for the end credit. Set `accent=None` to omit that credit.

Save, then inspect the first flash, render a rehearsal, and generate the materials for your actors.

~~~bash
python studio.py frame lighthouse --time 2.75
python studio.py render lighthouse --width 540 -o export/lighthouse-rehearsal.mp4
python studio.py script lighthouse
python studio.py booth lighthouse -o export/lighthouse-recorder.html
~~~

The last two commands write `scripts/lighthouse.md`, `scripts/lighthouse.srt` and a self-contained recording page. Regenerate them whenever the lines or timing change. Story modules are executable Python, so read unfamiliar ones before running them.

## Record with friends

1. **Director** — Send each actor the rehearsal MP4 and the new HTML file. The page contains the dialogue and acting notes, so share it privately.
2. **Actor** — Open the downloaded HTML in a desktop browser such as Chrome. Choose the story and role. Click **Record line**, allow microphone access and speak after the three-second countdown. Press **Stop** after the last word.
3. **Actor** — Listen back and retake any line you want. Download the role ZIP **before closing the tab**. Takes stay on your device. Send the ZIP to the director privately.
4. **Director** — Drop the ZIPs straight into the matching recording folder. Keep one copy of each line. If you extract an archive, move the ZIP out of that folder.
5. **Director** — Check the takes and render the final cut. The first command lists missing IDs. The second requires a usable recording for every line.

~~~bash
python studio.py check lighthouse
python studio.py render lighthouse --strict -o export/Two-Lights.mp4
~~~

| Story ID | Recording folder | Example WAV filename |
| --- | --- | --- |
| `lighthouse` | `recordings/lighthouse/` | `lighthouse__k01.wav` |
| `starter` | `recordings/starter/` | `starter__t01.wav` |

A phone or audio editor works too. Export one mono WAV per cue, with **two underscores** between the story ID and cue ID. The importer also accepts FFmpeg-readable MP3, FLAC, M4A, Ogg and WebM files.

<details>
<summary>Microphone, timing and export tips</summary>

If local files cannot access the microphone, put the HTML in a folder by itself, run this command from that folder and open [the recorder](http://127.0.0.1:8765/lighthouse-recorder.html) on the same computer. Stop the server with Ctrl+C.

~~~bash
python -m http.server 8765 --bind 127.0.0.1
~~~

| What happened | What to try |
| --- | --- |
| A line runs long | Record a shorter take or extend its cue without crossing the next line. The mixer rejects overruns to protect the last word. |
| A take is missing | Check the story ID and cue ID. Use `--voices PATH` for a different directory or a single ZIP. |
| Two clips match | Keep one take per ID, including any copies inside ZIPs. |
| The mouth moves through a pause | A fan or background music can trigger the loudness detector. Try headphones and a quieter room. |
| You want a different mix | Use `--no-foley` for dialogue alone, `--silent` for video alone, or `--no-captions` to hide the dialogue text. |

</details>

## How the engine works

1. [The timeline](ink/timeline.py) finds the active shot and line at time `t`. It builds a fresh stage, so jumping to the 42nd second works without drawing the first 41.
2. [The grid](ink/grid.py) stores a byte from 32 to 126 and an RGB ink color per cell. A vertical stage is 90 columns by 80 rows. Spaces leave gaps in a stamp unless you ask for a solid background.
3. [The actors](ink/actors.py) draw coats, eyes, brows and mouths in layers. Walking follows distance traveled. [The dragon](ink/dragon.py) has its own jaw, wings and tail.
4. [The mixer](ink/sound.py) trims quiet edges, levels each take and measures loudness every 25 milliseconds. That signal selects one of four jaw openings. With no take, a timed pattern lets the actor rehearse silently.
5. [The renderer](ink/raster.py) looks up a cached font mask for each character. At full size each cell covers 12 × 24 pixels. [The exporter](studio.py) streams 12 drawings per second to FFmpeg, holding each for two frames in a 24 fps MP4.

Read the [engine guide](docs/ENGINE.md) for poses, colors and camera timing.

## Contribute

A new blink or a better walk is a good first contribution. See [CONTRIBUTING.md](CONTRIBUTING.md) for the tests and a checklist. Recordings, role ZIPs and personal exports are ignored by Git. Check staged files before publishing and ask performers before sharing their voices.

## Credits and license

The engine runs offline after installation. It uses no image model, speech synthesis or inference service. The initial code, ASCII drawings and template were developed with AI assistance.

The project uses the [MIT license](LICENSE). The bundled fonts retain their own licenses, [DejaVu Sans Mono](fonts/DejaVu-LICENSE.txt) and [DM Mono](fonts/DM-Mono-OFL.txt).
