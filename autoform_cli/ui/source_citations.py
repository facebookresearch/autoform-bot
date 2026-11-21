"""The Cited by list render ends a source note's page with (#593).

Each published article whose ``## Sources`` links a note is listed on the note's page, under the heading of the
note its link names, or under the note as a whole, with the link's own label beside it, which gives the locator.
The section is written after the site's checks of each page, so a title and a label go into it only as the text the
site shows for them, escaped: no markup, link, image or HTML of theirs reaches the note.
"""

from __future__ import annotations

import html
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from urllib.parse import unquote, urlsplit

from ..graph import Graph, _containers
from ..markdown import frontmatter_end, render_html, render_tree

#: A heading the page shows, with its id and its HTML.
_HEADING = re.compile(r"<h[1-6]\b[^>]*\bid=\"([^\"]*)\"[^>]*>(.*?)</h[1-6]>", re.DOTALL)
_TAG = re.compile(r"<[^>]+>")
#: Math the site typesets, which a heading's or a label's text keeps as written, for the math extension to read.
_MATH = re.compile(r"<span class=\"arithmatex\">(.*?)</span>", re.DOTALL)
#: What Markdown, raw HTML, attribute lists or the math extension could read as markup in plain text.
_MARKUP = frozenset("\\`*_{}[]<>&$|~^")
#: The link a label is shown in, as the citing article shows it.
_LINK = re.compile(r"<a href=\"#\">(.*)</a>", re.DOTALL)

#: Per note, the fragment each citation names ("" for the note as a whole), with the citing article and its label.
Citations = Mapping[Path, Mapping[str, Sequence[tuple[str, str]]]]


def cited_notes(graph: Graph, published: Mapping[str, object]) -> dict[Path, dict[str, list[tuple[str, str]]]]:
    """The citations of each note, by its resolved path, from the articles in *published*.

    A chapter or part page, an article the roadmap's folders give children, is left out: its role is recorded, and
    it lists the notes of its part rather than citing a passage.
    """

    containers = _containers(graph)
    cited: dict[Path, dict[str, list[tuple[str, str]]]] = {}
    for node in graph.nodes.values():
        if node.id not in published or node.id in containers:
            continue
        for target, label in node.source_labels:
            try:
                parts = urlsplit(target)
                if parts.scheme or parts.netloc or not parts.path:
                    continue
                note = (node.path.parent / unquote(parts.path)).resolve()
            except (OSError, ValueError):
                # A malformed target, such as an unclosed IPv6 host or a NUL, names no note; the check that reads it
                # already warns, and render publishes it as written.
                continue
            cited.setdefault(note, {}).setdefault(unquote(parts.fragment), []).append((node.id, label))
    return cited


def cited_by(
    page: str,
    citations: Mapping[str, Sequence[tuple[str, str]]],
    *,
    graph: Graph,
    links: Mapping[str, str],
    order: Sequence[str],
) -> str:
    """The Cited by section for a note whose published Markdown is *page*.

    Citations are grouped by the heading their fragment names, in the page's order, after those of the note as a
    whole, which also take a fragment the page has no heading for. Articles follow the book's reading order.
    """

    lines = page.splitlines()
    headings = {
        anchor: _plain(inner)
        for anchor, inner in _HEADING.findall(render_html("\n".join(lines[frontmatter_end(lines) :])))
    }
    groups: dict[str, list[tuple[str, str]]] = {"": []}
    groups.update((anchor, []) for anchor in headings)
    for fragment, cited in citations.items():
        groups[fragment if fragment in headings else ""].extend(cited)
    place = {node_id: index for index, node_id in enumerate(order)}
    count = len({node_id for cited in groups.values() for node_id, _ in cited})
    cite = "article cites" if count == 1 else "articles cite"
    out = ["## Cited by", "", f"{count} {cite} this note in their Sources.", ""]
    for anchor, cited in groups.items():
        if not cited:
            continue
        depth = ""
        if anchor:
            out.append(f"- [{headings[anchor]}](#{anchor})")
            depth = "    "
        for node_id, label in sorted(cited, key=lambda item: (place.get(item[0], len(place)), item[0])):
            title, shown = _title(graph.nodes[node_id].title), _label(label)
            out.append(f"{depth}- [{title}]({links[node_id]})" + (f": {shown}" if shown else ""))
    return "\n".join(out) + "\n"


def _label(label: str) -> str:
    """A link's authored label as the text the site shows in the link, in Markdown that shows the same."""

    return _shown(label, f"[{label}](#)", _LINK, 1)


def _title(title: str) -> str:
    """An article's authored title as the text the site shows in its heading, in Markdown that shows the same."""

    return _shown(title, f"# {title}", _HEADING, 2)


def _shown(text: str, source: str, element: re.Pattern[str], group: int) -> str:
    """*text*, written as *source*, as the text the site shows in the *element* it converts *source* to.

    Raw HTML in *text* could forge anything, a formula's span among them, so text holding any is shown as typed,
    as the site shows a page holding it. Otherwise only the converter wrote the HTML, and its formulas are kept.
    """

    if render_tree(source, allow_html=False) is None:
        return _literal(" ".join(text.split()))
    shown = element.search(render_html(source))
    return _plain(shown.group(group)) if shown else _literal(" ".join(text.split()))


def _plain(inner: str) -> str:
    """HTML as Markdown text that shows the same: its typeset math as written, the rest as escaped text."""

    pieces, end = [], 0
    for math in _MATH.finditer(inner):
        pieces += [_escaped(inner[end : math.start()]), html.unescape(math.group(1))]
        end = math.end()
    return " ".join("".join([*pieces, _escaped(inner[end:])]).split())


def _literal(text: str) -> str:
    """*text* as typed, with every character Markdown, raw HTML or the math extension could read written as a
    character reference."""

    return "".join(f"&#{ord(character)};" if character in _MARKUP else character for character in text)


def _escaped(fragment: str) -> str:
    """The text of an HTML *fragment*, with every character Markdown, raw HTML or the math extension could read as
    markup written as a character reference."""

    return _literal(html.unescape(_TAG.sub("", fragment)))
