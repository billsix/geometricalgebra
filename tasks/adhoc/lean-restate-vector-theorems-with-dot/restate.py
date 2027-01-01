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
# License along with this library; if not, see <https://www.gnu.org/licenses/>.
"""Restate the theorems of Lean files with ``dot``, as the table classifies them.

For each theorem of a named file whose class in ``data/classification.tsv`` is "the dot
product of two vectors is meant" (or that is named with ``--also``), the statement is
rewritten use by use:

* ``scalar (scalarProduct X Y)`` becomes ``dot X Y``;
* ``scalarProduct X Y = 0`` and ``≠ 0`` become ``dot X Y = zero`` and ``≠ zero``;
* any other ``scalarProduct X Y`` becomes ``(dot X Y).s``.

A proof that starts with ``by`` gets one opening ``rw`` for each use, which turns the
goal and the hypotheses back into the ``scalarProduct`` form the rest of the proof was
written for. The evidence that an operand is a vector is its ``IsVector`` hypothesis or
``isVector_vec``; for a composite operand, the library's ``isVector_`` theorem for it. A theorem with an
operand the script has no evidence for is left as it is, and printed. A term-mode proof is marked with a
``-- RESTATED`` comment and repaired by hand.

Then every use of a restated theorem, in every file, is repaired where the repair is
mechanical:

* an argument for a restated hypothesis ``h`` is wrapped, ``((dot_eq_zero_iff ha
  hb).mpr h)``;
* in a ``rw`` or ``simp`` list, the link rules follow the theorem (``T ha hb, dot_vec ha
  hb``), or come first when it is used right to left (``← dot_vec ha hb, ← T ha hb``).

Every other use is printed, to be repaired by hand from the build's errors.

The script matches on content, so a theorem already restated (no ``scalarProduct`` left
in its statement) is skipped and its uses are left alone: a second run changes nothing.

Run from anywhere:
``python3 tasks/adhoc/lean-restate-vector-theorems-with-dot/restate.py G2.lean G3.lean``.
"""

import argparse
import csv
import dataclasses
import pathlib
import re

import inventory

HERE: pathlib.Path = pathlib.Path(__file__).resolve().parent
REPO: pathlib.Path = HERE.parents[2]
PROOFS: pathlib.Path = REPO / "proofs" / "GacalcProofs"
RESTATED_CLASS: str = "the dot product of two vectors is meant"
ALGEBRAS: tuple[str, ...] = ("G1", "G2", "G3", "Gn")

# A binder that gives a vector hypothesis, "(ha : IsVector a)": group 1 is the
# hypothesis, group 2 the vector.
VECTOR_BINDER: re.Pattern[str] = re.compile(r"\((\w+) : IsVector (\w+)\)")
# The word scalarProduct as an applied function: not part of a longer name.
APPLIED: re.Pattern[str] = re.compile(r"(?<![\w.])scalarProduct(?![\w.])")
# What follows an application that is compared with zero: " = 0" or " ≠ 0", then the
# end of that number. Group 1 is the relation.
ZERO_AFTER: re.Pattern[str] = re.compile(r"\s*(=|≠)\s*0(?=\s*(\)|$|∧|→|↔|:=))")
# The names of a round binder, "(ha : IsVector a)" or "(a b : G2)": group 1 is "ha" or
# "a b".
BINDER_NAMES: re.Pattern[str] = re.compile(r"\(([\w\s'₀-₉]+?) :")
# The tactic that opens a list of rewrite rules, at the end of the text before the
# "[": "rw", "rewrite", "simp", "simp only", "simp_rw", "nth_rewrite 2", "nth_rw 2".
RULE_LIST_OPENER: re.Pattern[str] = re.compile(
    r"(rw|rewrite|simp|simp only|simp_rw|nth_rewrite \d+|nth_rw \d+)\s*$"
)
# A Lean comment: a block "/- ... -/" (doc comments included) or a line "-- ...".
COMMENT: re.Pattern[str] = re.compile(r"/-.*?-/|--[^\n]*", re.DOTALL)


