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

"""Notebook helpers for the book: show a product term by term, and plot symbolic values.

``show_mult(a, b)`` shows the distribution of ``a * b`` the way a student
multiplies ``(x + 2) * (x + 3)`` by hand: every term of ``a`` times every term of
``b``, one table row per pair, then the sum. It needs only sympy and IPython, so
the book's notebooks (which draw with ePiX, not matplotlib) can use it without
importing the plotting helpers in ``gacalc.nbplotutils``, which re-exports it.

``show_cancellation(left, right, left_name, right_name)`` shows both sides of an
identity, then their difference blade by blade, with each pair of cancelling terms
marked by the same number, so a reader watches the terms disappear.

``show(*values)`` displays each value as ``Type:  <LaTeX>``, the graded type
named next to the math (``kind(value)`` gives the name alone).

``at_values(value, values)`` substitutes numbers for the symbols in a symbolic
result. The book's notebooks compute every step with symbolic coordinates and use
numbers only to draw the figures, and to show a drawn step at those numbers.
"""

import re
import typing
from collections.abc import Mapping, Sequence

import sympy
from IPython.display import Markdown, Math, display

from gacalc.base import (
    LATEX_LINE_WIDTH,
    Blade,
    MultiVectorBase,
    Real,
    TermGroup,
    blade_dict_latex,
    blade_latex,
    blade_term_groups,
    latex_broken,
    latex_rows,
    latex_visible_length,
)

V = typing.TypeVar("V", bound=MultiVectorBase)


@typing.overload
def at_values(value: V, values: Sequence[tuple[sympy.Symbol, Real]]) -> V: ...
@typing.overload
def at_values(value: Real, values: Sequence[tuple[sympy.Symbol, Real]]) -> Real: ...
def at_values(
    value: MultiVectorBase | Real,
    values: Sequence[tuple[sympy.Symbol, Real]],
) -> MultiVectorBase | Real:
    """``value`` with each ``(symbol, number)`` pair of ``values`` substituted.

    A multivector keeps its type, with every coefficient substituted and
    simplified; a number is substituted and simplified.

    Args:
        value: a symbolic number or multivector.
        values: the ``(symbol, number)`` pairs, e.g. ``[(a_1, 1), (a_2, 4)]``.

    Returns:
        MultiVectorBase | Real: ``value`` at those numbers.

    >>> import sympy
    >>> from gacalc.g2 import G, Scalar, e_1, e_2
    >>> a_1: sympy.Symbol
    >>> a_2: sympy.Symbol
    >>> a_1, a_2 = sympy.symbols("a_1 a_2", real=True)
    >>> from gacalc.g2 import Vector
    >>> a: Vector = G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2
    >>> at_values(a, [(a_1, 1), (a_2, 4)]) == 1 * e_1 + 4 * e_2
    True
    >>> at_values(a.magnitude(), [(a_1, 3), (a_2, 4)])
    5
    """

    def number_at(r: Real) -> Real:
        return sympy.simplify(sympy.sympify(r).subs(values))

    match value:
        case MultiVectorBase():
            return type(value).from_blade_dict(
                {blade: number_at(c) for blade, c in value.to_blade_dict().items()}
            )
        case _:
            return number_at(value)


def values_for(
    value: MultiVectorBase,
    numbers: Sequence[Real],
) -> list[tuple[sympy.Symbol, Real]]:
    """The ``(symbol, number)`` pairs that give each symbolic coefficient of ``value``
    its number, in blade order: the plot values of one symbolic vector, ready for
    :func:`at_values`.

    Args:
        value: a multivector whose every coefficient is a single symbol, as built by
            ``G.symbolic_vector`` and its siblings.
        numbers: one number per coefficient, in the order ``value`` displays them.

    Returns:
        list[tuple[sympy.Symbol, Real]]: the pairs.

    Raises:
        ValueError: if a coefficient is not a single symbol, or the counts differ.

    >>> from gacalc.g2 import G, Vector
    >>> a: Vector = G.symbolic_vector(prefix="a")
    >>> values_for(a, [3, 4])
    [(a_1, 3), (a_2, 4)]
    >>> at_values(a.magnitude(), values_for(a, [3, 4]))
    5
    """
    coefficients: list[Real] = list(value)
    if len(coefficients) != len(numbers):
        raise ValueError(
            f"{len(coefficients)} coefficients but {len(numbers)} numbers given"
        )

    def symbol(coefficient: Real) -> sympy.Symbol:
        if not isinstance(coefficient, sympy.Symbol):
            raise ValueError(f"the coefficient {coefficient} is not a single symbol")
        return coefficient

    return [(symbol(c), number) for c, number in zip(coefficients, numbers)]


def _blade_terms(mv: MultiVectorBase) -> list[MultiVectorBase]:
    """The single-blade multivectors that sum to ``mv`` (its product-table terms),
    ordered by grade, then by blade.

    Iteration yields coefficient values, so the decomposition goes through
    ``to_blade_dict``.

    >>> from gacalc.g2 import e_1, e_2
    >>> [term.to_blade_dict() for term in _blade_terms(2 * e_1 + 3 * e_2)]
    [{(1,): 2}, {(2,): 3}]
    """
    return [
        type(mv).from_blade_dict({blade: coef})
        for blade, coef in sorted(
            mv.to_blade_dict().items(),
            key=lambda item: (len(item[0]), item[0]),
        )
    ]


def _expand_numerators_dict(mv: MultiVectorBase) -> Mapping[Blade, Real]:
    """``mv``'s blade dict with each coefficient's numerator expanded and its
    denominator left factored, for display.

    It expands the raw ``to_blade_dict()`` coefficients without rebuilding the
    multivector. The eager-simplifying ``Gn``'s ``from_blade_dict`` re-runs
    ``sympy.simplify``, which would re-factor the distributed numerator (back to
    ``a0*(b0*c0 + ...)``); expanding the dict keeps the distributed form on every
    representation.
    """
    out: dict[Blade, Real] = {}
    blade: Blade
    coef: Real
    for blade, coef in mv.to_blade_dict().items():
        numerator: sympy.Expr
        denominator: sympy.Expr
        numerator, denominator = sympy.fraction(sympy.together(coef))
        out[blade] = sympy.expand(numerator) / denominator
    return out


