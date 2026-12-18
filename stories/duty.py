"""Off Duty. Two very old professionals discover a day off."""

from math import cos, sin
from random import Random

from ink.actors import GUARD, body, portrait
from ink.dragon import perched, soaring
from ink.grid import mix, span, step, tween
from ink.timeline import Film

BG = "170f22"
VIOLET = "47314d"
ROSE = "bb5c65"
SUN = "ffbe69"
SEA = "6dd9ce"
STONE = "65405a"
EDGE = "d3826c"


def sunset(g, t, sun=65, horizon=39, sail=False):
    rng = Random(918)
    for j in range(7, horizon + 1):
        col = mix("342644", "a94a58", ((j - 7) / (horizon - 7)) ** 1.95)
        g.text(0, j, "".join(rng.choices(" .:;", weights=(4, 4, 2, 1), k=90)), col)
    for i in range(39):
        x, y = rng.randint(0, 89), rng.randint(2, horizon - 6)
        g.put(x, y, "+" if i % 7 == 0 else ".", mix(VIOLET, SUN, 0.55 + sin(t + i) * 0.37))
    g.oval(sun, horizon - 9, 15, 8, "O%#@", SUN)
    for i in range(9):
        x = (rng.randint(0, 124) - t * (4.5 if sail else 1.53)) % 125 - 16
        y = rng.randint(11, horizon - 1)
        g.center(x, y, "__..----..____", EDGE if y < horizon - 6 else SUN)
        g.center(x - 3, y + 1, "-=-----------=-", ROSE)
    for j in range(3):
        for x in range(90):
            y = (
                horizon
                + int(2.4 * sin(x * 0.145 + j * 3) + 1.4 * cos(x * 0.23 - j * 2))
                + 3 * j
                - 4
            )
            if sail:
                y = round(y * 0.38 + horizon * 0.62)
            g.text(x, y, "/\\"[int(sin(x * 0.145 + j * 3) > 0)], ROSE if not j else STONE)
            g.rect(x, y + 1, 1, max(0, horizon + 4 - y), ":", VIOLET if j else "71354b")
    if not sail:
        g.rect(0, horizon + 3, 90, 54 - horizon - 3, ":. ", VIOLET)


def wall(g, t):
    g.rect(0, 45, 90, 9, "=:.:", VIOLET)
    for i in range(4):
        for x in range(-10 + 5 * (i % 2), 92, 11):
            g.text(x, 45 + 2 * i, "+---------+", STONE)
            g.put(x, 46 + 2 * i, "|", EDGE)
    for k in range(0, 90, 14):
        g.rect(k, 41, 9, 5, "-::", STONE)
        g.text(k, 41, "_________", EDGE)
    g.text(0, 50, "=" * 90, EDGE)
    g.text(0, 53, "-" * 90, STONE)


def tower(g, t):
    for j in range(34):
        g.text(55, 17 + j, "|" + ("...:..|..::." * 2) + "|", STONE)
        if j % 4 == 0:
            g.text(55, 17 + j, "+" + "-" * 24 + "+", VIOLET)
    for i in range(4):
        g.rect(52 + 8 * i, 14, 6, 6, "#:", EDGE)
    g.text(51, 19, "[" + "=" * 30 + "]", SUN)
    g.oval(67, 30, 6, 6, " ", BG, EDGE)
    g.rect(61, 30, 13, 9, " ", BG)
    g.text(60, 39, "===============", EDGE)
    g.stroke((67, 8), (67, 18), SUN)
    for j in range(4):
        w = round(13 + 3 * sin(4 * t + j * 0.5))
        g.text(67, 8 + j, "|" + "%" * w, ROSE)
    g.put(67, 7, "*", SUN)


def arrival(g, u, d):
    sunset(g, d.t, 24)
    tower(g, d.t)
    wall(g, d.t)
    x = tween(u, (0, 6), (3.1, 34))
    body(
        g, x, 50, GUARD, d.t, span(u, -1, 3.3, 0.65), x * 0.4, "sword", 1, "calm", d.mouth("Knight")
    )


def knight(g, u, d):
    t = d.t
    sunset(g, t, 69)
    wall(g, t)
    expression = "surprise" if t < 11 else "worried" if t < 16 else "sad" if t < 26 else "smile"
    portrait(
        g,
        38,
        28,
        GUARD,
        t,
        expression,
        1,
        d.mouth("Knight"),
        17.1 < t < 21,
        span(t, 17.1, 21, 0.7) * 2,
        False,
    )