@dataclasses.dataclass(frozen=True)
class Signature:
    """What changed in one restated theorem, for its callers.

    Attributes:
        explicit: the names of its round binders, in order.
        hypothesis_rules: for each restated hypothesis, the rules that turn its new
            form back into the old one.
        left_rules: the same for the left side of the conclusion (all of it, when it
            is neither an equation nor an "if and only if").
        right_rules: the same for the right side.
        one_sided: whether the conclusion is neither an equation nor an "if and only
            if" (a product compared with zero).
    """

    explicit: list[str]
    hypothesis_rules: dict[str, list[str]]
    left_rules: list[str]
    right_rules: list[str]
    one_sided: bool


class NoEvidenceError(Exception):
    """No term is known that proves an operand is a vector."""


@dataclasses.dataclass(frozen=True)
class Context:
    """What a statement offers as evidence that an operand is a vector.

    Attributes:
        vectors: for each vector of the statement, its ``IsVector`` hypothesis.
        hypotheses: for each other hypothesis, by the text of its proposition, its name.
        algebra: "G1", "G2", "G3" or "Gn".
    """

    vectors: dict[str, str]
    hypotheses: dict[str, str]
    algebra: str


def parts(operand: str) -> list[str]:
    """The function and the arguments of a bracketed application, ``(f X Y)``."""
    found: list[str] = []
    rest: str = operand[1:-1]
    while True:
        part: str
        part, rest = inventory.atom(rest)
        if not part:
            return found
        found.append(part)


