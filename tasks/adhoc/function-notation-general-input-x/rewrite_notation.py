"""Rewrite the book's function notation: constants after a semicolon, input named x.

Two passes, each over LaTeX only (code literals and ``twin:`` comments are skipped):

* ``syntax`` moves subscripts and from/to labels after a semicolon
  (``proj_a(b)`` -> ``proj(b; a)``, ``R_a^b(v)`` -> ``r(v; a, b)``), with an empty box
  where a function is named without its input.  Idempotent.
* ``letters`` renames vectors and their coordinates by the page's own map.  Run once: a
  map such as ``a -> x, b -> a`` is not idempotent.

Usage: rewrite_notation.py syntax FILE...
       rewrite_notation.py letters a=x,b=a FILE...
"""

import pathlib
import re
import sys
from collections.abc import Callable

VEC: str = (
    r"(?:\\(?:vec|hat)\{\\mathbf\{[a-z]\}\}(?:_\{?[0-9ijkn]\}?)?'?|\\mathbf\{e\}_\{\d+\}|[A-Z])"
)
# A subscript: a braced vector, or a bare capital.
SUB: str = rf"_(?:\{{({VEC})\}}|([A-Z]))"


def syntax(text: str) -> str:
    """Move every bound vector after a semicolon."""

    def called(name: str, match: re.Match[str]) -> str:
        return rf"\operatorname{{{name}}}({match['arg']}; {match[1] or match[2]})"

    for name in ("proj", "rej", "ref"):
        head: str = rf"\\operatorname\{{{name}\}}{SUB}"
        text = re.sub(head + r"\((?P<arg>[^()]*)\)", lambda m, n=name: called(n, m), text)
        text = re.sub(
            head, lambda m, n=name: rf"\operatorname{{{n}}}(\Box; {m[1] or m[2]})", text
        )
    text = re.sub(
        rf"(?<![A-Za-z])P{SUB}", lambda m: rf"\operatorname{{proj}}(\Box; {m[1] or m[2]})", text
    )
    turn: str = rf"R_\{{({VEC})\}}\^\{{({VEC})\}}"
    text = re.sub(
        rf"\\big\({turn}\\big\)\^\{{-1\}}", r"\\vec{\\mathbf{r}}^{-1}(\\Box; \1, \2)", text
    )
    text = re.sub(turn + r"\(([^()]*)\)", r"\\vec{\\mathbf{r}}(\3; \1, \2)", text)
    return re.sub(turn, r"\\vec{\\mathbf{r}}(\\Box; \1, \2)", text)


def letters(text: str, names: dict[str, str]) -> str:
    """Rename vectors and their coordinates, all at once."""
    old: str = "".join(names)
    text = re.sub(
        rf"(\\(?:vec|hat)\{{\\mathbf\{{)([{old}])(\}}\}})(?!_)",
        lambda m: m[1] + names[m[2]] + m[3],
        text,
    )
    return re.sub(
        rf"(?<![A-Za-z\\_])([{old}])('?_[123])(?![0-9A-Za-z])",
        lambda m: names[m[1]] + m[2],
        text,
    )


def outside_code(text: str, change: Callable[[str], str]) -> str:
    """Apply a change to everything but double-backtick literals."""
    parts: list[str] = re.split(r"(``[^`]*``)", text)
    return "".join(p if p.startswith("``") else change(p) for p in parts)


def main() -> None:
    match sys.argv[1:]:
        case ["syntax", *files]:
            for name in files:
                path: pathlib.Path = pathlib.Path(name)
                path.write_text(outside_code(path.read_text(), syntax))
        case ["letters", spec, *files]:
            names: dict[str, str] = dict(pair.split("=") for pair in spec.split(","))
            for name in files:
                path = pathlib.Path(name)
                path.write_text(outside_code(path.read_text(), lambda t: letters(t, names)))
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
