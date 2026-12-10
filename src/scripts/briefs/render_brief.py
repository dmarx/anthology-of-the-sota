# src/scripts/briefs/render_brief.py
"""Render one brief for a run, from the tree as it stands (ADR-tmpj1gpz).

A brief's page, `docs/briefs/<name>.md`, is regenerated on `main` only. A
lead whose branch changes a brief's template or the standing instructions
renders the brief here and points the worker at the rendered file. It
renders the configured `brief` view for that term, exactly as `luria index`
would, and writes nothing else.

    python3 src/scripts/briefs/render_brief.py file-paper /path/in/scratchpad/file-paper.md

Run it from the repository root. With no output path it prints the page.
"""
from pathlib import Path

import fire


class UnknownBrief(LookupError):
    """No term of the `briefs` vocabulary has this name."""


def render(name: str) -> str:
    """The page of brief `name`, rendered from the tree."""
    from luria import views
    from luria.config import current

    for view in current().views.values():
        if view.each == "briefs" and view.output.name == f"{name}.md":
            return views.render(view)
    raise UnknownBrief(f"no brief named {name!r}: not a term of the `briefs` vocabulary")


def main(name: str, out: str = "") -> None:
    text = render(name)
    if out:
        Path(out).write_text(text, encoding="utf-8")
        print(f"rendered {name} to {out}")
    else:
        print(text, end="")


if __name__ == "__main__":
    fire.Fire(main)
