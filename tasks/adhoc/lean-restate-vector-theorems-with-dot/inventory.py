"""List every Lean declaration that mentions ``scalarProduct``, one row each.

For tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md. A row says where the
declaration is, whether ``scalarProduct`` is in its statement or only in its proof,
what the two operands of each use in the statement are and whether each is known to
be a vector, and whether the proof unfolds the definition.

Prints tab-separated text with a header line. Run by ``discover.sh`` beside it.
"""

import dataclasses
import pathlib
import re
import sys

REPO: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
PROOFS: pathlib.Path = REPO / "proofs" / "GacalcProofs"

# A Lean declaration line, e.g. "@[simp] private theorem foo_bar :": optional
# attribute and modifiers, then group 1 the keyword and group 2 the declared name.
DECLARATION: re.Pattern[str] = re.compile(
    r"^(?:@\[[^\]]*\]\s*)?(?:private |protected |noncomputable )*"
    r"(theorem|lemma|def|abbrev|structure|instance)\s+([A-Za-z_][\w.']*)"
)
# A line that ends the declaration above it: a doc comment or section comment
# ("/-- ...", "/-! ..."), a twin tag ("-- twin: ..."), or a "namespace", "end",
# "section" or "open" line.
BOUNDARY: re.Pattern[str] = re.compile(r"^(/-[-!]|-- twin:|namespace\s|end\s|section\b|open\s)")
# The whole word scalarProduct, e.g. in "scalarProduct a b" but not in
# "scalarProduct_comm" or "toG2_scalarProduct".
BARE: re.Pattern[str] = re.compile(r"(?<![\w.])scalarProduct(?![\w'])")
# Any identifier that has scalarProduct in it, e.g. "mul_eq_scalarProduct_add_wedge".
ANY_NAME: re.Pattern[str] = re.compile(r"[\w.']*scalarProduct[\w']*")
# An identifier at the start of the text, e.g. "a", "a1", "w₃" or "G2.e_1".
IDENTIFIER: re.Pattern[str] = re.compile(r"[A-Za-z_α-ωϑ][\w.'₀-₉]*")
# A hypothesis that names a vector, e.g. "IsVector a": group 1 is the name.
IS_VECTOR: re.Pattern[str] = re.compile(r"IsVector\s+([A-Za-z_][\w'₀-₉]*)")

# Operations whose value is a vector when the listed arguments (by position, from 0)
# are vectors. An empty tuple means the value is always a vector. Each entry rests on
# a theorem of the corpus or on the constructor's own definition: isVector_vec,
# isVector_uvec, IsVector.add, IsVector.sub, IsVector.smul, isVector_proj,
# isVector_cross, isVector_recip1 (and 2, 3), isVector_dual (G2),
# isVector_rotXY (and XZ, YZ), sandwich_evenVersor_vec_isVector.
VECTOR_VALUED: dict[str, tuple[int, ...]] = {
    "vec": (),
    "e_1": (),
    "e_2": (),
    "e_3": (),
    "uvec": (),
    "add": (0, 1),
    "sub": (0, 1),
    "neg": (0,),
    "smul": (1,),
    "proj": (0, 1),
    "cross": (0, 1),
    # The reciprocal frame takes two vectors in G2 and three in G3: the third position
    # is checked only when the call has a third argument.
    "recip1": (0, 1, 2),
    "recip2": (0, 1, 2),
    "recip3": (0, 1, 2),
    "dual": (0,),
    "rotPlane": (2,),
    "rotXY": (2,),
    "rotXZ": (2,),
    "rotYZ": (2,),
    "sandwich": (1,),
}
# Operations whose value is a vector for vector arguments, with no theorem that says
# so: each proof that needs the fact derives it inline.
VECTOR_VALUED_WITHOUT_A_THEOREM: dict[str, tuple[int, ...]] = {
    "reject": (0, 1),
    "proj_plane": (0, 1, 2),
    "comb": (0, 1, 2),
    "segmentMidpoint": (0, 1),
    "rotateFromToProj": (0, 1, 2),
    "rotorSandwich": (1,),
}
# The operations that also take a plane, written as the wedge of two vectors, where
# the tables above say "vector".
TAKES_A_PLANE: frozenset[str] = frozenset({"reject", "dual"})


