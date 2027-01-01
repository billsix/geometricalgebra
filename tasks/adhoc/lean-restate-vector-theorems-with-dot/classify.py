"""Give each theorem of the inventory a class and a recommended form.

For tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md. Reads
``data/inventory.tsv`` (written by ``discover.sh``), keeps the theorems that have
``scalarProduct`` in their statement, and for each one reads three things: what its
operands are, what its Python twin writes, and which book pages name it. It writes
``data/classification.tsv`` and the Markdown table ``data/classification.md``, and
prints the counts by class and by form.

Run from anywhere:
``python3 tasks/adhoc/lean-restate-vector-theorems-with-dot/classify.py``
"""

import collections
import csv
import dataclasses
import enum
import pathlib
import re
import subprocess
import sys

HERE: pathlib.Path = pathlib.Path(__file__).resolve().parent
REPO: pathlib.Path = HERE.parents[2]


class Kind(enum.Enum):
    """What a theorem's statement means by ``scalarProduct``."""

    SCALAR_PRODUCT = "the scalar product is meant"
    LAW = "a law of the scalar product, for all multivectors"
    LINK = "the link between the two products"
    DOT = "the dot product of two vectors is meant"
    DOT_NO_THEOREM = "the dot product of two vectors, one with no theorem that it is a vector"
    NO_HYPOTHESIS = "about vectors, stated with no vector hypothesis"
    UNDECIDED = "undecided"


class Form(enum.Enum):
    """The form recommended for a statement (the task's (i), (ii) and (iii))."""

    STAYS = "(i) stays"
    DOT = "(ii) dot a b"
    DOT_READ_OUT = "(iii) (dot a b).s"
    DOT_AND_READ_OUT = "(ii) where it is a multivector or zero, (iii) where a number"
    ASK = "stays until its hypotheses are decided"


# A law of the operation itself, e.g. "scalarProduct_comm", "scalarProduct_add_left".
LAW_NAME: re.Pattern[str] = re.compile(r"scalarProduct_(comm|(add|sub|smul)_(left|right))")
# A theorem whose subject is the scalar product of any two multivectors, e.g.
# "toG2_scalarProduct", "scalarProduct_eq_rVectorPart_zero",
# "magnitudeSquared_eq_scalarProduct_reverse", "scalarProduct_reverse_conj".
SCALAR_PRODUCT_NAME: re.Pattern[str] = re.compile(
    r"toG\d_scalarProduct|scalarProduct_eq_rVectorPart_zero|scalarProduct_reverse"
)
# A theorem that says what the number is, so that the other form can be reached from
# it: "inner_vec", "dot_vec", "dot_s_vec", "dot_eq_zero_iff", "dot_ne_zero_iff",
# "scalarProduct_vec",
# "scalarProduct_coords", "scalarProduct_eq_inner"
# and "scalarProduct_comm_of_inner" (the last two against Mathlib's inner product).
LINK_NAME: re.Pattern[str] = re.compile(
    r"inner_vec|^dot_vec$|^dot_s_vec$|^dot_eq_zero_iff$|^dot_ne_zero_iff$|scalarProduct_vec|"
    r"scalarProduct_coords|scalarProduct_(eq|comm_of)_inner"
)
# One use in the inventory's operand columns, e.g.
# "(cross a b) · a [vector | vector | zero]": group 1 the left verdict, group 2 the
# right verdict, group 3 how the number is used.
USE: re.Pattern[str] = re.compile(r"\[([^|\]]*) \| ([^|\]]*) \| (\w+)\]")
# An operand that is itself a product or a reverse, so not a vector, e.g.
# "(mul R X) · (reverse R)": the verdict names its head.
NOT_A_VECTOR: frozenset[str] = frozenset({"?mul", "?reverse"})


@dataclasses.dataclass(frozen=True)
class Classified:
    """One theorem with its class.

    Attributes:
        row: the inventory's columns, by name.
        kind: what the statement means.
        form: the form recommended.
        uses: how the number is used, one word per use.
        python: what the Python twins write, or an empty string with no twin.
        pages: the book pages that name the theorem.
    """

    row: dict[str, str]
    kind: Kind
    form: Form
    uses: list[str]
    python: str
    pages: list[str]


