"""A profile rig with a hinged jaw, timed blinks, long tail and folding wings."""

from math import cos, sin

from .actors import GOLD, WHITE, blink
from .grid import mix

SCALE = "4fcdb3"
DUSK = "174757"
EDGE = "a9f6c2"
TEAL = "287e79"
BONE = "ffd291"


def head(g, x, y, t, mouth=0, mood="dry", look=0):
    """x,y mark the top of the snout. The eye is above and behind it."""
    x, y = round(x), round(y)

    def poly(pts, s, c, line=None):
        g.poly([(x + i, y + j) for i, j in pts], s, c, line)

    def path(pts, c, ch=None, w=1):
        g.path([(x + i, y + j) for i, j in pts], c, ch, w)

    # Far horn and sail behind the brow.
    poly([(19, -7), (30, -13), (32, -19), (35, -10), (26, -5)], "%/", BONE, WHITE)
    for k in range(6):
        a, b = 34 + k * 3, -9 + k * 3
        poly([(a - 3, b + 1), (a + 11, b - 6), (a + 3, b + 6)], "/#", "b86354", GOLD)
    poly([(29, -5), (44, -11), (53, -18), (50, -10), (40, -4)], "/%", BONE, WHITE)
    poly([(31, -7), (48, -8), (54, -11), (48, -4), (37, 1)], "/:", TEAL, EDGE)
    path([(33, -6), (43, -6), (51, -9)], EDGE)
    # Jaw plate. The front rotates down and back as the character speaks.
    poly(
        [(5 + mouth, 6 + mouth), (33, 4), (40, 7), (27, 11), (10 + mouth, 10 + mouth)],
        ":::",
        TEAL,
        EDGE,
    )
    if mouth:
        poly([(3, 5), (30, 5), (6 + mouth, 7 + mouth)], " ", DUSK)
        for k in range(3):
            g.put(x + 10 + 5 * k, y + 6, "V", WHITE)
    # Wedge-shaped skull and snout
    poly(
        [
            (0, 2),
            (4, 0),
            (15, 0),
            (19, -5),
            (22, -9),
            (30, -10),
            (41, -6),
            (45, 2),
            (40, 7),
            (34, 9),
            (28, 5),
            (17, 6),
            (4, 6),
            (0, 5),
        ],
        " ",
        DUSK,
        SCALE,
    )
    poly([(34, -6), (43, -4), (45, 2), (39, 7), (35, 5)], "o:O", TEAL)
    path([(1, 2), (4, 0), (15, 0), (19, -5), (22, -9), (29, -10)], EDGE)
    for i in range(5):
        g.text(x + 38 - i, y - 4 + i * 2, "(v)", SCALE)
    g.text(x + 3, y + 1, "(o)  .o.", BONE)
    g.text(x + 10, y + 3, ".  ' ..", SCALE)
    g.stamp(x + 29, y + 1, [". v .", ".  v  .", " v   v "], TEAL)
    # The eye and eyebrow animate independently from speech.
    shut = blink(t, 0.71) or mood == "rest"
    wide = mood == "alert"
    a, b = x + 26, y - 3
    if shut:
        g.center(a, b, "'.______.'", EDGE)
    else:
        g.center(a, b - 1, ".------.", GOLD)
        g.center(a, b, "( ###  )", GOLD)
        g.center(a, b + 1, "'------'", BONE)
        g.text(a - 2 + look, b, " @ ", WHITE)
        if wide:
            g.text(a - 2 + look, b - 1, "|", WHITE)
    bar = {"dry": "\\_______", "alert": "_.----._", "soft": " ____.-'", "stern": "___..--/"}.get(
        mood, "________"
    )
    g.center(a, b - (4 if wide else 3), bar, EDGE)
    path([(1, 5), (8, 6), (20, 6), (27, 5), (29, 4 if mood == "soft" else 5)], WHITE)
    if not mouth:
        g.text(x + 8, y + 7, "v    v      v", BONE)
    # Vapor curls out of the nostril.
    for j in range(7):
        a = (t * 0.63 + j / 7) % 1
        g.center(
            x + 3 - round(9 * a + 1.4 * sin(9 * a)),
            y - round(8 * a),
            ["~", ")", "(", "."][j % 4],
            mix("ebc4a4", "653e53", a),
        )


