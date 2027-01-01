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
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301  USA
"""Rename a Lean name wherever the tree cites it.

A Lean definition's name is part of the names of the theorems about it
(``cos_between_vec``, ``toG2_cos_between``), and those names are cited by ``twin:``
comments in tests and notebooks, by book pages and by the reference documents.  This
replaces one part of an identifier by another in every tracked file that may cite a
Lean name, and prints how many replacements each file got.

A part is matched where it stands between the separators of an identifier: the start
or end of the identifier, an underscore or a dot, so ``proj`` is found in
``proj_vec_eq`` and ``isVector_proj`` and not in ``project`` or ``projectNB``.

Not touched: ``tasks/archive``, ``tasks/review`` and ``CHANGELOG.md`` (records of the
past), ``tasks/adhoc/*/data`` (snapshots), the vendored Emacs tree, this directory, and
the two task documents that tell of the renaming.

Usage: ``python3 rename_lean_name.py OLD NEW [--only PATH_PREFIX ...] [--dry-run]``
"""

from __future__ import annotations

import argparse
import pathlib
import re
import subprocess

REPO: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
SUFFIXES: set[str] = {".lean", ".py", ".md", ".rst", ".dot", ".toml"}
EXCLUDED_PREFIXES: tuple[str, ...] = (
    "tasks/archive/",
    "tasks/review/",
    "entrypoint/",
    "CHANGELOG.md",
    "tasks/adhoc/lean-gn-definition-for-each-python-operation/",
    "tasks/lean-gn-definition-for-each-python-operation.md",
    "tasks/lean-audit-g1-g2-g3-against-gn.md",
)


def tracked_files(only: list[str]) -> list[pathlib.Path]:
    """The tracked files a Lean name may be cited in."""
    listed: str = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return [
        REPO / name
        for name in listed.splitlines()
        if pathlib.PurePosixPath(name).suffix in SUFFIXES
        and not name.startswith(EXCLUDED_PREFIXES)
        and "/data/" not in name
        and (not only or name.startswith(tuple(only)))
    ]


def main() -> None:
    """Replace the part in every file and print the counts."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old")
    parser.add_argument("new")
    parser.add_argument("--only", nargs="*", default=[])
    parser.add_argument("--dry-run", action="store_true")
    arguments: argparse.Namespace = parser.parse_args()
    # OLD as one part of an identifier: not preceded by a letter or digit, and followed
    # by the end of the identifier, an underscore, a dot or a prime.  `(?<![A-Za-z0-9])`
    # lets `_proj` and `.proj` match; `(?![A-Za-z0-9])` rejects `project`.
    part: re.Pattern[str] = re.compile(rf"(?<![A-Za-z0-9]){re.escape(arguments.old)}(?![A-Za-z0-9])")
    total: int = 0
    path: pathlib.Path
    for path in tracked_files(arguments.only):
        text: str = path.read_text()
        replaced: str
        count: int
        replaced, count = part.subn(arguments.new, text)
        if count:
            total += count
            print(f"{count:5d}  {path.relative_to(REPO)}")
            if not arguments.dry_run:
                path.write_text(replaced)
    print(f"{total:5d}  total")


if __name__ == "__main__":
    main()
