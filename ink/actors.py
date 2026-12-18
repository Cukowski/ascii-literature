"""Reusable two-scale character rigs. All joints are in text-cell coordinates."""

import math
from dataclasses import dataclass

from .grid import mix

WHITE = "ffe9bc"
FACE = "efb891"
DARK = "462e39"
GOLD = "ffbb58"
SILVER = "bacecf"


@dataclass(frozen=True)
class Costume:
    coat: str
    piping: str
    hair: str
    scarf: str
    kind: str = "locks"


TRAVELER = Costume("1b6772", "7addcb", "dd8c5c", "ffb95a")
KEEPER = Costume("803f62", "ff9d98", "ffe3c3", "faaf6d", "bun")
GUARD = Costume("425975", "b3d3de", "fff1d2", "ff6957", "helm")


def blink(t, seed=0):
    return (t + seed) % 4.53 < 0.153 or (t * 1.03 + seed) % 9.81 < 0.17


def face(g, x, y, style, t, expression="calm", gaze=1, mouth=0, down=False):
    """Expressive close-up. Origin is between the eyes."""
    x, y = round(x), round(y)
    hair = style.hair
    brow = hair if style.kind == "locks" else WHITE
    elder = style.kind == "bun"
    armor = style.kind == "helm"
    # Clear the silhouette, then give cheeks, ears and jaw their own outlines.
    g.oval(x, y - 1, 18, 11, " ", FACE)
    for d in (-1, 1):
        g.oval(x + d * 16, y + 2, 3, 2, " ", FACE, FACE)
        g.put(x + d * 17, y + 2, "c" if d < 0 else ")", FACE)
        if elder:
            g.center(x + d * 18, y + 5, "*", GOLD)
    for j, w in enumerate([16, 16, 16, 15, 15, 14, 13, 12, 10, 8]):
        g.text(x - w, y + j, "|" + " " * (2 * w - 1) + "|", FACE)
        if j > 2:
            g.put(x - w, y + j, "\\", WHITE)
            g.put(x + w, y + j, "/", WHITE)
    g.center(x, y + 10, "'--------------'", FACE)
    if elder:
        g.oval(x - 11, y - 11, 9, 5, "/oOo\\", "b2b1ad", WHITE)
        g.oval(x, y - 7, 18, 5, "/%%/}", "aca99d", hair)
        for k in range(6):
            w = 18 - k * 3
            g.text(x - 17, y - 5 + k, "/" + "#" * max(0, w - 2) + "/", hair)
            g.text(x + 17 - w + 1, y - 5 + k, "\\" + "%" * max(0, w - 2) + "\\", hair)
        g.center(x, y - 6, "==*============================*==", style.scarf)
        for d in [-1, 1]:
            g.stamp(x + d * 16 - 1, y - 2, ["(%)", "(%)", " @ "], hair)
    elif armor:
        g.oval(x, y - 8, 20, 7, "/.::", "657c9b", style.piping)
        g.stamp(
            x - 2,
            y - 18,
            ["  __..--~~~~~--..__", " /%#################'-.", "/###.-~~~~----..___  _ '", "|#|"],
            style.scarf,
        )
        for j in range(10):
            g.center(x, y - 14 + j, "[:::]", style.piping)
        for k in (-19, 17):
            g.rect(x + k, y - 5, 3, 13, "#", "758ba0")
            g.stroke((x + k + 1, y - 5), (x + k + 1, y + 7), SILVER, "|")
        g.center(x, y - 6, "." + 39 * "_" + ".", WHITE)
        g.center(x, y - 5, "[o====o====o====o===*===o====o====o====o]", GOLD)
        for j in range(8):
            w = 15 - j
            g.center(
                x,
                y + 6 + j,
                ("/" + "#" * (w - 1) + "V" + "#" * (w - 1) + "\\")
                if j < 2
                else "\\" + "%" * (w - 1) + "V" + "%" * (w - 1) + "/",
                mix(SILVER, WHITE, 1 - j / 9),
            )
        g.center(x, y + 14, "'-._________.-'", SILVER)
        g.center(x, y + 5, "_.-======-^-======-._", hair)
    else:
        g.oval(x - 1, y - 9, 18, 5, "%/M#", "9a5547", hair)
        g.stamp(
            x - 16,
            y - 14,
            [
                r"          _..----.       /",
                r"    _.--/#####/###\__.-//",
                r"  .####################/",
            ],
            hair,
        )
        for j, w in enumerate([29, 23, 17, 9, 5, 4, 3]):
            g.text(x - 17, y - 7 + j, "#" * (w // 2) + "\\" + "%" * (w - w // 2 - 2) + "/", hair)
            g.text(x + 12 + j // 2, y - 7 + j, "\\" + "#" * (5 - j // 2), hair)
        g.stamp(x - 19, y - 4, ["  \\##", "  /##", " /##/", "(##/", " \\/"], hair)
    if not armor:
        for k in (-8, 7):
            g.text(x + k - 4, y - 3, " " * 9, FACE)
    # Independent gaze, lids, cheeks and eyebrow slopes.
    closed = blink(t, 0.51 if elder else 0.07) or expression in ("eyes_closed", "laugh")
    for d in [-1, 1]:
        a = x + 7 * d
        if elder:
            g.stamp(
                a - 6,
                y - 2,
                ["  .-------.", " /         \\", "(           )", " \\         /", "  '-------'"],
                "9ddbcf",
            )
            g.center(x, y, "-+-", "9ddbcf")
        if closed:
            g.center(a, y, "^-^" if expression == "laugh" else "\\___/", WHITE)
        else:
            lid = ".___." if down else ".---."
            g.center(a, y, lid if down else "(   )", WHITE)
            if expression == "surprise":
                g.center(a, y - 1, ".---.", WHITE)
            g.put(a + gaze, y + int(down), "@", WHITE)
            if not down:
                g.center(a, y + 1, "'-'", FACE)
        left, right = {
            "worried": ("/~~~", "~~~\\"),
            "sad": ("..-/", "\\-.."),
            "angry": ("~~\\_", "_/~~"),
            "surprise": (".--.", ".--."),
            "wry": ("----", "/~~~"),
            "smile": (".--.", ".--."),
        }.get(expression, ("----", "----"))
        level = (
            y - (3 if elder else 2) - int(expression == "surprise" or expression == "wry" and d > 0)
        )
        g.center(a, level, left if d < 0 else right, brow)
        if expression == "sad" and d < 0:
            g.put(a, y + 2, ",", "aad4ee")
        g.center(x + 10 * d, y + 3, ". ' ." if not armor else "-=-", "d98875")
    g.center(x + gaze * 2, y + 3, "L." if gaze >= 0 else ".J", FACE)
    lips = {
        "sad": ".----.",
        "worried": "._.._",
        "angry": "[===]",
        "wry": "____/",
        "surprise": "(o)",
        "laugh": "\\___/",
        "smile": "'-----'",
        "eyes_closed": "---",
    }.get(expression, "----")
    if mouth:
        lips = ["", "( )", "( o )", "(  O  )"][mouth]
    if armor:
        g.center(x, y + 7, "    " + lips + "    ", WHITE)
    else:
        g.center(x + gaze, y + 6, lips, WHITE)


def portrait(g, x, y, style, t, expression="calm", gaze=1, mouth=0, down=False, nod=0, hand=False):
    """A second independent pose layer controls shoulders and a raised hand."""
    sway = round(0.64 * math.sin(1.7 * t))
    x = round(x)
    h = round(y + nod)
    g.poly(
        [
            (x - 34, 53),
            (x - 32, y + 16),
            (x - 11, y + 9),
            (x + 11, y + 9),
            (x + 32, y + 16),
            (x + 34, 53),
        ],
        "::. ",
        style.coat,
        style.piping,
    )
    for d in [-1, 1]:
        g.path([(x + d * 25, 53), (x + d * 22, y + 17), (x + d * 13, y + 12)], style.piping)
        g.path([(x + d * 6, 53), (x + d * 11, y + 17), (x + d * 19, y + 13)], style.piping)
    for j in range(y + 16, 53, 3):
        g.center(x, j, "(o)", GOLD)
    if style.kind != "helm":
        for j in range(5):
            g.center(x, y + 9 + j, "\\" + ("/#" * 15)[:29] + "/", style.scarf)
        g.poly(
            [(x + 3, y + 12), (x + 10, y + 13), (x + 13, 51), (x + 6, 52)],
            "%//",
            style.scarf,
            WHITE,
        )
        for j in [17, 20]:
            g.text(x + 6, y + j, "------", WHITE)
    face(g, x + sway, h, style, t, expression, gaze, mouth, down)
    if hand:
        g.stroke((x - 25, 51), (x - 21, 35), style.coat, "%", 7)
        g.stamp(
            x - 25,
            29,
            ["  _ _ _", " | | | |", " | | | |_", " |       )", " (      /", "  |____|"],
            WHITE,
            True,
        )


def arm(g, p, q, r, style):
    g.path([p, q, r], mix(style.coat, style.piping, 0.33), "#", 3)
    g.path([(x - 1, y) for x, y in [p, q, r]], style.piping)
    g.center(*r, "(o)", WHITE)


def body(
    g, x, feet, style, t, walk=0, phase=0, pose="rest", direction=1, face_mood="calm", mouth=0
):
    """Foot-anchored gait. Phase follows distance so the feet move with the walk."""
    x = round(x)
    f = round(feet)
    y = f - 19 - round(abs(math.sin(phase)) * walk)
    coat = style.coat
    trim = style.piping
    g.rect(x - 8, y + 2, 17, 9)
    for d in (-1, 1):
        s = math.sin(phase) * d * walk
        lift = max(0, math.cos(phase) * d * walk)
        hip = (x + d * 3, y + 11)
        ankle = (x + round(3 * d + s * 5), f - 1 - round(lift * 2))
        knee = (x + round(3 * d + s * 2 + direction * lift * 3), f - 5 - round(lift))
        g.path([hip, knee, ankle], coat, "#", 3)
        g.path([hip, knee, ankle], trim)
        g.center(ankle[0] + direction, ankle[1] + 1, "[___]", trim)
    g.poly(
        [(x - 6, y), (x + 6, y), (x + 7, y + 11), (x - 7, y + 11)],
        "##:" if style.kind == "helm" else ":##:",
        coat,
        trim,
    )
    for j in range(3, 10, 2):
        g.put(x, y + j, "o", GOLD)
    g.center(x, y + 8, "======[o]======", trim)
    for d in (-1, 1):
        p = (x + d * 5, y + 1)
        q = (x + d * 8, y + 5)
        r = (x + d * 7 - round(d * walk * math.sin(phase) * 4), y + 9)
        if d == direction:
            if pose == "wave":
                q = (x + d * 10, y + 2)
                r = (x + d * round(10 + 2 * math.sin(t * 7)), y - 3)
            if pose == "point":
                q, r = (x + d * 9, y + 2), (x + d * 14, y - 1)
            if pose == "offer":
                q, r = (x + d * 9, y + 5), (x + d * 12, y + 4)
            if pose == "sword":
                q, r = (x + d * 9, y + 4), (x + d * 12, y + 3)
                g.stroke((r[0], r[1] - 1), (r[0] + 4 * d, y - 10), SILVER, "/", 2)
                g.center(r[0], r[1] - 1, "--+--", GOLD)
        if d == -direction and pose == "case":
            r = (x + d * 8, y + 8)
            g.center(r[0], y + 9, ".---.", GOLD)
            g.rect(r[0] - 5, y + 10, 11, 6, "#:", "92573f")
            g.center(r[0], y + 10, "+--|---|--+", GOLD)
            for k in range(1, 5):
                g.center(r[0], y + 10 + k, "|  | o |  |", GOLD)
            g.center(r[0], y + 15, "+--|---|--+", GOLD)
        arm(g, p, q, r, style)
    g.oval(x, y - 4, 6, 4, " ", WHITE, FACE)
    if style.kind == "helm":
        g.oval(x, y - 8, 7, 3, "%%:", coat, trim)
        g.stamp(x - 1, y - 13, ["  .--~~---.", " /#%#####-..", "/#/"], style.scarf)
        g.center(x, y - 6, "[o=====*=====o]", GOLD)
        g.stamp(
            x - 5, y - 2, ["(===-^-===)", " \\#######/", "  \\#####/", "   \\___/"], WHITE, True
        )
    elif style.kind == "bun":
        g.oval(x - 4, y - 8, 4, 2, "@o", style.hair)
        g.center(x, y - 7, "/###########\\", style.hair)
        g.center(x, y - 6, "(##/     \\##)", style.hair)
        g.center(x, y - 4, "(   )-(   )", style.piping)
    else:
        g.stamp(
            x - 7,
            y - 9,
            [
                "      _..--",
                "  .-######--.",
                " /#####/ \\###\\",
                "(###/     \\##)",
                " |#         #|",
            ],
            style.hair,
        )
    for d in (-1, 1):
        g.put(
            x + 3 * d + direction,
            y - 4,
            "-" if blink(t, 0.71 * d + style.kind.count("e")) or face_mood == "closed" else "o",
            WHITE,
        )
    g.center(
        x,
        y - 2 if style.kind != "helm" else y - 1,
        "(o)" if mouth else "\\_/" if face_mood == "smile" else "---",
        WHITE,
    )
    if style.kind != "helm":
        for j in (0, 1):
            g.center(x, y + j, "[===========]", style.scarf)
        g.path(
            [
                (x - 4 * direction, y + 1),
                (x - 10 * direction, y + 3),
                (x - direction * 14, y + 3 + math.sin(t * 3)),
            ],
            style.scarf,
            "=",
            2,
        )