@dataclasses.dataclass(frozen=True)
class Declaration:
    """One declaration of a Lean file.

    Attributes:
        path: the file, relative to the repository root.
        line: the line of the keyword, from 1.
        namespace: the namespace the declaration is in.
        kind: the keyword (``theorem``, ``def``, ...).
        name: the declared name, unqualified.
        twin: whether a ``-- twin:`` tag is above it.
        statement: the text up to the first ``:=`` outside brackets.
        proof: the text after it.
    """

    path: str
    line: int
    namespace: str
    kind: str
    name: str
    twin: bool
    statement: str
    proof: str


def split_at_assignment(text: str) -> tuple[str, str]:
    """Split a declaration at its first ``:=`` outside brackets.

    Args:
        text: the declaration, from its keyword to its last line.

    Returns:
        The statement and the proof; the proof is empty when there is no ``:=``.
    """
    depth: int = 0
    index: int
    character: str
    for index, character in enumerate(text):
        match character:
            case "(" | "[" | "{" | "⟨":
                depth += 1
            case ")" | "]" | "}" | "⟩":
                depth -= 1
            case ":" if depth == 0 and text[index : index + 2] == ":=":
                return text[:index], text[index + 2 :]
            case _:
                pass
    return text, ""


def declarations(path: pathlib.Path) -> list[Declaration]:
    """The declarations of one Lean file, in file order.

    Args:
        path: the file.

    Returns:
        One ``Declaration`` per theorem, lemma, def, abbrev, structure or instance.
    """
    found: list[Declaration] = []
    namespaces: list[str] = []
    lines: list[str] = path.read_text().splitlines()
    # The declaration being read: its first line's index and match, or None between two.
    start: int | None = None
    opened_by: re.Match[str] | None = None

    def finish(end: int) -> None:
        if start is None or opened_by is None:
            return
        statement: str
        proof: str
        statement, proof = split_at_assignment("\n".join(lines[start:end]))
        found.append(
            Declaration(
                path=str(path.relative_to(REPO)),
                line=start + 1,
                namespace=".".join(namespaces),
                kind=opened_by.group(1),
                name=opened_by.group(2),
                twin=any(
                    earlier.startswith("-- twin:")
                    for earlier in lines[max(0, start - 40) : start]
                    if not BOUNDARY.match(earlier) or earlier.startswith("-- twin:")
                )
                and twin_belongs(lines, start),
                statement=statement,
                proof=proof,
            )
        )

    index: int
    line: str
    for index, line in enumerate(lines):
        declared: re.Match[str] | None = DECLARATION.match(line)
        if declared or BOUNDARY.match(line):
            finish(index)
            start = index if declared else None
            opened_by = declared
        # A "namespace NAME" line opens a namespace: group 1 is NAME.
        opened: re.Match[str] | None = re.match(r"namespace\s+(\S+)", line)
        if opened:
            namespaces.append(opened.group(1))
        # An "end NAME" line closes one: group 1 is NAME.
        closed: re.Match[str] | None = re.match(r"end\s+(\S+)", line)
        if closed and namespaces and namespaces[-1] == closed.group(1):
            namespaces.pop()
    finish(len(lines))
    return found


def twin_belongs(lines: list[str], start: int) -> bool:
    """Whether the nearest ``-- twin:`` tag above line ``start`` is this declaration's.

    A tag sits above the declaration's doc comment, so between the tag and the
    keyword there is the doc comment and nothing else.

    Args:
        lines: the file's lines.
        start: the index of the declaration's keyword line.

    Returns:
        True when no other declaration lies between the tag and ``start``.
    """
    index: int
    for index in range(start - 1, -1, -1):
        if lines[index].startswith("-- twin:"):
            return True
        if DECLARATION.match(lines[index]):
            return False
    return False