def perched(g, t, jaw, mood, near=False, lift=0):
    x = 12 if near else 35
    y = round((30 if near else 26) + 1.2 * sin(t * 1.72) - lift)
    # shoulder fan, neck, and the lighter row of belly scales
    g.poly(
        [(x + 42, 42), (x + 50, 16), (x + 69, 8), (x + 64, 24), (x + 73, 35), (x + 55, 47)],
        "/:",
        "572f49",
        "e37b63",
    )
    for j in range(4):
        g.stroke((x + 51, 18), (x + 58 + j * 4, 38 - j * 4), "d07860")
    g.poly(
        [
            (x + 29, y + 2),
            (x + 39, y - 4),
            (x + 54, y + 4),
            (x + 62, 53),
            (x + 15, 53),
            (x + 24, 44),
            (x + 34, y + 10),
        ],
        ".:o",
        DUSK,
        SCALE,
    )
    g.poly(
        [(x + 32, y + 6), (x + 42, y + 9), (x + 33, 53), (x + 15, 53), (x + 25, 46)],
        ":::",
        "9c644a",
        BONE,
    )
    for i in range(5):
        if y + 10 + 4 * i < 53:
            g.stroke((x + 32 - 2 * i, y + 9 + 4 * i), (x + 41 - i, y + 10 + 4 * i), BONE, "=")
    head(g, x, y, t, jaw, mood, 1 if mood == "alert" else 0)
    if not near:
        g.stamp(
            61,
            47,
            [
                r"    .-----.__",
                r"   /  #%#    \ ",
                r"  /%#####%###%",
                r".(___)(___)(___)",
                r"   V    V    V",
            ],
            EDGE,
            True,
        )


def soaring(g, x, y, t, beat=1, dragon=0, rider=0):
    """Side view. Two wing joints, trailing membranes and a flexible tail."""
    x, y = round(x), round(y)
    sweep = sin(t * 3.35) * beat

    def wing(far):
        a = t * 3.35 - (0.45 if far else 0)
        elbow = (x - 2 + round(cos(a) * 4), y - 6 - round(6 * sin(a) * beat))
        tip = (x - 26 + round(6 * cos(a - 0.6)), y - 6 - round(13 * sin(a - 0.55) * beat))
        end = (x - 20, y - round(7 * sin(a - 0.94) * beat))
        membrane = [
            (x + 6, y),
            elbow,
            tip,
            end,
            (x - 13, y - 2 - round(3 * sweep)),
            (x - 10, y + 1),
            (x - 4, y),
        ]
        g.poly(membrane, "//::", "352e4d" if far else "3b7476", TEAL if far else EDGE)
        for dest in [tip, end, (x - 14, y - 2), (x - 10, y + 1)]:
            g.stroke(elbow, dest, TEAL if far else SCALE)

    wing(True)
    for j in range(29):
        g.text(
            x - 8 - j,
            y + 1 + round(2.4 * sin(t * 2.7 + j * 0.17)) - j // 8,
            "#" * max(1, 6 - j // 4),
            SCALE,
        )
    g.oval(x, y, 13, 4, "#:%", TEAL, EDGE)
    g.path([(x + 5, y + 1), (x + 13, y - 2), (x + 17, y - 5), (x + 22, y - 6)], EDGE, "#", 5)
    g.oval(x + 21, y - 6, 5, 3, "%", TEAL, EDGE)
    g.stamp(
        x + 15,
        y - 11,
        [
            r"\   \ ",
            r" \   \ ",
            r"  >---\___",
            r"  (   @   \_____",
            r"   \        . o )",
            r"    \__..------/",
        ],
        EDGE,
        True,
    )
    g.put(x + 21, y - 8, "@", GOLD)
    for j in (0, -11):
        g.path([(x + j, y + 3), (x + j - 2, y + 5), (x + j - 5, y + 5)], SCALE, "#", 2)
        g.center(x + j - 6, y + 6, "^^", BONE)
    # The armored rider keeps low, with a loose red plume.
    g.stamp(
        x + 1,
        y - 13,
        [
            "   .--.",
            r"  /###\ ",
            r"  [o=o]",
            r"  (o o)",
            r"  \###/",
            r"  /#|_\__",
            r" /##_    )",
            r"(___ \--",
            r"    \_\ ",
        ],
        WHITE,
        True,
    )
    g.path(
        [(x + 5, y - 13), (x + 2, y - 14), (x - 5, y - 14 + round(sin(t * 4)))], "ff7d57", "~", 2
    )
    if dragon:
        g.center(x + 26, y - 5, "(o)", BONE)
    if rider:
        g.center(x + 5, y - 9, "o", GOLD)
    wing(False)