def evidence(operand: str, context: Context) -> str:
    """The term that proves ``operand`` is a vector.

    Raises:
        NoEvidenceError: when the statement's hypotheses and the library's
            ``isVector_`` theorems do not give one.
    """
    if operand in context.vectors:
        return context.vectors[operand]
    if context.algebra == "G3" and operand in ("e_1", "e_2", "e_3"):
        return f"isVector_{operand}"
    if not operand.startswith("("):
        raise NoEvidenceError(operand)

    def hypothesis(proposition: str) -> str:
        if proposition not in context.hypotheses:
            raise NoEvidenceError(f"{operand}: no hypothesis {proposition}")
        return context.hypotheses[proposition]

    function: str
    arguments: list[str]
    function, *arguments = parts(operand)
    match (function, context.algebra, len(arguments)):
        case ("vec", "G2", 2):
            return "(isVector_vec _ _)"
        case ("vec", "G3", 3):
            return "(isVector_vec _ _ _)"
        case ("sub" | "add", _, 2):
            return (
                f"({evidence(arguments[0], context)}.{function} {evidence(arguments[1], context)})"
            )
        case ("smul", _, 2):
            return f"({evidence(arguments[1], context)}.smul _)"
        case ("proj" | "cross", _, 2):
            return (
                f"(isVector_{function} {evidence(arguments[0], context)}"
                f" {evidence(arguments[1], context)})"
            )
        case ("reject", "G3", 2) if arguments[0].startswith("(wedge "):
            # a rejection from a plane: the plane's own hypothesis, or the frame's
            plane: list[str] = parts(arguments[0])[1:]
            vectors_of_plane: str = " ".join(
                evidence(vector, context) for vector in [*plane, arguments[1]]
            )
            nonzero: str = f"magnitudeSquared (wedge {plane[0]} {plane[1]}) ≠ 0"
            if nonzero in context.hypotheses:
                return f"(isVector_reject_plane {vectors_of_plane} {context.hypotheses[nonzero]})"
            volume: str = hypothesis(f"magnitudeSquared (vol3 {plane[0]} {plane[1]} {arguments[1]}) ≠ 0")
            return (
                f"(isVector_reject_plane {vectors_of_plane}"
                f" (frame_nonzero {vectors_of_plane} {volume}).1)"
            )
        case ("reject", _, 2):
            pair: str = f"{evidence(arguments[0], context)} {evidence(arguments[1], context)}"
            if f"magnitudeSquared {arguments[0]} ≠ 0" in context.hypotheses:
                return (
                    f"(isVector_reject {pair} {context.hypotheses[f'magnitudeSquared {arguments[0]} ≠ 0']})"
                )
            if context.algebra == "G2":
                area: str = hypothesis(f"magnitudeSquared (wedge {arguments[0]} {arguments[1]}) ≠ 0")
                return f"(isVector_reject_of_frame {pair} {area})"
            # In G3, the frame's volume hypothesis "magnitudeSquared (vol3 a1 a2 a3) ≠ 0" names the
            # third vector: group 1.
            proposition: str
            for proposition in context.hypotheses:
                third: re.Match[str] | None = re.fullmatch(
                    rf"magnitudeSquared \(vol3 {re.escape(arguments[0])} {re.escape(arguments[1])} (\w+)\) ≠ 0",
                    proposition,
                )
                if third:
                    return (
                        f"(isVector_reject {pair} (frame_nonzero {pair}"
                        f" {evidence(third.group(1), context)}"
                        f" {context.hypotheses[proposition]}).2)"
                    )
            raise NoEvidenceError(f"{operand}: no hypothesis that {arguments[0]} is not zero")
        case ("dual", "G2", 1):
            return f"(isVector_dual {evidence(arguments[0], context)})"
        case ("dual", "G3", 1) if arguments[0].startswith("(wedge "):
            wedged: list[str] = parts(arguments[0])[1:]
            return (
                "(isVector_dual_of_isBivector (isBivector_wedge"
                f" {evidence(wedged[0], context)} {evidence(wedged[1], context)}))"
            )
        case ("project_plane", "G3", 3):
            return "(isVector_project_plane " + " ".join(
                evidence(argument, context) for argument in arguments
            ) + ")"
        case ("segmentMidpoint", "G2", 2):
            return (
                f"(isVector_segmentMidpoint {evidence(arguments[0], context)}"
                f" {evidence(arguments[1], context)})"
            )
        case ("rotateFromToProj", "G2", 3):
            return (
                f"(isVector_rotateFromToProj {arguments[0]}"
                f" {evidence(arguments[1], context)} {arguments[2]})"
            )
        case ("recip1" | "recip2", "G2", 2):
            return (
                f"(isVector_{function} {evidence(arguments[0], context)}"
                f" {evidence(arguments[1], context)}"
                f" {hypothesis(f'magnitudeSquared (wedge {arguments[0]} {arguments[1]}) ≠ 0')})"
            )
        case ("recip1" | "recip2" | "recip3", "G3", 3):
            frame: str = " ".join(arguments)
            projection: str = {"recip1": ".1", "recip2": ".2.1", "recip3": ".2.2"}[function]
            return (
                "(isVector_recip "
                + " ".join(evidence(argument, context) for argument in arguments)
                + f" {hypothesis(f'magnitudeSquared (vol3 {frame}) ≠ 0')}){projection}"
            )
        case ("comb", "G3", 6):
            return "(isVector_comb " + " ".join(
                evidence(argument, context) for argument in arguments[:3]
            ) + " _ _ _)"
        case _:
            raise NoEvidenceError(operand)


