r"""Give a name to each side of the ``show_equal`` calls whose two sides print alike.

``NAMES`` maps a notebook and the line its call starts on to the LaTeX of the left
and right side, ``@a`` standing for ``\vec{\mathbf{a}}`` and so on. A call that
already starts with a string is left alone, so a second run changes nothing.
"""

import ast
import pathlib
import re

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]

V: str = r"\vec{\mathbf{%s}}"
DOT: str = r" \cdot "
WEDGE: str = r" \wedge "
I: str = r"\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2"
PROJ1: str = r"\operatorname{proj}_{@e1}"
REJ1: str = r"\operatorname{rej}_{@e1}"
Q: str = r"R_{\pi/2}"
R1A: str = r"R_{@e1}^{@a}"

NAMES: dict[str, dict[int, tuple[str, str]]] = {
    "angle-in-any-dimension.py": {
        146: (r"@a \cdot @b", r"|@a| * (\text{reach of } @b)"),
        196: (r"@a \cdot @b", r"k * |@a|^2"),
    },
    "bootstrap-product.py": {
        204: (r"\text{the product built here}", r"@a * @b"),
        218: (r"@a * @b", r"@a \cdot @b + @a \wedge @b"),
        238: (r"@b * @b", r"|@b|^2"),
        258: (r"\text{the quarter turn built here}", r"R_{\pi/2}(@b)"),
        278: (r"\text{the part along}", r"@a \cdot @b"),
        298: (r"\text{the part across}", r"@a \wedge @b"),
    },
    "bootstrap-projection-from-product.py": {
        200: (r"@a^{-1}", r"\frac{1}{|@a|^2} * @a"),
    },
    "bootstrap-projection.py": {
        253: (r"\text{first part}", r"x_1 * @e1"),
        272: (r"\text{second part}", r"x_2 * @e2"),
    },
    "bootstrap-rotation-from-projection.py": {
        235: (r"\cos(\theta)", r"\text{the formula for it}"),
        254: (r"\sin(\theta)", r"\text{the formula for it}"),
        400: (r"R(\hat{\mathbf{a}})", r"\hat{\mathbf{b}}"),
    },
    "bootstrap-rotation.py": {
        190: (r"R_{\pi/2}(\text{the point})", r"\text{the point a quarter turn on}"),
        237: (r"|R_\theta(@x)|^2", r"|@x|^2"),
    },
    "displayg2.py": {
        167: (r"@a \cdot @b + @a \wedge @b", r"@a * @b"),
    },
    "displaymv.py": {
        396: (
            r"\operatorname{proj}_{e_3 e_1}(@a)",
            r"\operatorname{proj}_{e_1 e_3}(@a)",
        ),
        453: (r"B^{-1} * (B * a)", r"1"),
        698: (r"B * B^{*-1}", r"@e1 * @e2 * @e3"),
    },
    "dual.py": {
        164: (r"|@a * I^{-1}|^2", r"|@a|^2"),
        209: (r"\text{the product}", r"\text{the product, regrouped}"),
        256: (r"R_{\pi/2}^{-1}(@a)", r"@a * I^{-1}"),
    },
    "everything-in-2d.py": {
        257: (r"f(@p)", r"4 * @a + 2 * @b"),
        376: (r"f(@x) \text{ along } @e1", r"b_1 + x_1 * m"),
        581: (
            PROJ1 + r"(k * @a + @b)",
            r"k * " + PROJ1 + r"(@a) + " + PROJ1 + r"(@b)",
        ),
        590: (REJ1 + r"(k * @a + @b)", r"k * " + REJ1 + r"(@a) + " + REJ1 + r"(@b)"),
        634: (r"\text{gacalc's projection}", PROJ1 + r"(@x)"),
        640: (r"\text{gacalc's rejection}", REJ1 + r"(@x)"),
        756: (Q + r"(\text{at } \beta)", r"\text{at } \beta + \pi/2"),
        781: (Q + r"(k * @a + @b)", r"k * " + Q + r"(@a) + " + Q + r"(@b)"),
        810: (r"|" + Q + r"(@x)|^2", r"|@x|^2"),
        831: (r"\text{gacalc's quarter turn}", Q + r"(@x)"),
        973: (r"(" + R1A + r")^{-1}(" + R1A + r"(@x))", r"@x"),
        979: (R1A + r"((" + R1A + r")^{-1}(@x))", r"@x"),
        1303: (r"R_{@b}^{@a}(R_{@a}^{@b}(@x))", r"@x"),
        1641: (
            r"\operatorname{ref}_{@a}(\operatorname{ref}_{@a}(@x))",
            r"@x",
        ),
        1841: (r"\frac{1}{2} * (@a * @b + @b * @a)", r"@a \cdot @b"),
        1847: (r"\frac{1}{2} * (@a * @b - @b * @a)", r"@a \wedge @b"),
        1894: (r"@a * (k * @a)", r"(k * @a) * @a"),
        1901: (
            r"@a * (k * " + Q + r"(@a))",
            r"-1 * ((k * " + Q + r"(@a)) * @a)",
        ),
        1935: (r"\text{gacalc's signed area}", r"\text{the wedge's coefficient}"),
        2022: (r"\text{the product built above}", r"@a * @b"),
        2064: (r"@x * (" + I + r")", Q + r"(@x)"),
        2733: (r"Q(R(@x))", r"f(@x)"),
        2741: (r"a'_1 * b'_2", r"\text{the coefficient of } @a \wedge @b"),
        2757: (r"\text{gacalc's first unit vector}", r"\hat{\mathbf{u}}_1"),
        2814: (r"@a * @a^{*}", r"|@a|^2 * I^{-1}"),
        2843: (r"\text{gacalc's dual}", r"@a * I^{-1}"),
        2973: (r"\text{the coordinate read}", r"\sigma"),
        2981: (r"\text{the coordinate read}", r"\tau"),
        3099: (r"\frac{@x \wedge @b}{@a \wedge @b}", r"s"),
        3105: (r"\frac{@a \wedge @x}{@a \wedge @b}", r"t"),
        3123: (r"t \text{ from the triangle}", r"t"),
        3219: (r"f^{-1}(f(@x))", r"@x"),
        3241: (r"f^{-1}(f(@x))", r"@x"),
        3269: (r"f^{-1}(@x) \text{ by areas}", r"f^{-1}(@x) \text{ by peeling}"),
        3283: (r"\text{gacalc's map}", r"f(@x)"),
        3423: (r"@a * @p", r"-1 * (@p * @a)"),
        3432: (r"@a * (k * @a)", r"(k * @a) * @a"),
        3441: (r"@b * @a", r"@a \cdot @b - @a \wedge @b"),
    },
    "frame-qr-2d.py": {
        166: (r"@v_2", r"\text{rebuilt from the table}"),
        225: (r"\text{base} * \text{height}", r"\text{area}"),
    },
    "frame-qr-3d.py": {
        137: (r"\text{base area} * \text{height}", r"\text{volume}"),
        340: (r"f^{-1}(@y)", r"@x"),
    },
    "geometry-from-vectors.py": {
        148: (r"\text{halfway}", r"@m"),
        168: (r"@m - @a", r"@b - @m"),
        267: (r"(@b - @a) + (@c - @b)", r"@c - @a"),
        307: (r"@m_{ac} - @m_{ab}", r"\frac{1}{2} * (@c - @b)"),
    },
    "levels-of-abstraction.py": {
        214: (r"@a * @b", r"\text{its grade 0 part} + \text{its grade 2 part}"),
    },
    "notation.py": {
        115: (r"f(x * @e1)", r"y * @e1"),
    },
    "one-dimension.py": {
        210: (r"f(@x) \text{ along } @e1", r"b_1 + x_1 * m"),
    },
    "orthogonal.py": {
        105: (r"\text{the turn} \cdot @x", r"0"),
        142: (r"\text{the rejection} \cdot @a", r"0"),
        165: (r"|@x|^2", r"\text{the parts squared}"),
        197: (r"@w_1 \cdot @w_2", r"0"),
        217: (r"\text{the parts added}", r"@x"),
    },
    "plotting-a-table.py": {
        195: (r"\text{the plotted point}", r"\text{the graph paper's point}"),
    },
    "product-from-projection.py": {
        146: (r"@a \text{ times } @x", r"b_1 * a_1 + b_2 * a_2"),
        159: (r"@a \text{ times } @y", r"a_1 * b_2 - a_2 * b_1"),
        198: (r"@a * @b", r"\text{the product built here}"),
        213: (r"@a \cdot @b", r"|@a| * b'_1"),
        228: (r"@a \wedge @b", r"|@a| * b'_2 * " + I),
        241: (r"@a * @b", r"@a \cdot @b + @a \wedge @b"),
    },
    "projection-rejection-3d.py": {
        143: (r"\text{projection} + \text{rejection}", r"@x"),
        209: (r"\text{the part along}", r"@a \cdot @b"),
    },
    "proof-reciprocal-frame.py": {
        232: (r"\text{the first coordinate}", r"x_1"),
        245: (r"\text{the second coordinate}", r"x_2"),
        271: (r"\text{rebuilt}", r"@y"),
        315: (r"\text{the ratio of heights}", r"x_1"),
        546: (r"\text{rebuilt}", r"@z"),
        564: (r"\text{the folded form}", r"@v^1"),
        580: (r"\frac{@w_3}{|@w_3|^2}", r"@v^3"),
        599: (r"f^{-1}(f(@z))", r"@z"),
        620: (r"f(f^{-1}(@z))", r"@z"),
        647: (r"f^{-1}(@z) \text{ by reciprocals}", r"f^{-1}(@z) \text{ by peeling}"),
    },
    "proof-rotate-from-a-to-b.py": {
        234: (r"@a \text{ on the axis}", r"|@a| * @e1"),
        392: (r"R(@a)", r"|@a| * \hat{\mathbf{b}}"),
    },
    "proof-rotate.py": {
        116: (r"\hat{\mathbf{w}}", r"R_{\pi/2}(\hat{\mathbf{u}})"),
    },
    "reflection.py": {
        297: (r"\operatorname{ref}_{@a}(\operatorname{ref}_{@a}(@x))", r"@x"),
    },
    "relative-graph-paper.py": {
        182: (r"\text{the standard steps at } @x", r"f(@x)"),
        188: (r"\text{the relative steps at } @x", r"f(@x)"),
    },
    "rotate.py": {
        116: (r"R(@a)", r"|@a| * \hat{\mathbf{b}}"),
    },
    "rotation-from-vectors.py": {
        242: (r"\text{the carried vector}", r"\text{the expected vector}"),
    },
    "three-dimensions.py": {
        138: (r"\text{the grade 0 part of } @p * @q", r"@p \cdot @q"),
    },
}


