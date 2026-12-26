#!/usr/bin/env python3
"""Reword, sentence by sentence, what ``rename.py`` left.

Each entry is a file, a phrase (matched across line breaks and comment markers) and its
replacement, which keeps the phrase's line breaks.  Idempotent: a phrase already gone is
skipped, and the run ends by listing any "standard position" still there.
"""

import pathlib
import re

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
# a line break inside a phrase, with the next line's indent and comment marker
GAP: str = r"(?:[ \t]*\n[ \t]*(?:(?:#:?|--|>)[ \t]*)?|[ \t]+)"
E_RST: str = r":math:`\vec{\mathbf{e}}_1`"
E_MD: str = r"$\vec{\mathbf{e}}_1$"
A_RST: str = r":math:`\vec{\mathbf{a}}`"
B_RST: str = r":math:`\vec{\mathbf{b}}`"
X_RST: str = r":math:`\vec{\mathbf{x}}`"
A_MD: str = r"$\vec{\mathbf{a}}$"
B_MD: str = r"$\vec{\mathbf{b}}$"
EDITS: dict[str, list[tuple[str, str]]] = {
    "book/docs/bootstrap-product.rst": [
        (
            f"measured in {B_RST}'s standard position",
            f"measured with {B_RST} rotated onto {E_RST}",
        ),
    ],
    "book/docs/bootstrap-projection.rst": [
        (
            f"done in {A_RST}'s standard position",
            f"done with {A_RST} rotated onto {E_RST}",
        ),
        ("in standard position, the", f"with a on the e_1 axis, the"),
        (
            f"in {A_RST}'s standard position",
            f"with {A_RST} rotated onto {E_RST}",
        ),
    ],
    "book/docs/dual-3d.rst": [
        ("rotating to standard position", "reduction to the natural basis"),
    ],
    "book/docs/product-from-projection.rst": [
        ("in standard position, the", "with a on the e_1 axis, the"),
    ],
    "book/docs/projection.rst": [
        ("rotating to standard position", "reduction to the natural basis"),
    ],
    "book/docs/proof-cross.rst": [
        (
            "by Rotating to Standard Position",
            "by Reduction to the Natural Basis",
        ),
        ("cross product **in standard position**", f"cross product **along {E_RST}**"),
        ("cross in standard position", "cross there"),
    ],
    "book/docs/proof-dependencies.dot": [
        (r"standard position\nproof-cross", r"reduction to the natural basis\nproof-cross"),
    ],
    "book/docs/proof-projection-3d.rst": [
        ("back in standard position", f"back on the {E_RST} axis"),
    ],
    "book/docs/proof-projection.rst": [
        (
            "by Rotating to Standard Position",
            "by Reduction to the Natural Basis",
        ),
        ("rotating into standard position", f"rotating onto {E_RST}"),
        ("Project in standard position", f"Project along {E_RST}"),
        ("In standard position step 2", f"With {A_RST} on {E_RST}, step 2"),
        ("in standard position, the", "with a on the e_1 axis, the"),
    ],
    "book/docs/proof-rotate-from-a-to-b.rst": [
        (
            "in standard position, rotate**",
            f"with** {A_RST} **on the axis, rotate**",
        ),
        ("in standard position, rotate e1", "with a on the e1 axis, rotate e1"),
    ],
    "book/figures/epix/_projection_scene.py": [
        ("Standard position: rotate", "Onto e_1: rotate"),
    ],
    "book/figures/epix/nb4.py": [
        (
            "in standard position the projection",
            f"with {A_MD} on {E_MD} the projection",
        ),
    ],
    "book/figures/epix/rotate_ab_step2.py": [
        ("in standard position, rotate", f"with {A_MD} on the axis, rotate"),
    ],
    "notebooks/README.md": [
        ("Projection by Rotating to Standard Position", "Projection by Reduction to the Natural Basis"),
        ("Cross Product by Rotating to Standard Position", "Cross Product by Reduction to the Natural Basis"),
    ],
    "notebooks/bootstrap-product.py": [
        (
            f"in {A_MD}'s standard position",
            f"where {A_MD} lies along {E_MD}",
        ),
    ],
    "notebooks/bootstrap-rotation-from-projection.py": [
        (
            f"in {A_MD}'s standard position",
            f"where {A_MD} lies along {E_MD}",
        ),
        (
            "in ``onto``'s standard position",
            "with ``onto`` rotated onto ``e_1``",
        ),
        (
            f"in {A_MD}'s standard position",
            f"with {A_MD} rotated onto {E_MD}",
        ),
        (
            f"Into {A_MD}'s standard position, then back out of {B_MD}'s",
            f"Rotate {A_MD} onto {E_MD}, then {E_MD} onto {B_MD}",
        ),
    ],
    "notebooks/dual-3d.py": [
        ("rotating to standard position", "reduction to the natural basis"),
    ],
    "notebooks/projection.py": [
        ("by Rotating to Standard Position", "by Reduction to the Natural Basis"),
    ],
    "notebooks/proof-cross.py": [
        ("cross product by standard position", "cross product by the natural basis"),
        ("by Rotating to Standard Position", "by Reduction to the Natural Basis"),
        ("In standard position, the", f"With {A_MD} on {E_MD}, the"),
    ],
    "notebooks/proof-projection.py": [
        ("Projection by standard position", "Projection by the natural basis"),
        ("by Rotating to Standard Position", "by Reduction to the Natural Basis"),
    ],
    "notebooks/proof-rotate-from-a-to-b.py": [
        ("in standard position, turn", f"with {A_MD} on the axis, turn"),
    ],
    "notebooks/reflection.py": [
        ("by Rotating to Standard Position", "by Reduction to the Natural Basis"),
    ],
    "proofs/GacalcProofs/Bootstrap2D.lean": [
        ("in `a`'s standard position", "with `a` rotated onto `e₁`"),
        ("in `a`'s standard position", "with `a` rotated onto `e₁`"),
        ("in `a`'s standard position", "with `a` rotated onto `e₁`"),
        ("in `a`'s standard position", "with `a` rotated onto `e₁`"),
    ],
    "proofs/GacalcProofs/CrossNaturalBasis.lean": [
        ("rotate to standard position", "rotate onto `e₁`"),
    ],
    "proofs/GacalcProofs/NaturalBasis.lean": [
        ("point of standard position", "point of the natural basis"),
        ("rotate to standard position", "rotate onto `e₁`"),
        ("(the standard position)", "(on the natural basis)"),
        ("rotate to standard position", "rotate onto `e₁`"),
        ("concrete standard position", "concrete alignment"),
        ("done in standard position", "done along `e₁`"),
        ("coordinates in standard position", "coordinates after the alignment"),
    ],
    "proofs/GacalcProofs/NaturalBasis2D.lean": [
        ("point of standard position", "point of the natural basis"),
        ("rotate to standard position", "rotate onto `e₁`"),
        ("concrete 2D standard position", "concrete 2D alignment"),
        ("done in standard position", "done along `e₁`"),
        ("in standard position. -/", "along `e₁`. -/"),
        ("read off standard position", "read off the natural basis"),
    ],
    "proofs/GacalcProofs/Reflect.lean": [
        ("Reflection by standard position", "Reflection by the natural basis"),
        ("In standard position the", "With `d` on the x-axis the"),
    ],
    "proofs/GacalcProofs/RotateFromTo2D.lean": [
        ("— standard position", "— the natural basis"),
    ],
    "proofs/README.md": [
        ("*Standard position (the", "*The natural basis (the"),
    ],
    "src/gacalc/epixscene/figures/proof_cross.py": [
        ("into standard position and back", "onto ``e_1`` and back"),
        ("In standard position, the", "With ``a`` on ``e_1``, the"),
    ],
    "src/gacalc/naturalbasis.py": [
        ("(standard position) using", "(reduction to the natural basis) using"),
        ("point of standard position", "point of the natural basis"),
    ],
    "tasks/archive/2026/10/04/investigate-lean-proofs-for-ga.md": [
        ("𝒢₁, standard position,", "𝒢₁, the natural basis,"),
    ],
    "tasks/archive/2026/10/04/lean-proof-rotation-from-scratch.md": [
        ("via standard position", "via the natural basis"),
    ],
    "tasks/archive/2026/10/04/reduce-to-natural-basis.md": [
        ("justified standard position", "justified the natural-basis reduction"),
        ("rotating to standard position", "rotating onto `e₁`"),
    ],
    "tasks/archive/2026/10/07/book-epix-figures-step-2-projection-2d.md": [
        ("so in standard position a′", "so with `a` on `e_1`, a′"),
    ],
    "tasks/archive/2026/10/08/book-proof-rotate-from-a-to-b.md": [
        ("(2D, standard position)", "(2D, the natural basis)"),
    ],
    "tasks/archive/2026/10/08/projection-natural-basis-make-2d.md": [
        ("rotation to standard position", "rotation onto `e_1`"),
    ],
    "tasks/archive/2026/10/09/fix-bold-nested-math-step-headings.md": [
        ("in standard position, rotate", "with `a` on the axis, rotate"),
        ("in standard position, rotate", "with `a` on the axis, rotate"),
    ],
    "tasks/archive/2026/11/16/book-notebooks-teaching-style-sweep.md": [
        ("lands in standard position", "lands on the `e_1` axis"),
    ],
    "tasks/archive/2026/11/19/fill-placeholder-book-notebooks.md": [
        ("rotating to standard position", "reduction to the natural basis"),
    ],
    "tasks/archive/2026/12/09/angle-arcs-radius-one-and-direction-arrow.md": [
        ("to reach standard position", "to put a on e₁"),
    ],
    "tasks/proof-projection-book-voice-pass.md": [
        ("by Rotating to Standard Position", "by Reduction to the Natural Basis"),
        ("rotate to standard position", "rotate onto `e_1`"),
    ],
    "tasks/reference/book-outline.md": [
        ("rotating to standard position", "reduction to the natural basis"),
    ],
    "tasks/reference/lean-ga-proof-architecture.md": [
        ("rotating to standard position", "rotating onto `e₁`"),
        ("by standard position (𝒢₂)", "by the natural basis (𝒢₂)"),
        ("in `a`'s standard position", "with `a` rotated onto `e₁`"),
    ],
    "tasks/reference/reduction-to-natural-basis.md": [
        ("place it in standard position,", "put one side on an axis,"),
        ("— the standard position —", "— onto the natural basis —"),
        ("in `a`'s standard position", "with `a` rotated onto `e₁`"),
        ("in `a`'s standard position", "with `a` rotated onto `e₁`"),
    ],
}


