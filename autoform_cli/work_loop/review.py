"""The review job's decisions: which pull requests a worker may review, whose review claim stands, which code
owners a change has, and the text of the review it posts.

These functions read the plain data :func:`.github.normalize_pr` returns and decide nothing about GitHub by
themselves; the worker acts on their answers.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping, Sequence

from . import prstate
from .prstate import parse_marker

CODEOWNERS_PATHS = (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS")
VERDICTS = {"approved": "APPROVE", "change requested": "REQUEST_CHANGES"}
_MAX_REVIEW = 60000


def claims(pr: Mapping[str, object], *, markers: Iterable[str]) -> list[dict[str, object]]:
    """The review claims on ``pr``, earliest first: conversation comments that carry the loop's review-claim marker
    or one of the profile's claim markers (another review fleet's)."""

    wanted = tuple(markers)
    found = [
        comment for comment in pr.get("comments") or []  # type: ignore[union-attr]
        if comment.get("kind") == "comment"
        and (parse_marker(comment.get("body")).get("review") == "claim"
             or any(text in str(comment.get("body") or "") for text in wanted))
    ]

    def order(comment: Mapping[str, object]) -> tuple[str, int]:
        digits = re.sub(r"\D", "", str(comment.get("id") or ""))
        return str(comment.get("created_at") or ""), int(digits or 0)

    return sorted(found, key=order)


def is_ours(comment: Mapping[str, object], *, login: str, site: str) -> bool:
    """Whether a claim is this worker's: posted by its login, from its state directory (``site``)."""

    return (str(comment.get("author") or "").lower() == login.lower()
            and parse_marker(comment.get("body")).get("site") == site)


def reviewed_heads(pr: Mapping[str, object], login: str) -> set[str]:
    """The heads ``login`` reviewed: those the loop's review markers name and, for a review without one, the commit
    GitHub gives (GitHub moves that to a later head when a push leaves the diff as it was, so a marker wins)."""

    heads: set[str] = set()
    for review in pr.get("reviews") or []:  # type: ignore[union-attr]
        if str(review.get("author") or "").lower() != login.lower():
            continue
        head = parse_marker(review.get("body")).get("head")
        if head:
            heads.add(str(head))
        elif review.get("commit"):
            heads.add(str(review["commit"]))
    return heads


def required_green(pr: Mapping[str, object], required: Iterable[str | tuple[str, int | None]] | None) -> bool:
    """Whether every check the base branch requires ran at the head and passed (a skipped one counts as passed),
    from the GitHub App the rule names if it names one; with no required check, whether every check passed."""

    if pr.get("checks_complete") is False or (pr.get("checks_commit") and pr.get("checks_commit") != pr.get("head")):
        return False
    latest = prstate.latest_checks(pr)

    def passed(check: Mapping[str, object]) -> bool:
        return check.get("status") == "COMPLETED" and check.get("conclusion") in prstate.OK

    wanted = [item if isinstance(item, tuple) else (item, None) for item in (required or ())]
    if not wanted:
        return bool(latest) and all(passed(check) for check in latest.values())
    for name, app in wanted:
        runs = [check for key, check in latest.items() if key[1] == name and (app is None or check.get("app") == app)]
        if not runs or not all(passed(check) for check in runs):
            return False
    return True


def pick_problem(pr: Mapping[str, object], *, login: str, site: str, base: str, markers: Iterable[str],
                 max_lines: int | None, required: Iterable[str | tuple[str, int | None]] | None,
                 first_refusal: bool) -> str:
    """Why this worker may not review ``pr`` now, or ``""``. A pull request it already reviewed (first refusal)
    needs a new head; any other needs to be unreviewed and unclaimed by anyone else."""

    if pr.get("state") not in (None, "", "OPEN"):
        return "closed"
    if pr.get("draft"):
        return "a draft"
    if str(pr.get("base") or "") != base:
        return f"targets {pr.get('base')}, not {base}"
    if str(pr.get("author") or "").lower() == login.lower():
        return "this account opened it"
    if pr.get("in_merge_queue"):
        return "in the merge queue"
    lines = int(pr.get("additions") or 0) + int(pr.get("deletions") or 0)
    if max_lines is not None and lines > max_lines:
        return f"{lines} changed lines, over the limit of {max_lines}"
    if str(pr.get("head") or "") in reviewed_heads(pr, login):
        return "this account reviewed its head"
    if not first_refusal:
        others = [review for review in pr.get("reviews") or []  # type: ignore[union-attr]
                  if str(review.get("author") or "").lower() != login.lower()]
        if others:
            return "another account reviewed it"
        for claim in claims(pr, markers=markers):
            if not is_ours(claim, login=login, site=site):
                return f"@{claim.get('author')} claimed its review"
    if not required_green(pr, required):
        return "its required checks have not all passed"
    return ""


def parse_codeowners(text: str) -> list[tuple[re.Pattern[str], tuple[str, ...]]]:
    """CODEOWNERS rules in file order, as (path pattern, owners); the last rule that matches a path wins."""

    rules: list[tuple[re.Pattern[str], tuple[str, ...]]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        owners: list[str] = []
        for field in fields[1:]:
            if field.startswith("#"):
                break
            owners.append(field)
        rules.append((_pattern(fields[0].replace("\\ ", " ")), tuple(owners)))
    return rules


def _pattern(text: str) -> re.Pattern[str]:
    """A CODEOWNERS (gitignore-style) path pattern as a regular expression over repository-relative paths."""

    anchored = text.startswith("/") or "/" in text.rstrip("/")
    directory = text.endswith("/")
    body = text.strip("/")
    out, index = "", 0
    while index < len(body):
        if body.startswith("**/", index):
            out, index = out + "(?:.*/)?", index + 3
        elif body.startswith("**", index):
            out, index = out + ".*", index + 2
        elif body[index] == "*":
            out, index = out + "[^/]*", index + 1
        elif body[index] == "?":
            out, index = out + "[^/]", index + 1
        else:
            out, index = out + re.escape(body[index]), index + 1
    return re.compile("^" + ("" if anchored else "(?:.*/)?") + out + ("/.*" if directory else "(?:/.*)?") + "$")


def owners_of(path: str, rules: Sequence[tuple[re.Pattern[str], tuple[str, ...]]]) -> tuple[str, ...]:
    owners: tuple[str, ...] = ()
    for pattern, names in rules:
        if pattern.match(path):
            owners = names
    return owners


def review_body(text: str, *, verdict: str, login: str, agent: str, guide: str, base: str, head: str, site: str,
                code_owner: bool) -> str:
    """The posted review: the agent's findings, a line saying an agent wrote it, the loop's marker, and the
    verdict line last."""

    kept = [line for line in str(text).strip().splitlines() if not line.strip().lower().startswith("verdict:")]
    findings = "\n".join(kept).strip()[:_MAX_REVIEW]
    note = (
        f"This review was written by an AI agent ({agent}) that `autoform work`, AutoformBot's worker loop, runs for "
        f"{login}. It reviewed head `{head}` against `{guide}` as `{base}` has it."
    )
    if code_owner:
        note += (f" {login} is a code owner of files this pull request changes, so the verdict is posted as a"
                 " comment and the decision stays with them.")
    mark = "<!-- autoform-work " + json.dumps({"review": verdict, "head": head, "site": site}, sort_keys=True,
                                              separators=(",", ":")) + " -->"
    return f"{findings}\n\n---\n{note}\n{mark}\n\nVerdict: {verdict}\n"
