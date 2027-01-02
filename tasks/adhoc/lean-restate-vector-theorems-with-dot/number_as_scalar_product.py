# Copyright (c) 2027 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
"""Write the number of a product of two vectors as ``scalarProduct a b``.

Decision 5 of the task: in the Lean files every ``(dot a b).s`` becomes
``(scalarProduct a b)``, and a proof no longer rewrites with the link ``dot_s_vec``,
because its goal already reads ``scalarProduct``. The link's own statement in ``G1``,
``G2`` and ``G3`` stays. A second run changes nothing. The Lean build finds what the
change breaks.

Usage: ``python tasks/adhoc/lean-restate-vector-theorems-with-dot/number_as_scalar_product.py``
"""

import pathlib
import re

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
PROOFS: pathlib.Path = ROOT / "proofs" / "GacalcProofs"
LINK: str = "dot_s_vec"
OPENERS: str = "([{⟨"
CLOSERS: str = ")]}⟩"


def closing(text: str, start: int) -> int:
    """The index of the bracket that closes the one at ``start``."""
    depth: int = 0
    index: int
    for index in range(start, len(text)):
        if text[index] in OPENERS:
            depth += 1
        elif text[index] in CLOSERS:
            depth -= 1
            if depth == 0:
                return index
    raise ValueError(f"no closing bracket for position {start}")


def top_level_items(text: str) -> list[str]:
    """The comma-separated items of a bracketed list, commas inside brackets aside."""
    items: list[str] = []
    depth: int = 0
    begin: int = 0
    index: int
    character: str
    for index, character in enumerate(text):
        if character in OPENERS:
            depth += 1
        elif character in CLOSERS:
            depth -= 1
        elif character == "," and depth == 0:
            items.append(text[begin:index])
            begin = index + 1
    items.append(text[begin:])
    return items


def restate_numbers(text: str) -> str:
    """Every ``(dot X Y).s`` as ``(scalarProduct X Y)``, except in the link itself."""
    at: int = 0
    while (at := text.find("(dot ", at)) != -1:
        end: int = closing(text, at)
        line: str = text[text.rfind("\n", 0, at) + 1 : text.find("\n", at)]
        # ".s" and then no further letter, so not a field such as ".scalar"
        number: bool = re.match(r"\.s(?![\w])", text[end + 1 :]) is not None
        if number and f"theorem {LINK}" not in line and "starts by rewriting" not in line:
            product: str = f"scalarProduct {text[at + len('(dot ') : end]}"
            # an argument of a function keeps its brackets; beside an operator, or
            # alone inside another pair, the product needs none
            before: str = text[:at].rstrip()[-1]
            written: str = product if before in "([{|=/+*-^∧:" else f"({product})"
            text = f"{text[:at]}{written}{text[end + 3 :]}"
        at += 1
    return text


def drop_link(text: str) -> str:
    """Take the link out of every ``rw`` and ``simp only`` list, with the tactic when
    its list becomes empty."""
    at: int = 0
    # "rw [" or "simp only [": a tactic with a list of theorems
    opener: re.Pattern[str] = re.compile(r"(?:rw|simp only) \[")
    found: re.Match[str] | None
    while (found := opener.search(text, at)) is not None:
        start: int = found.end() - 1
        end: int = closing(text, start)
        items: list[str] = top_level_items(text[start + 1 : end])
        # an item that is the link with its hypotheses, forward or backward
        kept: list[str] = [
            item for item in items if not re.match(rf"\s*(?:← )?{LINK}\b", item)
        ]
        at = end
        if len(kept) == len(items):
            continue
        if kept:
            text = f"{text[: start + 1]}{','.join(kept).lstrip()}{text[end:]}"
            at = start + 1
        else:
            line_start: int = text.rfind("\n", 0, found.start()) + 1
            line_end: int = text.find("\n", end)
            whole_line: bool = not text[line_start : found.start()].strip()
            # nothing after the list but an optional "at h"
            rest: re.Match[str] | None = re.fullmatch(
                r"(?: at [\w']+)?", text[end + 1 : line_end]
            )
            if whole_line and rest is not None:
                text = text[:line_start] + text[line_end + 1 :]
                at = line_start
            else:
                print(f"by hand: {text[line_start:line_end]}")
    return text


def main() -> None:
    changed: int = 0
    path: pathlib.Path
    for path in sorted(PROOFS.glob("*.lean")):
        before: str = path.read_text()
        after: str = drop_link(restate_numbers(before))
        # "(dot_s_vec h h).symm.trans (fact)": the fact alone now has the right form
        after = re.sub(
            rf"\({LINK} \w+ \w+\)\.symm\.trans \((dot_self_vec_eq_\w+ \w+)\)",
            r"(\1)",
            after,
        )
        if after != before:
            path.write_text(after)
            changed += 1
    print(f"{changed} files changed")


if __name__ == "__main__":
    main()
