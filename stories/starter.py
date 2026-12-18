"""Copy with python studio.py new my_story. Edit the copy to tell your own story."""

from ink.actors import TRAVELER, body, portrait
from ink.grid import span, step
from ink.timeline import Film


def wide(g, u, ctx):
    # u is time since this cut. ctx.t is time since the opening frame.
    x = 14 + 31 * step(u, 0, 3.2)
    g.text(0, 51, "=" * g.w, "478a9f")
    g.stamp(61, 13, ["    *", "  .   .", "*   +   *"], "ffd383")
    body(
        g,
        x,
        50,
        TRAVELER,
        ctx.t,
        walk=span(u, -0.5, 3.4, 0.5),
        phase=x * 0.4,
        pose="wave" if u > 3.2 else "rest",
        mouth=ctx.mouth("Traveler"),
    )


def close(g, u, ctx):
    mood = "surprise" if u < 1.5 else "smile"
    portrait(g, 42, 27, TRAVELER, ctx.t, mood, 1, ctx.mouth("Traveler"))


def build():
    return Film(
        "starter",
        "A little light",
        10,
        roles={"Traveler": "86e0cb"},
        cues=[
            ("t01", 0.5, 3.6, "Traveler", "Is anyone up there?", "Call out."),
            ("t02", 4.6, 6.9, "Traveler", "Oh. Hello.", "The star blinked."),
        ],
        shots=[(0, wide), (4, close)],
        paper="0b1425",
        accent="86e0cb",
    )
