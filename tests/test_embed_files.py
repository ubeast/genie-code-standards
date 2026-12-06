"""Tests for docs/embed_files.py, which copies the real README, HANDOFF and CHANGELOG into the pitch deck.

The last test is the guard: it fails whenever the deck's copies fall behind the real files. Fix it by running
`python docs/embed_files.py` from the repo's top folder.
"""

import html
import re
import sys
from pathlib import Path

import pytest

DOCS_DIR: Path = Path(__file__).resolve().parent.parent / "docs"
if str(DOCS_DIR) not in sys.path:
    sys.path.insert(0, str(DOCS_DIR))

import embed_files as ef  # noqa: E402  (must come after the path change above)

PAGE: str = f"<html><body>before\n{ef.START_MARKER}\nold\n{ef.END_MARKER}\nafter</body></html>"


def templates(page: str) -> dict[str, str]:
    """Return {file name: text} read back out of the page the way a browser would decode it."""
    found: list[tuple[str, str]] = re.findall(r'<template data-file="([^"]+)">(.*?)</template>', page, flags=re.S)
    return {html.unescape(name): html.unescape(text) for name, text in found}


def test_embed_replaces_only_the_block() -> None:
    page: str = ef.embed(PAGE, {"README.md": "# Title"})
    assert page.startswith("<html><body>before\n")
    assert page.endswith("\nafter</body></html>")
    assert "old" not in page
    assert templates(page) == {"README.md": "# Title"}


def test_embed_round_trips_text_that_looks_like_html() -> None:
    tricky: str = "Use `<name>` & </template> <script>alert(1)</script>\n| a | b |"
    assert templates(ef.embed(PAGE, {"HANDOFF.md": tricky})) == {"HANDOFF.md": tricky}


def test_embed_is_idempotent() -> None:
    once: str = ef.embed(PAGE, {"CHANGELOG.md": "x"})
    assert ef.embed(once, {"CHANGELOG.md": "x"}) == once
    assert ef.is_current(once, {"CHANGELOG.md": "x"})
    assert not ef.is_current(once, {"CHANGELOG.md": "y"})


def test_embed_refuses_a_page_without_markers() -> None:
    with pytest.raises(ValueError, match="markers"):
        ef.embed("<html></html>", {"README.md": "x"})


def test_read_files_reads_in_tab_order(tmp_path: Path) -> None:
    for name in ef.EMBEDDED_FILES:
        (tmp_path / name).write_text(f"text of {name}", encoding="utf-8")
    assert list(ef.read_files(tmp_path)) == list(ef.EMBEDDED_FILES)


def test_deck_has_the_current_files() -> None:
    page: str = ef.DECK.read_text(encoding="utf-8")
    assert ef.is_current(page, ef.read_files(ef.REPO_ROOT)), (
        "The pitch deck's copies of README/HANDOFF/CHANGELOG are out of date. Run: python docs/embed_files.py"
    )