#: The visible characters a product-table cell holds before its math is broken.
TABLE_CELL_WIDTH: int = 24


def _latex(mv: MultiVectorBase, width: int = LATEX_LINE_WIDTH) -> str:
    """``mv`` as LaTeX with its math delimiters (from ``blade_dict_latex``), each
    numerator expanded (``_expand_numerators_dict``), broken into rows past
    ``width`` visible characters."""
    return blade_dict_latex(_expand_numerators_dict(mv), width=width)


def _math_body(latex: str) -> str:
    """``latex`` without its surrounding ``$`` / ``$$`` delimiters.

    ``IPython.display.Math`` adds its own; a delimiter left inside breaks the
    equation environment the book's PDF build puts it in.

    >>> _math_body("$$3 e_{1}$$")
    '3 e_{1}'
    """
    return latex.strip().strip("$").strip()


def _row_products(
    a: MultiVectorBase,
    b: MultiVectorBase,
) -> list[tuple[MultiVectorBase, MultiVectorBase, dict[Blade, list[sympy.Expr]]]]:
    """Every (left term, right term, product) of ``a * b``, the product as its
    expanded monomials per blade."""
    rows: list[
        tuple[MultiVectorBase, MultiVectorBase, dict[Blade, list[sympy.Expr]]]
    ] = []
    left: MultiVectorBase
    right: MultiVectorBase
    for left in _blade_terms(a):
        for right in _blade_terms(b):
            rows.append(
                (
                    left,
                    right,
                    {
                        blade: _signed_terms(coefficient)
                        for blade, coefficient in sorted(
                            (left * right).to_blade_dict().items(),
                            key=lambda item: (len(item[0]), item[0]),
                        )
                    },
                )
            )
    return rows


def _cancelling_labels(
    products: Sequence[Mapping[Blade, Sequence[sympy.Expr]]],
) -> dict[tuple[int, Blade, int], int]:
    """Number the monomials of the table's products that cancel in the sum.

    A monomial cancels a monomial of the same blade, in another row or the same
    one, that is its negative. Each pair gets the next number, the same on both;
    the key is ``(row, blade, index of the monomial)``.

    >>> a: sympy.Symbol
    >>> b: sympy.Symbol
    >>> a, b = sympy.symbols("a b")
    >>> _cancelling_labels([{(1, 2): [a * b]}, {(1, 2): [-a * b]}, {(): [a]}])
    {(0, (1, 2), 0): 1, (1, (1, 2), 0): 1}
    """
    entries: list[tuple[tuple[int, Blade, int], sympy.Expr]] = [
        ((row, blade, index), term)
        for row, product in enumerate(products)
        for blade, terms in product.items()
        for index, term in enumerate(terms)
    ]
    labels: dict[tuple[int, Blade, int], int] = {}
    key: tuple[int, Blade, int]
    term: sympy.Expr
    for key, term in entries:
        if key in labels:
            continue
        partner: tuple[int, Blade, int] | None = next(
            (
                other_key
                for other_key, other in entries
                if other_key not in labels
                and other_key != key
                and other_key[1] == key[1]
                and other == -term
            ),
            None,
        )
        if partner is not None:
            label: int = len(labels) // 2 + 1
            labels[key] = label
            labels[partner] = label
    return labels


def _with_operator(operator: str, latex: str) -> str:
    """``latex`` (``$...$``) with ``operator`` in front, inside the same math.

    >>> _with_operator("*", "$3$")
    '$* \\\\; 3$'
    """
    return "$" + operator + " \\; " + _math_body(latex) + "$"


def _table_cell(latex: str) -> str:
    """``latex`` with every bar written as a command, for a Markdown table cell.

    A bare ``|`` ends a Markdown table cell, even inside ``$...$``, so ``|B|^{2}``
    or sympy's ``\\left|x\\right|`` would split the cell. ``\\vert`` and
    ``\\Vert`` draw the same bars.

    >>> print(_table_cell(r"$\\frac{1}{|B|^{2}} + \\left|x\\right| + \\|v\\|$"))
    $\\frac{1}{\\vert B\\vert ^{2}} + \\left\\vert x\\right\\vert  + \\Vert v\\Vert $
    """
    return latex.replace("\\|", "\\Vert ").replace("|", "\\vert ")