def restate_text(text: str, context: Context) -> tuple[str, list[str]]:
    """Rewrite every application in ``text``.

    Returns:
        The new text, and for each application the rewrite rule that turns its new
        form back into the old one.
    """
    rules: list[str] = []
    result: str = ""
    position: int = 0
    while True:
        found: re.Match[str] | None = APPLIED.search(text, position)
        if not found:
            return result + text[position:], rules
        left: str
        right: str
        rest: str
        left, rest = inventory.atom(text[found.end() :])
        right, rest = inventory.atom(rest)
        if not (left and right):
            result += text[position : found.end()]
            position = found.end()
            continue
        end: int = len(text) - len(rest)
        before: str = result + text[position : found.start()]
        proofs_of_vectors: str = f"{evidence(left, context)} {evidence(right, context)}"
        zero: re.Match[str] | None = ZERO_AFTER.match(rest)
        if before.rstrip().endswith("scalar (") and rest.lstrip().startswith(")"):
            # "scalar (scalarProduct X Y)" -> "dot X Y": the wrapper and its bracket go
            before = before.rstrip()[: -len("scalar (")]
            bare: bool = before.rstrip().endswith(("(", "=", ":"))
            result = before + (f"dot {left} {right}" if bare else f"(dot {left} {right})")
            position = end + rest.index(")") + 1
            rules.append(f"dot_vec {proofs_of_vectors}")
        # Compared with zero, and the whole of that side: after a bracket, a colon,
        # a connective or a comma, not the last term of a sum.
        elif zero and re.search(r"(^|[(:∧→↔,])\s*$", before):
            relation: str = zero.group(1)
            result = before + f"dot {left} {right} {relation} zero"
            position = end + zero.end()
            link: str = "dot_eq_zero_iff" if relation == "=" else "dot_ne_zero_iff"
            rules.append(f"{link} {proofs_of_vectors}")
        else:
            result = before + f"(dot {left} {right}).s"
            position = end
            rules.append(f"dot_s_vec {proofs_of_vectors}")


def binders(statement: str) -> list[tuple[int, int, list[str]]]:
    """The top-level round-bracket binders of a statement, ``(names : type)``.

    Returns:
        For each, its start and end in the statement and its names.
    """
    found: list[tuple[int, int, list[str]]] = []
    depth: int = 0
    start: int = 0
    index: int
    character: str
    for index, character in enumerate(statement):
        match character:
            case "(" | "[" | "{" | "⟨":
                if depth == 0:
                    start = index
                depth += 1
            case ")" | "]" | "}" | "⟩":
                depth -= 1
                if depth == 0 and character == ")":
                    named: re.Match[str] | None = BINDER_NAMES.match(statement[start : index + 1])
                    if named:
                        found.append((start, index + 1, named.group(1).split()))
            case ":" if depth == 0:
                return found
            case _:
                pass
    return found


def split_conclusion(conclusion: str) -> int:
    """Where the right side of a conclusion starts: at its ``↔``, or at its first ``=``.

    Returns:
        The index, or the length of the text when the conclusion has one side only
        (``scalarProduct a b = 0`` is one side: the comparison with zero is one use;
        so is a conjunction of statements).
    """
    depth: int = 0
    equals_at: int = -1
    index: int
    character: str
    for index, character in enumerate(conclusion):
        match character:
            case "(" | "[" | "{" | "⟨":
                depth += 1
            case ")" | "]" | "}" | "⟩":
                depth -= 1
            case "↔" if depth == 0:
                return index
            case "∧" | "∨" | "→" | "∃" | "∀" if depth == 0:
                # several statements joined: no one equation to read a side of
                return len(conclusion)
            case "=" if depth == 0 and equals_at < 0 and conclusion[index - 1] == " ":
                equals_at = index
            case _:
                pass
    if equals_at < 0 or conclusion[equals_at + 1 :].strip() == "0":
        return len(conclusion)
    return equals_at


def unique(rules: list[str]) -> list[str]:
    """The rules in order, each once."""
    return list(dict.fromkeys(rules))


