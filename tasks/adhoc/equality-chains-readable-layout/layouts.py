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
# License along with this library; if not, see
# <https://www.gnu.org/licenses/>.
"""Candidate layouts for a long equality chain, tried on the recorded chains.

``parse_chain`` reads a display that ``show_equal`` made back into its steps, each
a list of rows; the ``*_layout`` functions set those steps out again. Run as a
script it measures every recorded chain (``measures.tsv``) and writes the worst
ones in every layout (``candidates.jsonl``, for ``render_chains.py``)::

    D=tasks/adhoc/equality-chains-readable-layout
    make shell-exec CMD="python $D/layouts.py"
"""

import json
import pathlib
import re
import sys
from collections.abc import Callable, Sequence
from typing import Any

REPO: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
OUTPUT: pathlib.Path = REPO / "output" / "equality-chains"

BEGIN: str = "\\begin{aligned}"
END: str = "\\end{aligned}"

#: A chain is a list of steps, and a step a list of rows.
Chain = list[list[str]]


def split_rows(text: str) -> list[str]:
    r"""``text`` cut at each ``\\`` that is not inside a nested ``aligned`` block.

    Example:
        >>> split_rows(r"a \\ \begin{aligned}b \\ c\end{aligned} \\ d")
        ['a ', ' \\begin{aligned}b \\\\ c\\end{aligned} ', ' d']
    """
    rows: list[str] = [""]
    depth: int = 0
    position: int = 0
    while position < len(text):
        if text.startswith(BEGIN, position):
            depth += 1
            rows[-1] += BEGIN
            position += len(BEGIN)
        elif text.startswith(END, position):
            depth -= 1
            rows[-1] += END
            position += len(END)
        elif depth == 0 and text.startswith("\\\\", position):
            rows.append("")
            position += 2
        else:
            rows[-1] += text[position]
            position += 1
    return rows


def unwrapped(text: str) -> str | None:
    """The body of ``text`` when all of it is one ``aligned`` block, else ``None``."""
    stripped: str = text.strip()
    if not (stripped.startswith(BEGIN) and stripped.endswith(END)):
        return None
    body: str = stripped[len(BEGIN) : -len(END)]
    # one block, not two side by side: the body's own blocks are balanced throughout
    depth: int = 0
    position: int
    for position in range(len(body)):
        if body.startswith(BEGIN, position):
            depth += 1
        elif body.startswith(END, position):
            depth -= 1
            if depth < 0:
                return None
    return body


def step_rows(step: str) -> list[str]:
    """The rows of one step: its own ``aligned`` block's rows, or itself."""
    body: str | None = unwrapped(step)
    if body is None:
        return [step.strip()]
    return [
        row.strip().removeprefix("&").removeprefix("\\quad").strip()
        for row in split_rows(body)
    ]


def parse_chain(display: str) -> Chain:
    r"""The steps of a display made by ``show_equal``, each as its rows.

    Example:
        >>> parse_chain(r"\begin{aligned}x &= a \\ &= b\end{aligned}")
        [['x'], ['a'], ['b']]
        >>> parse_chain(
        ...     r"n = \begin{aligned}&a \\ &\quad + b\end{aligned}"
        ... )
        [['n'], ['a', '+ b']]
    """
    body: str | None = unwrapped(display)
    if body is None:
        # one line, or a name and a block: the top-level " = " signs part the steps
        steps: list[str] = [""]
        depth: int = 0
        position: int = 0
        while position < len(display):
            if display.startswith(BEGIN, position):
                depth += 1
            elif display.startswith(END, position):
                depth -= 1
            if depth == 0 and display.startswith(" = ", position):
                steps.append("")
                position += 3
            else:
                steps[-1] += display[position]
                position += 1
        return [step_rows(step) for step in steps]
    rows: list[str] = split_rows(body)
    first: str = rows[0].strip().removeprefix("&")
    chain: list[str] = first.split(" &= ", 1) if " &= " in first else [first]
    row: str
    for row in rows[1:]:
        chain.append(
            row.strip()
            .removeprefix("&")
            .removeprefix("\\quad")
            .strip()
            .removeprefix("=")
            .strip(),
        )
    return [step_rows(step) for step in chain]


def current_layout(chain: Chain) -> str:
    """The layout in force, rebuilt from the steps (to check the parser)."""

    def block(rows: Sequence[str]) -> str:
        """One step: a nested block when it has several rows."""
        if len(rows) == 1:
            return rows[0]
        return BEGIN + "&" + " \\\\ &\\quad ".join(rows) + END

    steps: list[str] = [block(rows) for rows in chain]
    return BEGIN + "&" + " \\\\ &\\quad = ".join(steps) + END