def wyrm(g, u, d):
    t = d.t
    sunset(g, t, 9)
    mood = "dry" if t < 15 else "soft" if t < 27 else "alert" if t < 34 else "soft"
    lift = 1.1 * sin(1.3 * u) - span(t, 21, 24, 1)
    perched(g, t, d.mouth("Dragon"), mood, True, lift)


def both(g, u, d):
    t = d.t
    sunset(g, t, 19)
    wall(g, t)
    crouch = step(t, 33, 36)
    perched(g, t, d.mouth("Dragon"), "soft" if t > 24 else "dry", False, -4 * crouch)
    x = 18 + step(t, 34, 36.75) * 14
    body(
        g,
        x,
        50,
        GUARD,
        t,
        span(t, 34, 36.8, 0.46),
        x * 0.46,
        "offer" if 25 < t < 31 else "rest",
        1,
        "smile" if t > 31 else "calm",
        d.mouth("Knight"),
    )


def flight(g, u, d):
    sunset(g, u, 61, 40, True)
    # The sea slides beneath them, with a path of reflected light on it.
    rng = Random(871)
    g.rect(0, 40, 90, 15, "~:", "22405a")
    for j in range(14):
        for k in range(8):
            x = round((rng.randrange(90) - u * (j * 0.62 + 1.6)) % 92)
            c = (
                mix("3d8694", SEA, rng.random() * 0.54)
                if abs(x - 61) > rng.randrange(5, 14)
                else SUN
            )
            g.text(x, 40 + j, rng.choice(("~~", "...", "-=-", "__", "~~-")), c)
    x = tween(u, (0, -21), (2.8, 43), (8, 46), (11, 103))
    y = round(29 - 4 * step(u, 0, 2.4) + 2.4 * sin(u * 1.6))
    soaring(g, x, y, u, 0.84, d.mouth("Dragon"), d.mouth("Knight"))
    for i in range(4):
        g.center(
            (84 + 6 * i - u * 4.4) % 99,
            5 + i * 2 + round(sin(u * 2 + i)),
            r"\v/" if sin(i + u * 5) > 0.1 else "-v-",
            SUN,
        )


def build():
    film = Film(
        "duty",
        "Off Duty",
        47,
        {"Knight": "ffbb67", "Dragon": "8cf5cb"},
        [
            (
                "k01",
                0.24,
                4.0,
                "Knight",
                "Stand aside! I've come to rescue the princess!",
                "Grand proclamation. He has rehearsed this for decades.",
            ),
            ("d01", 4.41, 6.17, "Dragon", "She left.", "Very dry. A fact."),
            ("k02", 6.73, 7.99, "Knight", "When?", "The speech is ruined."),
            ("d02", 8.35, 11.06, "Dragon", "Thirty-two years ago.", "Do the arithmetic first."),
            ("k03", 11.52, 13.75, "Knight", "But...", "His breath runs out. Leave the space."),
            (
                "k04",
                14.05,
                18.55,
                "Knight",
                "I've spent my whole life looking for this tower.",
                "The armor suddenly feels heavy.",
            ),
            (
                "d03",
                19.26,
                23.12,
                "Dragon",
                "I've spent mine guarding it.",
                "The joke has caught up with you too.",
            ),
            (
                "k05",
                25.41,
                28.53,
                "Knight",
                "Have you ever seen the sea?",
                "An idea, almost a secret.",
            ),
            ("d04", 29.25, 30.46, "Dragon", "No.", "A little embarrassed."),
            ("k06", 31.02, 32.96, "Knight", "Neither have I.", "With the beginning of a grin."),
            ("d05", 33.52, 35.06, "Dragon", "Get on.", "Mischief. Keep it quiet."),
            ("k07", 38.76, 40.79, "Knight", "Is it far?", "Call above the wind."),
            (
                "d06",
                41.58,
                43.72,
                "Dragon",
                "I hope so.",
                "Make this the happiest line in the film.",
            ),
        ],
        [
            (0, arrival),
            (4.13, wyrm),
            (6.37, knight),
            (8.2, wyrm),
            (11.3, knight),
            (16.4, both),
            (19.1, wyrm),
            (23.43, both),
            (26.53, knight),
            (28.92, wyrm),
            (30.75, knight),
            (33.06, both),
            (36.65, flight),
        ],
        BG,
        SUN,
    )
    from .noises import towers as sound_design

    film.effects = sound_design
    return film
