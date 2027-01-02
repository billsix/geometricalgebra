# Copyright (c) 2025-2027 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
"""Move an everything notebook's checks and proofs into named functions.

Each ``show_equal`` that holds a string, and each ``show_proof``, becomes a function in
``gacalc.everything.checks_<n>d`` or ``proofs_<n>d``, named in ``spec_<n>d.txt``. The
notebook's cell becomes a call with the values the check is about. It reads the notebook
at the commit in ``BASE``, so a second run writes the same files.

Usage, from the repository root: ``python name_the_checks.py 2d`` (or ``3d``), then
``ruff check --fix --select I001,F401`` and ``ruff format`` on what it wrote.
"""

import ast
import builtins
import io
import pathlib
import re
import subprocess
import sys
import tokenize

HERE: pathlib.Path = pathlib.Path(__file__).resolve().parent
ROOT: pathlib.Path = HERE.parents[2]
BASE: str = "d17a0731"
PACKAGE: pathlib.Path = ROOT / "src/gacalc/everything"
LICENSE: str = """# Copyright (c) 2025-2027 William Emerison Six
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

"""

PERPENDICULAR: str = r'''def perpendicular(*, u: Vector, v: Vector) -> None:
    """``u`` and ``v`` make a right angle, by Pythagoras and its converse."""
    show_equal(
        r"|\vec{\mathbf{u}} + \vec{\mathbf{v}}|^2",
        (u + v).magnitude_squared(),
        u.magnitude_squared() + v.magnitude_squared(),
        r"|\vec{\mathbf{u}}|^2 + |\vec{\mathbf{v}}|^2",
    )
'''