def atom(text: str) -> tuple[str, str]:
    """Read one argument from the start of ``text``.

    Args:
        text: Lean text that starts, after spaces, with an argument.

    Returns:
        The argument (a bracketed expression with its brackets, or an identifier) and
        the text after it; the argument is empty when the text starts with neither.
    """
    stripped: str = text.lstrip()
    if stripped.startswith("("):
        depth: int = 0
        index: int
        character: str
        for index, character in enumerate(stripped):
            depth += {"(": 1, ")": -1}.get(character, 0)
            if depth == 0:
                return stripped[: index + 1], stripped[index + 1 :]
        return "", stripped
    named: re.Match[str] | None = IDENTIFIER.match(stripped)
    if named:
        return named.group(0), stripped[named.end() :]
    return "", stripped


def uses(text: str) -> list[tuple[str, str, str]]:
    """The applications ``scalarProduct X Y`` in ``text``.

    Args:
        text: Lean text.

    Returns:
        For each application, in order of appearance, its two operands and how the
        number is used: ``"wrapped"`` (made a multivector, ``scalar (scalarProduct a
        b)``), ``"zero"`` (compared with 0) or ``"number"`` (anything else). A bare
        ``scalarProduct`` with no operands (in a ``simp only`` list) is left out.
    """
    found: list[tuple[str, str, str]] = []
    bare: re.Match[str]
    for bare in BARE.finditer(text):
        left: str
        rest: str
        left, rest = atom(text[bare.end() :])
        right: str
        right, rest = atom(rest)
        if not (left and right):
            continue
        before: str = text[: bare.start()].rstrip()
        if before.endswith(("scalar (", "scalar")):
            found.append((left, right, "wrapped"))
        # What follows is "= 0" or "≠ 0" and then no more of a number, e.g.
        # "scalarProduct a b = 0)" but not "scalarProduct a b = 0.5" or "= 0 + x".
        elif re.match(r"\s*(=|≠)\s*0\s*(\)|$|∧|→|↔)", rest) or re.search(
            # The same with 0 on the left: "0 = scalarProduct a b".
            r"(^|[(:∧→↔])\s*0\s*(=|≠)$",
            before,
        ):
            found.append((left, right, "zero"))
        else:
            found.append((left, right, "number"))
    return found


def is_vector(expression: str, vectors: frozenset[str]) -> str:
    """Whether ``expression`` is known to be a vector.

    Args:
        expression: an operand, with or without its brackets.
        vectors: the names the statement has an ``IsVector`` hypothesis for.

    Returns:
        ``"vector"``; ``"vector, no theorem"`` when it is one by an operation that has
        no theorem saying so; or ``"?head"``, naming the variable with no ``IsVector``
        hypothesis or the operation that does not give a vector.
    """
    inner: str = expression.strip()
    while inner.startswith("(") and atom(inner) == (inner, ""):
        inner = inner[1:-1].strip()
    head: str
    rest: str
    head, rest = atom(inner)
    if head in vectors:
        return "vector"
    # Qualified names such as G2.e_1 are looked up by their last component.
    operation: str = head.rsplit(".", 1)[-1]
    proved: tuple[int, ...] | None = VECTOR_VALUED.get(operation)
    needed: tuple[int, ...] | None = (
        VECTOR_VALUED_WITHOUT_A_THEOREM.get(operation) if proved is None else proved
    )
    if needed is None:
        return f"?{head}"
    arguments: list[str] = []
    while True:
        argument: str
        argument, rest = atom(rest)
        if not argument:
            break
        arguments.append(argument)

    def argument_verdict(position: int) -> str:
        if position >= len(arguments):
            return f"?{head}"
        argument: str = arguments[position].strip()
        # "(wedge a b)" with a and b vectors, where the operation takes a plane.
        if operation in TAKES_A_PLANE and argument.startswith("(wedge "):
            first: str
            second: str
            after: str
            first, after = atom(argument[len("(wedge ") : -1])
            second, after = atom(after)
            return next(
                (
                    verdict
                    for verdict in (is_vector(first, vectors), is_vector(second, vectors))
                    if verdict != "vector"
                ),
                "vector",
            )
        return is_vector(argument, vectors)

    verdicts: list[str] = [
        argument_verdict(position)
        for position in needed
        if position < len(arguments) or not operation.startswith("recip")
    ]
    unknown: str | None = next(
        (verdict for verdict in verdicts if verdict.startswith("?")),
        None,
    )
    if unknown is not None:
        return unknown
    if proved is None or "vector, no theorem" in verdicts:
        return "vector, no theorem"
    return "vector"


