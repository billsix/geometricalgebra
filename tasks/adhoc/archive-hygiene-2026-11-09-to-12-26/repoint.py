# Copyright (c) 2025-2026 William Emerison Six
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; version 2.1.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
"""Repoint stale paths in the task docs, and drop leftover triage lines.

In every Markdown file under ``tasks/`` except the review records:

- ``tasks/<slug>.md`` that no longer exists, when exactly one archived doc has that
  name, becomes the archived path;
- ``book/docs/notebooks/<name>.py`` becomes ``notebooks/<name>.py`` when that file
  exists (the notebooks moved on 2026-11-19).

In archived docs from 2026-11-09 on, the ``**Priority:**`` and ``**Difficulty:**``
header lines are removed. A second run changes nothing. Prints a count for each kind.
"""

import pathlib
import re
import sys

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
FIRST_DAY: tuple[int, int, int] = (2026, 11, 9)

# A pointer to an open task, "tasks/some-slug.md", not preceded by a longer path such
# as "tasks/archive/2026/12/10/"; group 1 is the slug.
OPEN_TASK: re.Pattern[str] = re.compile(r"(?<![\w/.-])tasks/([a-z0-9][a-z0-9-]*)\.md")
# A notebook at its old place, "book/docs/notebooks/rotate.py"; group 1 is the name.
OLD_NOTEBOOK: re.Pattern[str] = re.compile(r"book/docs/notebooks/([A-Za-z0-9_-]+\.py)")
# A triage header line, "**Priority:** 7", with the blank line after it.
TRIAGE: re.Pattern[str] = re.compile(r"^\*\*(Priority|Difficulty):\*\*.*\n\n?", re.MULTILINE)


def archived_day(path: pathlib.Path) -> tuple[int, int, int] | None:
    """The date folder of an archived doc, or None for a doc that is not archived."""
    parts: tuple[str, ...] = path.relative_to(ROOT).parts
    if parts[:2] != ("tasks", "archive") or len(parts) < 6:
        return None
    return int(parts[2]), int(parts[3]), int(parts[4])


def main() -> int:
    """Rewrite the docs in place and print what changed."""
    archive: dict[str, list[pathlib.Path]] = {}
    path: pathlib.Path
    for path in (ROOT / "tasks" / "archive").rglob("*.md"):
        archive.setdefault(path.stem, []).append(path)
    counts: dict[str, int] = {"task pointers": 0, "notebook paths": 0, "triage lines": 0}
    files: int = 0

    def repointed_task(match: re.Match[str]) -> str:
        slug: str = match.group(1)
        homes: list[pathlib.Path] = archive.get(slug, [])
        if (ROOT / "tasks" / f"{slug}.md").exists() or len(homes) != 1:
            return match.group(0)
        counts["task pointers"] += 1
        return str(homes[0].relative_to(ROOT))

    def repointed_notebook(match: re.Match[str]) -> str:
        if not (ROOT / "notebooks" / match.group(1)).exists():
            return match.group(0)
        counts["notebook paths"] += 1
        return f"notebooks/{match.group(1)}"

    for path in sorted((ROOT / "tasks").rglob("*.md")):
        relative: tuple[str, ...] = path.relative_to(ROOT).parts
        if relative[1] in {"review", "adhoc"}:
            continue
        before: str = path.read_text()
        after: str = OLD_NOTEBOOK.sub(repointed_notebook, OPEN_TASK.sub(repointed_task, before))
        day: tuple[int, int, int] | None = archived_day(path=path)
        if day is not None and day >= FIRST_DAY:
            after, removed = TRIAGE.subn("", after)
            counts["triage lines"] += removed
        if after != before:
            path.write_text(after)
            files += 1
    print(f"{files} files:", ", ".join(f"{count} {kind}" for kind, count in counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
