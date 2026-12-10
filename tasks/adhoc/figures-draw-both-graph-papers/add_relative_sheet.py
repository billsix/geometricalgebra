#!/usr/bin/env python3
"""Pass ``relative_along`` (and ``relative_across``) to each listed figure's scene.

Each entry names a live figure function in ``src/gacalc/epixscene/figures/``, or a
prebuilt book figure in ``book/figures/epix/``, and the vector(s) whose relative graph
paper it draws (tasks/reference/figure-graph-paper.md).  The keyword goes into the
function's ``scene_around``/``scene_2d`` call, or the book figure's module-level
``unit_circle_scene`` call; ``ruff
format`` lays the call out afterwards.  Idempotent: a call that already passes
``relative_along`` is left alone.
"""

import ast
import pathlib

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
FIGURES: pathlib.Path = ROOT / "src" / "gacalc" / "epixscene" / "figures"
BOOK_FIGURES: pathlib.Path = ROOT / "book" / "figures" / "epix"

# figure function -> (along, across or None)
SHEETS: dict[str, tuple[str, str | None]] = {
    "projection.parts": ("P_A", None),
    "proof_projection.given": ("P_A", None),
    "proof_projection.base": ("P_A_ALIGNED", None),
    "proof_projection.back": ("P_A", None),
    "bootstrap_projection.given": ("P_A", None),
    "bootstrap_projection.base": ("P_A_ROTATED", None),
    "bootstrap_projection.back": ("P_A", None),
    "bootstrap_projection_from_product.product": ("P_A", None),
    "reference_projection_rejection.plane": ("P_A", None),
    "reflection.given": ("P_A", None),
    "reflection.flip": ("P_A_ALIGNED", None),
    "reflection.back": ("P_A", None),
    "reflection.parts": ("P_A", None),
    "reference_reflection.plane": ("P_A", None),
    "orthogonal.split": ("P_A", None),
    "levels_of_abstraction.parts": ("P_A", None),
    "reference_dot_product.vectors": ("P_A", None),
    "reference_dot_product.triangle": ("P_A", None),
    "reference_geometric_product.plane": ("P_A", None),
    "bootstrap_product.product": ("P_A", None),
    "bootstrap_rotation_from_projection.first": ("P_A", None),
    "bootstrap_rotation_from_projection.second": ("P_X", None),
    "bootstrap_rotation.blend": ("P_X", None),
    "proof_rotate.frame": ("P_X", None),
    "proof_rotate.turned": ("P_X", None),
    "reference_rotation.plane": ("P_X", None),
    "rotate.a_to_b": ("P_A", None),
    "rotation_from_vectors.unit": ("P_A_HAT", None),
    "rotation_from_vectors.any_length": ("P_A", None),
    "proof_rotate_from_a_to_b.given": ("P_A", None),
    "reference_magnitude.base_height": ("P_A", None),
    "reference_wedge_product.triangle": ("P_A", None),
    "proof_reciprocal_frame.frame": ("P_A_1", "P_A_2"),
    "proof_reciprocal_frame.rebuilt": ("P_A_1", "P_A_2"),
    "reference_reciprocal_frame.plane": ("P_A", "P_B"),
}

# prebuilt book figure -> the vector whose relative sheet it draws
BOOK_SHEETS: dict[str, str] = {
    "proj1": "B",
    "proj2": "B",
    "sp1": "B",
    "sp2": "B",
    "sp5": "B",
    "rotate5": "x_prime",
    "rotate6": "x_prime",
    "rotate7": "x_prime",
    "rotate8": "x_prime",
    "rotate9": "x_prime",
    "rotate_ab_goal": "A",
    "boot_product": "PRODUCT_A",
    "boot_project_product": "INVERSE_A",
    "boot_rotate_from_projection": "FROM_PROJ_A",
}

SCENES: frozenset[str] = frozenset({"scene_around", "scene_2d", "unit_circle_scene"})


def scene_call(function: ast.AST) -> ast.Call:
    """The one scene call in a function or module."""
    calls: list[ast.Call] = [
        node
        for node in ast.walk(function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in SCENES
    ]
    if len(calls) != 1:
        raise SystemExit(f"{getattr(function, 'name', 'module')}: {len(calls)} calls")
    return calls[0]


def insertion(text: str, call: ast.Call, along: str, across: str | None) -> tuple[int, str]:
    """Where, and what, to insert into ``call`` to pass the relative sheet."""
    lines: list[str] = text.splitlines(keepends=True)
    offsets: list[int] = [0]
    line: str
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    assert call.end_lineno is not None and call.end_col_offset is not None
    end: int = offsets[call.end_lineno - 1] + call.end_col_offset - 1
    assert text[end] == ")"
    before: str = text[:end].rstrip()
    separator: str = ""
    if before.endswith(","):
        separator = " "
    if not before.endswith((",", "(")):
        separator = ", "
    keywords: str = f"relative_along={along}" + (
        f", relative_across={across}" if across is not None else ""
    )
    return len(before), separator + keywords


def book_main() -> int:
    """Edit the prebuilt book figures in place; return how many changed."""
    changed: int = 0
    name: str
    along: str
    for name, along in BOOK_SHEETS.items():
        path: pathlib.Path = BOOK_FIGURES / f"{name}.py"
        text: str = path.read_text()
        call: ast.Call = scene_call(ast.parse(text))
        if any(keyword.arg == "relative_along" for keyword in call.keywords):
            continue
        position: int
        addition: str
        position, addition = insertion(text=text, call=call, along=along, across=None)
        path.write_text(text[:position] + addition + text[position:])
        changed += 1
    return changed


def main() -> None:
    """Edit the figure modules in place."""
    changed: int = 0
    module: str
    for module in sorted({key.split(".")[0] for key in SHEETS}):
        path: pathlib.Path = FIGURES / f"{module}.py"
        text: str = path.read_text()
        tree: ast.Module = ast.parse(text)
        lines: list[str] = text.splitlines(keepends=True)
        offsets: list[int] = [0]
        line: str
        for line in lines:
            offsets.append(offsets[-1] + len(line))
        insertions: list[tuple[int, str]] = []
        node: ast.stmt
        for node in tree.body:
            key: str = f"{module}.{getattr(node, 'name', '')}"
            if not isinstance(node, ast.FunctionDef) or key not in SHEETS:
                continue
            call: ast.Call = scene_call(node)
            if any(keyword.arg == "relative_along" for keyword in call.keywords):
                continue
            along: str
            across: str | None
            along, across = SHEETS[key]
            assert call.end_lineno is not None and call.end_col_offset is not None
            end: int = offsets[call.end_lineno - 1] + call.end_col_offset - 1
            assert text[end] == ")"
            before: str = text[:end].rstrip()
            separator: str = " " if before.endswith(",") else ", "
            keywords: str = f"relative_along={along}" + (
                f", relative_across={across}" if across is not None else ""
            )
            insertions.append((len(before), separator + keywords))
        position: int
        addition: str
        for position, addition in sorted(insertions, reverse=True):
            text = text[:position] + addition + text[position:]
            changed += 1
        path.write_text(text)
    changed += book_main()
    print(f"changed {changed} scene calls")


if __name__ == "__main__":
    main()