# a name a check computes from its own vectors, and how: (first cell it holds in, code)
DERIVED: dict[str, dict[str, tuple[int, str]]] = {
    "2d": {
        "a_1": (452, "a_1: Real = coordinate_1(a)"),
        "a_2": (452, "a_2: Real = coordinate_2(a)"),
        "b_1": (452, "b_1: Real = coordinate_1(b)"),
        "b_2": (452, "b_2: Real = coordinate_2(b)"),
        "x_coordinate_1": (553, "x_coordinate_1: Real = coordinate_1(x)"),
        "x_coordinate_2": (553, "x_coordinate_2: Real = coordinate_2(x)"),
        "a_general": (520, "a_general: G = G.from_blade_dict(a.to_blade_dict())"),
        "b_general": (520, "b_general: G = G.from_blade_dict(b.to_blade_dict())"),
        "c_0": (533, "c_0: Real = C.r_vector_part(0).scalar_part()"),
        "c_1": (533, "c_1: Real = C.coefficient(G.e_1)"),
        "c_2": (533, "c_2: Real = C.coefficient(G.e_2)"),
        "c_12": (533, "c_12: Real = C.coefficient(G.e_12)"),
        "x_along": (547, "x_along: Vector = project(onto=a)(x)"),
        "x_across": (547, "x_across: Vector = reject(away_from=a)(x)"),
        "I_inverse": (730, "I_inverse: Bivector = e_12.inverse()"),
        "a_dual": (730, "a_dual: Vector = a * I_inverse"),
    },
    "3d": {
        **{
            f"{v}_{i}": (12, f"{v}_{i}: Real = {v}.coefficient(e_{i})")
            for v in "abx"
            for i in (1, 2, 3)
        },
        "a_general": (56, "a_general: G = G.from_blade_dict(a.to_blade_dict())"),
        "b_general": (56, "b_general: G = G.from_blade_dict(b.to_blade_dict())"),
        "x_dot_p": (66, "x_dot_p: Scalar = G.from_real(x.dot(p).scalar_part())"),
        "x_dot_q": (66, "x_dot_q: Scalar = G.from_real(x.dot(q).scalar_part())"),
        "x_along": (80, "x_along: Vector = x.project(onto=a)(x)"),
        "x_across": (80, "x_across: Vector = x.reject(away_from=a)(x)"),
        "I_inverse": (114, "I_inverse: Trivector = e_123.inverse()"),
        "length_a": (141, "length_a: Real = a.magnitude()"),
        "length_b": (141, "length_b: Real = b.magnitude()"),
    },
}
# the same, for one cell only
DERIVED_IN: dict[str, dict[int, dict[str, str]]] = {
    "2d": {
        **{
            cell: {"x_on_line": "x_on_line: Vector = G.from_real(x_1) * e_1"}
            for cell in (86, 186)
        },
        415: {
            "unit_at_alpha": "unit_at_alpha: Vector = G.from_real(sympy.cos(alpha)) * e_1"
            " + G.from_real(sympy.sin(alpha)) * e_2",
            "unit_at_beta": "unit_at_beta: Vector = G.from_real(sympy.cos(beta)) * e_1"
            " + G.from_real(sympy.sin(beta)) * e_2",
        },
        469: {
            "p_1": "p_1: Real = z.scalar_part()",
            "p_2": "p_2: Real = z.coefficient(e_12)",
            "q_1": "q_1: Real = w.scalar_part()",
            "q_2": "q_2: Real = w.coefficient(e_12)",
        },
    },
    "3d": {
        116: {"normal": "normal: Vector = B * I_inverse"},
        118: {"normal": "normal: Vector = B * I_inverse"},
        178: {
            "volume": "volume: Trivector = p ^ q ^ w",
            "reciprocal_p": "reciprocal_p: Vector = (q ^ w) * volume.inverse()",
            "reciprocal_q": "reciprocal_q: Vector = (w ^ p) * volume.inverse()",
            "reciprocal_w": "reciprocal_w: Vector = (p ^ q) * volume.inverse()",
        },
    },
}
# a parameter whose name in the function is not the notebook's: the prose's own letter
RENAMED: dict[str, dict[str, str]] = {
    "2d": {
        "first_factor": "u",
        "second_factor": "v",
        "f_peel": "f",
        "f_areas": "f",
        "on_bisector": "p",
        "midpoint": "m",
    },
    "3d": {"height": "h", "in_plane": "f", "turn": "R", "after": "S", "upright": "h",
           "flat": "f"},
}
HOW_TO_READ: str = """\
# **A proof or a check is one line of code here,** such as
# `proofs.dot_keeps_the_part_along(x=x, a=a)`. It works out every line for the vectors it
# is given, stops with an error if two sides differ, and shows them. To read its code, put
# `??` after the name, without the parentheses. To try other vectors, pass them.
#
"""
TAKEN: str = "# **Taken as known:**"
# edits written by hand, made before anything is moved: (the notebook's text, the new one)
BY_HAND: dict[str, list[tuple[str, str]]] = {
    "2d": [
        (TAKEN, HOW_TO_READ + TAKEN),
        ("def show_perpendicular(u: Vector, v: Vector) -> None:", "def perpendicular(u: Vector, v: Vector) -> None:"),
        ("show_perpendicular(project_onto_e_1(x), reject_from_e_1(x))",
         "checks.perpendicular(u=project_onto_e_1(x), v=reject_from_e_1(x))"),
        ("show_perpendicular(x, rotate_90_degrees()(x))",
         "checks.perpendicular(u=x, v=rotate_90_degrees()(x))"),
        ("show_perpendicular(project(onto=a)(x), reject(away_from=a)(x))",
         "checks.perpendicular(u=project(onto=a)(x), v=reject(away_from=a)(x))"),
        ("# The check used from here on shows that the two sides are equal:",
         "# The check used from here on, `checks.perpendicular`, shows that the two sides are\n"
         "# equal."),
        ('def output_at(x_value: Real) -> float:\n'
         '    """The output\'s coordinate at the input ``x_value``, at ``line_values``."""\n'
         "    output: Vector = at_values(f(x_on_line), [*line_values, (x_1, x_value)])\n"
         "    return float(output.coefficient(e_1))\n\n\n",
         "output_at: Callable[[Real], float] = output_at_of(f, line_values)\n"),
        ("\n\noutput_at: Callable", "\noutput_at: Callable"),
        ('def output_number(input_number: int) -> sympy.Expr:\n'
         '    """The output\'s coordinate at ``input_number``, at ``line_values``."""\n'
         "    return sympy.sympify(output_at(input_number))\n\n\n",
         "output_number: Callable[[int], sympy.Expr] = output_number_of(f, line_values)\n"),
        ("W: Versor = z\n", ""),
        # the definitions are in the module; these sentences led up to their code
        (" As a\n# program:", ""),
        ("# **As functions that answer yes or no:**",
         "# **As functions that answer yes or no,** `is_parallel` and `is_perpendicular`:"),
    ],
    "3d": [
        (TAKEN, HOW_TO_READ + TAKEN),
        ("sandwich(a) * sandwich(b)", "sandwich(turn, a) * sandwich(turn, b)"),
        ("        sandwich(a * b),", "        sandwich(turn, a * b),"),
        ("sandwich(a).dot(sandwich(b))", "sandwich(turn, a).dot(sandwich(turn, b))"),
    ],
}  # fmt: skip
TYPES: str = (
    "ComposableFunction InvertibleFunction compose inverse"
)
IMPORTS: dict[str, str] = {
    "sympy": "import sympy",
    "Real": "from gacalc.base import Real",
    "MultiVectorBase": "from gacalc.base import MultiVectorBase",
    "Frame": "from gacalc.frame import Frame",
    "InverseMethod": "from gacalc.frame import InverseMethod",
    **{name: f"from gacalc.functions import {name}" for name in TYPES.split()},
    **{
        name: f"from gacalc.nbdisplay import {name}"
        for name in ("at_values", "show_equal", "show_proof")
    },
    **{
        name: f"from gacalc.transforms import {name}"
        for name in ("plane_rotation", "compose_intermediate_fns", "translate")
    },
}


