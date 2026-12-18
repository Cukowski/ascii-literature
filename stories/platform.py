"""Forty Minutes. Snow, a station clock and two strangers."""

from math import cos, pi, sin
from random import Random

from ink.actors import KEEPER, TRAVELER, body, portrait
from ink.grid import mix, span, step, tween
from ink.timeline import Film

BG = "061420"
IRON = "25485d"
RIM = "63919d"
ICE = "b3ddd9"
LIGHT = "ffe6ac"
AMBER = "eb9c4d"
AQUA = "73e3d2"


def snow(g, t, front=False):
    rng = Random(76 if front else 50)
    for i in range(24 if front else 173):
        speed = rng.uniform(3, 6) * (1.55 if front else 1)
        x = round((rng.random() * 90 + t * 1.24 + sin(t * 0.72 + i) * 1.3) % 90)
        y = round((rng.random() * 56 + speed * t) % 56)
        if front and 12 < x < 71 and 10 < y < 45:
            continue
        g.put(x, y, "*" if i % 7 == 0 else ".", mix(IRON, ICE, rng.uniform(0.25, 0.83)))


def sky(g, t):
    rng = Random(165)
    for j in range(10, 38):
        s = "".join(rng.choice(".. ' :   , ") for _ in range(90))
        g.text(0, j, s, mix(BG, "254c67", (j - 10) / 28))
    for x in range(-1, 92, 7):
        y = rng.randint(19, 28)
        g.rect(x, y, 7, 37 - y, ":: ", "19344a")
        g.text(x, y, "_______", RIM)
        for k in range(y + 1, 36, 2):
            g.text(x + 1, k, "::   :" if k % 4 else "|  ::", mix(IRON, AMBER, rng.random() ** 5))
    snow(g, t)