def restate(declaration: inventory.Declaration) -> tuple[str, str, Signature] | None:
    """The new statement and proof of one theorem, or ``None`` when nothing changes."""
    statement: str = declaration.statement
    if not APPLIED.search(statement):
        return None
    context: Context = Context(
        vectors={vector: hypothesis for hypothesis, vector in VECTOR_BINDER.findall(statement)},
        hypotheses={
            # "(han : magnitudeSquared a ≠ 0)": the proposition, then the name.
            statement[start + 1 : end - 1].partition(" : ")[2]: names[0]
            for start, end, names in binders(statement)
            if len(names) == 1
        },
        algebra=algebra_of(declaration.namespace),
    )
    pieces: list[str] = []
    opening: list[str] = []
    explicit: list[str] = []
    hypothesis_rules: dict[str, list[str]] = {}
    position: int = 0
    start: int
    end: int
    names: list[str]
    new: str
    rules: list[str]
    for start, end, names in binders(statement):
        new, rules = restate_text(statement[start:end], context)
        pieces.append(statement[position:start] + new)
        position = end
        explicit.extend(names)
        if rules:
            hypothesis_rules[names[0]] = unique(rules)
            opening.append(f"  rw [{', '.join(unique(rules))}] at {names[0]}")
    conclusion: str = statement[position:]
    right_at: int = split_conclusion(conclusion)
    left_rules: list[str]
    right_rules: list[str]
    new, left_rules = restate_text(conclusion[:right_at], context)
    pieces.append(new)
    new, right_rules = restate_text(conclusion[right_at:], context)
    pieces.append(new)
    rules = unique(left_rules + right_rules)
    if rules:
        opening.append(f"  rw [{', '.join(rules)}]")
    signature: Signature = Signature(
        explicit,
        hypothesis_rules,
        unique(left_rules),
        unique(right_rules),
        right_at == len(conclusion),
    )
    proof: str = declaration.proof
    by: re.Match[str] | None = re.match(r"(\s*)by[ \t]*(\n?)", proof)
    if by is None:
        return (
            "".join(pieces),
            "\n  -- RESTATED: a term-mode proof, repair by hand" + proof,
            signature,
        )
    body: str = proof[by.end() :]
    if not by.group(2):
        body = "  " + body
    return "".join(pieces), " by\n" + "\n".join(opening) + "\n" + body, signature


def targets(file_name: str, also: list[str]) -> set[tuple[str, str]]:
    """The (namespace, name) pairs to restate in one file."""
    with (HERE / "data" / "classification.tsv").open() as handle:
        rows: list[dict[str, str]] = list(csv.DictReader(handle, delimiter="\t"))
    return {
        (row["theorem"].rpartition(".")[0], row["theorem"].rpartition(".")[2])
        for row in rows
        if row["file"] == file_name and (row["class"] == RESTATED_CLASS or row["theorem"] in also)
    }


def algebra_of(namespace: str) -> str:
    """The algebra a namespace belongs to: the first of G1, G2, G3, Gn in it."""
    part: str
    for part in namespace.split("."):
        if part in ALGEBRAS:
            return part
    return ""


def namespace_at_each_line(lines: list[str]) -> list[str]:
    """The open namespace at each line of a file, joined with dots."""
    open_namespaces: list[str] = []
    found: list[str] = []
    line: str
    for line in lines:
        # A "namespace NAME" line opens a namespace: group 1 is NAME.
        opened: re.Match[str] | None = re.match(r"namespace\s+(\S+)", line)
        if opened:
            open_namespaces.append(opened.group(1))
        # An "end NAME" line closes one: group 1 is NAME.
        closed: re.Match[str] | None = re.match(r"end\s+(\S+)", line)
        if closed and open_namespaces and open_namespaces[-1] == closed.group(1):
            open_namespaces.pop()
        found.append(".".join(open_namespaces))
    return found


def arguments_after(text: str, count: int) -> tuple[list[str], int]:
    """Up to ``count`` arguments on the same line as the start of ``text``.

    Returns:
        The arguments and the length of the text they take.
    """
    found: list[str] = []
    taken: int = 0
    while len(found) < count:
        # The spaces before the next argument, on this line.
        spaces: re.Match[str] | None = re.match(r"[ ]+", text[taken:])
        if not spaces:
            break
        argument: str
        rest: str
        argument, rest = inventory.atom(text[taken + spaces.end() :])
        if not argument or argument in ("at", "with", "using", "from"):
            break
        found.append(argument)
        taken = len(text) - len(rest)
    return found, taken