def reworded(text: str, old: str, new: str) -> str:
    """``text`` with the first ``old`` replaced by ``new``, its line breaks kept."""
    pattern: str = GAP.join(re.escape(word) for word in old.split())
    match: re.Match[str] | None = re.search(pattern, text)
    if match is None:
        return text
    breaks: list[re.Match[str]] = list(re.finditer(GAP, match[0]))
    words: list[str] = new.split(" ")
    spaces: list[str] = [" "] * (len(words) - 1)
    found: re.Match[str]
    for found in breaks:
        if "\n" in found[0] and spaces:
            at: int = round(found.start() / len(match[0]) * len(words)) - 1
            spaces[min(max(at, 0), len(spaces) - 1)] = found[0]
    joined: str = words[0] + "".join(
        space + word for space, word in zip(spaces, words[1:], strict=True)
    )
    return text[: match.start()] + joined + text[match.end() :]


def main() -> None:
    """Apply every edit and report what is left."""
    name: str
    edits: list[tuple[str, str]]
    for name, edits in EDITS.items():
        path: pathlib.Path = ROOT / name
        text: str = path.read_text()
        old: str
        new: str
        for old, new in edits:
            text = reworded(text=text, old=old, new=new)
        path.write_text(text)
        match: re.Match[str]
        for match in re.finditer(rf"(?i)standard{GAP}position", text):
            line: int = text.count("\n", 0, match.start()) + 1
            print(f"{name}:{line}: {text.splitlines()[line - 1].strip()}")


if __name__ == "__main__":
    main()