def product_table_markdown(a: MultiVectorBase, b: MultiVectorBase) -> str:
    """A Markdown table of every term of ``a`` times every term of ``b``.

    One row per pair: the left term, ``*`` and the right term, ``=`` and their
    product (three columns, so the PDF's table spends no column on an operator),
    terms in grade-then-blade order. Summing the last column gives ``a * b``.
    Terms of the products that cancel in that sum (a term and its negative, of the
    same blade) carry the same number under an ``\\underbrace``, so a reader sees
    which products drop out. A cell wider than ``TABLE_CELL_WIDTH`` breaks into
    rows, and a bar in a cell is written ``\\vert`` so it cannot end the cell.

    >>> from gacalc.g2 import e_1, e_2
    >>> lines: list[str] = (
    ...     product_table_markdown(1 * e_1 + 2 * e_2, 3 * e_1).splitlines()
    ... )
    >>> print(lines[0])
    | Left Component | * Right Component | = Product |
    >>> len(lines)  # header, separator, then 2 * 1 = 2 term pairs
    4
    >>> print(lines[2])
    | $1\\vec{\\mathbf{e}}_{1}$ | $* \\; 3\\vec{\\mathbf{e}}_{1}$ | $= \\; 3$ |

    The two cross terms of ``(e_1 + e_2) * (e_1 + e_2)`` cancel:

    >>> table: str = product_table_markdown(1 * e_1 + 1 * e_2, 1 * e_1 + 1 * e_2)
    >>> table.count("underbrace{1}_{1}")
    2
    """

    def _marked_product_latex(
        row: int,
        product: Mapping[Blade, Sequence[sympy.Expr]],
        labels: Mapping[tuple[int, Blade, int], int],
    ) -> str:
        """One table product as inline LaTeX, each cancelling monomial under its
        numbered ``\\underbrace``, broken into rows past ``TABLE_CELL_WIDTH``."""
        tokens: list[str] = []
        blade: Blade
        terms: Sequence[sympy.Expr]
        for blade, terms in product.items():
            coefficient: list[str] = _marked_tokens(
                terms,
                [labels.get((row, blade, index)) for index in range(len(terms))],
            )
            if blade != ():
                coefficient[0] = "(" + coefficient[0]
                coefficient[-1] = coefficient[-1] + ") " + blade_latex(blade)
            if tokens:
                coefficient[0] = "+ " + coefficient[0]
            tokens.extend(coefficient)
        return "$" + latex_broken(tokens, TABLE_CELL_WIDTH) + "$"

    header: str = "| Left Component | * Right Component | = Product |"
    separator: str = "|---|---|---|"
    rows: list[
        tuple[MultiVectorBase, MultiVectorBase, dict[Blade, list[sympy.Expr]]]
    ] = _row_products(a, b)
    labels: dict[tuple[int, Blade, int], int] = _cancelling_labels(
        [product for _, _, product in rows]
    )
    marked_rows: set[int] = {row for row, _, _ in labels}
    lines: list[str] = [
        f"| {_table_cell(_latex(left, TABLE_CELL_WIDTH))} "
        f"| {_table_cell(_with_operator('*', _latex(right, TABLE_CELL_WIDTH)))} | "
        + _table_cell(
            _with_operator(
                "=",
                _marked_product_latex(row, product, labels)
                if row in marked_rows
                else _latex(left * right, TABLE_CELL_WIDTH),
            )
        )
        + " |"
        for row, (left, right, product) in enumerate(rows)
    ]
    return "\n".join([header, separator, *lines])


def kind(value: MultiVectorBase) -> str:
    """The name of ``value``'s runtime type, the graded type a result landed in.

    >>> from gacalc.g2 import e_1, e_2
    >>> kind(1 * e_1)
    'Vector'
    >>> kind((1 * e_1) * (1 * e_2))
    'Versor'
    >>> kind((1 * e_1) ^ (1 * e_2))
    'Bivector'
    """
    return type(value).__name__


def show(*values: MultiVectorBase) -> None:
    """Display each value as ``Type:  <LaTeX>``, its type named before the math."""
    value: MultiVectorBase
    for value in values:
        display(Math(f"{kind(value)}:\\quad " + value._repr_latex_().strip("$")))


