#!/usr/bin/env python3
# Copyright (c) 2025-2026 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
#
# This library is free software; you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License, version
# 2.1, as published by the Free Software Foundation.
#
# This library is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License (the LICENSE file in this repository)
# for more details.

"""List the steps of the Lean chain proofs that break the one-step rule.

A chain is a theorem marked ``-- chain`` on the line above it (above its doc comment)
in ``proofs/GacalcProofs/*.lean``.  Its proof is a single ``calc``, after any number of
``have name : statement := term`` lines, and each step has a comment above it and one
of these justifications: ``rfl``, a term, ``by rw [...]`` or ``by simp only [...]``
with facts of one group, or on the last step ``by ring`` or ``by module`` under a
comment that says which laws it stands for.  The rule and the reasons are in
``tasks/reference/lean-one-step-proof-chains.md``.

Lean checks that a step is true; this checks that a student can follow it.  Each row is
``file:theorem, step N: what was found``.

Usage: ``python tools/check_one_step_proofs.py``
(a report, not a gate: it never fails a build)
"""

from __future__ import annotations

import dataclasses
import pathlib
import re

PROOFS: pathlib.Path = (
    pathlib.Path(__file__)
    .resolve()
    .parents[1]
    .joinpath(
        "proofs",
        "GacalcProofs",
    )
)

# One idea a student would say in a sentence, and the facts that spell it.  Each pattern
# matches a whole fact name with its namespace taken off, e.g. "e1_mul_e2".  A new name
# is added here by decision, in the group whose sentence it belongs to.
GROUPS: dict[str, re.Pattern[str]] = {
    "write a sum out": re.compile(r"sum_range_(two|three|four)|sum_blade[123]"),
    "a sum as a list": re.compile(
        r"sum_(cons|nil)|add_(assoc|zero)|zero_add|neg_zero",
    ),
    "arithmetic with 0 and 1": re.compile(
        r"(zero|one|neg_one)_(mul|smul|add)|(mul|smul|add)_(zero|one)"
        r"|neg_zero|rVectorPart_zero",
    ),
    "the product distributes": re.compile(r"add_mul|mul_add|sum_mul_sum"),
    "the products of the basis vectors": re.compile(r"e\d_mul_e\d"),
    "the grade part is linear": re.compile(r"rVectorPart_(add|smul|neg)"),
    "the grade of a basis blade": re.compile(r"e_empty|rVectorPart_e_of_card(_ne)?"),
    "the coefficient of 1 in a basis blade": re.compile(
        r"one_apply_empty|e_apply_empty"
    ),
    "a grade part as a list of coefficients": re.compile(r"rVectorPart_(\d|above)"),
    "the products of the grade parts": re.compile(r"mul_grades_\d_\d"),
    "the sign the reverse gives a grade": re.compile(r"reverse_sign_\d"),
    "the products of two vectors": re.compile(r"(inner|outer|project|reject)_vec"),
    "the basis blades times the pseudoscalar": re.compile(r"e\d+_mul_e\d+"),
    "change of representation": re.compile(r"toG\d_\w+"),
}
# The words the comment above a "ring" or "module" step must hold.
LAWS: dict[str, tuple[str, ...]] = {
    "ring": ("commutative", "associative", "distributive"),
    "module": ("vector-space laws",),
}
# The marker line, then the text up to the next blank line that follows a proof: group 1
# is an optional doc comment and the theorem, e.g. "/-- ... -/\ntheorem foo ... := rfl".
CHAIN: re.Pattern[str] = re.compile(
    r"^-- chain\n((?:/--.*?-/\n)?theorem .*?)(?=\n\n|\Z)",
    re.MULTILINE | re.DOTALL,
)
# The declared name: group 1 of "theorem foo (a : G2) ...".
NAME: re.Pattern[str] = re.compile(r"^theorem (\S+)", re.MULTILINE)
# A tactic a chain may not use anywhere: "simp" not followed by "only", a listed tactic
# as a whole word (not part of a name such as "G2.ext"), or the "<;>" combinator.
BANNED: re.Pattern[str] = re.compile(
    r"(?<![\w.])(?:simp(?! only)|ext|norm_num|decide|omega|linarith|field_simp)(?!\w)"
    r"|<;>",
)
# A rewriting justification: group 1 is the list in "by rw [a, ← b x]".
REWRITE: re.Pattern[str] = re.compile(r"by (?:rw|simp only) \[(.*)\]", re.DOTALL)
# "G2.ext (by ring) rfl": the structure's ext lemma; group 1 is its arguments.
EXT_TERM: re.Pattern[str] = re.compile(
    r"G\d\.ext((?: (?:rfl|\(by (?:ring|module)\)))+)"
)


@dataclasses.dataclass(frozen=True)
class Step:
    """One ``calc`` step: the comment above it and what justifies it."""

    comment: str
    justification: str


def fact_names(rewrites: str) -> list[str]:
    """The distinct facts of a rewrite list, without arrows, arguments or namespaces.

    Args:
        rewrites: The text between the brackets of ``rw [...]``.

    Returns:
        list[str]: the names, in the order of their first use.

    >>> fact_names("← G2.foo a, foo b, _root_.add_zero, bar (by decide)")
    ['foo', 'add_zero', 'bar']
    """
    names: list[str] = []
    depth: int = 0
    item: str = ""
    character: str
    for character in rewrites + ",":
        depth += (character in "([{⟨") - (character in ")]}⟩")
        if character == "," and depth == 0:
            names.append(item.replace("←", "").split()[0].split(".")[-1])
            item = ""
        else:
            item += character
    return list(dict.fromkeys(names))