def split_strings(code: str, width: int = 60) -> str:
    """Write each long string as several short ones, which Python joins again."""
    lines: list[str] = code.splitlines(keepends=True)
    tokens: list[tokenize.TokenInfo] = [
        token
        for token in tokenize.generate_tokens(io.StringIO(code).readline)
        if token.type == tokenize.STRING and len(token.string) > width + 8
    ]
    for token in reversed(tokens):
        if token.string.startswith('"""'):
            continue
        row, start = token.start
        # the prefix and the text between the quotes, such as r and \vec{x} in r"\vec{x}"
        match: re.Match[str] | None = re.fullmatch(r'(r?)"(.*)"', token.string)
        assert match and token.end[0] == row, token.string
        pieces: list[str] = [""]
        # a word with the space before it, so that no piece loses one
        for word in re.findall(r"^\S+| +\S+", match[2]):
            if pieces[-1] and len(pieces[-1]) + len(word) > width:
                pieces.append("")
            pieces[-1] += word
        assert "".join(pieces) == match[2], token.string
        new: str = ("\n" + " " * start).join(f'{match[1]}"{p}"' for p in pieces)
        line: str = lines[row - 1]
        lines[row - 1] = line[:start] + new + line[token.end[1] :]
    return "".join(lines)


def loaded(node: ast.AST) -> list[str]:
    """The names a piece of code reads, in order, without its own loop variables."""
    bound: set[str] = {
        name.id
        for part in ast.walk(node)
        if isinstance(part, ast.comprehension)
        for name in ast.walk(part.target)
        if isinstance(name, ast.Name)
    } | {
        arg.arg
        for part in ast.walk(node)
        if isinstance(part, ast.Lambda)
        for arg in part.args.args
    }
    names: list[ast.Name] = [n for n in ast.walk(node) if isinstance(n, ast.Name)]
    names.sort(key=lambda n: (n.lineno, n.col_offset))
    found: dict[str, None] = {
        n.id: None
        for n in names
        if isinstance(n.ctx, ast.Load)
        and n.id not in bound
        and not hasattr(builtins, n.id)
    }
    return list(found)


def target_of(statement: ast.stmt) -> str | None:
    """The name a one-name assignment binds."""
    match statement:
        case ast.AnnAssign(target=ast.Name(id=name)):
            return name
        case ast.Assign(targets=[ast.Name(id=name)]):
            return name
        case _:
            return None


def without(body: str, statements: list[ast.stmt]) -> str:
    """The cell without these statements."""
    lines: list[str] = body.splitlines(keepends=True)
    for statement in reversed(statements):
        del lines[statement.lineno - 1 : statement.end_lineno]
    return "".join(lines).lstrip("\n")


def move_definitions(
    parts: list[str], bodies: list[str], provided: set[str]
) -> None:
    """Take out the functions that ``operations_<n>d`` holds."""
    for i, body in enumerate(bodies):
        if "[markdown]" in parts[2 * i + 1]:
            continue
        moved: list[ast.stmt] = [
            node
            for node in ast.parse(body).body
            if (getattr(node, "name", None) or target_of(node)) in provided
        ]
        if moved:
            bodies[i] = without(body, moved)