def show_mult(a: MultiVectorBase, b: MultiVectorBase) -> None:
    """Display (in a notebook) the full distributive expansion of ``a * b``.

    Shows the product to evaluate, the table of every term-by-term product
    (``product_table_markdown``, where terms that cancel in the sum carry the same
    number), then the sum, all rendered as LaTeX.
    """
    display(Markdown("**We want to evaluate**"))
    left: str = _math_body(_latex(a, LATEX_LINE_WIDTH // 2))
    right: str = _math_body(_latex(b, LATEX_LINE_WIDTH // 2))
    display(Math(latex_broken([f"({left})", f"* ({right})"])))
    display(Markdown("**Multivector Multiplication is distributive over addition**"))
    table: str = product_table_markdown(a, b)
    display(Markdown(table))
    if "underbrace" in table:
        display(Markdown("Terms with the same number cancel in the sum."))
    display(Markdown("**Summing all the products up, we get**"))
    display(Math(_math_body(_latex(a * b))))


def _signed_terms(coefficient: Real) -> list[sympy.Expr]:
    """The monomials of ``coefficient`` once expanded, in sympy's order (no zeros).

    >>> a: sympy.Symbol
    >>> b: sympy.Symbol
    >>> a, b = sympy.symbols("a b")
    >>> _signed_terms(a * (b - 2))
    [-2*a, a*b]
    >>> _signed_terms(0)
    []
    """
    return [
        term for term in sympy.Add.make_args(sympy.expand(coefficient)) if term != 0
    ]


def _pair_labels(
    left_terms: Sequence[sympy.Expr],
    right_terms: Sequence[sympy.Expr],
) -> tuple[list[int | None], list[int | None]]:
    """Number the pairs of equal terms that cancel in ``(left) - (right)``.

    Each left term is paired with the first equal, still-unpaired right term; a
    pair gets the next number, the same on both of its terms. A term left over
    gets ``None``. (Terms on one side never cancel each other: sympy has already
    combined them when it expanded the side.)

    >>> a: sympy.Symbol
    >>> b: sympy.Symbol
    >>> c: sympy.Symbol
    >>> a, b, c = sympy.symbols("a b c")
    >>> _pair_labels([a, b], [b, a])
    ([1, 2], [2, 1])
    >>> _pair_labels([a, c], [b])
    ([None, None], [None])
    """
    right_labels: dict[int, int] = {}
    left_labels: list[int | None] = []
    term: sympy.Expr
    for term in left_terms:
        match_index: int | None = next(
            (
                index
                for index, other in enumerate(right_terms)
                if index not in right_labels
                and (other == term or sympy.expand(other - term) == 0)
            ),
            None,
        )
        if match_index is None:
            left_labels.append(None)
        else:
            right_labels[match_index] = len(right_labels) + 1
            left_labels.append(right_labels[match_index])
    return left_labels, [right_labels.get(index) for index in range(len(right_terms))]


def _marked_tokens(
    terms: Sequence[sympy.Expr],
    labels: Sequence[int | None],
) -> list[str]:
    """``terms`` as signed LaTeX pieces of one sum (``["0"]`` when empty), each
    labelled term under a numbered ``\\underbrace``.

    >>> a: sympy.Symbol
    >>> b: sympy.Symbol
    >>> a, b = sympy.symbols("a b")
    >>> _marked_tokens([a, -b], [1, None])
    ['\\\\underbrace{a}_{1}', '- b']
    """

    def part(position: int, term: sympy.Expr, label: int | None) -> str:
        negative: bool = term.could_extract_minus_sign()
        body: str = sympy.latex(-term if negative else term)
        marked: str = body if label is None else f"\\underbrace{{{body}}}_{{{label}}}"
        return ("- " if negative else ("" if position == 0 else "+ ")) + marked

    return [
        part(position, term, label)
        for position, (term, label) in enumerate(zip(terms, labels, strict=True))
    ] or ["0"]


def _common_denominator(left: Real, right: Real) -> sympy.Expr:
    """The least common multiple of the denominators of the expanded terms of
    ``left`` and ``right``.

    >>> a: sympy.Symbol
    >>> b: sympy.Symbol
    >>> a, b = sympy.symbols("a b", positive=True)
    >>> _common_denominator(a / b, 1 / (a * b))
    a*b
    >>> _common_denominator(a / (a + b) + b / (a + b), 1)
    a + b
    >>> _common_denominator(a, b)
    1
    """
    return sympy.lcm(
        [
            sympy.fraction(term)[1]
            for term in [*_signed_terms(left), *_signed_terms(right)]
        ]
        or [sympy.Integer(1)]
    )


#: The longest cancellation line, in LaTeX characters, worth showing term by term.
#: A longer one (sides that cancel only through a square-root or trigonometric
#: identity, expanded into hundreds of terms) is shown by its residual alone.
LONGEST_CANCELLATION_LINE: int = 3000


def _paired_line(
    left: sympy.Expr,
    right: sympy.Expr,
    prefix: str,
) -> tuple[str, sympy.Expr]:
    """``(left terms) - (right terms) = residual`` with the cancelling pairs
    numbered, and the residual of the expansion."""
    left_terms: list[sympy.Expr] = _signed_terms(left)
    right_terms: list[sympy.Expr] = _signed_terms(right)
    left_labels: list[int | None]
    right_labels: list[int | None]
    left_labels, right_labels = _pair_labels(left_terms, right_terms)
    residual: sympy.Expr = sympy.expand(left - right)
    # the residual as its own terms, so a long one can break across rows too
    result: list[str] = _marked_tokens(
        _signed_terms(residual),
        [None] * len(_signed_terms(residual)),
    )
    result[0] = "= " + result[0]
    simplest: sympy.Expr = sympy.simplify(residual)
    if simplest != residual:
        result.append("= " + sympy.latex(simplest))
    tokens: list[str] = _marked_tokens(left_terms, left_labels)
    if right_terms:
        right_tokens: list[str] = _marked_tokens(right_terms, right_labels)
        tokens[0] = "(" + tokens[0]
        tokens[-1] = tokens[-1] + ")"
        right_tokens[0] = "- (" + right_tokens[0]
        right_tokens[-1] = right_tokens[-1] + ")"
        tokens.extend(right_tokens)
    tokens.extend(result)
    tokens[0] = prefix + tokens[0]
    return latex_broken(tokens), residual


def _difference_latex(left: Real, right: Real, name: str) -> str:
    """One LaTeX line showing the number ``left - right`` cancel term by term.

    Each side is simplified, then both are expanded into monomials and the
    cancelling pairs numbered (``_pair_labels``). If the terms do not cancel as
    written because the sides are fractions, both sides are first multiplied by
    their common denominator ``D``, and the line says so. Whatever is left is the
    residual; when it is not visibly ``0``, the line also shows what it simplifies
    to. A line longer than ``LONGEST_CANCELLATION_LINE`` shows only the residual and
    what it simplifies to. ``name`` (the blade, or empty for a number) starts the
    line.
    """
    # each side in its simplest form first: a computed side (a round trip through
    # a frame, say) can be a large unsimplified expression whose expansion is slow
    left = sympy.simplify(sympy.sympify(left))
    right = sympy.simplify(sympy.sympify(right))
    prefix: str = name + ":\\quad " if name else ""
    line: str
    residual: sympy.Expr
    line, residual = _paired_line(left, right, prefix)
    if residual != 0:
        denominator: sympy.Expr = _common_denominator(left, right)
        if denominator != 1:
            factor: str = sympy.latex(denominator)
            if denominator.is_Add:
                factor = f"({factor})"
            scaled_prefix: str = (
                ",\\ ".join(
                    [*([name] if name else []), f"\\text{{both sides}} * {factor}"]
                )
                + ":\\quad "
            )
            scaled_line: str
            scaled_residual: sympy.Expr
            scaled_line, scaled_residual = _paired_line(
                sympy.cancel(left * denominator),
                sympy.cancel(right * denominator),
                scaled_prefix,
            )
            if scaled_residual == 0:
                line = scaled_line
    if len(line) > LONGEST_CANCELLATION_LINE:
        difference: sympy.Expr = sympy.simplify(left - right)
        line = f"{prefix}\\text{{left}} - \\text{{right}} = {sympy.latex(difference)}"
    return line


def cancellation_latex(
    left: MultiVectorBase | Real,
    right: MultiVectorBase | Real,
) -> list[str]:
    """LaTeX lines showing ``left − right`` cancel term by term.

    Each coefficient is expanded into monomials. A monomial of ``left`` that also
    appears in ``right`` is a cancelling pair: both copies are marked
    ``\\underbrace{…}_{k}`` with the same number ``k``, so a reader can match them
    (and, on paper, cross them off). Whatever does not cancel is left unmarked, and
    the line ends with the residual, ``0`` for an identity. Each side is simplified
    first, and sides that are fractions may be multiplied by their common
    denominator (``_difference_latex``).

    Either side may be a multivector or a number. Two numbers give one line; a
    multivector gives one line per blade, named by the blade.

    Args:
        left: the left side of the claimed identity.
        right: the right side.

    Returns:
        list[str]: one line per blade present on either side, grade then blade
        order: ``<blade>: (left terms) - (right terms) = residual``.

    Example:
        ``a * b + a * c`` against ``a * c + a * b``: the terms pair up across the
        sides, and the difference is zero.

        >>> from gacalc.g2 import G, Scalar, e_1
        >>> a: sympy.Symbol
        >>> b: sympy.Symbol
        >>> c: sympy.Symbol
        >>> a, b, c = sympy.symbols("a b c")
        >>> line: str
        >>> [line] = cancellation_latex(
        ...     G.from_real(a * b + a * c) * e_1, G.from_real(a * c + a * b) * e_1
        ... )
        >>> line.count("underbrace"), line.endswith("= 0")
        (4, True)

        Two numbers: each side is simplified first, so a sum of fractions that is
        ``1`` shows as ``1``.

        >>> cancellation_latex(a / (a + b) + b / (a + b), 1)
        ['(\\\\underbrace{1}_{1}) - (\\\\underbrace{1}_{1}) = 0']
    """

    def _coefficients(value: MultiVectorBase | Real) -> Mapping[Blade, Real]:
        """``value``'s blade dict; a number is a scalar-blade dict (empty for ``0``)."""
        match value:
            case MultiVectorBase():
                return value.to_blade_dict()
            case _:
                return {} if sympy.sympify(value) == 0 else {(): value}

    if not isinstance(left, MultiVectorBase) and not isinstance(right, MultiVectorBase):
        return [_difference_latex(left, right, "")]
    left_coefficients: Mapping[Blade, Real] = _coefficients(left)
    right_coefficients: Mapping[Blade, Real] = _coefficients(right)
    # a blade whose coefficient is 0 on both sides (stored, but simplifying to 0)
    # has nothing to show
    blades: list[Blade] = [
        blade
        for blade in sorted(
            set(left_coefficients) | set(right_coefficients),
            key=lambda blade: (len(blade), blade),
        )
        if sympy.simplify(sympy.sympify(left_coefficients.get(blade, 0))) != 0
        or sympy.simplify(sympy.sympify(right_coefficients.get(blade, 0))) != 0
    ]
    return [
        _difference_latex(
            left_coefficients.get(blade, 0),
            right_coefficients.get(blade, 0),
            "\\text{scalar}" if blade == () else blade_latex(blade),
        )
        for blade in blades
    ] or ["0 - 0 = 0"]


def _value_dict(value: MultiVectorBase | Real) -> Mapping[Blade, Real]:
    """``value``'s blade dict; a number is a scalar-blade dict (empty for ``0``)."""
    match value:
        case MultiVectorBase():
            return value.to_blade_dict()
        case _:
            return {} if sympy.sympify(value) == 0 else {(): value}


#: One side of an equality: the terms of its value, one group per blade
#: (``base.blade_term_groups``). A name, or a number, is a single group.
Side = list[TermGroup]

#: The room, in visible characters, that a later row of a side gives up to its indent
#: and to the ``=`` in front of the side.
_INDENT: int = 6


def _dict_side(coefficients: Mapping[Blade, Real]) -> Side:
    """A blade dict as a side, ``0`` when it is empty. A number stands bare, not in
    the parentheses a scalar part of a multivector takes, and is cut into its terms
    only when it is too long for a line."""
    if not coefficients:
        return [("", ["0"], "")]
    elif set(coefficients) == {()}:
        number: sympy.Expr = sympy.sympify(coefficients[()])
        whole: str = sympy.latex(number)
        if latex_visible_length(whole) <= LATEX_LINE_WIDTH or not number.is_Add:
            return [("", [whole], "")]
        terms: list[sympy.Expr] = list(number.as_ordered_terms())
        return [("", _marked_tokens(terms, [None] * len(terms)), "")]
    else:
        # a term that starts with a minus sign takes no plus sign in front of it
        return [
            (
                "" if opening == "+ " and pieces[0].startswith("-") else opening,
                pieces,
                closing,
            )
            for opening, pieces, closing in blade_term_groups(
                coefficients,
                width=LATEX_LINE_WIDTH,
            )
        ]


def _group_rows(group: TermGroup, width: int) -> list[str]:
    r"""One blade's term as rows no wider than ``width``. Parentheses around a
    fraction are made as tall as it: ``\left(`` and ``\right)`` when both stand on
    one row, the fixed-size ``\biggl(`` and ``\biggr)`` when rows part them, since
    ``\left`` cannot be closed on a later row.

    >>> _group_rows(("+ (", ["a", "+ b"], ")e"), width=80)
    ['+ (a + b)e']
    >>> _group_rows(("(", [r"\frac{a}{b}", "+ c"], ")e"), width=80)
    ['\\left(\\frac{a}{b} + c\\right)e']
    >>> _group_rows(("(", [r"\frac{a}{b}", "+ c"], ")e"), width=1)
    ['\\biggl(\\frac{a}{b}', '+ c\\biggr)e']
    """
    opening: str
    pieces: list[str]
    closing: str
    opening, pieces, closing = group
    rows: list[str] = latex_rows(
        [opening + pieces[0] + closing]
        if len(pieces) == 1
        else [opening + pieces[0], *pieces[1:-1], pieces[-1] + closing],
        width,
    )
    if opening.endswith("(") and any("\\frac" in piece for piece in pieces):
        left: str = "\\left(" if len(rows) == 1 else "\\biggl("
        right: str = "\\right)" if len(rows) == 1 else "\\biggr)"
        rows[0] = opening[:-1] + left + rows[0][len(opening) :]
        rows[-1] = rows[-1][: len(rows[-1]) - len(closing)] + right + closing[1:]
    return rows


def _side_text(side: Side) -> str:
    """A side on one row, however long."""
    return " ".join(row for group in side for row in _group_rows(group, 10**9))


def _side_rows(side: Side, width: int) -> list[str]:
    r"""A side as the rows it takes: one when it fits in ``width``; else a row
    started at each blade, a blade's own later rows indented, so a reader sees
    where each blade's part begins and can set two sides blade against blade.

    >>> _side_rows([("(", ["a", "+ b"], ")e"), ("+ (", ["c", "+ d"], ")f")], 20)
    ['(a + b)e + (c + d)f']
    >>> _side_rows([("(", ["a", "+ b"], ")e"), ("+ (", ["c", "+ d"], ")f")], 10)
    ['(a', '\\qquad + b)e', '+ (c', '\\qquad + d)f']
    """
    text: str = _side_text(side)
    if latex_visible_length(text) <= width:
        return [text]
    rows: list[str] = []
    group: TermGroup
    for group in side:
        first: str
        later: list[str]
        first, *later = _group_rows(group, width - _INDENT)
        rows.append(first)
        rows.extend("\\qquad " + row for row in later)
    return rows


def _expanded_dict(coefficients: Mapping[Blade, Real]) -> Mapping[Blade, Real]:
    """Each coefficient over one denominator, its numerator multiplied out."""
    out: dict[Blade, Real] = {}
    blade: Blade
    coefficient: Real
    for blade, coefficient in coefficients.items():
        numerator: sympy.Expr
        denominator: sympy.Expr
        numerator, denominator = sympy.fraction(
            sympy.together(sympy.sympify(coefficient))
        )
        expanded: sympy.Expr = sympy.expand(numerator) / denominator
        if expanded != 0:
            out[blade] = expanded
    return out


def _require_equal(
    first: MultiVectorBase | Real,
    other: MultiVectorBase | Real,
) -> None:
    """Raise ``ValueError`` unless ``first`` and ``other`` are equal, blade by
    blade."""
    left: Mapping[Blade, Real] = _value_dict(first)
    right: Mapping[Blade, Real] = _value_dict(other)
    blade: Blade
    for blade in {*left, *right}:
        difference: sympy.Expr = sympy.sympify(left.get(blade, 0)) - sympy.sympify(
            right.get(blade, 0)
        )
        if sympy.simplify(difference) != 0 and (
            sympy.simplify(sympy.factor(sympy.together(difference))) != 0
        ):
            raise ValueError(
                f"not equal at blade {blade}: {left.get(blade, 0)} "
                f"and {right.get(blade, 0)}"
            )


#: A side that multiplies out to more terms than this shows no term-by-term step.
_MOST_TERMS: int = 24


def _uncombined_terms(expression: sympy.Expr) -> list[sympy.Expr]:
    """``expression`` multiplied out with like terms left apart, as by hand: each
    factor's terms times each other's, in order.

    >>> a: sympy.Symbol
    >>> b: sympy.Symbol
    >>> a, b = sympy.symbols("a b")
    >>> _uncombined_terms((a + b) * (a - b))
    [a**2, -a*b, a*b, -b**2]
    """
    match expression:
        case sympy.Add():
            return [
                term for part in expression.args for term in _uncombined_terms(part)
            ]
        case sympy.Mul():
            terms: list[sympy.Expr] = [sympy.S.One]
            factor: sympy.Expr
            for factor in expression.args:
                parts: list[sympy.Expr] = _uncombined_terms(factor)
                terms = [left * right for left in terms for right in parts]
                if len(terms) > _MOST_TERMS:
                    return terms
            return terms
        case sympy.Pow(base=sympy.Add() as base, exp=sympy.Integer() as power) if (
            power > 1
        ):
            return _uncombined_terms(sympy.Mul(*[base] * int(power), evaluate=False))
        case _:
            return [expression]


def _self_cancelling_labels(
    terms: Sequence[sympy.Expr],
    start: int,
) -> list[int | None]:
    """A number for each pair of terms that sum to zero, the same on both, counting
    from ``start``; ``None`` for a term that stays.

    >>> a: sympy.Symbol
    >>> b: sympy.Symbol
    >>> a, b = sympy.symbols("a b")
    >>> _self_cancelling_labels([a, b, -a], start=1)
    [1, None, 1]
    """
    labels: list[int | None] = [None] * len(terms)
    next_label: int = start
    position: int
    term: sympy.Expr
    for position, term in enumerate(terms):
        partner: int | None = next(
            (
                index
                for index in range(position + 1, len(terms))
                if labels[index] is None and terms[index] == -term
            ),
            None,
        )
        if labels[position] is None and partner is not None:
            labels[position] = labels[partner] = next_label
            next_label += 1
    return labels


def _cancelling_side(coefficients: Mapping[Blade, Real]) -> Side | None:
    """The value multiplied out term by term, each cancelling pair under braces
    with one number; ``None`` when nothing cancels or it is too long to read."""
    side: Side = []
    next_label: int = 1
    blade: Blade
    coefficient: Real
    for blade, coefficient in coefficients.items():
        numerator: sympy.Expr
        denominator: sympy.Expr
        numerator, denominator = sympy.fraction(sympy.sympify(coefficient))
        terms: list[sympy.Expr] = _uncombined_terms(numerator)
        if len(terms) > _MOST_TERMS:
            return None
        labels: list[int | None] = _self_cancelling_labels(terms, start=next_label)
        next_label += len({label for label in labels if label is not None})
        part: list[str] = _marked_tokens(terms, labels)
        if denominator != 1:
            # a fraction's numerator cannot break across lines
            if latex_visible_length(" ".join(part)) > LATEX_LINE_WIDTH:
                return None
            part = [
                rf"\frac{{{' '.join(part)}}}{{{sympy.latex(denominator)}}}",
            ]
        wrapped: bool = blade != () and denominator == 1 and len(part) > 1
        side.append(
            (
                ("+ " if side and (wrapped or not part[0].startswith("- ")) else "")
                + ("(" if wrapped else ""),
                part,
                (")" if wrapped else "")
                + ("" if blade == () else " " + blade_latex(blade)),
            ),
        )
    if next_label == 1:
        return None
    return side


def _matched_sides(
    first: Mapping[Blade, Real],
    other: Mapping[Blade, Real],
) -> list[Side]:
    """Both sides of a law multiplied out term by term, a term of one side under
    braces with the same number as its partner on the other."""
    blades: list[Blade] = sorted({*first, *other}, key=lambda b: (len(b), b))
    terms: list[list[list[sympy.Expr]]] = [
        [_uncombined_terms(sympy.sympify(side.get(blade, 0))) for blade in blades]
        for side in (first, other)
    ]
    labels: list[list[list[int | None]]] = [[], []]
    offset: int = 0
    left_terms: list[sympy.Expr]
    right_terms: list[sympy.Expr]
    for left_terms, right_terms in zip(*terms, strict=True):
        left_labels: list[int | None]
        right_labels: list[int | None]
        left_labels, right_labels = _pair_labels(left_terms, right_terms)
        position: int
        found: list[int | None]
        for position, found in enumerate((left_labels, right_labels)):
            labels[position].append(
                [None if label is None else label + offset for label in found]
            )
        offset += sum(label is not None for label in left_labels)
    sides: list[Side] = []
    for side_terms, side_labels in zip(terms, labels, strict=True):
        made: Side = []
        blade: Blade
        part_terms: list[sympy.Expr]
        part_labels: list[int | None]
        for blade, part_terms, part_labels in zip(
            blades,
            side_terms,
            side_labels,
            strict=True,
        ):
            part: list[str] = _marked_tokens(part_terms, part_labels)
            made.append(
                (
                    ("+ " if made and (blade != () or part[0][:2] != "- ") else "")
                    + ("" if blade == () else "("),
                    part,
                    "" if blade == () else ") " + blade_latex(blade),
                ),
            )
        sides.append(made)
    return sides


#: A first step longer than this takes rows of its own, above the first ``=``.
_LONGEST_NAME: int = LATEX_LINE_WIDTH // 3


#: A step of a chain longer than this is left out when a shorter form of the same
#: value is there to show: nobody reads a page of unsimplified algebra.
_LONGEST_STEP: int = 4 * LATEX_LINE_WIDTH


def _fits(text: str) -> bool:
    """Whether a step can be printed: short enough to read, with no fraction
    whose numerator or denominator, which cannot break, is wider than a line."""
    # the arguments of each \frac, braces nested up to three deep
    part: str = r"\{((?:[^{}]|\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\})*)\}"
    return latex_visible_length(text) <= _LONGEST_STEP and all(
        latex_visible_length(argument) <= LATEX_LINE_WIDTH
        for fraction in re.findall(r"\\frac" + part + part, text)
        for argument in fraction
    )


def _chain_block(sides: Sequence[Side]) -> str:
    r"""The sides of a chain set out to be read: on one line when they fit, else as
    one flat ``aligned`` block.

    In the block every ``=`` is in one column, on the first row of the side it
    starts. A side's later rows start to the right of that column, a new row at
    each blade and a blade's own later rows indented again (``_side_rows``). When
    some side has several rows, the sides stand further apart than the rows of one
    side. A short first side, usually a name, stays left of the first ``=``.

    The block is flat on purpose: TeX and MathJax centre a nested ``aligned`` on
    the line it sits in, which puts the ``=`` beside the middle row of a side and
    leaves a reader unable to tell which rows belong to which side. The rules are
    the usual ones for a displayed equation: break before a ``+`` or ``-``, and
    start a continuation to the right of the relation (Knuth, *The TeXbook*,
    chapter 19; the *User's Guide for the amsmath Package*, "Displayed equations",
    https://www.math.uni-bielefeld.de/~rost/amslatex/doc/amsldoc.pdf; Downes,
    "Breaking equations", *TUGboat* 18(3),
    https://tug.org/TUGboat/tb18-3/tb56down.pdf). It uses only what MathJax 3
    and LaTeX both have (https://docs.mathjax.org/en/v3.2/input/tex/extensions/ams.html).
    More: ``tasks/reference/equality-chain-layout.md``.

    >>> _chain_block([[("", ["x"], "")], [("", ["a + b"], "")]])
    'x = a + b'
    """
    if not sides:
        return ""
    one_line: str = " = ".join(_side_text(side) for side in sides)
    if latex_visible_length(one_line) <= LATEX_LINE_WIDTH:
        return one_line
    blocks: list[list[str]] = [_side_rows(side, LATEX_LINE_WIDTH) for side in sides]

    def placed(rows: Sequence[str], lead: str) -> str:
        """A side's rows, the first after ``lead``, the rest under it."""
        return " \\\\ ".join(
            [lead + rows[0], *("&\\phantom{{}={}} " + row for row in rows[1:])],
        )

    head: str
    rest: list[list[str]]
    if (
        len(blocks) > 1
        and len(blocks[0]) == 1
        and latex_visible_length(blocks[0][0]) <= _LONGEST_NAME
    ):
        head = placed(blocks[1], blocks[0][0] + " &= ")
        rest = blocks[2:]
    else:
        head = placed(blocks[0], "&\\phantom{{}={}} ")
        rest = blocks[1:]
    # more room between two sides than between the rows of one
    between: str = (
        " \\\\[1.5ex] " if any(len(rows) > 1 for rows in blocks) else " \\\\ "
    )
    return (
        "\\begin{aligned}"
        + between.join([head, *(placed(rows, "&= ") for rows in rest)])
        + "\\end{aligned}"
    )


def equality_chain_latex(
    *steps: str | MultiVectorBase | Real,
    match_terms: bool = False,
) -> str:
    r"""The LaTeX of a chain of equalities, ``a = b = c``, as a written proof has it.

    A step is a LaTeX string (a name for a side, or a step written by hand) or a
    value. Every value is checked equal to the first one; strings are not checked. A
    value is shown as it was built and, where that differs, multiplied out: the first
    value leads from its own form to the expanded one, a later value from the expanded
    form to its own. Where terms cancel, a middle step writes them all out, each
    cancelling pair under braces with the same number, so a reader can cross them off.
    A step that repeats the one before it is left out, and so is the last value's own
    form when it prints like the first value's.

    Args:
        *steps: at least two, in reading order. When the first and the last value
            print alike, one end at least must be a name: a chain that reads
            ``X = X`` does not say what was compared.
        match_terms: for a law, such as distributivity, of exactly two values: write
            both out term by term, each term numbered like its partner.

    Returns:
        str: one line when it is short, else one ``aligned`` block, laid out by
        ``_chain_block``: every ``=`` in one column at the first row of its side,
        and a long side with a row for each blade.

    Raises:
        ValueError: fewer than two steps; two values that are not equal; or two
            ends that print alike with a name on neither.

    Example:
        >>> from gacalc.g2 import G
        >>> a: sympy.Symbol
        >>> b: sympy.Symbol
        >>> a, b = sympy.symbols("a b")
        >>> equality_chain_latex("x", G.from_real(a * (a + b)), "y")
        'x = a \\left(a + b\\right) = a^{2} + a b = y'
        >>> equality_chain_latex(G.from_real(a * (a + b)), G.from_real(a * a + a * b))
        'a \\left(a + b\\right) = a^{2} + a b'
    """
    if len(steps) < 2:
        raise ValueError("an equality needs two sides")
    first: MultiVectorBase | Real | None = None
    first_text: str | None = None
    ends_alike: bool = False
    shown: list[Side] = []
    step: str | MultiVectorBase | Real
    for step in steps:
        if isinstance(step, str):
            shown.append([("", [step], "")])
            continue
        built: Side = _dict_side(_value_dict(step))
        expanded: Side = _dict_side(_expanded_dict(_value_dict(step)))
        if not _fits(_side_text(built)):
            built = _dict_side(
                {
                    blade: sympy.simplify(sympy.sympify(coefficient))
                    for blade, coefficient in _value_dict(step).items()
                }
            )
        if not _fits(_side_text(expanded)):
            expanded = built
        by_terms: Side | None = _cancelling_side(_value_dict(step))
        # a value too wide to print is still checked, and its name stands for it
        printable: bool = _fits(_side_text(built))
        middle: list[Side] = [] if by_terms is None else [by_terms]
        if first is None:
            first = step
            if printable:
                shown.extend([built, *middle, expanded])
                first_text = _side_text(built)
        else:
            _require_equal(first, step)
            ends_alike = printable and _side_text(built) == first_text
            if printable:
                shown.extend(
                    [expanded, *reversed(middle), *([] if ends_alike else [built])],
                )
    if (
        ends_alike
        and not match_terms
        and not isinstance(steps[0], str)
        and not isinstance(steps[-1], str)
    ):
        raise ValueError(
            "both ends print alike, so the chain would read X = X: "
            "name a side, as in show_equal('the turned vector', left, right)"
        )
    chain: list[Side] = [
        side
        for index, side in enumerate(shown)
        if not index or _side_text(side) != _side_text(shown[index - 1])
    ]
    if match_terms:
        values: list[MultiVectorBase | Real] = [
            step for step in steps if not isinstance(step, str)
        ]
        if len(values) != 2:
            raise ValueError("matching terms needs exactly two values")
        chain = [
            *([("", [step], "")] for step in steps[:1] if isinstance(step, str)),
            *_matched_sides(_value_dict(values[0]), _value_dict(values[1])),
            *([("", [step], "")] for step in steps[-1:] if isinstance(step, str)),
        ]
    # both sides print alike: still write the equality, not one bare side
    if len(chain) == 1:
        chain = [chain[0], chain[0]]
    return _chain_block(chain)


def show_equal(
    *steps: str | MultiVectorBase | Real,
    match_terms: bool = False,
) -> None:
    """Display (in a notebook) ``a = b = …``, checking that the values are equal.

    See ``equality_chain_latex``.

    Args:
        *steps: LaTeX strings and values, in reading order.
        match_terms: number each term like its partner on the other side. Each
            side is then displayed on its own, since two sides written out term by
            term are taller than a printed page.
    """
    if not match_terms:
        display(Math(equality_chain_latex(*steps)))
        return
    names: list[str] = [step for step in steps if isinstance(step, str)]
    values: list[MultiVectorBase | Real] = [
        step for step in steps if not isinstance(step, str)
    ]
    # equality_chain_latex checks the values and numbers the pairs
    equality_chain_latex(*values, match_terms=True)
    position: int
    side: Side
    for position, side in enumerate(
        _matched_sides(_value_dict(values[0]), _value_dict(values[1])),
    ):
        display(
            Math(
                _chain_block(
                    [
                        [("", [names[position] if position < len(names) else ""], "")],
                        side,
                    ],
                ),
            ),
        )


def show_difference(
    left: MultiVectorBase | Real,
    right: MultiVectorBase | Real,
) -> None:
    """Display (in a notebook) ``left − right`` cancelling term by term.

    For a check whose two sides the notebook has just shown: one line per blade
    (a single line for numbers) from ``cancellation_latex``, where matching terms
    carry the same number under an ``\\underbrace``, so the reader watches the
    terms disappear instead of being handed a bare ``0``.

    Args:
        left: the left side, already computed.
        right: the right side.
    """
    display(Markdown("Terms with the same number cancel:"))
    text: str
    for text in cancellation_latex(left, right):
        display(Math(text))


def show_cancellation(
    left: MultiVectorBase | Real,
    right: MultiVectorBase | Real,
    left_name: str,
    right_name: str,
) -> None:
    """Display (in a notebook) both sides of an identity, then their difference
    cancelling term by term.

    Shows ``left`` and ``right`` expanded, then one line per blade from
    ``cancellation_latex``, where matching terms carry the same number under an
    ``\\underbrace``, so the reader watches the terms disappear instead of being
    handed a bare ``0``. Either side may be a multivector or a number.

    Args:
        left: the left side, already computed.
        right: the right side, already computed.
        left_name: LaTeX for how the left side was built, e.g. ``a * (b + c)``.
        right_name: LaTeX for the right side.
    """

    def _side_latex(value: MultiVectorBase | Real) -> str:
        """``value`` as LaTeX without delimiters: a multivector through ``_latex``, a
        number with each numerator expanded."""
        match value:
            case MultiVectorBase():
                return _math_body(_latex(value))
            case _:
                numerator: sympy.Expr
                denominator: sympy.Expr
                numerator, denominator = sympy.fraction(
                    sympy.together(sympy.sympify(value))
                )
                return sympy.latex(sympy.expand(numerator) / denominator)

    display(Markdown("**The left side**"))
    display(Math(f"{left_name} = " + _side_latex(left)))
    display(Markdown("**The right side**"))
    display(Math(f"{right_name} = " + _side_latex(right)))
    display(
        Markdown(
            "**Their difference, blade by blade.** Terms with the same number cancel:"
        )
    )
    text: str
    for text in cancellation_latex(left, right):
        display(Math(text))
