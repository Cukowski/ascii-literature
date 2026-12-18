"""A 16:9 insert for a programming video. Uses the same rigs as both shorts."""

from ink.actors import GUARD, KEEPER, TRAVELER, body, face
from ink.grid import rgb, span, step
from ink.timeline import Film

BG = "081421"
GOLD = "ffbb6d"
WHITE = "ffedd0"
TEAL = "76dfcb"
INK = "315064"


def title(g, i, text):
    g.label(18, 3.8, "0" + str(i) + " / 03", TEAL, 23)
    g.label(80, 4, text, WHITE, 35)
    g.text(7, 7, "-" * 146, INK)


def cells(g, u, d):
    title(g, 1, "One character per cell")
    for x in (43, 117):
        face(g, x, 24, TRAVELER, u, "smile", 1)
    g.ink[:, :80][g.ch[:, :80] != 32] = rgb("a7bbc6")
    # Preserve the section heading and legend after desaturating the drawing.
    g.text(7, 7, "-" * 146, INK)
    g.label(43, 39, "ASCII BYTES", TEAL, 24)
    g.label(117, 39, "BYTES + RGB INK", GOLD, 24)
    g.stroke((80, 10), (80, 40), INK, "|")
    g.put(80, 25, ">", GOLD)


def faces(g, u, d):
    title(g, 2, "Eyes, brows and mouth")
    for i, (mood, actor) in enumerate(
        [("worried", TRAVELER), ("smile", KEEPER), ("surprise", GUARD)]
    ):
        x = 30 + i * 50
        changed = u >= 0.58 + i * 1.25
        face(g, x, 25, actor, u + 0.74 * i, mood if changed else "calm", 1 - i if changed else 0)
        g.label(x, 41, mood.upper() if changed else "CALM", GOLD if changed else TEAL, 22)


def walk(g, u, d):
    title(g, 3, "Walking follows distance")
    x = 16 + 114 * step(u, 0, 5)
    for i in range(10, 151, 10):
        g.put(i, 39, "|", INK)
    g.text(6, 38, "=" * 148, INK)
    body(
        g, x, 37, TRAVELER, d.t, span(u, -0.2, 5.25, 0.78), x * 0.4, "wave" if u > 4.65 else "case"
    )
    g.label(80, 42, "x = %03d       phase = x * 0.4" % round(x), TEAL, 24)


def build():
    film = Film("lab", "", 16, {}, [], [(0, cells), (5, faces), (10, walk)], BG, None, 160, 45)
    film.title = "Inside the engine"
    film.show_title = False
    return film