def drop_unused(parts: list[str], bodies: list[str]) -> None:
    """Take out each assignment that nothing reads any more."""
    cells: list[int] = [
        i for i in range(len(bodies)) if "[markdown]" not in parts[2 * i + 1]
    ]
    changed: bool = True
    while changed:
        changed = False
        for i in cells:
            read: set[str] = {n for j in cells for n in loaded(ast.parse(bodies[j]))}
            unused: list[ast.stmt] = [
                node
                for node in ast.parse(bodies[i]).body
                if target_of(node) and target_of(node) not in read
            ]
            if unused:
                print("unused in cell", i, *(target_of(node) for node in unused))
                bodies[i] = without(bodies[i], unused)
                changed = True


def main(which: str) -> None:
    """Write the two modules and the notebook."""
    notebook: str = f"notebooks/everything-in-{which}.py"
    source: str = subprocess.run(
        ["git", "show", f"{BASE}:{notebook}"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    for old, new in BY_HAND[which]:
        assert source.count(old) >= 1, old
        source = source.replace(old, new)
    only: set[int] = {int(cell) for cell in sys.argv[2:]}
    spec: dict[int, tuple[str, str]] = {}
    for line in (HERE / f"spec_{which}.txt").read_text().splitlines():
        if line and not line.startswith("#"):
            cell, name, doc = (part.strip() for part in line.split("|"))
            spec[int(cell)] = (name, doc)
    # the cells' first lines are kept: "# %%" and what follows it
    parts: list[str] = re.split(r"^(# %%.*\n)", source, flags=re.MULTILINE)
    bodies: list[str] = parts[2::2]
    operations: str = (PACKAGE / f"operations_{which}.py").read_text()
    provided: set[str] = {
        name
        for node in ast.parse(operations).body
        for name in [getattr(node, "name", None) or target_of(node)]
        if name and name != "__all__"
    }
    algebra: set[str] = {
        "G", "Vector", "Bivector", "Trivector", "Versor", "Scalar",
        *(f"e_{s}" for s in ("1", "2", "3", "12", "13", "23", "123")),
    }  # fmt: skip
    known: set[str] = provided | algebra | set(IMPORTS)
    types: dict[str, str] = {}
    functions: dict[str, dict[str, str]] = {"checks": {}, "proofs": {}}
    if which == "2d":
        functions["checks"]["perpendicular"] = PERPENDICULAR
        types["W"] = "Versor"
    trees: dict[int, ast.Module] = {
        i: ast.parse(body)
        for i, body in enumerate(bodies)
        if "[markdown]" not in parts[2 * i + 1]
    }
    for i, tree in trees.items():
        body = bodies[i]
        for node in tree.body:
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                types[node.target.id] = ast.unparse(node.annotation)
        if i not in spec:
            last = tree.body[-1] if tree.body else None
            text = ast.unparse(last) if last else ""
            if re.match(r"show_(equal|proof)\(", text) and re.search(
                r"show_proof|'.*'", text
            ):
                print("no name for cell", i, text[:70])
            continue
        if only and i not in only:
            continue
        name, doc = spec[i]
        *setup, show = tree.body
        kind: str = "proofs" if "show_proof" in ast.unparse(show)[:10] else "checks"
        later: set[str] = {
            used for j, other in trees.items() if j > i for used in loaded(other)
        }
        derived: dict[str, str] = {
            key: code for key, (first, code) in DERIVED[which].items() if i >= first
        } | DERIVED_IN[which].get(i, {})
        # what a statement that stays in the notebook reads has to stay with it
        for statement in reversed(setup):
            if target_of(statement) in later:
                later |= set(loaded(statement))
        inside: dict[str, str] = {}
        kept: list[ast.stmt] = []
        for statement in setup:
            bound: str | None = target_of(statement)
            if bound is None:
                kept.append(statement)
            elif bound in derived:
                if bound in later:
                    kept.append(statement)
            elif bound in later:
                kept.append(statement)
            else:
                inside[bound] = ast.get_source_segment(body, statement) or ""
        needed: list[str] = []
        lines: list[str] = []

        def need(names: list[str]) -> None:
            for used in names:
                code: str | None = inside.get(used) or derived.get(used)
                if used in known or used in needed:
                    continue
                if code is None:
                    needed.append(used)
                elif code not in lines:
                    need(
                        [
                            n
                            for n in loaded(ast.parse(code).body[0].value)  # type: ignore[attr-defined]
                        ]
                    )
                    if code not in lines:
                        lines.append(code)

        need([n for n in loaded(show)])
        renames: dict[str, str] = {
            old: new for old, new in RENAMED[which].items() if old in needed
        }
        if len(set(renames.values())) < len(renames):
            renames = {}
        twins: list[str] = re.findall(r"^# twin: .*$", body, re.MULTILINE)
        shown: str = ast.get_source_segment(body, show) or ""
        code: str = "\n".join([*lines, *twins, shown])
        for old, new in renames.items():
            # the whole name, and never one inside a LaTeX string (they hold no such word)
            code = re.sub(rf"(?<![\w\\]){old}\b", new, code)
        parameters: str = ", ".join(
            f"{renames.get(n, n)}: {types.get(n, 'Vector')}" for n in needed
        )
        star: str = "*, " if needed else ""
        definition: str = (
            f'def {name}({star}{parameters}) -> None:\n    """{doc}"""\n'
            + "".join(f"    {line}\n" if line else "\n" for line in code.split("\n"))
        )
        previous: str | None = functions[kind].get(name)
        if previous and previous != definition:
            print("two versions of", name)
        functions[kind][name] = definition
        # the sandwich's versor is the number plus area the notebook calls z
        passed: dict[str, str] = {"W": "z"}
        arguments: str = ", ".join(
            f"{renames.get(n, n)}={passed.get(n, n)}" for n in needed
        )
        call: str = f"{kind}.{name}({arguments})"
        kept_code: list[str] = [ast.get_source_segment(body, k) or "" for k in kept]
        end: str = body[len(body.rstrip()) :]
        bodies[i] = "\n".join([*kept_code, call]) + end
        print(f"{i}: {call}", "| kept:", *(target_of(k) for k in kept))
    if not only:
        move_definitions(parts, bodies, provided | {"perpendicular"})
        drop_unused(parts, bodies)
    first: int = next(i for i in trees if "import sympy" in bodies[i])
    bodies[first] = bodies[first].replace(
        "from gacalc.frame import",
        f"from gacalc.everything import checks_{which} as checks\n"
        f"from gacalc.everything import proofs_{which} as proofs\n"
        + "".join(
            f"from gacalc.everything.operations_{which} import {name}\n"
            for name in ([] if only else sorted(provided))
        )
        + "from gacalc.frame import",
        1,
    )
    parts[2 * first + 1] = '# %% jupyter={"source_hidden": true}\n'
    parts[2::2] = bodies
    # a cell that held only a definition is gone, with its first line
    text: str = "".join(
        head + body
        for head, body in zip(["", *parts[1::2]], [parts[0], *bodies], strict=True)
        if body.strip()
    )
    (ROOT / notebook).write_text(text)
    dimension: str = "the plane" if which == "2d" else "space"
    for kind, found in functions.items():
        joined: str = "\n\n".join(found.values())
        used: set[str] = set(loaded(ast.parse(joined))) | set(
            re.findall(r"\b[A-Z]\w+", joined)
        )
        imports: list[str] = [v for k, v in IMPORTS.items() if k in used]
        imports += [
            f"from gacalc.g{which[0]} import {n}" for n in sorted(algebra & used)
        ]
        imports += [
            f"from gacalc.everything.operations_{which} import {n}"
            for n in sorted(provided & used)
        ]
        what: str = (
            "checks of ``notebooks/everything-in-{0}.py``: one function for each\n"
            "equality, which shows its two sides and raises an error if they differ."
            if kind == "checks"
            else "proofs of ``notebooks/everything-in-{0}.py``: one function for each, a\n"
            "chain of equalities with a reason on every line, each line checked."
        ).format(which)
        names: str = "".join(f'    "{n}",\n' for n in sorted(found))
        (PACKAGE / f"{kind}_{which}.py").write_text(
            LICENSE
            + f'"""The {what}\n\nEach takes the values it is about, in {dimension}, so a'
            " reader can pass others.\n"
            '"""\n\n'
            + "\n".join(imports)
            + f"\n\n__all__: list[str] = [\n{names}]\n\n\n"
            + split_strings(joined)
        )


if __name__ == "__main__":
    main(sys.argv[1])