def clock(g, x, y, r, t):
    # A clock face drawn on the text lattice, with a working second hand.
    g.oval(x, y, r + 2, r // 2 + 1, "#%", IRON, AMBER)
    g.oval(x, y, r, r // 2, " ", BG, ICE)
    for k in range(60):
        a = k * pi / 30
        if r < 14 and k % 5:
            continue
        g.put(
            x + sin(a) * (r - 1),
            y - cos(a) * (r - 1) * 0.5,
            "o" if k % 5 == 0 else ".",
            LIGHT if k % 5 == 0 else RIM,
        )
    if r >= 14:
        for i in range(1, 13):
            a = i * pi / 6
            g.center(x + sin(a) * (r - 4), y - cos(a) * (r - 4) * 0.5, str(i), LIGHT)
    for a, length, c in [
        (5.79, 0.49, ICE),
        (4.18, 0.71, ICE),
        ((int(t) + 12) * pi / 30, 0.81, AMBER),
    ]:
        g.stroke((x, y), (x + length * r * sin(a), y - length * r * cos(a) * 0.5), c)
    g.put(x, y, "@", LIGHT)


def lamp(g, x, y, t):
    g.stroke((x, 8), (x, y - 2), IRON, "|")
    g.stamp(x - 4, y - 2, ["  .---.", " /#####\\", "/#######\\", " '-----'"], AMBER, True)
    g.center(x, y, "@@@@@@@", LIGHT)
    g.glow(x, y, 16, AMBER, 0.65 + 0.05 * sin(6 * t))


def station(g, t, train=False, clock_x=44):
    sky(g, t)
    if train:
        shift = -round(103 * step(t, -1, 5.1))
        for x in range(shift, shift + 86, 17):
            g.rect(x, 22, 17, 14, "%:", "2a5666")
            g.text(x, 22, "=================", ICE)
            g.text(x, 23, "-----------------", AMBER)
            for i in range(4):
                g.text(x + 2, 24 + i, "|##%##|##%##|", LIGHT if x % 3 else AMBER)
            g.text(x, 30, "=================", AMBER)
            g.text(x, 35, "_(@)______(@)____", RIM)
        g.center(shift + 85, 32, "(*)", "ff6749")
    for j in range(36, 55):
        g.text(
            0,
            j,
            ("____.________|______" * 5)[:90] if j % 3 == 0 else (".       :   .   " * 6)[:90],
            mix(IRON, BG, (j - 36) / 22),
        )
    g.text(0, 37, "=" * 90, RIM)
    for x in (-5, 11, 29, 60, 78, 94):
        g.stroke((45 + (x - 45) * 0.46, 38), (x, 53), IRON)
    g.text(0, 8, "=" * 90, IRON)
    for x in range(-3, 95, 16):
        g.path([(x, 8), (x + 8, 12), (x + 16, 8)], IRON)
    g.text(0, 12, "=" * 90, RIM)
    for x in (4, 84):
        g.rect(x, 13, 3, 28, "|:|", IRON)
        g.path([(x, 19), (x + (-1 if x > 45 else 1) * 12, 12)], RIM)
    g.stroke((clock_x, 9), (clock_x, 17), RIM, "|", 2)
    clock(g, clock_x, 20, 10, t)
    for x in [16, 72]:
        lamp(g, x, 17, t)
    g.text(0, 53, "=" * 90, IRON)
    g.text(0, 54, "-" * 90, "152e42")


def longshot(g, u, d):
    t = d.t
    station(g, t, t < 5.2)
    if t < 11:
        x = tween(t, (0, 10), (2.4, 25))
        walk = span(t, -0.6, 2.52, 0.62)
        y = 64
    elif t < 40:
        x, y, walk = 24, 63, 0
    else:
        x = tween(t, (40, 24), (42, 28), (45, 32), (47.3, 17), (50.5, -12))
        y = tween(t, (40, 63), (43.3, 55), (45, 54), (47.6, 35), (50.5, 6))
        walk = span(t, 40, 44, 0.61) + span(t, 45.1, 50.7, 0.58)
    body(
        g,
        x,
        49,
        TRAVELER,
        t,
        walk,
        x * 0.44,
        "case",
        1 if t < 45.15 else -1,
        "smile" if t > 43.7 else "calm",
        d.mouth("Eli"),
    )
    pose = (
        "wave"
        if 4.0 < t < 6.4
        else "point"
        if 11 < t < 13.7
        else "offer"
        if 42 < t < 45.3
        else "rest"
    )
    body(
        g,
        y,
        48,
        KEEPER,
        t,
        walk if t > 40 else 0,
        y * 0.44,
        pose,
        -1,
        "smile" if t > 38 else "calm",
        d.mouth("Mae"),
    )
    snow(g, t, True)


def close(g, u, d, mae):
    t = d.t
    sky(g, t)
    for x in [6, 81]:
        g.rect(x - 1, 8, 3, 45, "|:|", IRON)
        lamp(g, x + (-5 if x > 40 else 5), 14, t)
    g.rect(0, 39, 90, 15, "_.. ", IRON)
    if mae:
        mood = (
            "smile"
            if t < 9 or t > 37
            else "sad"
            if 21 < t < 26
            else "worried"
            if t < 31
            else "calm"
        )
        nod = 1.6 * span(t, 22, 26, 1) - 0.9 * span(t, 37, 44, 0.65)
        portrait(g, 44, 28, KEEPER, t, mood, -1, d.mouth("Mae"), 22.5 < t < 25.5, nod, 4.2 < t < 6)
    else:
        mood = (
            "wry"
            if t < 11
            else "worried"
            if t < 21
            else "sad"
            if t < 36
            else "smile"
            if t > 43
            else "calm"
        )
        down = 28 < t < 35 or 36 < t < 37.4
        nod = 1.7 * span(t, 27, 36.4, 1.3) + span(t, 39, 40, 0.35)
        portrait(g, 39, 28, TRAVELER, t, mood, -1 if 33 < t < 34 else 1, d.mouth("Eli"), down, nod)
    snow(g, t, True)


def mae(g, u, d):
    close(g, u, d, True)


def eli(g, u, d):
    close(g, u, d, False)


def watch(g, u, d):
    sky(g, d.t)
    for i in (38, 45):
        g.stroke((i, 7), (i, 14), RIM, "|", 2)
    clock(g, 42, 29, 29, d.t)
    g.center(42, 49, "[    P L A T F O R M    3    ]", ICE)
    snow(g, d.t, True)


def build():
    film = Film(
        "platform",
        "Forty Minutes",
        50,
        {"Eli": AQUA, "Mae": "ffbb93"},
        [
            (
                "e01",
                0.29,
                3.98,
                "Eli",
                "You can go home now. I'm the last one.",
                "Calling to a stranger. Carry a heavy bag.",
            ),
            ("m01", 4.38, 6.88, "Mae", "I'm in no hurry.", "A small, unforced smile."),
            ("e02", 7.46, 10.38, "Eli", "Who are you waiting for?", "He expects a name."),
            ("m02", 11.03, 13.4, "Mae", "See that clock?", "Point. Let him look."),
            (
                "m03",
                13.99,
                18.79,
                "Mae",
                "When I first came here, I stood under it for an hour.",
                "Remember the platform. Keep it matter of fact.",
            ),
            ("e03", 19.12, 21.42, "Eli", "Were they that late?", "Genuine surprise."),
            ("m04", 22.11, 24.82, "Mae", "Nobody was coming.", "Let the last word fall."),
            (
                "m05",
                25.34,
                30.12,
                "Mae",
                "I just wanted the others to think somebody was.",
                "Quiet confession. Let Eli have the silence.",
            ),
            ("m06", 31.01, 33.66, "Mae", "How long have you been here?", "Ask gently."),
            ("e04", 34.52, 36.68, "Eli", "Forty minutes.", "He has just understood."),
            ("m07", 37.19, 39.13, "Mae", "What's your name?", "A little warmth."),
            ("e05", 39.45, 40.64, "Eli", "Eli.", "A name, barely audible. Say EE-lie."),
            (
                "m08",
                41.58,
                44.78,
                "Mae",
                "Welcome home, Eli.",
                "A greeting he can believe. Say EE-lie.",
            ),
        ],
        [
            (0, longshot),
            (4, mae),
            (7.13, eli),
            (10.75, longshot),
            (13.5, watch),
            (16.4, mae),
            (18.9, eli),
            (21.72, mae),
            (27.82, eli),
            (30.75, mae),
            (33.75, eli),
            (36.93, mae),
            (39.24, eli),
            (40.8, longshot),
            (43.12, eli),
            (45.13, longshot),
        ],
        BG,
        AQUA,
    )
    from .noises import station as sound_design

    film.effects = sound_design
    return film
