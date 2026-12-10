# tests/test_render_brief.py
"""Render a real brief from the tree, so the test runs against luria.yaml
and the templates as they stand on the branch (ADR-tmpj1gpz)."""
import os
from pathlib import Path

import pytest

from scripts.briefs import render_brief as rb

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _at_root():
    here = Path.cwd()
    os.chdir(ROOT)
    yield
    os.chdir(here)


def test_renders_with_its_standing_instructions():
    text = rb.render("file-paper")
    assert "# Brief: file one paper into the anthology" in text
    assert "## Standing instructions" in text
    assert "Every worker, whatever its brief" in text        # the class `all`
    assert "Workers that create record entries" in text      # the writer class
    assert "Workers that read and report" not in text
    assert "{{" not in text and "{%" not in text


def test_parameters_survive_rendering():
    text = rb.render("file-paper")
    assert "{PAPER}" in text and "{FOCUS}" in text


def test_unknown_brief_is_refused():
    with pytest.raises(rb.UnknownBrief):
        rb.render("no-such-brief")


def test_writes_the_file(tmp_path):
    out = tmp_path / "b.md"
    rb.main("file-paper", str(out))
    assert "## Standing instructions" in out.read_text()