def latex(name: str) -> str:
    """``name`` with each ``@letter`` written out as the arrowed bold letter."""
    # "@e1" is a basis vector and "@a" any other one; group 1 the letter, 2 the index
    return re.sub(
        r"@([a-z])([123])?",
        lambda found: V % found.group(1)
        + (f"_{found.group(2)}" if found.group(2) else ""),
        name,
    )


def main() -> None:
    """Put each call's two names around its two values."""
    name: str
    calls: dict[int, tuple[str, str]]
    for name, calls in NAMES.items():
        path: pathlib.Path = ROOT / "notebooks" / name
        source: str = path.read_text()
        lines: list[bytes] = source.encode().splitlines(keepends=True)
        edits: list[tuple[int, int, str]] = []
        node: ast.AST
        for node in ast.walk(ast.parse(source)):
            match node:
                case ast.Call(func=ast.Name(id="show_equal"), args=[first, *_, last]):
                    if node.lineno not in calls:
                        continue
                    if isinstance(first, ast.Constant | ast.JoinedStr):
                        continue
                    before: str
                    after: str
                    before, after = (latex(side) for side in calls[node.lineno])
                    assert last.end_lineno is not None
                    assert last.end_col_offset is not None
                    start: int = sum(map(len, lines[: first.lineno - 1]))
                    end: int = sum(map(len, lines[: last.end_lineno - 1]))
                    edits.append(
                        (
                            end + last.end_col_offset,
                            end + last.end_col_offset,
                            f', r"{after}"',
                        )
                    )
                    edits.append(
                        (
                            start + first.col_offset,
                            start + first.col_offset,
                            f'r"{before}", ',
                        )
                    )
                case _:
                    pass  # every other node stays
        data: bytes = source.encode()
        begin: int
        stop: int
        text: str
        for begin, stop, text in sorted(edits, reverse=True):
            data = data[:begin] + text.encode() + data[stop:]
        path.write_text(data.decode())
        print(name, len(edits) // 2, "of", len(calls))


if __name__ == "__main__":
    main()