def split_steps(calc: str) -> list[Step]:
    """The steps of a ``calc`` block.

    Args:
        calc: The text from the word ``calc`` to the end of the proof.

    Returns:
        list[Step]: one entry for each line that starts ``_ =`` or, for a first step
            written under the opening expression, ``=``.

    >>> split_steps("calc a\\n    -- why\\n    _ = b := rfl")
    [Step(comment='why', justification='rfl')]
    """
    steps: list[Step] = []
    comment: list[str] = []
    body: list[str] = []

    def finish() -> None:
        """Close the step being read, if there is one."""
        if body:
            text: str = " ".join(body)
            steps.append(Step(step_comment, text.rpartition(":=")[2].strip()))
            body.clear()

    step_comment: str = ""
    line: str
    for line in map(str.strip, calc.splitlines()[1:]):
        if line.startswith("--"):
            finish()
            comment.append(line.removeprefix("--").strip())
        elif line.startswith(("_ = ", "= ")):
            finish()
            step_comment = " ".join(comment)
            comment.clear()
            body.append(line)
        elif body:
            body.append(line)
    finish()
    return steps


def step_faults(step: Step, is_last: bool, given: frozenset[str]) -> list[str]:
    """What one step does that the rule does not allow.

    Args:
        step: The step.
        is_last: Whether it ends its ``calc``.
        given: The names the chain's ``have`` lines introduce, a group of their own.

    Returns:
        list[str]: one phrase for each fault.

    >>> step_faults(Step("why", "by rw [mul_add, e1_mul_e1]"), True, frozenset())
    ['facts of more than one group: mul_add, e1_mul_e1']
    """

    def collecting(tactic: str) -> list[str]:
        """The faults of a step that ``ring`` or ``module`` proves."""
        missing: list[str] = [w for w in LAWS[tactic] if w not in step.comment]
        return ([] if is_last else [f"{tactic} before the last step"]) + (
            [f"{tactic} without the words: {', '.join(missing)}"] if missing else []
        )

    def one_group(names: list[str]) -> bool:
        """Whether some one group, or the ``have`` lines, holds every name."""
        groups: list[re.Pattern[str]] = list(GROUPS.values())
        return given.issuperset(names) or any(
            all(pattern.fullmatch(name) for name in names) for pattern in groups
        )

    faults: list[str] = [] if step.comment else ["no comment above the step"]
    why: str = step.justification
    rewrite: re.Match[str] | None = REWRITE.fullmatch(why)
    ext_term: re.Match[str] | None = EXT_TERM.fullmatch(why)
    if why in ("by ring", "by module"):
        faults += collecting(why.removeprefix("by "))
    elif ext_term is not None:
        tactic: str
        for tactic in LAWS:
            if f"by {tactic}" in ext_term[1]:
                faults += collecting(tactic)
    elif rewrite is not None:
        names: list[str] = fact_names(rewrite[1])
        if len(names) > 1 and not one_group(names):
            faults.append(f"facts of more than one group: {', '.join(names)}")
    elif re.search(r"(?<!\w)by(?!\w)", why):
        faults.append(f"not an allowed justification: {why}")
    else:
        pass  # rfl, or one theorem applied to arguments
    return faults


def chain_faults(text: str) -> list[str]:
    """Every fault of the marked theorems in one Lean file.

    Args:
        text: The file.

    Returns:
        list[str]: rows ``theorem, step N: fault``, or ``theorem: fault`` for the proof
            as a whole.

    >>> chain_faults("-- chain\\ntheorem foo : a = b := by\\n  ring\\n")
    ['foo: the proof is not a single calc']
    """

    def proof_faults(name: str, proof: str) -> list[str]:
        """The rows of one proof, the text after the theorem's ``:= by``."""
        opening: str
        word: str
        calc: str
        opening, word, calc = proof.partition("calc ")
        # A "have" line of the opening, "have ha0 : a = 0 := foo ha": group 1 its name.
        given: list[str] = re.findall(r"^\s*have (\S+) :", opening, re.MULTILINE)
        other: list[str] = [
            line
            for line in opening.splitlines()
            if line.strip() and not line.startswith(("  have ", "    ", "  --"))
        ]
        if not word or other or "calc " in calc:
            return [f"{name}: the proof is not a single calc"]
        steps: list[Step] = split_steps(calc)
        # "(by decide)" as an argument settles a side condition such as 1 ≠ 2.
        code: str = re.sub(r"--.*", "", proof).replace("(by decide)", "")
        return [f"{name}: uses {found}" for found in BANNED.findall(code)] + [
            f"{name}, step {number}: {fault}"
            for number, step in enumerate(steps, start=1)
            for fault in step_faults(step, number == len(steps), frozenset(given))
        ]

    rows: list[str] = []
    declaration: str
    for declaration in CHAIN.findall(text):
        found: re.Match[str] | None = NAME.search(declaration)
        if found is None:
            continue
        rows += proof_faults(found[1], declaration.partition(":= by\n")[2])
    marked: int = len(re.findall(r"^-- chain$", text, re.MULTILINE))
    if marked != len(CHAIN.findall(text)):
        rows.append("a '-- chain' line has no theorem directly below it")
    return rows


def main() -> None:
    """Print one row for each fault, then how many chains were read."""
    count: int = 0
    path: pathlib.Path
    for path in sorted(PROOFS.glob("*.lean")):
        text: str = path.read_text()
        count += len(CHAIN.findall(text))
        row: str
        for row in chain_faults(text):
            print(f"{path.name}:{row}")
    print(f"{count} chains read")


if __name__ == "__main__":
    main()
