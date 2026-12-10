"""The files a project's ``mkdocs.yml`` keeps off its site with ``exclude_docs``.

MkDocs matches each file's path below ``docs_dir`` against the setting's
gitignore-style patterns with pathspec's ``GitIgnoreSpec``, and builds and
copies no file that matches. Render's output is that ``docs_dir``, and a file
copied there keeps its path below the blueprint, so the same matcher, given
that path, says whether MkDocs would leave the copy out.
"""

from __future__ import annotations

from pathlib import Path

import yaml
from pathspec.gitignore import GitIgnoreSpec

#: The configurations ``mkdocs build`` reads from a project's root, the first that exists: ``autoform init`` writes
#: the first, beside the blueprint.
MKDOCS_CONFIGS = ("mkdocs.yml", "mkdocs.yaml")


class _Tagged:
    """A value under a tag render does not resolve, such as MkDocs' ``!ENV``."""

    __slots__ = ("tag",)

    def __init__(self, tag: str) -> None:
        self.tag = tag


class _Loader(yaml.SafeLoader):
    """``yaml.safe_load``'s loader, which reads a value under a tag it does not
    know, such as MkDocs' ``!ENV`` or a theme's ``!!python/name:``, as that tag
    alone, running nothing."""


_Loader.add_multi_constructor("", lambda _loader, _suffix, node: _Tagged(node.tag))


def excluded_docs(project: Path) -> tuple[GitIgnoreSpec | None, list[str]]:
    """The ``exclude_docs`` patterns of the MkDocs configuration in *project*,
    or None when there is none or it sets none, and a warning for each part of
    it render cannot read or apply. MkDocs refuses some such configurations and
    reads others render does not follow; either way render goes on and leaves
    out nothing for what it did not apply."""

    for name in MKDOCS_CONFIGS:
        settings, problem = _load(project / name)
        if problem is not None:
            return None, [_unread(name, problem)]
        if settings is None:
            continue
        warnings = _inherited(project, name, settings)
        patterns = settings.get("exclude_docs")
        if patterns is None:
            return None, warnings
        if isinstance(patterns, _Tagged):
            problem = f"sets exclude_docs with the tag {patterns.tag}, which render does not resolve"
        elif not isinstance(patterns, str):
            problem = "sets exclude_docs to something other than a multiline string"
        else:
            try:
                return GitIgnoreSpec.from_lines(patterns.splitlines()), warnings
            except ValueError as error:
                problem = f"sets exclude_docs to a pattern MkDocs refuses ({error})"
        return None, [*warnings, _unread(name, problem)]
    return None, []


def _load(path: Path) -> tuple[dict[object, object] | None, str | None]:
    """The settings of the configuration at *path*, or why they cannot be read;
    neither when there is no such file."""

    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, None
    except OSError as error:
        return None, f"cannot be read ({error.strerror or error})"
    except UnicodeError:
        return None, "is not UTF-8 text"
    try:
        settings = yaml.load(text, Loader=_Loader)
    # Besides its own errors, PyYAML raises a ValueError for a date that does not exist, a KeyError or an
    # AttributeError for a value its tag cannot hold, and a RecursionError for a deeply nested value.
    except Exception as error:
        mark = getattr(error, "problem_mark", None)
        return None, "is not valid YAML" + (f" (line {mark.line + 1})" if mark is not None else "")
    if settings is None:
        return None, "holds no settings"
    if not isinstance(settings, dict):
        return None, "is not a mapping of settings"
    return settings, None


def _inherited(project: Path, name: str, settings: dict[object, object]) -> list[str]:
    """Why render may leave out less than MkDocs, which merges the configuration
    *name* over the one its INHERIT names: render applies only the exclude_docs
    *name* sets, which wins in MkDocs too, so it warns only when *name* sets none
    and the inherited configuration may: it sets one, inherits in turn, or
    cannot be read."""

    if "INHERIT" not in settings or "exclude_docs" in settings:
        return []
    inherited = settings["INHERIT"]
    if not isinstance(inherited, str):
        named = "names no path render can read"
    else:
        # MkDocs reads the path from the configuration's own folder.
        parent, problem = _load(project / inherited)
        if parent is None:
            named = f"names {inherited}, which {problem or 'does not exist'}"
        elif "exclude_docs" in parent:
            named = f"names {inherited}, which sets exclude_docs"
        elif "INHERIT" in parent:
            named = f"names {inherited}, which inherits in turn"
        else:
            return []
    return [f"{name}: INHERIT {named}; render applies only the exclude_docs this file sets, and it sets none"]


def _unread(name: str, problem: str) -> str:
    return f"{name}: {problem}, so render applies no exclude_docs from it"
