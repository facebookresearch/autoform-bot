"""Check and render warn where the site prints a page's layout otherwise than an editor shows it (#908)."""

from __future__ import annotations

from pathlib import Path

import pytest

from autoform_cli.__main__ import main
from autoform_cli.ui.publishable import layout_warnings
from tests.ui.test_site_math import _vault, _with_base_notes, _with_narrative

_FOLDED_FIX = (
    "the site typesets $$...$$ only as a block of its own, so give each a blank line above and below, "
    "with nothing else on its $$ lines, indented as its list item's text when in one"
)
_GLUED = (
    "a list directly under a line of text prints as that paragraph's text, markers included; "
    "put a blank line above the list"
)


def _warnings(text: str) -> tuple[str, ...]:
    return layout_warnings(text, [text])


def test_a_display_under_a_line_of_text_is_named() -> None:
    """The issue's two displays: one prints inline between two $, the other
    is never typeset."""

    text = (
        "The sum satisfies\n$$a^2 + b^2 = c^2$$\nfor every triple.\n\n"
        "The set is\n$$\nB = \\{0\\}\n$$\nwith one point.\n"
    )

    assert _warnings(text) == (
        f"lines 2, 7: display formulas print as text: $$a^2 + b^2 = c^2$$, $$ B = {{0}} $$; {_FOLDED_FIX}",
    )


@pytest.mark.parametrize(
    ("text", "quoted", "line"),
    [
        ("- an item\n  $$x = 1$$\n- another\n", "$$x = 1$$", 2),
        ("Inline $a$ and then $$y$$ mid-sentence.\n", "$$y$$", 1),
        ("> A quote\n> $$x + 1$$\n> goes on.\n", "$$x + 1$$", 2),
    ],
)
def test_a_display_folded_anywhere_is_named(text: str, quoted: str, line: int) -> None:
    assert _warnings(text) == (f"line {line}: display formulas print as text: {quoted}; {_FOLDED_FIX}",)


@pytest.mark.parametrize(
    "text",
    [
        "The set is\n\n$$\nB = \\{0\\}\n$$\n\nwith one point.\n",
        "Text.\n\n$$a = b$$\n\nMore.\n",
        "- an item\n\n    $$x = 1$$\n\n- another\n",
        "Two $a$$b$ formulas side by side.\n",
        "A price of \\$\\$ and code `$$x$$`.\n",
        "```\ntext\n$$x$$\n```\n",
    ],
)
def test_a_display_of_its_own_or_a_dollar_shown_as_typed_is_not_named(text: str) -> None:
    assert _warnings(text) == ()


def test_a_list_glued_to_its_lead_in_line_and_one_not_starting_at_1_are_named() -> None:
    """The issue's lists: CommonMark lets a bullet with content, or 1., start
    a list under a paragraph line, and the site's converter does not; and the
    site numbers every list from 1."""

    text = (
        "This chapter uses two conventions:\n- sums over the empty set are zero\n- indices are **natural**\n\n"
        "0. the empty case\n1. the single case\n\n"
        "Text\n* a [linked](page.md) star\n1. one\n2. two, which CommonMark does not let start a list\n"
    )

    assert _warnings(text) == (
        f"lines 2, 3, 9, 10: {_GLUED}",
        "line 5: numbered lists that start at 0 are numbered from 1 on the site; number each from 1",
    )


@pytest.mark.parametrize(
    "text",
    [
        "Intro:\n\n- a\n- b\n\n1. x\n2. y\n",
        "A line\n2. that CommonMark does not let interrupt it\n",
        "A line\n-\nwith a bare dash.\n",
        "1. one\n\n3. a later item of the same list\n",
    ],
)
def test_a_list_the_site_prints_as_an_editor_shows_it_is_not_named(text: str) -> None:
    assert _warnings(text) == ()


def test_check_names_each_published_part_and_keeps_its_exit_status(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A chapter is read a stretch at a time and a leaf by its boxes, each
    warning naming the line in its file; none fails check."""

    blueprint = _vault(tmp_path)
    _with_narrative(blueprint, "## Definitions\n\nThe sum satisfies\n$$a = b$$\nfor all.\n\n- [Base](base.md)")
    _with_base_notes(blueprint, "Text\n- one\n- two")

    assert main(["check", str(blueprint)]) == 0
    out = capsys.readouterr().out
    assert f"warning: roadmap: line 11: display formulas print as text: $$a = b$$; {_FOLDED_FIX}" in out
    assert f"warning: base: lines 8, 9: {_GLUED}" in out


def test_a_page_shown_as_typed_gets_no_layout_warning(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Render shows such a page as typed, so its layout is never printed."""

    blueprint = _vault(tmp_path)
    _with_base_notes(blueprint, "Some <b>bold</b>, and\n$$a = b$$\nfolded.")

    assert main(["check", str(blueprint)]) == 0
    out = capsys.readouterr().out
    assert "base: the site shows it as typed until these are fixed" in out
    assert "display formulas print as text" not in out
