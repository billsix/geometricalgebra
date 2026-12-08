"""Merge the drawing steps that more than one batch of figure modules repeated.

The four parallel conversions each kept a private shared module; this moves what
several of them repeated into ``gacalc.epixscene.figures`` itself:

- ``point_of(value=v)`` for ``point(coordinates=list(v))``, the ePiX point of a
  numeric vector;
- ``tex``, the label formatter ``_frames`` defined, also used for
  ``sympy.latex(at_values(x, values))`` in ``product_from_projection``;
- ``SPACE_LOWER_LEFT`` / ``SPACE_UPPER_RIGHT``, the frame ``_projection`` and
  ``reference_rotation`` each defined for their 3D figures.

Idempotent: a second run changes nothing. Run from anywhere; ruff then sorts and
merges the imports it adds.
"""

import pathlib
import re

FIGURES: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[3] / "src/gacalc/epixscene/figures"
)
CALL: str = "point(coordinates=list("


def replace_point_calls(text: str) -> str:
    """Every ``point(coordinates=list(EXPR))`` in ``text`` as ``point_of(value=EXPR)``."""
    out: list[str] = []
    rest: str = text
    while (start := rest.find(CALL)) >= 0:
        # find the parenthesis that closes list(
        depth: int = 1
        index: int = start + len(CALL)
        while depth:
            depth += {"(": 1, ")": -1}.get(rest[index], 0)
            index += 1
        expression: str = rest[start + len(CALL) : index - 1]
        assert rest[index] == ")", rest[start : index + 1]
        out.append(rest[:start] + f"point_of(value={expression})")
        rest = rest[index + 1 :]
    return "".join(out) + rest


def edit(name: str, *pairs: tuple[str, str]) -> None:
    """Apply each (old, new) replacement to one module, once, unless already done."""
    path: pathlib.Path = FIGURES / name
    text: str = path.read_text()
    old: str
    new: str
    for old, new in pairs:
        if (new and new in text) or (not new and old not in text):
            continue
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)


def main() -> None:
    edit(
        "__init__.py",
        (
            "belongs in the ``epixscene`` module it fits; :func:`point_at` is the step every"
            " figure\nshares.",
            "belongs in the ``epixscene`` module it fits; the steps many figures share are"
            " here:\n:func:`point_at`, :func:`point_of`, :func:`tex` and the frame of the"
            " reference\nnotebooks' 3D figures.",
        ),
        (
            '__all__: list[str] = ["PlotValues", "point_at"]',
            '__all__: list[str] = [\n    "SPACE_LOWER_LEFT",\n    "SPACE_UPPER_RIGHT",\n'
            '    "PlotValues",\n    "point_at",\n    "point_of",\n    "tex",\n]',
        ),
        (
            "    return point(coordinates=list(at_values(value, values)))\n",
            "    return point(coordinates=list(at_values(value, values)))\n\n\n"
            "def point_of(value: MultiVectorBase) -> Point:\n"
            '    """The ePiX point of a numeric vector."""\n'
            "    return point(coordinates=list(value))\n\n\n"
            "def tex(value: Real, values: PlotValues) -> str:\n"
            '    """``value`` at the plot ``values``, as LaTeX for a figure label."""\n'
            "    return sympy.latex(at_values(value, values))\n\n\n"
            "# the frame of a 3D figure in the reference notebooks, around the plane of"
            " two vectors\n"
            "SPACE_LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)\n"
            "SPACE_UPPER_RIGHT: Point = Point(x=4.6, y=3.4)\n",
        ),
    )
    edit(
        "_projection.py",
        (
            '__all__: list[str] = ["PLANE_LOWER_LEFT", "PLANE_UPPER_RIGHT", "p_and_q_plane"]',
            '__all__: list[str] = ["p_and_q_plane"]',
        ),
        (
            "# the frame of a 3D figure drawn around the plane of p and q\n"
            "PLANE_LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)\n"
            "PLANE_UPPER_RIGHT: Point = Point(x=4.6, y=3.4)\n\n\n",
            "",
        ),
        (
            "Drawing shared by the figure modules of the projection notebooks: the frame"
            " and the\nplane of ``p`` and ``q`` that several 3D figures draw their vectors"
            " in.",
            "Drawing shared by the figure modules of the projection notebooks: the plane"
            " of ``p``\nand ``q`` that several 3D figures draw their vectors in.",
        ),
    )
    edit(
        "reference_rotation.py",
        (
            "# the frame of the figure in space\n"
            "LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)\n"
            "UPPER_RIGHT: Point = Point(x=4.6, y=3.4)\n\n\n",
            "from gacalc.epixscene.figures import SPACE_LOWER_LEFT, SPACE_UPPER_RIGHT\n\n\n",
        ),
        (
            "scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT)",
            "scene_3d(lower_left=SPACE_LOWER_LEFT, upper_right=SPACE_UPPER_RIGHT)",
        ),
    )
    name: str
    for name in ("reference_reflection.py", "projection_rejection_3d.py", "reference_dot_product.py"):
        path: pathlib.Path = FIGURES / name
        text: str = path.read_text()
        text = re.sub(
            r"from gacalc\.epixscene\.figures\._projection import (\(\s*)?"
            r"PLANE_LOWER_LEFT,\s*PLANE_UPPER_RIGHT,?(\s*p_and_q_plane,?)?\s*\)?\n",
            lambda m: (
                "from gacalc.epixscene.figures import SPACE_LOWER_LEFT, SPACE_UPPER_RIGHT\n"
                + (
                    "from gacalc.epixscene.figures._projection import p_and_q_plane\n"
                    if m.group(2)
                    else ""
                )
            ),
            text,
        )
        text = text.replace("PLANE_LOWER_LEFT", "SPACE_LOWER_LEFT").replace(
            "PLANE_UPPER_RIGHT", "SPACE_UPPER_RIGHT"
        )
        path.write_text(text)
    edit(
        "_frames.py",
        (
            'def tex(value: Real, values: PlotValues) -> str:\n'
            '    """``value`` at the plot ``values``, as LaTeX for a figure label."""\n'
            "    return sympy.latex(at_values(value, values))\n\n\n",
            "",
        ),
        (
            '__all__: list[str] = ["box", "parallelogram", "tex"]',
            '__all__: list[str] = ["box", "parallelogram"]',
        ),
    )
    for name in ("frame_qr_2d.py", "frame_qr_3d.py"):
        edit(name, ("from gacalc.epixscene.figures._frames import tex\n",
                    "from gacalc.epixscene.figures import tex\n"))
    edit(
        "product_from_projection.py",
        (
            'text="$" + sympy.latex(at_values(area, values)) + "$",',
            'text="$" + tex(value=area, values=values) + "$",',
        ),
    )
    path: pathlib.Path
    for path in sorted(FIGURES.glob("*.py")):
        if path.name == "__init__.py":
            continue
        text = path.read_text()
        replaced: str = replace_point_calls(text)
        if "tex(value=" in replaced and "import tex" not in replaced and "_frames" not in path.name:
            future: str = "from __future__ import annotations\n"
            replaced = replaced.replace(
                future, future + "\nfrom gacalc.epixscene.figures import tex\n", 1
            )
        if replaced != text:
            if "point_of(" in replaced and "point_of\n" not in replaced:
                replaced = replaced.replace(
                    "\nfrom ", "\nfrom gacalc.epixscene.figures import point_of\nfrom ", 1
                )
            path.write_text(replaced)


if __name__ == "__main__":
    main()
