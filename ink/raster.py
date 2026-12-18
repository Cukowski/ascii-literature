"""Text rendering only. Shapes and scenery are already in the character buffer."""

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = Path(__file__).resolve().parents[1] / "fonts"


@lru_cache(maxsize=64)
def font(size, bold=True):
    return ImageFont.truetype(
        str(FONTS / ("DejaVuSansMono-Bold.ttf" if bold else "DMMono_400Regular.ttf")), size
    )


@lru_cache(maxsize=8)
def glyphs(w, h):
    result = np.zeros((127, h, w), np.uint8)
    f = font(round(w / 0.60))
    for code in range(33, 127):
        cell = Image.new("L", (w, h))
        ImageDraw.Draw(cell).text((w / 2, h / 2), chr(code), font=f, anchor="mm", fill=255)
        result[code] = np.asarray(cell)
    return result


def render(g, width=1080):
    # Work in sparse cell coordinates, leaving untouched paper between letters.
    if width % g.w:
        raise ValueError("Width must be a multiple of the number of columns")
    w = width // g.w
    h = w * 2
    y, x = np.nonzero(g.ch != 32)
    assert np.min(g.ch) >= 32 and np.max(g.ch) <= 126
    img = np.empty((g.h * h, g.w * w, 3), np.uint8)
    img[:] = g.bg
    alpha = glyphs(w, h)[g.ch[y, x]].astype(np.uint16)[..., None]
    ink = g.ink[y, x][:, None, None, :].astype(np.uint16)
    paper = np.array(g.bg, np.uint16)
    img[
        y[:, None, None] * h + np.arange(h)[None, :, None],
        x[:, None, None] * w + np.arange(w)[None, None, :],
    ] = ((ink * alpha + paper * (255 - alpha) + 127) // 255).astype("B")
    out = Image.fromarray(img)
    draw = ImageDraw.Draw(out)
    for cx, cy, s, color, size in g.labels:
        f = font(max(1, round(size * width / 1080)), size != 36)
        if draw.textlength(s, font=f) > width - 2 * abs(width * 0.5 - cx * w):
            raise ValueError(f"Text outside frame: {s}")
        draw.text((cx * w, cy * h), s, fill=color, font=f, anchor="mm")
    return out