def substitute(rule: str, by_name: dict[str, str]) -> str | None:
    """A rule with the theorem's binder names replaced by a call's arguments.

    Returns:
        ``None`` when the rule names a binder the call gives no argument for.
    """
    missing: bool = False

    def replace(found: re.Match[str]) -> str:
        nonlocal missing
        word: str = found.group(0)
        if word not in by_name:
            return word
        if by_name[word] == "":
            missing = True
        return by_name[word]

    # A whole identifier, e.g. "ha" in "dot_vec ha hb" but not the "ha" of "hab".
    result: str = re.sub(r"(?<![\w.'])[A-Za-z_][\w']*(?![\w'])", replace, rule)
    return None if missing else result


def fix_callers(signatures: dict[tuple[str, str], Signature]) -> None:
    """Repair the uses of the restated theorems in every Lean file."""
    if not signatures:
        return
    names: str = "|".join(
        sorted({re.escape(name) for _, name in signatures}, key=len, reverse=True)
    )
    # A use of one of the theorems, e.g. "G3.mul_eq_wedge_of_perp": group 1 is the
    # qualifier ("G3", or nothing), group 2 the name.
    use: re.Pattern[str] = re.compile(
        rf"(?<![\w.'`])(?:(?:GacalcProofs\.)?(G[123n])\.)?({names})(?![\w'])"
    )
    path: pathlib.Path
    for path in sorted(PROOFS.glob("*.lean")):
        text: str = path.read_text()
        comments: list[tuple[int, int]] = [found.span() for found in COMMENT.finditer(text)]
        namespaces: list[str] = namespace_at_each_line(text.splitlines())
        edits: list[tuple[int, int, str]] = []
        found: re.Match[str]
        for found in use.finditer(text):
            if any(start <= found.start() < end for start, end in comments):
                continue
            line_number: int = text.count("\n", 0, found.start())
            line_start: int = text.rfind("\n", 0, found.start()) + 1
            # The text before the name on its line ends with the keyword: its declaration.
            if re.search(r"\b(theorem|lemma)\s+$", text[line_start : found.start()]):
                continue
            algebra: str = found.group(1) or algebra_of(namespaces[line_number])
            signature: Signature | None = signatures.get((algebra, found.group(2)))
            if signature is None:
                continue
            where: str = f"{path.name}:{line_number + 1}: {found.group(0)}"
            given: list[str]
            taken: int
            given, taken = arguments_after(text[found.end() :], len(signature.explicit))
            call_end: int = found.end() + taken
            by_name: dict[str, str] = {
                name: (given[index] if index < len(given) else "")
                for index, name in enumerate(signature.explicit)
            }
            # the arguments for restated hypotheses
            offset: int = found.end()
            index: int
            argument: str
            for index, argument in enumerate(given):
                offset = text.index(argument, offset)
                name: str = signature.explicit[index]
                if name in signature.hypothesis_rules:
                    rules: list[str | None] = [
                        substitute(rule, by_name) for rule in signature.hypothesis_rules[name]
                    ]
                    if None in rules:
                        print(f"{where}: hypothesis {name}: by hand")
                    elif len(rules) == 1 and str(rules[0]).startswith(
                        ("dot_eq_zero_iff", "dot_ne_zero_iff")
                    ):
                        edits.append(
                            (offset, offset + len(argument), f"(({rules[0]}).mpr {argument})")
                        )
                    else:
                        joined: str = ", ".join(str(rule) for rule in rules)
                        edits.append(
                            (
                                offset,
                                offset + len(argument),
                                f"(by rw [{joined}]; exact {argument})",
                            )
                        )
                offset += len(argument)
            missing: list[str] = [
                name for name in signature.hypothesis_rules if by_name.get(name, "") == ""
            ]
            if missing:
                print(f"{where}: no argument for {', '.join(missing)}: by hand")
            # the conclusion
            if not (signature.left_rules or signature.right_rules):
                continue
            left: list[str | None] = [substitute(rule, by_name) for rule in signature.left_rules]
            right: list[str | None] = [
                substitute(rule, by_name) for rule in signature.right_rules
            ]
            conclusion: list[str | None] = left + right
            before: str = text[: found.start()].rstrip()
            backward: bool = before.endswith("←")
            if backward:
                before = before[:-1].rstrip()
            in_list: bool = before.endswith(",") or before.endswith("[")
            opener_at: int = -1
            depth: int = 0
            position: int
            for position in range(found.start() - 1, max(found.start() - 2000, -1), -1):
                character: str = text[position]
                if character in ")]}⟩":
                    depth += 1
                elif character in "([{⟨":
                    if depth == 0:
                        opener_at = position if character == "[" else -1
                        break
                    depth -= 1
            listed: bool = (
                in_list and opener_at >= 0 and bool(RULE_LIST_OPENER.search(text[:opener_at]))
            )
            if (
                (signature.one_sided or not listed)
                and len(conclusion) == 1
                and conclusion[0] is not None
                and conclusion[0].startswith(("dot_eq_zero_iff", "dot_ne_zero_iff"))
                and len(given) == len(signature.explicit)
            ):
                # a proof that the dot product is (or is not) zero: read it back as a
                # proof about the scalar product
                edits.append((found.start(), found.start(), f"(({conclusion[0]}).mp ("))
                edits.append((call_end, call_end, "))"))
                continue
            if (
                None in conclusion
                or not in_list
                or opener_at < 0
                or not RULE_LIST_OPENER.search(text[:opener_at])
            ):
                print(f"{where}: conclusion used outside a rule list: by hand")
                continue
            # A rule turns the new form into the old one. Left to right, the theorem
            # reads its left side in the goal (so the goal is first put in the new form)
            # and writes its right side (which is then put back in the old form); right
            # to left, the two sides change places.
            reads: list[str | None] = right if backward else left
            writes: list[str | None] = left if backward else right
            first_at: int = text.rfind("←", 0, found.start()) if backward else found.start()
            if reads:
                edits.append((first_at, first_at, "".join(f"← {rule}, " for rule in reads)))
            if writes:
                edits.append((call_end, call_end, "".join(f", {rule}" for rule in writes)))
        start: int
        end: int
        new: str
        for start, end, new in sorted(edits, reverse=True):
            text = text[:start] + new + text[end:]
        if edits:
            path.write_text(text)
            print(f"{path.name}: {len(edits)} uses repaired")


