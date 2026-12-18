"""Local recordings, energy-driven mouth animation, and stereo PCM mixing."""

import subprocess
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

RATE = 48000


def samples(sec):
    return int(round(sec * RATE))


def decode(data):
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-protocol_whitelist",
        "pipe",
        "-i",
        "pipe:0",
        "-vn",
        "-t",
        "60",
        "-ac",
        "1",
        "-ar",
        str(RATE),
        "-f",
        "f32le",
        "pipe:1",
    ]
    p = subprocess.run(cmd, input=data, capture_output=True)
    if p.returncode:
        raise ValueError("Cannot decode audio: " + p.stderr.decode(errors="replace")[:250])
    return np.frombuffer(p.stdout, dtype="<f4").copy()


def envelope(x, seconds):
    n = samples(seconds)
    z = np.pad(x, (0, (-len(x)) % n)).reshape(-1, n)
    return np.sqrt(np.mean(z**2, axis=1))


def taper(x, sec):
    n = min(len(x) // 2, samples(sec))
    if n:
        ramp = np.linspace(0, 1, n, dtype="f") ** 2
        x[:n] *= ramp
        x[-n:] *= ramp[::-1]
    return x


@dataclass
class Take:
    pcm: np.ndarray
    levels: np.ndarray
    delay: float

    def jaw(self, seconds):
        i = int((seconds - self.delay) * 40)
        if seconds < self.delay or not 0 <= i < len(self.levels):
            return 0
        return int(np.searchsorted([0.09, 0.34, 0.70], self.levels[i]))


def prepare(pcm, cue):
    if not len(pcm) or not np.isfinite(pcm).all():
        raise ValueError(f"{cue.id}: invalid samples")
    x = pcm.astype("f")
    x -= x.mean()
    level = envelope(x, 0.01)
    active = np.flatnonzero(level > max(0.00075, level.max() * 0.028))
    if len(active) < 4:
        raise ValueError(f"{cue.id}: no usable voice level")
    a = max(0, (active[0] - 6) * 480)
    b = min(len(x), (active[-1] + 10) * 480)
    x = taper(x[a:b], 0.009)
    if len(x) > samples(cue.length):
        raise ValueError(
            f"{cue.id}: {len(x) / RATE:.2f}s needs a shorter take or a longer cue ({cue.length:.2f}s). No words were cut."
        )
    rms = np.sqrt(np.mean(x * x))
    x *= min(0.112 / max(rms, 0.00001), 0.78 / max(abs(x).max(), 0.00001))
    levels = envelope(x, 0.025)
    levels = np.convolve(levels, [0.20, 0.55, 0.25], mode="same")
    levels /= max(0.002, np.percentile(levels, 92))
    return Take(x, levels, min(0.16, (cue.length - len(x) / RATE) / 2))


def load_takes(film, folder, strict=False):
    """Match names in folders or ZIPs. Never extract untrusted paths."""
    folder = Path(folder)
    allowed = {c.id: c for c in film.cues}
    takes = {}

    def accept(name, data):
        path = Path(name)
        if path.suffix.lower() not in (".wav", ".mp3", ".flac", ".ogg", ".webm", ".m4a"):
            return
        stem = path.stem.lower()
        prefix = film.slug + "__"
        key = stem[len(prefix) :] if stem.startswith(prefix) else stem
        if key not in allowed:
            return
        if key in takes:
            raise ValueError(f"Two clips for {key}. Keep one version per line.")
        try:
            takes[key] = prepare(decode(data()), allowed[key])
        except ValueError as exc:
            raise ValueError(f"{path.name}: {exc}") from exc

    if folder.is_file():
        items = [folder]
    else:
        items = sorted(path for path in folder.rglob("*") if path.is_file())
    for item in items:
        if item.suffix.lower() == ".zip":
            with zipfile.ZipFile(item) as z:
                for entry in z.infolist():
                    if entry.file_size > 25000000:
                        raise ValueError("Oversize entry in " + item.name)
                    accept(entry.filename, lambda: z.read(entry))
        elif item.stat().st_size <= 25000000:
            accept(item.name, item.read_bytes)
    missing = sorted(allowed.keys() - takes.keys())
    if strict and missing:
        raise ValueError("Missing recordings: " + ", ".join(missing))
    return takes


def mix(film, takes, sounds=True):
    bus = np.zeros((samples(film.duration), 2), dtype="f")
    if sounds and hasattr(film, "effects"):
        film.effects(bus)
        # Rehearsal exports have extra headroom while nobody is speaking.
        if not takes:
            bus *= 3.65
        else:
            bus *= 1.28
    for cue in film.cues:
        if cue.id not in takes:
            continue
        take = takes[cue.id]
        i = samples(cue.start + take.delay)
        bus[i : i + len(take.pcm)] += take.pcm[:, None]
    return np.clip(bus, -0.93, 0.93)
