# Copyright (c) 2025-2026 William Emerison Six
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License version 2.1 as published by the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA
# 02110-1301, USA.

"""Rewrite ``Scalar(x)`` and ``Scalar.from_real(x)`` as ``G.from_real(x)``.

Covers the bare and the module-qualified forms (``g2.Scalar(x)`` becomes
``g2.G.from_real(x)``) and leaves ``Scalar(coeff_scalar=...)``, the keyword
constructor and the repr, alone. Wherever a bare ``Scalar`` was rewritten, every
``from gacalc.gN import ...`` line of that file that imports ``Scalar`` (a real
import or a ``>>>`` doctest one) also imports ``G``; ``ruff check --fix`` then
drops a ``Scalar`` import left unused. Idempotent: a second run changes nothing.

Usage: ``python tasks/adhoc/scalar-to-from-real-in-generated-code/scalar_to_from_real.py``
"""

import pathlib
import re
import subprocess

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
SITES: pathlib.Path = pathlib.Path(__file__).resolve().parent / "data/sites-before.txt"

# ``Scalar(`` or ``Scalar.from_real(``, optionally module-qualified, not the
# keyword constructor.
CONSTRUCTION: re.Pattern[str] = re.compile(
    r"(?P<prefix>\b\w+\.)?\bScalar(?:\.from_real)?\((?!coeff_scalar=)"
)
# A single-line import of Scalar from a generated module (real or doctest).
IMPORT_LINE: re.Pattern[str] = re.compile(
    r"^(?P<lead>\s*(?:>>> )?from gacalc\.g\d+ import )(?P<names>[^(\n]*\bScalar\b[^(\n]*)$",
    re.MULTILINE,
)
# A parenthesized multi-line import of Scalar from a generated module.
PAREN_IMPORT: re.Pattern[str] = re.compile(
    r"^(?P<lead>from gacalc\.g\d+ import \()(?P<names>[^)]*\bScalar\b[^)]*)\)",
    re.MULTILINE,
)


def rewrite(text: str) -> tuple[str, bool]:
    """Rewrite every construction; report whether a bare ``Scalar`` was among them.

    >>> rewrite("a = Scalar(x) * e_1 + g2.Scalar.from_real(2)")
    ('a = G.from_real(x) * e_1 + g2.G.from_real(2)', True)
    >>> rewrite("g2.Scalar(coeff_scalar=3)")
    ('g2.Scalar(coeff_scalar=3)', False)
    """
    bare: list[bool] = []

    def replace(match: re.Match[str]) -> str:
        prefix: str = match.group("prefix") or ""
        bare.append(not prefix)
        return f"{prefix}G.from_real("

    return CONSTRUCTION.sub(replace, text), any(bare)


def add_g_to_imports(text: str) -> str:
    """Add ``G`` to each import line of ``Scalar`` that does not already have it.

    >>> add_g_to_imports("from gacalc.g2 import Scalar, e_1\\n")
    'from gacalc.g2 import G, Scalar, e_1\\n'
    >>> add_g_to_imports("    >>> from gacalc.g3 import G, Scalar\\n")
    '    >>> from gacalc.g3 import G, Scalar\\n'
    """

    def single(match: re.Match[str]) -> str:
        names: str = match.group("names")
        if re.search(r"\bG\b", names):
            return match.group(0)
        return f"{match.group('lead')}G, {names}"

    def parenthesized(match: re.Match[str]) -> str:
        names: str = match.group("names")
        if re.search(r"\bG\b", names):
            return match.group(0)
        return f"{match.group('lead')}\n    G,{names})"

    return PAREN_IMPORT.sub(parenthesized, IMPORT_LINE.sub(single, text))


def main() -> None:
    """Rewrite each file the discovery snapshot lists, and print a count per file."""
    paths: list[str] = sorted(
        {line.split(":", 1)[0] for line in SITES.read_text().splitlines() if line}
    )
    for relative in paths:
        path: pathlib.Path = ROOT / relative
        before: str = path.read_text()
        after: str
        had_bare: bool
        after, had_bare = rewrite(before)
        if had_bare:
            after = add_g_to_imports(after)
        if after != before:
            path.write_text(after)
            changed: int = len(CONSTRUCTION.findall(before))
            print(f"{changed:4d}  {relative}")
    subprocess.run(["git", "-C", str(ROOT), "diff", "--stat", "--", *paths], check=False)


if __name__ == "__main__":
    main()
