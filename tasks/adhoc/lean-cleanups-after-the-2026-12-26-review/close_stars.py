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
"""Write the product star in Lean comments with no spaces around it.

Inside a block comment (``/- … -/``) or after ``--``, ``a * b`` becomes ``a*b``. Lean
code is not touched, and neither is a star that opens a list item or closes bold text.
A second run changes nothing.
"""

import pathlib
import re
import sys

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]

# A star with one space on each side, between two characters that are not spaces or
# stars: the "b * c" of "a = b * c". Group 1 and group 2 are those neighbours.
SPACED_STAR: re.Pattern[str] = re.compile(r"([^\s*]) \* ([^\s*])")


def closed(text: str) -> str:
    """Comment text with each spaced product star closed up."""
    previous: str = ""
    while previous != text:
        previous = text
        text = SPACED_STAR.sub(r"\1*\2", text)
    return text


def rewritten(source: str) -> str:
    """A Lean file with the stars in its comments closed up."""
    result: list[str] = []
    in_block: bool = False
    line: str
    for line in source.split("\n"):
        if in_block:
            result.append(closed(text=line))
            in_block = "-/" not in line
            continue
        block_start: int = line.find("/-")
        line_start: int = line.find("--")
        if block_start != -1 and (line_start == -1 or block_start <= line_start):
            result.append(line[:block_start] + closed(text=line[block_start:]))
            in_block = "-/" not in line[block_start:]
        elif line_start != -1:
            result.append(line[:line_start] + closed(text=line[line_start:]))
        else:
            result.append(line)
    return "\n".join(result)


def main() -> int:
    """Rewrite every proof file; print each changed path with its count."""
    path: pathlib.Path
    for path in sorted((ROOT / "proofs" / "GacalcProofs").glob("*.lean")):
        before: str = path.read_text()
        after: str = rewritten(source=before)
        if after != before:
            path.write_text(after)
            pairs: zip[tuple[str, str]] = zip(before.split("\n"), after.split("\n"))
            count: int = sum(a != b for a, b in pairs)
            print(f"{path.name}: {count} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