def main() -> None:
    """Restate the listed theorems of the files named on the command line."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", help="file names under proofs/GacalcProofs")
    parser.add_argument("--also", action="append", default=[], help="a qualified theorem name")
    parser.add_argument("--skip", action="append", default=[], help="a qualified theorem name")
    arguments: argparse.Namespace = parser.parse_args()
    signatures: dict[tuple[str, str], Signature] = {}
    file_name: str
    for file_name in arguments.files:
        path: pathlib.Path = PROOFS / file_name
        wanted: set[tuple[str, str]] = targets(file_name, arguments.also)
        text: str = path.read_text()
        changed: int = 0
        # Bottom-up, so that an edit does not move the text of a declaration above it.
        declaration: inventory.Declaration
        for declaration in reversed(inventory.declarations(path)):
            short_namespace: str = declaration.namespace.removeprefix("GacalcProofs.")
            qualified: str = f"{short_namespace}.{declaration.name}"
            if (short_namespace, declaration.name) not in wanted or qualified in arguments.skip:
                continue
            new: tuple[str, str, Signature] | None
            try:
                new = restate(declaration)
            except NoEvidenceError as error:
                print(f"{file_name}: {qualified}: left as it is, no vector evidence: {error}")
                continue
            if new is None:
                continue
            old: str = declaration.statement + ":=" + declaration.proof
            if text.count(old) != 1:
                print(f"{file_name}: {qualified}: its text was not found once, skipped")
                continue
            text = text.replace(old, new[0] + ":=" + new[1])
            signatures[(algebra_of(short_namespace), declaration.name)] = new[2]
            changed += 1
        path.write_text(text)
        print(f"{file_name}: {changed} restated of {len(wanted)} listed")
    fix_callers(signatures)


if __name__ == "__main__":
    main()
