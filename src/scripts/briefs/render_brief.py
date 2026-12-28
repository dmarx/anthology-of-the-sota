# src/scripts/briefs/render_brief.py
"""Render one brief for a run, from the tree as it stands (ADR-069).

A brief's page, `docs/briefs/<name>.md`, is published on `main` only. A lead
whose branch changes a brief (its document in `record/briefs.d/`, or the
standing instructions in `record/passages.d/`) renders the brief here and
points the worker at the rendered file. It runs mantle's own publication, as
CI does, into a temporary directory and copies out the one page, so a brief is
laid out by one implementation and nothing is written into the tree.

    python3 src/scripts/briefs/render_brief.py file-paper /path/in/scratchpad/file-paper.md --mantle ~/mantle

Run it from the repository root, with luria installed. `--mantle`, or the
MANTLE environment variable, names a checkout of dmarx/mantle that has had
`pip install -e .` and `npm ci` run in it; CI uses its `main`, so pull it
first. With no output path it prints the page.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import fire


class UnknownBrief(LookupError):
    """No BRIEF document has this name as its slug."""


class NoMantle(FileNotFoundError):
    """No mantle checkout was named, or the one named is not one."""


def mantle_home(mantle: str = "") -> Path:
    """The mantle checkout to publish with."""
    named = mantle or os.environ.get("MANTLE", "")
    home = Path(named).expanduser().resolve()
    if not named or not (home / "scripts/publish.mjs").is_file():
        raise NoMantle(
            "name a mantle checkout with --mantle or MANTLE:\n"
            "  git clone https://github.com/dmarx/mantle <dir> && cd <dir>\n"
            "  pip install -e . && npm ci")
    return home


def publish(root: Path, home: Path, tmp: Path) -> Path:
    """Write the record's pages under `tmp`, as mantle's publish action does."""
    build, out = tmp / "build", tmp / "out"
    build.mkdir()
    for stub in (root / "record").glob("*/README.stub"):  # read from its root
        target = out / stub.relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(stub, target)
    db, meta, data = build / "record.sqlite", build / "meta.json", build / "data"
    for cwd, *cmd in (
        (root, "luria", "export", "-o", db),
        (home, sys.executable, "-m", "mantle.record_meta", "--root", root, "--out", meta),
        (home, sys.executable, "-m", "mantle.make_data", "--db", db, "--meta", meta,
         "--views", root / "views.yaml", "--out", data, "--root", root),
        (home, "node", "scripts/publish.mjs", "--data", data, "--root", out),
    ):
        done = subprocess.run([str(c) for c in cmd], cwd=cwd, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if done.returncode:
            raise RuntimeError(f"{' '.join(map(str, cmd))} failed:\n{done.stdout}")
    return out


def render(name: str, mantle: str = "") -> str:
    """The page of brief `name`, laid out by mantle from the tree."""
    home = mantle_home(mantle)
    with tempfile.TemporaryDirectory() as tmp:
        pages = publish(Path.cwd(), home, Path(tmp)) / "docs/briefs"
        names = sorted(p.stem for p in pages.glob("*.md") if p.stem != "README")
        if name not in names:
            raise UnknownBrief(f"no brief named {name!r}; the briefs are {', '.join(names)}")
        return (pages / f"{name}.md").read_text(encoding="utf-8")


def main(name: str, out: str = "", mantle: str = "") -> None:
    try:
        text = render(name, mantle)
    except (NoMantle, UnknownBrief) as problem:
        sys.exit(f"render_brief: {problem}")
    if out:
        Path(out).write_text(text, encoding="utf-8")
        print(f"rendered {name} to {out}")
    else:
        print(text, end="")


if __name__ == "__main__":
    fire.Fire(main)
