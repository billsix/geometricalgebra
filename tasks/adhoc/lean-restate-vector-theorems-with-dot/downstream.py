"""Count the theorems stated with ``scalarProduct`` whose proofs do real arithmetic.

For tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md, finding 4. It matches
words in each declaration (``field_simp``, ``generalize``, ``magnitude``, a division),
so the counts are a measure of size and not a proof of anything.

Run from anywhere:
``python3 tasks/adhoc/lean-restate-vector-theorems-with-dot/downstream.py``
"""

import collections
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import inventory  # noqa: E402  (the sibling script; the path is set on the line above)


def main() -> None:
    """Print the counts."""
    counts: collections.Counter[str] = collections.Counter()
    definitions: collections.Counter[str] = collections.Counter()
    path: pathlib.Path
    for path in sorted(inventory.PROOFS.glob("*.lean")):
        declaration: inventory.Declaration
        for declaration in inventory.declarations(path):
            if declaration.kind == "def" and inventory.uses(declaration.proof):
                definitions[declaration.name] += 1
            in_statement: list[tuple[str, str, str]] = inventory.uses(declaration.statement)
            if declaration.kind != "theorem" or not in_statement:
                continue
            counts["theorems stated with scalarProduct"] += 1
            is_number: bool = any(use == "number" for _, _, use in in_statement)
            has_field_simp: bool = "field_simp" in declaration.proof
            counts["use it as a number"] += is_number
            counts["proof calls field_simp"] += has_field_simp
            counts["use it as a number, and the proof calls field_simp"] += is_number and has_field_simp
            counts["proof generalizes"] += "generalize" in declaration.proof
            counts["statement has a magnitude or a square root"] += (
                "magnitude" in declaration.statement or "Real.sqrt" in declaration.statement
            )
            counts["statement has a cosine"] += "cos" in declaration.statement
            counts["statement divides"] += " / " in declaration.statement
    label: str
    count: int
    for label, count in counts.items():
        sys.stdout.write(f"{count:4d}  {label}\n")
    sys.stdout.write("definitions that use it: " + ", ".join(f"{name} ({count})" for name, count in definitions.items()) + "\n")


if __name__ == "__main__":
    main()