def is_name(rows: Sequence[str]) -> bool:
    """Whether a step is short enough to stand left of the first ``=``."""
    return len(rows) == 1 and len(rows[0]) <= 60


def hanging_layout(chain: Chain) -> str:
    """Every ``=`` in one column at the left, a side's later rows indented past it,
    and a gap between sides but none inside one."""
    lines: list[str] = []
    rest: Chain = chain
    if is_name(chain[0]):
        lines.append(chain[0][0] + " &= " + chain[1][0])
        lines.extend("&\\phantom{{}={}}\\qquad " + row for row in chain[1][1:])
        rest = chain[2:]
    else:
        lines.append("&\\phantom{{}={}} " + chain[0][0])
        lines.extend("&\\phantom{{}={}}\\qquad " + row for row in chain[0][1:])
        rest = chain[1:]
    rows: list[str]
    for rows in rest:
        lines[-1] += " \\\\[1.5ex]"
        lines.append("&= " + rows[0])
        lines.extend("&\\phantom{{}={}}\\qquad " + row for row in rows[1:])
    return (
        BEGIN
        + "\n".join(
            line if line.endswith("]") or index == len(lines) - 1 else line + " \\\\"
            for index, line in enumerate(lines)
        )
        + END
    )


def ruled_layout(chain: Chain) -> str:
    """As the hanging layout, and a side of several rows has a rule down its left."""

    def side(rows: Sequence[str]) -> str:
        """One side: a ruled block when it has several rows."""
        if len(rows) == 1:
            return rows[0]
        return (
            "\\begin{array}[t]{|l}"
            + " \\\\ ".join([rows[0], *("\\quad " + row for row in rows[1:])])
            + "\\end{array}"
        )

    lines: list[str]
    rest: Chain
    if is_name(chain[0]):
        lines = [chain[0][0] + " &= " + side(chain[1])]
        rest = chain[2:]
    else:
        lines = ["&\\phantom{{}={}} " + side(chain[0])]
        rest = chain[1:]
    lines.extend("&= " + side(rows) for rows in rest)
    return BEGIN + " \\\\[1.5ex]\n".join(lines) + END


def labelled_layout(chain: Chain) -> str:
    """Each side by itself under a label, numbered in reading order, and a last
    line that says they are equal."""
    lines: list[str] = []
    labels: list[str] = []
    number: int = 0
    rows: list[str]
    for rows in chain:
        if is_name(rows) and len(chain) > 2 and rows in (chain[0], chain[-1]):
            labels.append(rows[0])
            continue
        number += 1
        label: str = f"\\text{{({number})}}"
        labels.append(label)
        lines.append(label + " &\\quad " + rows[0])
        lines.extend("&\\quad\\qquad " + row for row in rows[1:])
        lines[-1] += " \\\\[1.5ex]"
    lines.append("&\\quad " + " = ".join(labels))
    return (
        BEGIN
        + "\n".join(
            line if line.endswith("]") or index == len(lines) - 1 else line + " \\\\"
            for index, line in enumerate(lines)
        )
        + END
    )


def summary_layout(chain: Chain) -> list[str]:
    """Two displays: the chain with each long side as a number, then each numbered
    side written out."""
    short: list[str] = []
    long_sides: list[str] = []
    rows: list[str]
    for rows in chain:
        if is_name(rows):
            short.append(rows[0])
            continue
        label: str = f"\\text{{({len(long_sides) + 1})}}"
        short.append(label)
        lines: list[str] = [label + " &= " + rows[0]]
        lines.extend("&\\phantom{{}={}}\\qquad " + row for row in rows[1:])
        long_sides.append(" \\\\\n".join(lines))
    if not long_sides:
        return [" = ".join(short)]
    return [
        " = ".join(short),
        "\\text{where}\\quad" + BEGIN + " \\\\[1.5ex]\n".join(long_sides) + END,
    ]


# A basis blade as gacalc prints it, such as \vec{\mathbf{e}}_{1} or \mathbf{e}_{12}
# (group 1), when the sign of a next term follows it: the place where one blade's
# part of a side ends.
BLADE_END: re.Pattern[str] = re.compile(
    r"((?:\\vec\{\\mathbf\{e\}\}|\\mathbf\{e\})_\{\d+\}) (?=[+-] )",
)

# The same blade at the end of a row.
BLADE_LAST: re.Pattern[str] = re.compile(
    r"(?:\\vec\{\\mathbf\{e\}\}|\\mathbf\{e\})_\{\d+\}$",
)