def conclusion(statement: str) -> str:
    """The part of a statement after its binders.

    Args:
        statement: the declaration up to ``:=``.

    Returns:
        The text after the last ``:`` outside brackets, or all of it when there is none.
    """
    depth: int = 0
    last: int = -1
    index: int
    character: str
    for index, character in enumerate(statement):
        match character:
            case "(" | "[" | "{" | "⟨":
                depth += 1
            case ")" | "]" | "}" | "⟩":
                depth -= 1
            case ":" if depth == 0:
                last = index
            case _:
                pass
    return statement[last + 1 :]


def row(declaration: Declaration) -> list[str]:
    """The inventory row of one declaration.

    Args:
        declaration: a declaration that mentions ``scalarProduct`` somewhere.

    Returns:
        The columns named in ``HEADER``.
    """
    vectors: frozenset[str] = frozenset(IS_VECTOR.findall(declaration.statement))
    concluded: str = conclusion(declaration.statement)
    in_conclusion: list[tuple[str, str, str]] = uses(concluded)
    in_hypotheses: list[tuple[str, str, str]] = uses(declaration.statement[: -len(concluded) or None])

    def described(found: list[tuple[str, str, str]]) -> str:
        return "; ".join(
            f"{left} · {right} [{is_vector(left, vectors)} | {is_vector(right, vectors)} | {context}]"
            for left, right, context in found
        )

    return [
        declaration.path.removeprefix("proofs/GacalcProofs/"),
        str(declaration.line),
        declaration.namespace.removeprefix("GacalcProofs."),
        declaration.kind,
        declaration.name,
        "twin" if declaration.twin else "",
        ",".join(sorted(vectors)),
        str(len(in_hypotheses)),
        described(in_hypotheses),
        str(len(in_conclusion)),
        described(in_conclusion),
        # The proof unfolds the definition: the bare word is in it with no operands
        # after it (in a "simp only [...]" list, an "unfold" or a "rw").
        str(len(BARE.findall(declaration.proof)) - len(uses(declaration.proof))),
        # The proof names a lemma about it, e.g. scalarProduct_comm.
        str(len([name for name in ANY_NAME.findall(declaration.proof) if not BARE.fullmatch(name)])),
    ]


HEADER: list[str] = [
    "file",
    "line",
    "namespace",
    "kind",
    "name",
    "twin",
    "isvector_hypotheses",
    "uses_in_hypotheses",
    "hypothesis_operands",
    "uses_in_conclusion",
    "conclusion_operands",
    "proof_unfolds",
    "proof_lemma_mentions",
]


def main() -> None:
    """Print the inventory as tab-separated text."""
    sys.stdout.write("\t".join(HEADER) + "\n")
    path: pathlib.Path
    for path in sorted(PROOFS.glob("*.lean")):
        declaration: Declaration
        for declaration in declarations(path):
            if "scalarProduct" in declaration.statement + declaration.proof + declaration.name:
                sys.stdout.write("\t".join(row(declaration)) + "\n")


if __name__ == "__main__":
    main()
