"""Generate a private, standalone recording sheet from one or more Film objects."""

import json
from dataclasses import asdict
from pathlib import Path


def build(films, out):
    data = [
        dict(title=f.title, slug=f.slug, roles=f.roles, cues=[asdict(c) for c in f.cues])
        for f in films
    ]
    payload = json.dumps(data, ensure_ascii=True).replace("<", r"\u003c")
    template = Path(__file__).with_name("booth.html").read_text(encoding="utf-8")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(template.replace("/*STORIES*/[]", payload).encode("utf-8"))