def blade_layout(chain: Chain) -> str:
    """As the hanging layout, and a side of several rows starts a row at each
    blade: a blade's own later rows are indented, the next blade is not."""

    def side(rows: Sequence[str]) -> list[str]:
        """The rows of one side, cut after each blade, the later rows of a blade
        indented."""
        if len(rows) == 1:
            return list(rows)
        made: list[str] = []
        starts_blade: bool = True
        row: str
        for row in rows:
            # split() gives text, blade, text, blade, ..., text
            pieces: list[str] = BLADE_END.split(row)
            parts: list[str] = [
                (pieces[index] + "".join(pieces[index + 1 : index + 2])).strip()
                for index in range(0, len(pieces), 2)
            ]
            part: str
            for part in parts:
                made.append(part if starts_blade else "\\qquad " + part)
                starts_blade = BLADE_LAST.search(part) is not None
        return made

    lines: list[str] = []
    rest: Chain
    first: list[str]
    if is_name(chain[0]):
        first = side(chain[1])
        lines.append(chain[0][0] + " &= " + first[0])
        rest = chain[2:]
    else:
        first = side(chain[0])
        lines.append("&\\phantom{{}={}} " + first[0])
        rest = chain[1:]
    lines.extend("&\\phantom{{}={}} " + row for row in first[1:])
    rows: list[str]
    for rows in rest:
        lines[-1] += " \\\\[1.5ex]"
        later: list[str] = side(rows)
        lines.append("&= " + later[0])
        lines.extend("&\\phantom{{}={}} " + row for row in later[1:])
    return (
        BEGIN
        + "\n".join(
            line if line.endswith("]") or index == len(lines) - 1 else line + " \\\\"
            for index, line in enumerate(lines)
        )
        + END
    )


LAYOUTS: dict[str, Callable[[Chain], str | list[str]]] = {
    "as it is now": current_layout,
    "A hanging": hanging_layout,
    "B ruled": ruled_layout,
    "C labelled sides": labelled_layout,
    "D summary, then sides": summary_layout,
    "E a row per blade": blade_layout,
}

#: The chains the layouts are compared on, one of each kind of difficulty: a
#: notebook and the line of its ``show_equal`` call.
CASES: list[tuple[str, int]] = [
    # five steps, cancelling terms under braces
    ("everything-in-2d", 3677),
    # fractions too tall for their parentheses
    ("bootstrap-rotation-from-projection", 417),
    ("displayrotations", 112),
    # a name left of the first =, and a law matched term by term
    ("displaymv", 603),
    # a step of braces between two of fractions
    ("bootstrap-projection", 349),
    # numbers only, no blades
    ("angle-in-any-dimension", 184),
    # three dimensions: more blades
    ("reflection-3d", 111),
    ("dual-3d", 176),
]


def measures(record: dict[str, Any]) -> dict[str, Any]:
    """What makes a recorded chain hard to read, as numbers."""
    chains: list[Chain] = [parse_chain(display) for display in record["latex"]]
    step_sizes: list[int] = [len(rows) for chain in chains for rows in chain]
    text: str = " ".join(record["latex"])
    return {
        "notebook": record["notebook"],
        "line": record["line"],
        "displays": len(chains),
        "steps": len(step_sizes),
        "rows": sum(step_sizes),
        "tallest_step": max(step_sizes, default=0),
        "steps_over_one_row": sum(size > 1 for size in step_sizes),
        "fractions": text.count("\\frac"),
        "braces": text.count("\\underbrace"),
        "empty": int(not text.strip()),
    }


def main() -> None:
    """Measure every recorded chain and write the worst ones in every layout."""
    records: list[dict[str, Any]] = [
        json.loads(line)
        for line in (OUTPUT / "chains.jsonl").read_text().splitlines()
        if line
    ]
    measured: list[dict[str, Any]] = [measures(record) for record in records]
    columns: list[str] = list(measured[0])
    (OUTPUT / "measures.tsv").write_text(
        "\n".join(
            ["\t".join(columns)]
            + ["\t".join(str(row[column]) for column in columns) for row in measured],
        )
        + "\n",
    )
    worst: list[int] = [
        index
        for case in CASES
        for index, record in enumerate(records)
        if (record["notebook"], record["line"]) == case
    ]
    candidates: list[str] = []
    index: int
    for index in worst:
        record: dict[str, Any] = records[index]
        name: str
        layout: Callable[[Chain], str | list[str]]
        for name, layout in LAYOUTS.items():
            displays: list[str] = []
            display: str
            for display in record["latex"]:
                made: str | list[str] = layout(parse_chain(display))
                displays.extend([made] if isinstance(made, str) else made)
            candidates.append(
                json.dumps(
                    {
                        "title": f"{record['notebook']}:{record['line']}  [{name}]",
                        "latex": displays,
                    },
                ),
            )
    (OUTPUT / "candidates.jsonl").write_text("\n".join(candidates) + "\n")
    sys.stdout.write(
        f"{len(records)} chains measured; {len(worst)} set out in "
        f"{len(LAYOUTS)} layouts\n",
    )


if __name__ == "__main__":
    main()
