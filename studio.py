"""ASCII Literature. The files in stories/ are trusted local Python programs."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from importlib import import_module
from pathlib import Path

from ink.raster import render
from ink.sound import RATE, load_takes, mix, samples

ROOT = Path(__file__).resolve().parent
FPS = 12


def story(name):
    if (
        not re.fullmatch("[a-z][a-z0-9_]*", name)
        or not (ROOT / "stories" / (name + ".py")).exists()
    ):
        raise ValueError("Unknown story " + name)
    return import_module("stories." + name).build()


def timecode(t):
    m = round(t * 1000)
    return "%02d:%02d:%02d,%03d" % (m // 3600000, m // 60000 % 60, m // 1000 % 60, m % 1000)


def paperwork(film, folder):
    folder.mkdir(parents=True, exist_ok=True)
    srt = "\n\n".join(
        f"{i}\n{timecode(c.start)} --> {timecode(c.end)}\n" + "\n".join(c.lines)
        for i, c in enumerate(film.cues, 1)
    )
    (folder / (film.slug + ".srt")).write_text(srt + "\n", encoding="ascii")
    lines = [
        "# " + film.title,
        "",
        f"{film.duration} seconds. Record each line separately. Filenames are shown below.",
        "",
    ]
    for c in film.cues:
        lines.extend(
            [
                f"## {c.who}  /  {film.slug}__{c.id}.wav",
                "",
                f"{c.start:.2f} to {c.end:.2f} seconds. Aim for {max(0.5, c.length - 0.35):.1f} seconds.",
                "",
                "**" + c.line + "**",
                "",
                c.direction,
                "",
            ]
        )
    (folder / (film.slug + ".md")).write_text("\n".join(lines), encoding="utf-8")


def encode(film, args, takes):
    a = round(args.start * FPS)
    b = round((film.duration if args.end is None else args.end) * FPS)
    if not 0 <= a < b <= film.duration * FPS:
        raise ValueError("Invalid shot range")
    path = args.output or Path("export") / (film.slug + ".mp4")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not args.replace:
        raise ValueError("File exists. Use --replace or choose a new output name.")
    width = args.width
    height = (width // film.size[0]) * 2 * film.size[1]
    if width % film.size[0] or width % 2:
        raise ValueError("Choose an even width divisible by the number of columns.")
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{width}x{height}",
            "-r",
            str(FPS),
            "-i",
            "pipe:0",
        ]
        if not args.silent:
            audio = mix(film, takes, not args.no_foley)[samples(a / FPS) : samples(b / FPS)]
            wav = Path(tmp) / "sound.wav"
            with wave.open(str(wav), "wb") as f:
                f.setparams((2, 2, RATE, 0, "NONE", "NONE"))
                f.writeframes((audio * 32767).astype("<i2").tobytes())
            cmd += ["-i", str(wav), "-c:a", "aac", "-b:a", "192k"]
        cmd += [
            "-vf",
            "fps=24,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-g",
            "48",
            "-crf",
            "15",
            "-preset",
            "veryfast",
            "-tune",
            "animation",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=" + film.title,
            "-t",
            str((b - a) / FPS),
            str(path),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            try:
                for n in range(a, b):
                    g = film.frame(n / FPS, takes, not args.no_captions)
                    proc.stdin.write(render(g, width).tobytes())
                    if n % 120 == 0:
                        print(f"Frame {n - a + 1}/{b - a}", flush=True)
            finally:
                proc.stdin.close()
        if proc.returncode:
            raise RuntimeError("FFmpeg export failed")
    print(path)


def main():
    p = argparse.ArgumentParser(description="ASCII Literature | Local character animation")
    p.add_argument("action", choices=["list", "frame", "script", "check", "render", "new", "booth"])
    p.add_argument("name", nargs="?")
    p.add_argument("--time", type=float, default=1)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--end", type=float)
    p.add_argument("--width", type=int)
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--voices", type=Path)
    for flag in ["replace", "strict", "silent", "no-foley", "no-captions"]:
        p.add_argument("--" + flag, action="store_true")
    args = p.parse_args()
    if args.action == "list":
        for f in sorted((ROOT / "stories").glob("*.py")):
            if f.stem.startswith("_") or f.stem == "noises":
                continue
            film = story(f.stem)
            print(f"{f.stem:16} {film.duration:>5}s  {film.title}  /  " + ", ".join(film.roles))
        return
    if not args.name:
        p.error("Supply a story name.")
    if args.action == "new":
        if not re.fullmatch("[a-z][a-z0-9_]*", args.name):
            p.error("Use a lowercase module name.")
        path = ROOT / "stories" / (args.name + ".py")
        template = (ROOT / "stories" / "starter.py").read_text(encoding="utf8")
        with path.open("x", encoding="utf8") as f:
            f.write(template.replace('"starter"', repr(args.name)))
        (ROOT / "recordings" / args.name).mkdir(parents=True, exist_ok=True)
        print("Edit", path)
        return
    film = story(args.name)
    if args.width is None:
        args.width = film.size[0] * 12
    if args.width < film.size[0]:
        p.error("Width must be at least one pixel per column")
    if args.action == "script":
        paperwork(film, args.output or ROOT / "scripts")
        return
    if args.action == "booth":
        if not film.cues:
            p.error("This story has no lines to record.")
        from ink.booth import build

        build([film], args.output or Path("export") / (film.slug + "-booth.html"))
        return
    folder = args.voices or ROOT / "recordings" / film.slug
    if args.voices and not folder.exists():
        p.error("Recording folder or ZIP not found")
    takes = load_takes(film, folder, args.strict)
    missing = [c.id for c in film.cues if c.id not in takes]
    print(
        f"{len(takes)} of {len(film.cues)} recorded."
        + (" Rehearsal only: " + ", ".join(missing) if missing else "")
    )
    if args.action == "check":
        return
    if args.action == "frame":
        out = args.output or Path("export") / f"{film.slug}-{args.time:.3f}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        g = film.frame(args.time, takes, not args.no_captions)
        out.with_suffix(".txt").write_text(g.dump(), encoding="ascii")
        render(g, args.width).save(out)
        return
    if not shutil.which("ffmpeg"):
        p.error("FFmpeg is missing from PATH")
    encode(film, args, takes)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError, FileExistsError) as e:
        sys.exit(str(e))
