"""Optional effects made with arithmetic, oscillators and seeded noise. No samples."""

import numpy as np

from ink.sound import RATE, samples, taper


class Sound:
    def __init__(self, out):
        self.out = out
        self.rng = np.random.default_rng(855)

    def place(self, start, x, db, pan=0):
        i = samples(start)
        x = x[: len(self.out) - i]
        x = taper(x, 0.009)
        x = x * 10 ** (db / 20) / max(1e-8, np.max(abs(x)))
        self.out[i : i + len(x)] += x[:, None] * np.sqrt([1 - pan, 1 + pan])

    def air(self, t, d, level, hz, pan=0):
        n = samples(d)

        # Interpolated noise at two time scales approximates moving air.
        def wind(f):
            v = self.rng.normal(size=int(f * d) + 3)
            return np.interp(np.arange(n) * f / RATE, np.arange(len(v)), v)

        a = wind(hz) - wind(hz * 0.65) * 0.34
        a *= np.sin(np.linspace(0, np.pi, n)) ** 1.4
        self.place(t, a, level, pan)

    def ping(self, t, hz, d, volume, pan=0, rough=0):
        x = np.arange(samples(d)) / RATE
        a = (
            np.sin(2 * np.pi * hz * x)
            + 0.32 * np.sin(2 * np.pi * hz * 2.02 * x)
            + 0.14 * np.sin(2 * np.pi * hz * 3.03 * x)
        )
        a += rough * self.rng.normal(size=len(x))
        self.place(t, a * np.exp(-6 * x / d), volume, pan)


def station(bus):
    s = Sound(bus)
    for t in range(0, 48, 5):
        s.air(t, 7, -34, 355, -0.33)
        s.air(t, 0.94 * 7, -36, 770, 0.30)
    s.air(0, 5, -18, 180, 0.1)
    for i in range(9):
        j = 0.25 + i * 0.42
        s.ping(j, 80, 0.38, -18 - i * 0.9, 0.4 - i * 0.09, 0.24)
        s.ping(j + 0.115, 114, 0.32, -21 - i * 0.92, 0.38 - i * 0.09, 0.19)
    for j in (2.27, 2.95):
        s.ping(j, 696, 2, -27, 0.1)
        s.ping(j, 1035, 1.35, -31, 0.05)
    for i in range(5, 45):
        s.ping(
            i + 0.01,
            [730, 980][i % 2],
            0.097,
            -24 if 13 <= i < 19 or 29 <= i < 36 else -37,
            0,
            0.29,
        )
    for i in range(9):
        s.ping(45.27 + i * 0.47, 110, 0.24, -23 - i * 0.55, -0.15, 0.21)
        s.air(45.27 + i * 0.47, 0.19, -30, 2250)


def towers(bus):
    s = Sound(bus)
    for t in range(0, 46, 5):
        s.air(t, 7, -35, 260)
    for i in range(6):
        j = 0.19 + i * 0.492
        s.ping(j, 124, 0.34, -22, 0, 0.13)
        s.ping(j + 0.084, 1348, 0.30, -30, 0.05, 0.07)
    for j in [4.1, 8.15, 18.42, 23.12, 28.76, 33.09, 35.04]:
        s.air(j, 0.88, -25, 630, 0.19)
        s.ping(j + 0.07, 74, 0.81, -31, 0.1, 0.02)
    for j in np.arange(36.2, 46.0, 1.88):
        s.air(j, 1.26, -18, 181, -0.12)
        s.air(j + 0.12, 0.8, -26, 1004, 0.17)
    for j in (37, 40, 43):
        s.air(j, 4, -29, 4400, 0.25)
        s.air(j + 0.12, 3.8, -27, 760, -0.25)
    for j in [44.3, 44.54, 44.9]:
        s.ping(j, 1197, 0.39, -33, 0.23)
