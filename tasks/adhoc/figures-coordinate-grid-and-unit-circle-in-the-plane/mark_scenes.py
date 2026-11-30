"""Add ``unit_circle=True`` or ``ruled=False`` to the listed plane scenes of the notebooks.

A scene is named by its notebook and its position among that notebook's ``scene_around``
and ``scene_2d`` statements. Idempotent: a scene that already passes the argument is left
alone. Run from anywhere; ``ruff format`` afterwards settles the line breaks.
"""

from __future__ import annotations

import pathlib
import re

NOTEBOOKS: pathlib.Path = pathlib.Path(__file__).resolve().parents[3] / "notebooks"
OPENING: re.Pattern[str] = re.compile(r"^with (?:scene_around|scene_2d)\(", re.MULTILINE)

UNIT_CIRCLE: dict[str, list[int]] = {
    "reference-inverse": [1],
    "bootstrap-projection-from-product": [1],
    "frame-qr-2d": [1, 6, 11],
    "reference-reciprocal-frame": [1],
    "proof-reciprocal-frame": [1, 2],
    "rotation-from-vectors": [1, 2],
    "bootstrap-rotation-from-product": [1, 2],
    "reference-magnitude": [1],
    "reference-rotation": [1],
    "bootstrap-rotation": [1, 2],
    "bootstrap-rotation-from-projection": [2],
    "geometric-product": [1],
    "rotate": [1],
    "proof-rotate-from-a-to-b": [1, 2, 3, 4, 5],
    "reference-dual": [1],
    "dual": [1],
    "bootstrap-product": [2],
    "reference-dot-product": [2],
    "reflection": [2, 3, 4],
    "reference-reflection": [1],
}
NOT_RULED: dict[str, list[int]] = {
    "vector-addition": [3],
    "vectors-as-number-lines": [1, 2, 3],
}


def closing_paren(text: str, opening: int) -> int:
    """The index of the parenthesis that closes the one at ``opening``."""
    depth: int = 0
    index: int
    for index in range(opening, len(text)):
        if text[index] in "([":
            depth += 1
        elif text[index] in ")]":
            depth -= 1
            if depth == 0:
                return index
    raise ValueError("unbalanced parentheses")


def marked(text: str, ordinals: list[int], argument: str) -> str:
    """``text`` with ``argument`` appended to the call of each listed scene."""
    starts: list[int] = [match.end() - 1 for match in OPENING.finditer(text)]
    ordinal: int
    # last scene first, so earlier offsets stay valid
    for ordinal in sorted(ordinals, reverse=True):
        close: int = closing_paren(text, starts[ordinal - 1])
        call: str = text[starts[ordinal - 1] : close]
        if argument in call:
            continue
        separator: str = "" if call.rstrip().endswith(",") else ", "
        text = text[:close] + separator + argument + text[close:]
    return text


def main() -> None:
    """Rewrite every listed notebook in place and report the ones that changed."""
    table: dict[str, list[int]]
    argument: str
    for table, argument in [(UNIT_CIRCLE, "unit_circle=True"), (NOT_RULED, "ruled=False")]:
        name: str
        ordinals: list[int]
        for name, ordinals in table.items():
            path: pathlib.Path = NOTEBOOKS / f"{name}.py"
            before: str = path.read_text()
            after: str = marked(before, ordinals, argument)
            if after != before:
                path.write_text(after)
                print(f"{name}: {argument} on {ordinals}")


if __name__ == "__main__":
    main()