def git_grep(arguments: list[str]) -> list[str]:
    """Run ``git grep`` in the repository.

    Args:
        arguments: the arguments after ``git grep``.

    Returns:
        The lines it prints; none when nothing matches.
    """
    return subprocess.run(
        ["git", "grep", *arguments],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.splitlines()


def python_twin(qualified: str) -> str:
    """What the Python twins of a theorem write for the product of two vectors.

    Args:
        qualified: the theorem's full name, as its ``twin:`` tag has it.

    Returns:
        ``"dot"``, ``"scalar_product"``, ``"both"`` or ``"neither"`` for the 40 lines
        after each tag, or an empty string when no Python file carries the tag.
    """
    spellings: set[str] = set()
    tagged: list[str] = git_grep(["-n", "-A40", f"twin: {qualified}$", "--", "*.py"])
    if not tagged:
        return ""
    line: str
    for line in tagged:
        if ".dot(" in line:
            spellings.add("dot")
        if "scalar_product(" in line:
            spellings.add("scalar_product")
    match sorted(spellings):
        case []:
            return "neither"
        case [only]:
            return only
        case _:
            return "both"


def classify(row: dict[str, str]) -> tuple[Kind, Form, list[str]]:
    """The class and form of one theorem.

    Args:
        row: the inventory's columns, by name.

    Returns:
        The class, the recommended form, and how each use reads the number.
    """
    found: list[tuple[str, str, str]] = USE.findall(
        row["hypothesis_operands"] + "; " + row["conclusion_operands"]
    )
    verdicts: list[str] = [verdict for left, right, _ in found for verdict in (left, right)]
    uses: list[str] = [use for _, _, use in found]
    name: str = row["name"]

    if SCALAR_PRODUCT_NAME.search(name) or any(verdict in NOT_A_VECTOR for verdict in verdicts):
        return Kind.SCALAR_PRODUCT, Form.STAYS, uses
    if LAW_NAME.fullmatch(name):
        return Kind.LAW, Form.STAYS, uses
    if LINK_NAME.search(name):
        return Kind.LINK, Form.STAYS, uses
    if any(verdict.startswith("?") for verdict in verdicts):
        return Kind.NO_HYPOTHESIS, Form.ASK, uses

    form: Form
    match sorted(set(uses)):
        case ["wrapped"] | ["zero"] | ["wrapped", "zero"]:
            form = Form.DOT
        case ["number"]:
            form = Form.DOT_READ_OUT
        case _:
            form = Form.DOT_AND_READ_OUT
    if "vector, no theorem" in verdicts:
        return Kind.DOT_NO_THEOREM, form, uses
    if all(verdict == "vector" for verdict in verdicts):
        return Kind.DOT, form, uses
    return Kind.UNDECIDED, Form.ASK, uses


def main() -> None:
    """Write the classification and print its counts."""
    with (HERE / "data" / "inventory.tsv").open(newline="") as source:
        rows: list[dict[str, str]] = [
            row
            for row in csv.DictReader(source, delimiter="\t", quoting=csv.QUOTE_NONE)
            if row["kind"] == "theorem"
            and int(row["uses_in_hypotheses"]) + int(row["uses_in_conclusion"]) > 0
        ]

    classified: list[Classified] = []
    row: dict[str, str]
    for row in rows:
        kind: Kind
        form: Form
        uses: list[str]
        kind, form, uses = classify(row)
        classified.append(
            Classified(
                row=row,
                kind=kind,
                form=form,
                uses=uses,
                python=(
                    python_twin(f"GacalcProofs.{row['namespace']}.{row['name']}")
                    if row["twin"]
                    else ""
                ),
                pages=sorted(
                    {
                        pathlib.Path(path).name
                        # The name as a whole word, e.g. "reject_perp_scalarProduct".
                        for path in git_grep(["-l", "-w", row["name"], "--", "book/docs/*.rst"])
                    }
                ),
            )
        )

    with (HERE / "data" / "classification.tsv").open("w", newline="") as target:
        writer = csv.writer(target, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\")
        writer.writerow(
            [
                "file",
                "theorem",
                "class",
                "form",
                "uses",
                "python_twin_writes",
                "book_pages",
                "proof_unfolds",
            ]
        )
        one: Classified
        for one in classified:
            writer.writerow(
                [
                    one.row["file"],
                    f"{one.row['namespace']}.{one.row['name']}",
                    one.kind.value,
                    one.form.value,
                    ",".join(f"{count} {use}" for use, count in sorted(collections.Counter(one.uses).items())),
                    one.python,
                    ",".join(one.pages),
                    one.row["proof_unfolds"],
                ]
            )

    lines: list[str] = [
        "| Theorem | File | Uses | Class | Recommended form |",
        "| -- | -- | -- | -- | -- |",
    ]
    lines.extend(
        f"| `{one.row['namespace']}.{one.row['name']}` | `{one.row['file'].removesuffix('.lean')}` | "
        f"{', '.join(f'{count} {use}' for use, count in sorted(collections.Counter(one.uses).items()))} | "
        f"{one.kind.value} | {one.form.value} |"
        for one in sorted(classified, key=lambda each: (each.kind.value, each.row["file"], int(each.row["line"])))
    )
    (HERE / "data" / "classification.md").write_text("\n".join(lines) + "\n")

    sys.stdout.write(f"theorems classified: {len(classified)}\n")
    kind_count: collections.Counter[str] = collections.Counter(one.kind.value for one in classified)
    label: str
    count: int
    for label, count in kind_count.most_common():
        sys.stdout.write(f"  {count:4d}  {label}\n")
    sys.stdout.write("by form:\n")
    form_count: collections.Counter[str] = collections.Counter(one.form.value for one in classified)
    for label, count in form_count.most_common():
        sys.stdout.write(f"  {count:4d}  {label}\n")
    sys.stdout.write("what the Python twins of the tagged theorems write:\n")
    python_count: collections.Counter[str] = collections.Counter(
        one.python for one in classified if one.python
    )
    for label, count in python_count.most_common():
        sys.stdout.write(f"  {count:4d}  {label}\n")
    sys.stdout.write(
        f"theorems named on a book page: {len([one for one in classified if one.pages])}\n"
    )
    if kind_count[Kind.UNDECIDED.value]:
        sys.exit("a theorem was left without a class")


if __name__ == "__main__":
    main()
