"""Rebuild the repository header with python -m docs.cover."""

from pathlib import Path

from ink.actors import GUARD, KEEPER, TRAVELER, face
from ink.dragon import head
from ink.grid import Grid
from ink.raster import render

g = Grid(210, 41, "081421")
face(g, 26, 21, TRAVELER, 3, "worried", 1)
face(g, 72, 21, KEEPER, 1, "smile", -1)
face(g, 120, 21, GUARD, 2, "surprise", 1)
head(g, 148, 23, 1, mood="soft")
for x, word, color in [
    (26, "ELI", "74e0ce"),
    (72, "MAE", "f9b698"),
    (120, "KNIGHT", "ffbd65"),
    (173, "DRAGON", "99eac4"),
]:
    g.label(x, 38, word, color, 19)
render(g, 1680).save(Path(__file__).with_name("cast.png"))
