# tests/test_render_brief.py
"""Render a real brief from the tree, so the test runs against the BRIEF and
passage documents as they stand on the branch (ADR-069). Publishing needs a
mantle checkout, named by the MANTLE environment variable; without one those
tests skip."""
import os
from pathlib import Path

import pytest

from scripts.briefs import render_brief as rb

ROOT = Path(__file__).resolve().parents[1]
needs_mantle = pytest.mark.skipif(not os.environ.get("MANTLE"),
                                  reason="MANTLE names no mantle checkout")


@pytest.fixture(autouse=True)
def _at_root(monkeypatch):
    monkeypatch.chdir(ROOT)


@pytest.fixture(scope="module")
def pages(tmp_path_factory):
    return rb.publish(ROOT, rb.mantle_home(), tmp_path_factory.mktemp("mantle")) / "docs/briefs"


@needs_mantle
def test_renders_with_its_standing_instructions(pages):
    text = (pages / "file-paper.md").read_text()
    assert "# File one paper into the anthology" in text
    assert "## Standing instructions" in text
    assert "Every worker, whatever its brief" in text        # all workers
    assert "Workers that create record entries" in text      # writers
    assert "Workers that read and report" not in text        # not readers
    assert text.index("## Standing instructions") < text.index("## Parameters")


@needs_mantle
def test_a_reader_gets_the_readers_instructions(pages):
    text = (pages / "practice-sweep.md").read_text()
    assert "Workers that read and report" in text
    assert "Workers that create record entries" not in text


@needs_mantle
def test_parameters_survive_rendering(pages):
    text = (pages / "file-paper.md").read_text()
    assert "{PAPER}" in text and "{FOCUS}" in text


@needs_mantle
def test_unknown_brief_is_refused():
    with pytest.raises(rb.UnknownBrief, match="file-paper"):
        rb.render("no-such-brief")


@needs_mantle
def test_writes_the_file_and_nothing_in_the_tree(tmp_path):
    before = (ROOT / "docs/briefs/file-paper.md").stat().st_mtime_ns
    out = tmp_path / "b.md"
    rb.main("file-paper", str(out))
    assert "## Standing instructions" in out.read_text()
    assert (ROOT / "docs/briefs/file-paper.md").stat().st_mtime_ns == before


def test_a_missing_mantle_says_how_to_get_one(monkeypatch, tmp_path):
    monkeypatch.delenv("MANTLE", raising=False)
    with pytest.raises(rb.NoMantle, match="git clone"):
        rb.mantle_home()
    with pytest.raises(rb.NoMantle):
        rb.mantle_home(str(tmp_path))
