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


from __future__ import annotations

import abc
import dataclasses
import functools
import itertools
import math
import os
import re
import sys
import types
import typing
from collections.abc import Callable, Generator, Mapping, Sequence
from itertools import chain, combinations
from typing import TypeIs

import sympy

from gacalc.functions import (
    ComposableFunction,
    InvertibleFunction,
    Linearity,
    function_label,
)

# A multivector coefficient: a plain Python number or a sympy expression
# (symbolic mode).  Concrete `int | float | sympy.Expr` rather than the
# `numbers.Real` ABC -- ty turns `numbers.Real` arithmetic into `_ComplexLike`
# and then rejects `+`/`/`/`**` on it, which broke the generated versor sandwich.
Real = int | float | sympy.Expr
#: A basis blade: a tuple of basis-vector indices, e.g. ``(1, 2)`` ≙ e₁ * e₂ (``()`` is
#: the scalar blade).  The key type of the blade-dict interchange mapping.
Blade = tuple[int, ...]

#: A substitution handed to :meth:`MultiVectorBase.symbolically_equal` -- the relations
# sympy
#: cannot discover on its own (``{s**2: 1 - c**2}``), applied to each blade's difference
# before
#: ``simplify``. Typed to match ``sympy.Expr.subs``'s mapping overload.
SymbolicSubstitution = Mapping[sympy.Basic | complex, sympy.Expr | complex]
MultiVectorFn = Callable[["MultiVectorBase"], "MultiVectorBase"]

#: The code objects of every validation guard (``require_vector``, ``require_frame``,
#: …), so :func:`describe_caller` can step past guards that call other guards.
_GUARD_CODES: set[types.CodeType] = set()


def validation_guard[F: types.FunctionType](guard: F) -> F:
    """Mark ``guard`` as a validation guard, so error messages name its caller.

    A guard checks its arguments and raises ``ValueError`` naming the function that
    called it (via :func:`describe_caller`).  A guard may call another guard
    (``require_frame`` calls ``require_vectors``, which calls ``require_vector``);
    marking each one lets the innermost skip all of them and still name the real
    caller.

    Args:
        guard: the guard function (decorate it before any ``@staticmethod``).

    Returns:
        F: ``guard`` itself, unchanged.
    """
    _GUARD_CODES.add(guard.__code__)
    return guard


def describe_caller() -> str:
    """Name the function that called the current validation guard, and where.

    Called from inside a guard, while raising: walks up the Python stack past every
    frame belonging to a :func:`validation_guard` and describes the first frame that
    does not, as its qualified name and call site, e.g.
    ``"make_orthogonal_frame (frame.py:226)"``.  ``sys._getframe`` is a pointer walk
    (no source is read), and a guard calls this only when it is about to raise, so a
    check that passes costs nothing extra.

    Returns:
        str: ``"<qualified name> (<file name>:<line>)"`` for the guard's caller.
    """
    frame: types.FrameType | None = sys._getframe(1)
    while frame is not None and frame.f_code in _GUARD_CODES:
        frame = frame.f_back
    if frame is None:
        return "<unknown caller>"
    return (
        f"{frame.f_code.co_qualname} "
        f"({os.path.basename(frame.f_code.co_filename)}:{frame.f_lineno})"
    )


#: Type variable for the operand of a versor sandwich -- the result has the
#: operand's own type (see ``MultiVectorBase.sandwich``).
_OperandT = typing.TypeVar("_OperandT", bound="MultiVectorBase")


#: Session-wide blade *display* symbols (blade tuple -> LaTeX string), consulted
#: by ``blade_latex``/``blade_dict_latex`` when no explicit ``symbols`` argument
#: is passed.  Empty by default (standard e-notation).  A module global on
#: purpose: Jupyter invokes ``_repr_latex_()`` with **no arguments**, so plain
#: cell-output rendering can only honor a customization through state the method
#: can reach -- set it once in a notebook setup cell via ``set_blade_symbols``.
#: One map per kernel/process, applying to every algebra at once.  Display only:
#: the blade-tuple interchange format and ``__repr__`` never change.
_blade_display_symbols: dict[Blade, str] = {}


def set_blade_symbols(symbols: Mapping[Blade, str]) -> None:
    r"""Set the session-wide blade **display** symbols -- LaTeX rendering only.

    Meant for a notebook setup cell: every later LaTeX display (a value evaluated
    in a cell, ``show_mult``, plot labels) renders a mapped blade under its custom
    name -- e.g. the calc-3 unit vectors, often paired with the plain-Python
    input aliases ``i, j, k = e_1, e_2, e_3`` (which need no library support).

    Pass ``{}`` to reset.  Keys are canonical blade tuples (strictly increasing
    indices, validated); values are LaTeX.  Rename-only -- a symbol cannot carry
    a sign or reorder indices, and the stored value is untouched (tests pin the
    behavior via the pure ``symbols`` parameter of :func:`blade_dict_latex`,
    which bypasses this session map).

    Args:
        symbols: a canonical blade-tuple -> LaTeX-string map; ``{}`` resets to the
            default e-notation.

    Raises:
        ValueError: on a non-canonical blade key.

    Example:
        >>> from gacalc.gn import e_1, e_2
        >>> set_blade_symbols({(1,): r"\mathbf{i}", (2,): r"\mathbf{j}"})
        >>> (2 * e_1 + 3 * e_2)._repr_latex_()
        '$2\\mathbf{i} +  3\\mathbf{j}$'
        >>> set_blade_symbols({})  # reset to the default e-notation
        >>> (2 * e_1 + 3 * e_2)._repr_latex_()
        '$2\\vec{\\mathbf{e}}_{1} +  3\\vec{\\mathbf{e}}_{2}$'
    """
    _require_canonical_blades(symbols)
    _blade_display_symbols.clear()
    _blade_display_symbols.update(symbols)


def set_basis_names(*names: str) -> None:
    r"""Name the basis vectors for display: ``e_1`` is ``names[0]``, ``e_2`` is
    ``names[1]``, and so on.

    A higher blade of named vectors prints as their product. This replaces the whole
    map set by :func:`set_blade_symbols`, and like it changes LaTeX only; with no
    names it resets to the e-notation. A value stores no names, so one made earlier
    prints under the current ones, while a function keeps the label it was made with.

    Args:
        names: one plain name per basis vector, in order: letters, digits and spaces.

    Raises:
        ValueError: on a name holding anything else.

    Example:
        >>> from gacalc.gn import e_1, e_2
        >>> set_basis_names("time", "distance")
        >>> (2 * e_1 + 3 * e_2)._repr_latex_()
        '$2\\mathrm{time} +  3\\mathrm{distance}$'
        >>> (5 * e_1 * e_2)._repr_latex_()
        '$5\\mathrm{time} * \\mathrm{distance}$'
        >>> set_basis_names()  # reset to the default e-notation
    """
    name: str
    for name in names:
        # one or more ASCII letters, digits and spaces, e.g. "wind speed"
        if not re.fullmatch(r"[A-Za-z0-9 ]+", name):
            raise ValueError(f"not a plain basis name: {name!r}")
    latex: list[str] = [r"\mathrm{" + name.replace(" ", r"\ ") + "}" for name in names]
    symbols: dict[Blade, str] = {}
    grade: int
    for grade in range(1, len(names) + 1):
        blade: Blade
        for blade in combinations(range(1, len(names) + 1), grade):
            symbols[blade] = " * ".join(latex[index - 1] for index in blade)
    set_blade_symbols(symbols)


def basis_label(index: int, default: str) -> str:
    r"""The LaTeX of basis vector ``index``'s name, or ``default`` when it has none.

    Example:
        >>> basis_label(index=1, default="x")
        'x'
        >>> set_basis_names("time")
        >>> basis_label(index=1, default="x")
        '\\mathrm{time}'
        >>> set_basis_names()
    """
    return _blade_display_symbols.get((index,), default)


def with_basis_names(latex: str) -> str:
    r"""``latex`` with each basis blade written in e-notation replaced by its current
    display symbol; a blade with none is left as written.

    For a label typed by hand, such as a figure's.

    Example:
        >>> set_basis_names("time", "distance")
        >>> with_basis_names(r"$x * \vec{\mathbf{e}}_1$")
        '$x * \\mathrm{time}$'
        >>> with_basis_names(r"\mathbf{e}_{12}")
        '\\mathrm{time} * \\mathrm{distance}'
        >>> set_basis_names()
        >>> with_basis_names(r"$\vec{\mathbf{e}}_1$")
        '$\\vec{\\mathbf{e}}_1$'
    """

    def named(match: re.Match[str]) -> str:
        indices: str = match[1] or match[2]
        blade: Blade = tuple(int(digit) for digit in indices)
        return _blade_display_symbols.get(blade, match[0])

    # "\vec{\mathbf{e}}_1" or "\mathbf{e}_{12}": the indices are group 1 when
    # braced, group 2 when a single bare digit; the "\vec{...}" wrapper is optional.
    return re.sub(
        r"(?:\\vec\{)?\\mathbf\{e\}\}?_(?:\{([0-9]+)\}|([0-9]))",
        named,
        latex,
    )


def blade_latex(blade: Blade, symbols: Mapping[Blade, str] | None = None) -> str:
    r"""Render one basis blade as LaTeX: its custom symbol when ``blade`` has one,
    else ``\vec{\mathbf{e}}_{b}`` for a vector, one bold ``\mathbf{e}`` with the indices
    joined for a higher blade (``\mathbf{e}_{12}``: not a vector, so no arrow, and not
    written as a product), and ``1`` for the scalar blade ``()``.

    Args:
        blade: the basis blade to render (a canonical index tuple).
        symbols: a blade -> LaTeX-string map; ``None`` (the default) consults the
            session-wide map set by :func:`set_blade_symbols`.

    Returns:
        str: the LaTeX for the blade.

    Example:
        >>> blade_latex((1,), symbols={(1,): r"\mathbf{i}"})
        '\\mathbf{i}'
        >>> blade_latex((1,), symbols={})       # default e-notation
        '\\vec{\\mathbf{e}}_{1}'
        >>> blade_latex((1, 2), symbols={})
        '\\mathbf{e}_{12}'
        >>> blade_latex((), symbols={})
        '1'
    """
    if symbols is None:
        symbols = _blade_display_symbols
    custom: str | None = symbols.get(blade)
    if custom is not None:
        return custom
    match len(blade):
        case 0:
            return "1"
        case 1:
            return r"\vec{\mathbf{e}}_{" + str(blade[0]) + "}"
        case _:
            # Commas keep the indices apart once one has two digits: e_{1,10}.
            separator: str = "" if max(blade) < 10 else ","
            return r"\mathbf{e}_{" + separator.join(str(b) for b in blade) + "}"


#: How many visible characters a displayed line of math holds before it is broken
#: (about the book's text width at the PDF's math size). A rendered value, a
#: cancellation line, and so on, longer than this are broken between whole terms.
LATEX_LINE_WIDTH: int = 60


_LATEX_MARKUP: frozenset[str] = frozenset(
    {
        "vec",
        "hat",
        "tilde",
        "bar",
        "mathbf",
        "mathrm",
        "mathit",
        "boldsymbol",
        "text",
        "frac",
        "sqrt",
        "underbrace",
        "overbrace",
        "left",
        "right",
        "displaystyle",
    }
)
"""LaTeX commands that style their argument but print no glyph of their own."""

_LATEX_OPERATOR_NAMES: frozenset[str] = frozenset(
    {"sin", "cos", "tan", "cot", "sec", "csc", "arcsin", "arccos", "arctan"}
    | {"sinh", "cosh", "tanh", "log", "ln", "exp", "det"}
)
"""LaTeX commands that print their own name, upright (``\\cos`` prints "cos")."""


def _command_glyphs(name: str | None) -> str:
    r"""Stand-in characters, as many as the command ``\name`` prints glyphs.

    ``None`` (a ``\begin{...}`` or ``\end{...}``) and markup print nothing.

    Example:
        >>> [_command_glyphs(name) for name in ("vec", "cos", "quad", "theta", None)]
        ['', 'cos', 'xx', 'x', '']
    """
    match name:
        case None:
            return ""
        case "quad":
            return "xx"
        case _ if name in _LATEX_MARKUP:
            return ""
        case _ if name in _LATEX_OPERATOR_NAMES:
            return name
        case _:
            return "x"


def _brace_group(latex: str, start: int) -> tuple[str, int]:
    r"""The ``{...}`` group opening at ``latex[start]``: its contents, and the index
    just past its closing brace.

    Example:
        >>> _brace_group(r"\frac{a_{1}}{2}", 5)
        ('a_{1}', 12)
    """
    depth: int = 0
    index: int
    character: str
    for index, character in enumerate(latex[start:], start):
        match character:
            case "{":
                depth += 1
            case "}":
                depth -= 1
                if depth == 0:
                    return latex[start + 1 : index], index + 1
            case _:
                pass  # any other character leaves the depth as it is
    raise ValueError(f"unbalanced braces in {latex!r}")


def latex_visible_length(latex: str) -> int:
    r"""Roughly how many characters ``latex`` shows when typeset.

    Markup commands (``\vec``, ``\mathbf``, ``\underbrace``, ``\left`` …, see
    ``_LATEX_MARKUP``), ``\begin{...}`` / ``\end{...}``, braces, sub- and
    superscript marks and spaces are not counted. An operator name (``\cos``) counts
    its letters, ``\quad`` two, any other command (``\theta``, ``\wedge``) one,
    and every other character one. A ``\frac`` counts as the wider of its numerator
    and denominator, since they stack.

    Example:
        >>> latex_visible_length(r"2\vec{\mathbf{e}}_{1}")
        3
        >>> latex_visible_length(r"a_{1} b_{2} - a_{2} b_{1}")
        9
        >>> latex_visible_length(r"- \frac{a_{1} a_{2} b_{3}}{|B|^{2}}")
        7
        >>> latex_visible_length(r"\cos{\left(\theta \right)}")
        6
    """
    start: int = latex.find("\\frac{")
    if start < 0:
        # Inner pattern: a "\begin{...}" or "\end{...}" (group 1 empty, so it is
        # dropped) or any other "\name" command (group 1 the name), replaced by the
        # glyphs it draws. Outer pattern: what draws nothing is deleted: braces,
        # "_", "^", "&", whitespace and the spacing commands "\,", "\;", "\:",
        # "\!", "\\" and "\ ".
        return len(
            re.sub(
                r"[{}_^&\s]|\\[,;:!\\ ]",
                "",
                re.sub(
                    r"\\(?:begin|end)\{[^}]*\}|\\([A-Za-z]+)",
                    lambda command: _command_glyphs(command.group(1)),
                    latex,
                ),
            )
        )
    numerator: str
    after_numerator: int
    numerator, after_numerator = _brace_group(latex, start + len("\\frac"))
    denominator: str
    end: int
    denominator, end = _brace_group(latex, after_numerator)
    return (
        latex_visible_length(latex[:start])
        + max(latex_visible_length(numerator), latex_visible_length(denominator))
        + latex_visible_length(latex[end:])
    )


def latex_rows(tokens: Sequence[str], width: int) -> list[str]:
    r"""``tokens`` (pieces of one sum, in order) grouped into rows no wider than
    ``width`` visible characters.

    A row takes whole tokens only, so a token wider than ``width`` gets a row of
    its own. The tokens are joined with a space.

    Example:
        >>> latex_rows(["a", "+ b", "+ c", "- d"], width=4)
        ['a + b', '+ c - d']
        >>> latex_rows(["a + b"], width=1)
        ['a + b']
    """
    rows: list[list[str]] = []
    length: int = 0
    token: str
    for token in tokens:
        size: int = latex_visible_length(token)
        if rows and length + size <= width:
            rows[-1].append(token)
            length += size
        else:
            rows.append([token])
            length = size
    return [" ".join(row) for row in rows]


def latex_broken(tokens: Sequence[str], width: int = LATEX_LINE_WIDTH) -> str:
    r"""``tokens`` joined on one line when they fit in ``width`` visible
    characters, else as an ``aligned`` block of rows (``latex_rows``), each row
    after the first indented.

    Example:
        >>> latex_broken(["a", "+ b"])
        'a + b'
        >>> latex_broken(["a", "+ b", "+ c"], width=3)
        '\\begin{aligned}&a + b \\\\ &\\quad + c\\end{aligned}'
    """
    rows: list[str] = latex_rows(tokens, width)
    if len(rows) == 1:
        return rows[0]
    return "\\begin{aligned}&" + " \\\\ &\\quad ".join(rows) + "\\end{aligned}"


def term_tokens(term: sympy.Expr, first: bool, width: int) -> list[str]:
    r"""One term of a sum as tokens for :func:`latex_rows`: the signed term
    (:func:`signed_term_latex`), or, when that is wider than ``width`` and the term
    is a fraction whose numerator is a sum, ``\frac{1}{D} * (`` and the numerator's
    terms, so the long numerator can break across rows.

    Example:
        >>> a: sympy.Symbol
        >>> b: sympy.Symbol
        >>> c: sympy.Symbol
        >>> a, b, c = sympy.symbols("a b c")
        >>> term_tokens((a + b) / c, first=True, width=80)
        ['\\frac{a + b}{c}']
        >>> term_tokens((a + b) / c, first=False, width=2)
        ['+ \\frac{1}{c} * (a', '+ b)']
    """
    whole: str = signed_term_latex(term, first)
    if latex_visible_length(whole) <= width:
        return [whole]
    numerator: sympy.Expr
    denominator: sympy.Expr
    numerator, denominator = sympy.fraction(sympy.together(term))
    numerator = sympy.expand(numerator)
    if denominator == 1 or not numerator.is_Add:
        return [whole]
    negative: bool = numerator.could_extract_minus_sign()
    if negative:
        numerator = sympy.expand(-numerator)
    pieces: list[str] = [
        signed_term_latex(piece, first=position == 0)
        for position, piece in enumerate(numerator.as_ordered_terms())
    ]
    sign: str = "- " if negative else ("" if first else "+ ")
    pieces[0] = sign + "\\frac{1}{" + sympy.latex(denominator) + "} * (" + pieces[0]
    pieces[-1] = pieces[-1] + ")"
    return pieces


def signed_term_latex(term: sympy.Expr, first: bool) -> str:
    r"""One term of a sum as LaTeX with its sign in front (``+ x``, ``- x``); the
    first term of a sum shows only a minus.

    Example:
        >>> a: sympy.Symbol
        >>> b: sympy.Symbol
        >>> a, b = sympy.symbols("a b")
        >>> signed_term_latex(-a * b, first=False), signed_term_latex(a, first=True)
        ('- a b', 'a')
    """
    negative: bool = term.could_extract_minus_sign()
    body: str = sympy.latex(-term if negative else term)
    return ("- " if negative else ("" if first else "+ ")) + body


#: One blade's term of a value, in pieces a row can break between: what opens it
#: (``+`` and a parenthesis, when it has them), its pieces, and what closes it (a
#: parenthesis and the blade).
TermGroup = tuple[str, list[str], str]


def blade_term_groups(
    d: Mapping[Blade, Real],
    symbols: Mapping[Blade, str] | None = None,
    width: int = LATEX_LINE_WIDTH,
) -> list[TermGroup]:
    r"""Each blade's term of ``d``, in grade order, as ``(opening, pieces, closing)``:
    the monomials of a sum coefficient are the pieces, the parentheses around them
    and the blade's name are the opening and the closing, so a caller can break a
    long value into rows between pieces and start a row at each blade.

    Args:
        d: the blade -> coefficient mapping.
        symbols: a blade -> LaTeX-string map, as for :func:`blade_dict_latex`.
        width: a term wider than this that is a fraction is itself cut into pieces
            (:func:`term_tokens`).

    Returns:
        list[TermGroup]: one group per blade; every term after the first opens
        with ``+``.

    Example:
        >>> a: sympy.Symbol
        >>> b: sympy.Symbol
        >>> c: sympy.Symbol
        >>> a, b, c = sympy.symbols("a b c")
        >>> ijk: dict[Blade, str] = {(1,): r"\mathbf{i}", (2,): r"\mathbf{j}"}
        >>> blade_term_groups({(1,): a + b, (2,): c}, symbols=ijk)
        [('(', ['a', '+ b'], ')\\mathbf{i}'), ('+ ', ['c'], '\\mathbf{j}')]
    """

    def group(index: int, blade: Blade) -> TermGroup:
        """One blade's term: each monomial of a sum coefficient, the sum
        parenthesized as a whole, with the blade after the last."""
        coefficient: Real = d[blade]
        name: str = "" if blade == tuple() else blade_latex(blade, symbols)
        joiner: str = "" if index == 0 else "+ "
        if not isinstance(coefficient, sympy.Expr):
            return (joiner, [sympy.latex(coefficient)], name)
        elif not coefficient.is_Add:
            return (joiner, term_tokens(coefficient, first=True, width=width), name)
        else:
            return (
                joiner + "(",
                [
                    token
                    for position, term in enumerate(coefficient.as_ordered_terms())
                    for token in term_tokens(term, first=position == 0, width=width)
                ],
                ")" + name,
            )

    return [
        group(index, blade)
        for index, blade in enumerate(sorted(d.keys(), key=lambda b: (len(b), b)))
    ]


def blade_dict_latex(
    d: Mapping[Blade, Real],
    symbols: Mapping[Blade, str] | None = None,
    width: int = LATEX_LINE_WIDTH,
) -> str:
    r"""Render a blade -> coefficient dict as a LaTeX string (the body of
    ``_repr_latex_``, factored out so callers can render a chosen *view*).

    Blades are grade-ordered (``(len, indices)``); a sum coefficient is
    parenthesized; an empty dict renders as ``0``.  ``_repr_latex_`` passes the
    *simplified* dict (display-simplify); ``nbdisplay.show_mult`` passes the
    *expanded* dict, so distribution is visible there without that simplify.

    Each blade renders via :func:`blade_latex`, so ``symbols`` (or, by default,
    the session map set by :func:`set_blade_symbols`) applies here too.

    Args:
        d: the blade -> coefficient mapping to render.
        symbols: a blade -> LaTeX-string map; ``None`` (the default) consults the
            session-wide map set by :func:`set_blade_symbols`.
        width: the visible characters one line holds (``LATEX_LINE_WIDTH`` by
            default). A longer value is broken between whole terms, the monomials
            of each coefficient and the blades, into an ``aligned`` block, so it
            fits a printed page.

    Returns:
        str: the LaTeX string (``$...$``; ``$0$`` for an empty dict).

    Example:
        >>> blade_dict_latex({(1,): 2}) == r"$2\vec{\mathbf{e}}_{1}$"
        True
        >>> ijk: dict[Blade, str] = {(1,): r"\mathbf{i}", (2,): r"\mathbf{j}"}
        >>> blade_dict_latex({(1,): 2}, symbols=ijk) == r"$2\mathbf{i}$"
        True
        >>> blade_dict_latex({(1, 2): 5}, symbols=ijk) == (
        ...     r"$5\mathbf{e}_{12}$"
        ... )
        True

        A value too long for one line is broken between terms:

        >>> a: sympy.Symbol
        >>> b: sympy.Symbol
        >>> c: sympy.Symbol
        >>> a, b, c = sympy.symbols("a b c")
        >>> print(blade_dict_latex({(1,): a + b, (2,): c}, symbols=ijk, width=8))
        $\begin{aligned}&(a + b)\mathbf{i} \\ &\quad + c\mathbf{j}\end{aligned}$
    """

    def add_parens_or_dont(x: Real) -> str:
        # Parenthesize a sum so its terms bind to the blade; render straight from
        # the sympy/number object (no fragile sympify(str(x)) round-trip).
        return (
            "(" + sympy.latex(x) + ")"
            if isinstance(x, sympy.Expr) and x.is_Add
            else sympy.latex(x)
        )

    ordered: list[Blade] = sorted(d.keys(), key=lambda b: (len(b), b))
    blades: list[str] = [
        add_parens_or_dont(d[blade]) + blade_latex(blade, symbols)
        if blade != tuple()
        else add_parens_or_dont(d[blade])
        for blade in ordered
    ]
    line: str = "0" if not d else " +  ".join(blades)
    if latex_visible_length(line) <= width:
        return "$" + line + "$"

    def tokens(group: TermGroup) -> list[str]:
        """A group's pieces, the opening on the first and the closing on the last."""
        opening: str
        pieces: list[str]
        closing: str
        opening, pieces, closing = group
        return (
            [opening + pieces[0] + closing]
            if len(pieces) == 1
            else [opening + pieces[0], *pieces[1:-1], pieces[-1] + closing]
        )

    return (
        "$"
        + latex_broken(
            [
                token
                for group in blade_term_groups(d, symbols, width)
                for token in tokens(group)
            ],
            width,
        )
        + "$"
    )


def pseudoscalar_squared_sign(r: int) -> int:
    """The sign (``+1`` / ``−1``) of a grade-``r`` blade's square in Euclidean 𝒢ₙ.

    A grade-``r`` blade ``A`` satisfies ``A² = (−1)^(r * (r−1)/2) * |A|²``; this is
    that sign factor — equivalently the reversion sign for grade ``r``, and the
    sign of the ``r``-dimensional unit pseudoscalar squared. Named so ``reverse`` /
    ``exp`` (and the generator's emitted ``reverse``) read as what they mean.

    Uses the closed form ``(−1)^(r * (r−1)/2)``, proven equal to actually squaring the
    ``r``-dimensional unit pseudoscalar. For a hand-counted proof (grades 1–5,
    move-by-move) see ``tasks/reference/pseudoscalar-square-sign.md``; the
    equivalence is gated permanently by ``tests/test_pseudoscalar_square_sign.py``.
    Cost falls only on the two *non-generated* runtime callers, ``Gn.reverse`` and
    ``exp`` — the generator bakes this value as a compile-time constant into each
    generated ``reverse``, so the specialized classes pay nothing.

    Args:
        r: the grade of the blade.

    Returns:
        int: the sign factor ``(−1)^(r * (r−1)/2)`` (``+1`` or ``−1``).

    Examples:
        Notice the sign matches squaring the basis blades by hand: a vector
        squares to ``+1``, the unit bivector ``e_1 * e_2`` to ``-1``:

        >>> from gacalc.gn import e_1, e_2
        >>> pseudoscalar_squared_sign(1) == ((1 * e_1) * (1 * e_1)).scalar_part()
        True
        >>> pseudoscalar_squared_sign(2) == ((e_1 * e_2) * (e_1 * e_2)).scalar_part()
        True

        >>> [pseudoscalar_squared_sign(r) for r in range(1, 6)]  # +, -, -, +, +
        [1, -1, -1, 1, 1]
    """
    # Proven equal to squaring the unit pseudoscalar the slow, obviously-correct way
    # — the SAME calculation, kept here as a comment so it reads as a proof for a
    # student.  Computing it that way needs a deferred ``from gacalc.gn import Gn``
    # (a graded type can't build the
    # grade-1 vectors the pseudoscalar is made of, so only the full algebra Gn can):
    #
    #     from gacalc.gn import Gn
    #     return int(Gn.unit_pseudoscalar_squared(r).scalar_part())
    #
    # The closed form drops that base→gn coupling and is O(1).  The reversion swap
    # count for a grade-r blade is the triangular number r * (r−1)/2 (see the proof).
    return (-1) ** ((r * (r - 1)) // 2)


def pseudoscalar_squared_is_positive(r: int) -> bool:
    """Whether a grade-``r`` blade squares to a *positive* scalar (``A² > 0``).

    ``pseudoscalar_squared_sign(r) == 1``.  ``exp`` uses it to reject the
    positive-square (vector) case, which has no Euclidean exponential.

    Args:
        r: the grade of the blade.

    Returns:
        bool: ``True`` iff a grade-``r`` blade squares to a positive scalar.

    Examples:
        A vector squares to a positive number (``e_1 * e_1 = 1``); a bivector
        squares to a negative one (``(e_1 * e_2) * (e_1 * e_2) = -1``):

        >>> pseudoscalar_squared_is_positive(1)
        True
        >>> pseudoscalar_squared_is_positive(2)
        False
        >>> [pseudoscalar_squared_is_positive(r) for r in range(1, 6)]
        [True, False, False, True, True]
    """
    return pseudoscalar_squared_sign(r) == 1


def has_float_coefficients(values: Sequence["MultiVectorBase"]) -> bool:
    """Whether any coefficient of ``values`` is inexact: a Python ``float`` or a
    sympy ``Float`` (what float arithmetic through sympy produces).

    The library's float tolerance is decided by this when a caller passes no
    ``float_close_to_zero``: float input is compared with a tolerance, exact and
    symbolic input exactly (``resolve_float_tolerance``).

    >>> from gacalc.g2 import e_1, e_2
    >>> has_float_coefficients([1 * e_1, 2 * e_2])
    False
    >>> has_float_coefficients([1 * e_1, 0.5 * e_2])
    True
    """
    return any(
        isinstance(coefficient, float | sympy.Float)
        for value in values
        for coefficient in value.to_blade_dict().values()
    )


def resolve_float_tolerance(
    float_close_to_zero: bool | None,
    values: Sequence["MultiVectorBase"],
) -> bool:
    """The tolerance a comparison uses: the caller's explicit ``True``/``False``, or,
    for ``None`` (the default everywhere), whether the compared values hold floats.

    >>> from gacalc.g2 import e_1
    >>> resolve_float_tolerance(None, [0.5 * e_1])
    True
    >>> resolve_float_tolerance(None, [1 * e_1])
    False
    >>> resolve_float_tolerance(False, [0.5 * e_1])
    False
    """
    return (
        float_close_to_zero
        if float_close_to_zero is not None
        else has_float_coefficients(values)
    )


#: How small, relative to the product of its operands' lengths, a float product may
#: be and still count as zero (``is_negligible_product``).
_PRODUCT_REL_TOL: float = 1e-5


def is_negligible_product(
    product: "MultiVectorBase",
    operands: Sequence["MultiVectorBase"],
) -> bool:
    """Whether a float ``product`` of vectors is zero beside its operands' lengths.

    The floating-point test behind :meth:`MultiVectorBase.is_orthogonal_to`,
    :meth:`MultiVectorBase.is_parallel_to` and
    :func:`gacalc.frame.are_linearly_independent`:
    ``|product| <= 1e-5 * |v_1| * … * |v_k|``.  For an inner product of two
    vectors that is ``|cos(θ)| <= 1e-5``, and for their outer product
    ``|sin(θ)| <= 1e-5``, so the answer depends on the angle and not on how
    long the vectors are.

    When an operand has length zero, or the lengths' product rounds to zero,
    the product is zero too and the answer is ``True``.

    >>> from gacalc.gn import e_1, e_2
    >>> a: MultiVectorBase = 1e-3 * e_1
    >>> is_negligible_product(a.inner_product(a), [a, a])
    False
    >>> b: MultiVectorBase = 1e6 * e_1 + 1e-3 * e_2
    >>> is_negligible_product(b.outer_product(1e6 * e_1), [b, 1e6 * e_1])
    True

    Args:
        product: the inner or outer product of ``operands``.
        operands: the vectors that were multiplied.

    Returns:
        ``True`` when the product's magnitude is at most ``1e-5`` of the
        product of the operands' magnitudes.
    """
    return float(product.magnitude()) <= _PRODUCT_REL_TOL * math.prod(
        float(v.magnitude()) for v in operands
    )


#: How small, relative to the scalar part, a float multivector's other coefficients
#: may be and still count as rounding residue (``_is_scalar_up_to_rounding``).
_SCALAR_RESIDUE_REL_TOL: float = 1e-9


def _is_scalar_up_to_rounding(value: "MultiVectorBase") -> bool:
    """Whether a float ``value`` is a scalar except for rounding residue.

    ``True`` when some coefficient is inexact (a Python ``float`` or a sympy
    ``Float``, which float arithmetic through sympy produces), the scalar part is
    nonzero, and every other coefficient is at most ``_SCALAR_RESIDUE_REL_TOL``
    times the scalar part in size.  Exact (integer, rational, symbolic) input is
    never accepted here: it must pass the exact :meth:`MultiVectorBase.is_scalar`.

    >>> from gacalc.g3 import Versor
    >>> residue: Versor = Versor(coeff_scalar=173.6, coeff_e_23=8.9e-16)
    >>> _is_scalar_up_to_rounding(residue)
    True
    >>> _is_scalar_up_to_rounding(Versor(coeff_scalar=1.0, coeff_e_12=0.5))
    False
    >>> _is_scalar_up_to_rounding(Versor(coeff_scalar=1, coeff_e_12=0))  # exact
    False
    >>> import sympy
    >>> mixed: Versor = Versor(coeff_scalar=2.0, coeff_e_12=sympy.Symbol("x"))
    >>> _is_scalar_up_to_rounding(mixed)
    False
    """
    coefficients: Mapping[Blade, Real] = value.to_blade_dict()
    if not has_float_coefficients([value]):
        return False
    try:
        scalar: float = abs(float(coefficients.get((), 0)))
        return scalar > 0 and all(
            abs(float(c)) <= _SCALAR_RESIDUE_REL_TOL * scalar
            for blade, c in coefficients.items()
            if blade != ()
        )
    except TypeError:
        # a symbolic coefficient beside the float ones: not a rounding question
        return False


class MultiVectorBase(abc.ABC):
    """Abstract base class for an element (multivector) of a geometric algebra.

    Concrete representations (Gn, and later G) implement a tiny interchange
    protocol -- ``from_blade_dict`` / ``to_blade_dict`` -- plus the core
    ``_geometric_product``.  The blade dict (``Mapping[Blade, Real]``) is **the
    canonical interchange representation**: every type converts through it, and
    all the shared arithmetic below routes through it.  Every
    representation-independent method here is written against that protocol,
    constructing results of the caller's own concrete type via ``type(self)``.
    This is the abstraction boundary: only methods that touch the raw
    representation are reimplemented per subclass.

    The blade-dict contract (pinned by tests/test_blade_dict.py):

    - **It is read-only**: a ``Mapping``, so a ``dict`` and a ``frozendict``
      both satisfy it.  ``Gn.to_blade_dict`` returns its stored
      ``frozendict``, which raises ``TypeError`` on a write; a caller that
      wants to edit one copies it with ``dict(...)``.  Code that builds a
      blade dict by writing into it types it ``dict[Blade, Real]``.
    - **Keys are canonical**: strictly increasing index tuples; ``()`` is
      the scalar blade.  ``from_blade_dict`` (every representation, via
      ``_require_canonical_blades``) raises ``ValueError`` on a
      non-canonical key (``(2, 1)``, duplicates) -- it is NOT read as a
      signed permutation.
    - **Readers omit exact-zero coefficients** and a missing blade reads as
      0 (``.get(blade, 0)``).  The eager/lazy split shows here: ``Gn``
      simplifies a hidden zero away; the lazy classes prune only a
      structural ``0``.
    - **A graded type's ``from_blade_dict`` holds ONLY its own blades** and
      raises ``ValueError`` on any other key, so a result carrying a new
      grade must be built via dispatching arithmetic (``Bivector + scalar
      -> Versor``), never via ``from_blade_dict`` on the operand's type
      (see ``exp``).  A full class holds its dimension's blades only.
    """

    # No instance state of its own; empty slots so slotted subclasses (Gn,
    # G with ``slots=True``) don't inherit a __dict__ from the base.
    __slots__ = ()

    # ------------------------------------------------------------------
    # interchange protocol + construction (concrete subclasses implement
    # from_blade_dict / to_blade_dict; the rest is shared)
    # ------------------------------------------------------------------
    @classmethod
    @abc.abstractmethod
    def from_blade_dict(cls, blade_coef: Mapping[Blade, Real]) -> typing.Self:
        """Build an instance of this representation from a blade->coef mapping.

        Args:
            blade_coef: a canonical blade -> coefficient mapping (keys are
                strictly-increasing index tuples; see ``MultiVectorBase``).

        Returns:
            Self: an instance of this concrete representation holding those
            coefficients.

        Raises:
            ValueError: on a non-canonical blade key (indices must be strictly
                increasing -- see ``_require_canonical_blades``).
        """

    @abc.abstractmethod
    def to_blade_dict(self) -> Mapping[Blade, Real]:
        """Return this multivector as a canonical blade -> coefficient mapping.

        The contract the mapping meets is in the ``MultiVectorBase`` docstring.

        Returns:
            Mapping[Blade, Real]: the read-only blade -> coefficient interchange
            mapping (canonical keys, exact-zero coefficients omitted).
        """

    @classmethod
    def from_real(cls, real: Real) -> typing.Self:
        """The scalar (grade-0) multivector  ⟨A⟩₀ = real  — every other blade zero:
        the one constructor that lifts a **real number** (a plain ``int``/``float``
        or a symbolic ``sympy.Expr``) into the algebra.  The number you pass in is a
        ``Real``; the grade-0 *element* you get back is a ``Scalar`` — the two sides
        of the type boundary (``tasks/reference/scalar-vs-real-naming.md``).

        Args:
            real: the grade-0 coefficient — a number or a ``sympy.Expr``.

        Returns:
            Self: the multivector whose scalar part is ``real`` and whose every
            other blade coefficient is zero.

        Example:
            >>> from gacalc.g2 import G, Scalar
            >>> G.from_real(3).scalar_part()
            3
            >>> G.from_real(7).to_blade_dict() == {(): 7}  # scalar blade is ()
            True
        """
        return cls.from_blade_dict({tuple(): real})

    @classmethod
    def zero(cls) -> typing.Self:
        """The additive identity  0  — every blade coefficient zero.

        Returns:
            Self: the multivector with every coefficient zero.

        Examples:
            Adding zero changes nothing:

            >>> from gacalc.g3 import Vector, e_1, e_2
            >>> Vector.zero() + (1 * e_1 + 2 * e_2) == 1 * e_1 + 2 * e_2
            True
            >>> list(Vector.zero())  # every coordinate is 0
            [0, 0, 0]
        """
        # The empty blade dict, not from_real(0): a graded type with no scalar
        # slot refuses from_real.
        return cls.from_blade_dict({})

    @classmethod
    def one(cls) -> typing.Self:
        """The multiplicative identity  1  — the unit scalar (grade-0).

        Returns:
            Self: the unit scalar (scalar part 1, every other blade zero).

        Examples:
            Multiplying by one changes nothing:

            >>> from gacalc.g3 import G, Scalar, e_1, e_2
            >>> Scalar.one() * (1 * e_1 + 2 * e_2) == 1 * e_1 + 2 * e_2
            True
            >>> Scalar.one().scalar_part()
            1
        """
        return cls.from_blade_dict({(): 1})

    @classmethod
    def basis_vector(cls, i: int) -> typing.Self:
        """The i-th basis vector e_i of this representation (1-indexed).

        Part of the interchange protocol: lets representation-agnostic code
        (e.g. the transform layer) obtain a basis vector of the *caller's* own
        concrete type, so results stay in that type rather than coercing to Gn.

        Args:
            i: the 1-indexed basis-vector index (``1`` gives e₁).

        Returns:
            Self: the unit basis vector eᵢ of this representation.
        """
        return cls.from_blade_dict({(i,): 1})

    @classmethod
    def unit_pseudoscalar(cls, n: int) -> typing.Self:
        """Unit pseudoscalar  i  =  e₁ e₂ … e_n  — the highest-grade unit blade of
        the n-dimensional algebra.

        Args:
            n: the dimension of the algebra (the pseudoscalar is the product of
                e₁ through e_n).

        Returns:
            Self: the unit pseudoscalar e₁ * e₂ * … * e_n.

        Raises:
            ValueError: if ``cls`` cannot hold the grade-``n`` blade (a graded type
                such as ``g3.Vector``), rather than returning a silent zero.

        Examples:
            >>> from gacalc.gn import e_1, e_2, e_3, MultiVector
            >>> MultiVector.unit_pseudoscalar(1) == e_1
            True
            >>> MultiVector.unit_pseudoscalar(2) == e_1 * e_2
            True
            >>> MultiVector.unit_pseudoscalar(3) == e_1 * e_2 * e_3
            True

            Its square ``i^2`` is the scalar ``(-1)^(n * (n-1)/2)`` -- ``+1`` for ``n``
            in 1, 4, 5, 8, 9, … and ``-1`` for ``n`` in 2, 3, 6, 7, 10, … (the sign that
            makes ``i`` a complex or quaternionic imaginary; see
            :meth:`unit_pseudoscalar_squared`):

            >>> [int(MultiVector.unit_pseudoscalar_squared(n).scalar_part())
            ...  for n in range(1, 16)]
            [1, -1, -1, 1, 1, -1, -1, 1, 1, -1, -1, 1, 1, -1, -1]
        """
        # Built through the interchange at cls's own type; a graded type that
        # has no field for the blade raises there, naming the type and the blade.
        return cls.from_blade_dict({tuple(range(1, n + 1)): 1})

    @classmethod
    def bases(cls, n: int) -> Generator[typing.Self]:
        """Yield the  2ⁿ  basis blades of 𝒢ₙ, one multivector each, from the scalar
        1 through the pseudoscalar e₁ * e₂ * … * e_n (the powerset of {e₁, …, e_n},
        ordered by grade).  This is the linear basis every multivector is a sum over.

        Args:
            n: the dimension of the algebra (yields 2ⁿ blades).

        Yields:
            Self: each unit basis blade of 𝒢ₙ in grade order, from the scalar 1
            to the pseudoscalar.

        Raises:
            ValueError: if ``cls`` cannot hold one of the blades (a graded type),
                rather than yielding a silent zero.  ``symbolic_multivector`` is
                built from these blades, so it raises the same way.

        Examples:
            The plane 𝒢₂ has four basis blades: the scalar, two vectors, and the
            unit bivector:

            >>> from gacalc.gn import e_1, e_2, MultiVector
            >>> list(MultiVector.bases(2)) == [MultiVector.one(), e_1, e_2, e_1 * e_2]
            True

            In general there are 2ⁿ of them, one per subset of {e₁, …, e_n}:

            >>> [len(list(MultiVector.bases(n))) for n in range(1, 5)]
            [2, 4, 8, 16]
        """

        def powerset(iterable: Sequence[int]) -> chain[Blade]:
            s: list[int] = list(iterable)
            # chain.from_iterable flattens the list of combinations
            return chain.from_iterable(combinations(s, r) for r in range(len(s) + 1))

        b: Blade
        for b in powerset(range(1, n + 1)):
            # built through the interchange, as in unit_pseudoscalar
            yield cls.from_blade_dict({b: 1})

    @classmethod
    def symbolic_multivector(cls, n: int, prefix: str) -> typing.Self:
        """A general multivector of 𝒢ₙ with a distinct real symbolic coefficient on
        every basis blade, named from ``prefix`` and the blade's indices —
        ``prefix_0`` * 1 + ``prefix_1`` * e₁ + … + ``prefix_{12}`` * e₁₂ + … over all
        2ⁿ  blades.

        The workhorse for proving an identity symbolically: build one of these,
        run the operation, and check the result simplifies to the expected form.

        Args:
            n: the dimension of the algebra (gives 2ⁿ symbolic coefficients).
            prefix: the letter the symbols start with (``"a"`` gives ``a_0``,
                ``a_1``, …, ``a_{12}``, …; several indices are braced so LaTeX sets
                them all as the subscript).

        Returns:
            Self: a multivector carrying one distinct real symbol per basis blade.

        Examples:
            In one dimension there are two blades, 1 and e₁, so two symbols:

            >>> import sympy
            >>> from gacalc.gn import e_1, MultiVector
            >>> a_0: sympy.Symbol = sympy.Symbol("a_0", real=True)
            >>> a_1: sympy.Symbol = sympy.Symbol("a_1", real=True)
            >>> MultiVector.symbolic_multivector(1, "a") == a_0 + a_1 * e_1
            True

            In the plane every grade is present -- scalar, vector and bivector:

            >>> MultiVector.symbolic_multivector(2, "b").grades()
            [0, 1, 2]
        """

        def symbol(blade: Blade) -> sympy.Symbol:
            indices: str = "".join(str(i) for i in blade)
            match len(blade):
                case 0:
                    return sympy.Symbol(prefix + "_0", real=True)
                case 1:
                    return sympy.Symbol(prefix + "_" + indices, real=True)
                case _:
                    return sympy.Symbol(prefix + "_{" + indices + "}", real=True)

        # the same order as ``bases``: the powerset of the indices, by grade
        blades: chain[Blade] = chain.from_iterable(
            combinations(range(1, n + 1), r) for r in range(n + 1)
        )
        return sum(
            [symbol(b) * unit for b, unit in zip(blades, cls.bases(n), strict=True)],
            start=cls.zero(),
        )

    @classmethod
    def unit_pseudoscalar_squared(cls, n: int) -> typing.Self:
        """The square of the unit pseudoscalar,  i²  — the scalar
        :func:`~gacalc.base.pseudoscalar_squared_sign` (of the dimension ``n``;
        ``= (−1)^(n(n−1)/2)``) in Euclidean 𝒢ₙ (see
        ``tasks/reference/pseudoscalar-square-sign.md``); ±1, and the sign that
        decides whether i is a "complex/quaternionic" imaginary.

        Args:
            n: the dimension of the algebra.

        Returns:
            Self: the scalar multivector ``i²`` whose value is
            :func:`~gacalc.base.pseudoscalar_squared_sign` (``±1``).

        Examples:
            On a line the pseudoscalar is ``e_1``, which squares to ``+1``; in the
            plane it is ``e_1 * e_2``, which squares to ``-1`` like the imaginary
            unit:

            >>> from gacalc.gn import MultiVector
            >>> MultiVector.unit_pseudoscalar_squared(1) == MultiVector.one()
            True
            >>> MultiVector.unit_pseudoscalar_squared(2) == MultiVector.from_real(-1)
            True
            >>> MultiVector.unit_pseudoscalar_squared(3) == MultiVector.from_real(-1)
            True
        """
        unit_pseudoscalar: MultiVectorBase = cls.unit_pseudoscalar(n)
        return unit_pseudoscalar * unit_pseudoscalar

    # ------------------------------------------------------------------
    # core product: scalar dispatch is shared, the multivector*multivector
    # case is the representation-specific primitive _geometric_product
    # ------------------------------------------------------------------
    @abc.abstractmethod
    def _geometric_product(self, rhs: MultiVectorBase) -> typing.Self:
        """Geometric product  A * B  — the fundamental product of the
        algebra, from which the inner product  A · B  and outer product  A ∧ B  are
        derived.  This is the representation-specific primitive.

        Args:
            rhs: the right operand (another multivector of a compatible
                representation).

        Returns:
            Self: the geometric product ``self * rhs``.
        """

    def __mul__(self, rhs: MultiVectorBase | Real) -> typing.Self:
        """Geometric product  A * B.  A bare number on the right is lifted to a
        scalar first, so ``A * 2`` scales; otherwise this is the full product of the
        algebra, dispatched to the representation's ``_geometric_product``.

        Args:
            rhs: the right operand — a multivector, or a bare number / ``sympy``
                expression (lifted to the scalar part first).

        Returns:
            Self: the geometric product ``self * rhs``.

        Examples:
            A bare number scales; two parallel vectors multiply to a plain number:

            >>> from gacalc.gn import e_1, e_2, e_3
            >>> from gacalc.gn import a_1, a_2, b_1, b_2, MultiVector
            >>> (1 * e_1 + 2 * e_2) * 3 == 3 * e_1 + 6 * e_2
            True
            >>> (2 * e_1) * (3 * e_1) == MultiVector.from_real(6)
            True

            >>> e_1 * e_2 == -(e_2 * e_1)  # distinct basis vectors anticommute
            True
            >>> (e_1 * e_1).scalar_part() == 1  # and square to +1 (Euclidean)
            True
            >>> e_1 * e_3 * e_2 == -(e_1 * e_2 * e_3)  # one swap flips the sign
            True
            >>> e_3 * e_1 * e_2 == e_1 * e_2 * e_3  # two swaps restore it
            True

            For general vectors the product is the dot plus the wedge:

            >>> from gacalc.gn import Gn
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> u * v == u.dot(v) + u.wedge(v)
            True
        """
        match rhs:
            case int() | float() as n:
                return self._geometric_product(type(self).from_blade_dict({(): n}))
            case sympy.Expr() as s:
                return self._geometric_product(type(self).from_blade_dict({(): s}))
            case _:
                return self._geometric_product(rhs)

    def __rmul__(self, lhs: MultiVectorBase | Real) -> typing.Self:
        """Reflected geometric product  (number) A  — gives ``2 * A`` for a bare number
        on the left.  A multivector left operand is handled by its own ``__mul__``; any
        other left type returns ``NotImplemented`` so Python raises ``TypeError``.

        Args:
            lhs: the left operand — a bare number or ``sympy`` expression (lifted
                to the scalar part).

        Returns:
            Self: the geometric product ``lhs * self``, or ``NotImplemented`` for
            an unsupported left type.

        Examples:
            A number on the left stretches every coordinate:

            >>> import sympy
            >>> from gacalc.g3 import e_1, e_2
            >>> 3 * (1 * e_1 + 2 * e_2) == 3 * e_1 + 6 * e_2
            True
            >>> list(-1 * (1 * e_1 + 2 * e_2))  # -1 reverses the direction
            [-1, -2, 0]
            >>> k: sympy.Symbol = sympy.Symbol("k")
            >>> list(k * (1 * e_1 + 2 * e_2))
            [k, 2*k, 0]
        """
        match lhs:
            case int() | float() as n:
                return self._geometric_product(type(self).from_blade_dict({(): n}))
            case sympy.Expr() as s:
                return self._geometric_product(type(self).from_blade_dict({(): s}))
            case _:
                # multivector*multivector is handled by __mul__; any other left
                # operand is unsupported -- defer so Python raises a clean
                # TypeError.  (Negating `self * lhs` would be wrong: the geometric
                # product is not anticommutative.)
                return NotImplemented

    # ------------------------------------------------------------------
    # shared arithmetic, all built on the interchange + primitives
    # ------------------------------------------------------------------
    def __add__(self, rhs: MultiVectorBase | Real) -> typing.Self:
        """Sum  A + B  — coefficient-wise over the union of both multivectors' blades.
        A bare number adds to the scalar (grade-0) part, so ``bivector + c`` builds
        the versor  c + B  in every representation.

        Args:
            rhs: the right operand — a multivector, or a bare number / ``sympy``
                expression (added to the scalar part).

        Returns:
            Self: the coefficient-wise sum ``self + rhs``.

        Examples:
            Vectors add coordinate by coordinate, head to tail:

            >>> import sympy
            >>> from gacalc.g3 import e_1, e_2
            >>> (1 * e_1 + 2 * e_2) + (3 * e_1 + 4 * e_2) == 4 * e_1 + 6 * e_2
            True

            Adding a number puts it in the scalar part, beside the vector:

            >>> ((1 * e_1) + 2).grades()
            [0, 1]
            >>> a_1: sympy.Symbol
            >>> a_2: sympy.Symbol
            >>> b_1: sympy.Symbol
            >>> b_2: sympy.Symbol
            >>> a_1, a_2, b_1, b_2 = sympy.symbols("a_1 a_2 b_1 b_2")
            >>> (a_1 * e_1 + a_2 * e_2) + (b_1 * e_1 + b_2 * e_2) == (
            ...     (a_1 + b_1) * e_1 + (a_2 + b_2) * e_2
            ... )
            True
        """
        # A bare number is the scalar (grade-0) part -- the generated
        # specialized classes already accept ``mv + 2``; the shared base
        # matches them so e.g. ``bivector * (-s) + c`` builds a versor in
        # every representation.
        if isinstance(rhs, (int, float, sympy.Expr)):
            rhs = type(self).from_blade_dict({(): rhs})
        left: Mapping[Blade, Real] = self.to_blade_dict()
        right: Mapping[Blade, Real] = rhs.to_blade_dict()
        return type(self).from_blade_dict(
            {
                blade: (left.get(blade, 0) + right.get(blade, 0))
                for blade in (left.keys() | right.keys())
            }
        )

    def __radd__(self, lhs: Real) -> typing.Self:
        """Reflected sum  (number) + A  — addition commutes, so this gives ``2 + A``
        for free.  ``lhs`` is always a bare number (a multivector left operand uses
        its own ``__add__``).

        Args:
            lhs: the left operand — a bare number or ``sympy`` expression.

        Returns:
            Self: the sum ``lhs + self``.

        Examples:
            The order does not matter:

            >>> from gacalc.g3 import e_1
            >>> 2 + (1 * e_1) == (1 * e_1) + 2
            True
            >>> (2 + (1 * e_1)).scalar_part()
            2
        """
        # addition commutes; gives ``2 + mv`` for free.  ``lhs`` is a bare number,
        # never a multivector: Python only calls ``__radd__`` when the left operand
        # (here a non-multivector) has no ``__add__`` for us -- a multivector left
        # operand uses its own ``__add__``.  Typing it ``Real`` (not
        # ``MultiVectorBase | Real``) also matches the generated specialized
        # ``__radd__`` (whose ``lhs`` is a number union), so the override is
        # Liskov-clean at every dimension.
        return self.__add__(lhs)

    def __sub__(self, rhs: typing.Self) -> typing.Self:
        """Difference  A − B  =  A + (−B).

        Args:
            rhs: the multivector to subtract.

        Returns:
            Self: the difference ``self - rhs``.

        Examples:
            The difference ``b - a`` is the arrow from the tip of ``a`` to the tip
            of ``b``; anything minus itself is zero:

            >>> from gacalc.g3 import Vector, e_1, e_2
            >>> (3 * e_1 + 4 * e_2) - (1 * e_1 + 1 * e_2) == 2 * e_1 + 3 * e_2
            True
            >>> (1 * e_1 + 2 * e_2) - (1 * e_1 + 2 * e_2) == Vector.zero()
            True
        """
        return self + -rhs

    def __neg__(self) -> typing.Self:
        """Negation  −A — every coefficient sign-flipped (scalar factor −1).

        Returns:
            Self: ``self`` with every coefficient negated.

        Examples:
            Negation turns a vector around; doing it twice turns it back:

            >>> from gacalc.g3 import e_1, e_2
            >>> -(1 * e_1 + 2 * e_2) == -1 * e_1 - 2 * e_2
            True
            >>> -(-(1 * e_1 + 2 * e_2)) == 1 * e_1 + 2 * e_2
            True
        """
        return -1 * self

    def __truediv__(self, rhs: MultiVectorBase | Real) -> typing.Self:
        """Quotient  A / B  =  A * B⁻¹  — division IS multiplication by the
        inverse (right division: order matters in a non-commutative algebra).
        A bare number's inverse is its reciprocal, so ``v / s`` divides every
        coefficient.

        Args:
            rhs: the divisor — a multivector (right-multiplied by its inverse) or
                a bare number / ``sympy`` expression (its reciprocal).

        Returns:
            Self: the quotient ``self * rhs.inverse()``, or for a number each
            coefficient divided by it (an int divided by an int stays an exact
            ``Rational``; a float stays a float).

        Examples:
            Dividing by a number shrinks; dividing a vector by a parallel vector
            gives the ratio of their lengths, a plain number:

            >>> import sympy
            >>> from gacalc.gn import MultiVector
            >>> import gacalc.gn as gn
            >>> (6 * gn.e_1) / 2 == 3 * gn.e_1
            True
            >>> half: sympy.Rational = sympy.Rational(1, 2)
            >>> (1 * gn.e_1) / (2 * gn.e_1) == MultiVector.from_real(half)
            True
            >>> (1 * gn.e_2) / (1 * gn.e_1) == gn.e_2 * gn.e_1  # e_1 to e_2: a bivector
            True

            >>> from gacalc.g2 import e_1, e_2
            >>> (3.0 * e_1 + 4.0 * e_2) / 2 == 1.5 * e_1 + 2.0 * e_2
            True
            >>> list((3.0 * e_1 + 4.0 * e_2) / 2)   # the coordinate tuple
            [1.5, 2.0]

        Raises:
            ZeroDivisionError: if ``rhs`` is a zero-magnitude multivector (via
                ``inverse``) or a zero number.
        """
        if isinstance(rhs, (int, float, sympy.Expr)):
            if rhs == 0:
                raise ZeroDivisionError("cannot divide a multivector by zero")

            def divide(coefficient: Real) -> Real:
                # int / int stays an exact Rational; a float stays a float, and a
                # symbolic coefficient stays symbolic.
                match coefficient:
                    case int() if isinstance(rhs, int):
                        return sympy.Rational(coefficient, rhs)
                    case _:
                        return coefficient / rhs

            return type(self).from_blade_dict(
                {blade: divide(c) for blade, c in self.to_blade_dict().items()}
            )
        return self * rhs.inverse()

    def __abs__(self) -> Real:
        """Magnitude  \\|A\\|  =  ``abs(A)``  — the norm √⟨A A˜⟩; see ``magnitude``.

        Returns:
            Real: the magnitude ``|A|`` (see :meth:`magnitude`).

        Examples:
            The length of ``2 * e_3`` is 2; the 3-4-5 triangle gives 5:

            >>> from gacalc.g3 import e_1, e_2, e_3
            >>> abs(2 * e_3)
            2
            >>> abs(3 * e_1 + 4 * e_2)
            5
        """
        return self.magnitude()

    def __iter__(self):
        # Return intentionally left unannotated: typing it ``Generator[Real]``
        # makes ty treat a MultiVectorBase as a destructurable iterable, so the
        # ``case [*sequence]:`` patterns in project/reject/reflect then also match
        # a lone multivector and widen the bound element type -- a false positive
        # (at runtime a multivector is not a Sequence).  The docstring already
        # documents that iteration yields the coefficient values.
        """Iterate the coefficient values in blade order (a value/coordinate tuple).

        ``list(v)`` / ``tuple(v)`` / ``np.array([list(v), ...])`` give the numeric
        components, so a multivector reads as the numbers it holds.  To decompose
        into one single-blade multivector per term instead, iterate
        ``to_blade_dict()``.

        Yields:
            Real: each coefficient value, in grade-then-index blade order.

        Examples:
            A vector reads as its coordinate tuple, zeros included:

            >>> from gacalc.g3 import e_1, e_2, e_3
            >>> list(1 * e_1 + 2 * e_2 + 3 * e_3)
            [1, 2, 3]
            >>> list(3 * e_1)
            [3, 0, 0]
        """
        d: Mapping[Blade, Real] = self.to_blade_dict()
        yield from (d[key] for key in sorted(d.keys(), key=lambda b: (len(b), b)))

    def magnitude(self) -> Real:
        """Magnitude  ``|A|``  =  √(Ã ∗ A)  — the positive square root of the scalar
        product of A with its reverse.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 13,
        equation 1.49

        Float input stays a float: ``sympy.sqrt`` always returns a ``sympy.Expr``
        (e.g. ``sqrt(2.0)`` -> ``1.41421356237310`` as a ``sympy.Float``), which
        would leak symbolic objects into purely numeric pipelines (and, downstream,
        produce ``numpy`` ``dtype=object`` arrays).  When ``|A|²`` is a Python
        ``float`` (already inexact) we therefore take ``math.sqrt`` and return a
        ``float``.  An ``int`` ``|A|²`` keeps ``sympy.sqrt`` so exactness is preserved
        (``sqrt(25) == 5`` exactly, and a unit blade normalizes to ``Rational`` values,
        not floats); symbolic coefficients also stay symbolic.

        Returns:
            Real: the magnitude ``|A|`` — a ``float`` for float input, otherwise
            an exact ``sympy`` value.

        Examples:
            A scaled basis vector is as long as its scale, whichever way it points:

            >>> from gacalc.gn import e_1, e_2, e_3
            >>> (2 * e_3).magnitude() == 2
            True
            >>> (-2 * e_1).magnitude() == 2
            True

            >>> (3 * e_1 + 4 * e_2).magnitude() == 5
            True
            >>> (1 * e_1 + 2 * e_2 + 2 * e_3).magnitude() == 3
            True

            For a general vector it is the Pythagorean length:

            >>> import sympy
            >>> from gacalc.gn import a_1, a_2
            >>> (a_1 * e_1 + a_2 * e_2).magnitude() == sympy.sqrt(a_1**2 + a_2**2)
            True
        """
        magnitude_squared: Real = self.magnitude_squared()
        return (
            math.sqrt(magnitude_squared)
            if isinstance(magnitude_squared, float)
            else sympy.sqrt(magnitude_squared)
        )

    def magnitude_squared(self) -> Real:
        """Squared magnitude  ``|A|²``  =  Ã ∗ A  =  ⟨Ã * A⟩  (a scalar).

        Returns:
            Real: the scalar ``|A|²`` (the scalar product of the reverse with A).

        Examples:
            The square of the length, with no square root:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2
            >>> (2 * e_1).magnitude_squared() == 4
            True
            >>> (3 * e_1 + 4 * e_2).magnitude_squared() == 25
            True
            >>> (a_1 * e_1 + a_2 * e_2).magnitude_squared() == a_1**2 + a_2**2
            True
        """
        return self.reverse().scalar_product(self)

    def normalize(self) -> typing.Self:
        """Unit multivector  Â  =  A / ``|A|``  — A rescaled to magnitude 1.

        Raises ``ZeroDivisionError`` if ``A`` has zero magnitude (e.g. the zero
        vector), for **any** coefficient kind, so an int or symbolic zero never
        yields a ``nan``-poisoned value (sympy ``0 ** -1`` → ``zoo``,
        ``0 * zoo`` → ``nan``).

        Returns:
            Self: the unit multivector ``A / |A|`` (magnitude 1).

        Examples:
            Normalizing keeps the direction and drops the length, so a scaled
            basis vector becomes the basis vector (pointing the same way):

            >>> import sympy
            >>> from gacalc.gn import e_1, e_2
            >>> (5 * e_2).normalize() == 1 * e_2
            True
            >>> (-3 * e_1).normalize() == -1 * e_1
            True

            >>> (3 * e_1 + 4 * e_2).normalize() == (
            ...     sympy.Rational(3, 5) * e_1 + sympy.Rational(4, 5) * e_2
            ... )
            True

        Raises:
            ZeroDivisionError: if ``A`` has zero magnitude (for any coefficient
                kind).
        """
        # _coef_eq simplifies a symbolic magnitude, so a zero written as
        # sin(x)**2 + cos(x)**2 - 1 is found here and not returned as 0/0
        if _coef_eq(self.magnitude_squared(), 0):
            raise ZeroDivisionError("cannot normalize a zero-magnitude multivector")
        return self * (abs(self) ** (-1))

    def coefficient(self, blade: typing.Self) -> Real:
        """The coefficient this multivector stores on the unit basis ``blade``.

        A thin reader convenience: it reads the stored value straight from the
        blade-dict interchange — no geometric product — and is correct for any
        grade.  ``blade`` is a unit basis blade: a class constant like
        ``g2.Vector.e_1`` / ``g2.Bivector.e_12`` / ``g3.G.e_123``, or a module constant
        like ``gn.e_1``.  (Not from Hestenes/Sobczyk — a convenience over
        ``to_blade_dict()``.  For the scalar part or a whole grade, use
        ``scalar_part`` / ``r_vector_part``.)

        Args:
            blade: a unit basis blade — a class constant like ``g2.Vector.e_1`` /
                ``g2.Bivector.e_12``, or a module constant like ``gn.e_1``.

        Returns:
            Real: the coefficient stored on ``blade`` (0 if absent).

        Example:
            >>> from gacalc.g2 import Vector, Bivector
            >>> v: Vector = 3 * Vector.e_1 + 4 * Vector.e_2
            >>> v.coefficient(Vector.e_1), v.coefficient(Vector.e_2)
            (3, 4)
            >>> (7 * Bivector.e_12).coefficient(Bivector.e_12)   # reads any grade
            7
            >>> import gacalc.g3 as g3
            >>> B: g3.Bivector = (
            ...     4 * g3.Bivector.e_12 + 5 * g3.Bivector.e_13 + 6 * g3.Bivector.e_23
            ... )
            >>> B.coefficient(g3.Bivector.e_13)
            5
            >>> (5 * g3.Trivector.e_123).coefficient(g3.Trivector.e_123)
            5
        """
        key: Blade
        (key,) = blade.to_blade_dict()  # the single blade of a unit basis blade
        return self.to_blade_dict().get(key, 0)

    def _map_coefficients(self, op: Callable[[Real], Real]) -> typing.Self:
        """Return a new multivector with ``op`` applied to each coefficient.

        The same value, with its blade coefficients transformed (e.g. by a sympy
        rewrite).  Works on any representation via the blade-dict interchange, so
        ``Gn``/``G`` and the graded subtypes all inherit it.

        Args:
            op: a coefficient -> coefficient function applied to each stored
                coefficient.

        Returns:
            Self: a new multivector with ``op`` applied to every coefficient.
        """
        return type(self).from_blade_dict(
            {blade: op(coef) for blade, coef in self.to_blade_dict().items()}
        )

    def simplified(self) -> typing.Self:
        """The same multivector with every coefficient ``sympy.simplify``'d.

        The specialized/graded classes don't eager-simplify (the lazy policy), so a
        symbolic result can carry uncombined or uncancelled coefficients — e.g. a
        bivector times its dual whose terms should cancel.  ``simplified()`` returns
        an equal value with each coefficient in lowest terms, for display/inspection;
        the stored fields are untouched.  (``Gn`` already eager-simplifies, so this
        is a no-op there.)

        Returns:
            Self: an equal multivector with every coefficient ``sympy.simplify``'d.

        Examples:
            Plain numbers are already as simple as they get; a symbolic
            coefficient is reduced (here by ``sin(x)**2 + cos(x)**2 = 1``):

            >>> import sympy
            >>> from gacalc.g3 import e_1
            >>> (3 * e_1).simplified() == 3 * e_1
            True
            >>> x: sympy.Symbol = sympy.Symbol("x")
            >>> ((sympy.sin(x) ** 2 + sympy.cos(x) ** 2) * e_1).simplified() == 1 * e_1
            True
        """
        return self._map_coefficients(lambda c: sympy.simplify(sympy.sympify(c)))

    def expanded(self) -> typing.Self:
        """The same multivector with every coefficient ``sympy.expand``'d.

        Distributes products over sums in each coefficient — the fully *distributed*
        form (e.g. for showing that the geometric product is distributive).  Equal in
        value; only the coefficient form changes.

        Returns:
            Self: an equal multivector with every coefficient ``sympy.expand``'d.

        Examples:
            A product of sums is multiplied out:

            >>> import sympy
            >>> from gacalc.g3 import e_1
            >>> (2 * e_1).expanded() == 2 * e_1
            True
            >>> x: sympy.Symbol = sympy.Symbol("x")
            >>> ((x + 1) * (x - 1) * e_1).expanded() == (x**2 - 1) * e_1
            True
        """
        return self._map_coefficients(lambda c: sympy.expand(c))

    def inner_product(self, rhs: typing.Self) -> typing.Self:
        """Inner (dot) product  A · B  — the lowest-grade part of the geometric
        product, ⟨A * B⟩_|r−s| summed over the homogeneous grade-r, grade-s parts.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 6,
        equation 1.21a, 1.21b, 1.21c

        Args:
            rhs: the right operand.

        Returns:
            Self: the inner product ``A · B`` (the lowest-grade part of the
            geometric product).

        Examples:
            Perpendicular basis vectors have inner product 0; parallel ones
            multiply their lengths:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2, MultiVector
            >>> (1 * e_1).inner_product(1 * e_2) == MultiVector.zero()
            True
            >>> (2 * e_1).inner_product(3 * e_1) == MultiVector.from_real(6)
            True

            A vector dotted into a plane it lies in turns a quarter turn inside
            that plane, so ``e_1 · (e_1 * e_2) = e_2``:

            >>> (1 * e_1).inner_product(e_1 * e_2) == 1 * e_2
            True
            >>> from gacalc.gn import Gn
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> u.inner_product(v) == MultiVector.from_real(a_1 * b_1 + a_2 * b_2)
            True
        """

        def inner_product_of_homogenous_multivectors(
            lhs: MultiVectorBase,
            rhs: MultiVectorBase,
        ) -> MultiVectorBase:
            # # 1.21b
            left_grade: int = lhs.max_grade()
            right_grade: int = rhs.max_grade()
            assert lhs.is_homogeneous_of_grade_r(left_grade)
            assert rhs.is_homogeneous_of_grade_r(right_grade)
            return (lhs * rhs).r_vector_part(abs(left_grade - right_grade))

        inner: MultiVectorBase = sum(
            [
                inner_product_of_homogenous_multivectors(
                    self.r_vector_part(lg),
                    rhs.r_vector_part(rg),
                )
                for lg, rg in itertools.product(self.grades(), rhs.grades())
                if lg > 0 and rg > 0
            ],
            start=type(self).zero(),  # 1.21b
        )
        return typing.cast(typing.Self, inner)

    def dot(self, rhs: typing.Self) -> typing.Self:
        """Inner (dot) product  A · B  — a spelling of ``inner_product``.

        This is the Hestenes inner product, which EXCLUDES grade 0 (so it differs
        from the grade-0-including left/right contractions on scalar operands); see
        ``tasks/reference/contraction-and-dot-definitions.md``.

        Args:
            rhs: the right operand.

        Returns:
            Self: the inner product ``A · B`` (see :meth:`inner_product`).

        Examples:
            Perpendicular basis vectors dot to 0; a basis vector with itself to 1,
            and scaling either side scales the result:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2, MultiVector
            >>> (1 * e_1).dot(1 * e_2) == MultiVector.zero()
            True
            >>> (1 * e_1).dot(1 * e_1) == MultiVector.one()
            True
            >>> (2 * e_1).dot(3 * e_1) == MultiVector.from_real(6)
            True

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> a.dot(a) == MultiVector.from_real(25)      # |a|^2 = 3^2 + 4^2
            True
            >>> a.dot(a).is_scalar()
            True
            >>> a.dot(-4 * e_1 + 3 * e_2) == MultiVector.zero()   # perpendicular -> 0
            True
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> u.dot(v) == MultiVector.from_real(a_1 * b_1 + a_2 * b_2)
            True
        """
        return self.inner_product(rhs)

    def outer_product(self, rhs: typing.Self) -> typing.Self:
        """Outer (wedge) product  A ∧ B  — the highest-grade part of the geometric
        product, ⟨A * B⟩_(r+s) summed over the homogeneous grade-r, grade-s parts.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 6,
        equation 1.22a, 1.22b, 1.22c

        Args:
            rhs: the right operand.

        Returns:
            Self: the outer product ``A ∧ B`` (the highest-grade part of the
            geometric product).

        Examples:
            Parallel vectors span no area, so their outer product is 0; two
            perpendicular basis vectors span the unit square ``e_1 * e_2``:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2, MultiVector
            >>> (1 * e_1).outer_product(2 * e_1) == MultiVector.zero()
            True
            >>> (1 * e_1).outer_product(1 * e_2) == e_1 * e_2
            True
            >>> (2 * e_1).outer_product(3 * e_2) == 6 * e_1 * e_2  # a 2-by-3 rectangle
            True
            >>> from gacalc.gn import Gn
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> u.outer_product(v) == (a_1 * b_2 - a_2 * b_1) * e_1 * e_2
            True
        """

        def outer_product_of_homogenous_multivectors(
            lhs: MultiVectorBase,
            rhs: MultiVectorBase,
        ) -> MultiVectorBase:
            # 1.22a
            left_grade: int = lhs.max_grade()
            right_grade: int = rhs.max_grade()
            assert lhs.is_homogeneous_of_grade_r(left_grade)
            assert rhs.is_homogeneous_of_grade_r(right_grade)
            return (lhs * rhs).r_vector_part(left_grade + right_grade)

        # 1.22b
        # 1.22c, because unlike the inner_product, we keep grade 0s
        outer: MultiVectorBase = sum(
            [
                outer_product_of_homogenous_multivectors(
                    self.r_vector_part(lg),
                    rhs.r_vector_part(rg),
                )
                for lg, rg in itertools.product(self.grades(), rhs.grades())
            ],
            start=type(self).zero(),
        )
        return typing.cast(typing.Self, outer)

    def scalar_product(self, other: typing.Self) -> Real:
        """Scalar product  A ∗ B  =  ⟨A * B⟩  — the grade-0 (scalar) part of the
        geometric product.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 13,
        equation 1.44

        Args:
            other: the right operand.

        Returns:
            Real: the scalar product ``⟨A * B⟩`` (the grade-0 part of the product).

        Examples:
            For vectors it agrees with the dot product: 0 when perpendicular, the
            product of the lengths when parallel:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2
            >>> (1 * e_1).scalar_product(1 * e_2) == 0
            True
            >>> (2 * e_1).scalar_product(3 * e_1) == 6
            True

            A unit bivector squares to -1, so its scalar product with itself is -1
            even though its stored coefficient is +1:

            >>> (e_1 * e_2).scalar_product(e_1 * e_2) == -1
            True
            >>> from gacalc.gn import Gn
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> u.scalar_product(v) == a_1 * b_1 + a_2 * b_2
            True
        """
        return (self * other).scalar_part()

    def wedge(self, rhs: typing.Self) -> typing.Self:
        """Outer (wedge) product  A ∧ B  (alias of ``outer_product``).

        Args:
            rhs: the right operand.

        Returns:
            Self: the outer product ``A ∧ B`` (see :meth:`outer_product`).

        Examples:
            Parallel vectors wedge to 0 whatever their lengths; perpendicular basis
            vectors give the unit plane, and swapping them flips its orientation:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2, MultiVector
            >>> (1 * e_1).wedge(2 * e_1) == MultiVector.zero()
            True
            >>> (1 * e_1).wedge(1 * e_2) == e_1 * e_2
            True
            >>> (1 * e_2).wedge(1 * e_1) == -(e_1 * e_2)
            True

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> a.wedge(a) == MultiVector.zero()  # a vector wedged with itself is 0
            True
            >>> a.wedge(-4 * e_1 + 3 * e_2) == 25 * e_1 * e_2
            True
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> expected: Gn = (
            ...     (a_1 * b_2 - a_2 * b_1) * e_1 * e_2
            ... )  # determinant bivector
            >>> u.wedge(v) == expected and (u ^ v) == expected
            True
            >>> MultiVector.outer_product_of_vectors(u, v) == expected
            True
        """
        return self.outer_product(rhs)

    def __xor__(self, other: typing.Self) -> typing.Self:
        """Operator form of the outer product:  a ^ b  ==  a ∧ b  ==  a.wedge(b).

        Args:
            other: the right operand.

        Returns:
            Self: the outer product ``a ∧ b``.

        Examples:
            >>> from gacalc.gn import e_1, e_2, MultiVector
            >>> (1 * e_1) ^ (1 * e_2) == e_1 * e_2
            True
            >>> (1 * e_1) ^ (3 * e_1) == MultiVector.zero()  # parallel: no area
            True
        """
        return self.wedge(other)

    def left_contraction(self, rhs: typing.Self) -> typing.Self:
        """Left contraction  A ⌋ B  — for homogeneous grade-k (left) and grade-m
        (right) parts, the grade-(m−k) part of the geometric product ⟨A_k B_m⟩_(m−k),
        summed bilinearly; zero whenever m − k < 0.

        from M.D. Taylor, An Introduction to Geometric Algebra and Geometric
        Calculus, 2021, page 103.  (galgebra 0.6.0 agrees: its
        _LeftContractFunction keeps grade grade2 − grade1.)

        Grade-0 caveat: UNLIKE the Hestenes dot product (``inner_product``), the
        loop over source components INCLUDES grade 0 — Taylor (and galgebra's
        contraction) do; Hestenes' dot is undefined for scalars.  Taylor also calls
        grade 0 part of the plain dot product, which conflicts with Hestenes (see
        ``tasks/reference/contraction-and-dot-definitions.md``).

        Args:
            rhs: the right operand.

        Returns:
            Self: the left contraction ``A ⌋ B`` (grade m−k per homogeneous
            part; zero where m−k < 0).

        Examples:
            Contracting ``e_1`` out of the plane ``e_1 * e_2`` leaves ``e_2``; the
            bigger blade cannot be contracted out of the smaller one (0); and a
            scalar on the left just scales (grade 0 counts here):

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2, MultiVector
            >>> (1 * e_1).left_contraction(e_1 * e_2) == 1 * e_2
            True
            >>> (e_1 * e_2).left_contraction(1 * e_1) == MultiVector.zero()
            True
            >>> MultiVector.from_real(2).left_contraction(1 * e_1) == 2 * e_1
            True

            For two vectors it is the dot product:

            >>> from gacalc.gn import Gn
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> u.left_contraction(v) == u.dot(v)
            True
        """

        def left_contraction_of_homogenous_multivectors(
            lhs: MultiVectorBase,
            rhs: MultiVectorBase,
        ) -> MultiVectorBase:
            left_grade: int = lhs.max_grade()
            right_grade: int = rhs.max_grade()
            assert lhs.is_homogeneous_of_grade_r(left_grade)
            assert rhs.is_homogeneous_of_grade_r(right_grade)
            # grade m − k; r_vector_part of a negative grade is zero
            return (lhs * rhs).r_vector_part(right_grade - left_grade)

        contraction: MultiVectorBase = sum(
            [
                left_contraction_of_homogenous_multivectors(
                    self.r_vector_part(lg),
                    rhs.r_vector_part(rg),
                )
                for lg, rg in itertools.product(self.grades(), rhs.grades())
            ],
            start=type(self).zero(),
        )
        return typing.cast(typing.Self, contraction)

    def right_contraction(self, rhs: typing.Self) -> typing.Self:
        """Right contraction  A ⌊ B  — for homogeneous grade-k (left) and grade-m
        (right) parts, the grade-(k−m) part of the geometric product ⟨A_k B_m⟩_(k−m),
        summed bilinearly; zero whenever k − m < 0.

        from M.D. Taylor, An Introduction to Geometric Algebra and Geometric
        Calculus, 2021, page 103.  (galgebra 0.6.0 agrees: its
        _RightContractFunction keeps grade grade1 − grade2.)

        Grade-0 caveat: like the left contraction, the loop INCLUDES grade 0,
        unlike the Hestenes dot (``inner_product``) — see ``left_contraction`` and
        ``tasks/reference/contraction-and-dot-definitions.md``.

        Args:
            rhs: the right operand.

        Returns:
            Self: the right contraction ``A ⌊ B`` (grade k−m per homogeneous
            part; zero where k−m < 0).

        Examples:
            The mirror image of :meth:`left_contraction`: contracting ``e_2`` off
            the right of ``e_1 * e_2`` leaves ``e_1``:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2, MultiVector
            >>> (e_1 * e_2).right_contraction(1 * e_2) == 1 * e_1
            True
            >>> (1 * e_1).right_contraction(e_1 * e_2) == MultiVector.zero()
            True
            >>> from gacalc.gn import Gn
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> u.right_contraction(v) == u.dot(v)
            True
        """

        def right_contraction_of_homogenous_multivectors(
            lhs: MultiVectorBase,
            rhs: MultiVectorBase,
        ) -> MultiVectorBase:
            left_grade: int = lhs.max_grade()
            right_grade: int = rhs.max_grade()
            assert lhs.is_homogeneous_of_grade_r(left_grade)
            assert rhs.is_homogeneous_of_grade_r(right_grade)
            # grade k − m; r_vector_part of a negative grade is zero
            return (lhs * rhs).r_vector_part(left_grade - right_grade)

        contraction: MultiVectorBase = sum(
            [
                right_contraction_of_homogenous_multivectors(
                    self.r_vector_part(lg),
                    rhs.r_vector_part(rg),
                )
                for lg, rg in itertools.product(self.grades(), rhs.grades())
            ],
            start=type(self).zero(),
        )
        return typing.cast(typing.Self, contraction)

    def __lt__(self, other: typing.Self) -> typing.Self:
        """Operator form of the left contraction:  a < b  ==  a.left_contraction(b).

        Args:
            other: the right operand.

        Returns:
            Self: the left contraction ``a ⌋ b``.

        Examples:
            Parenthesize the ``<``: Python would otherwise chain it with ``==``.

            >>> from gacalc.gn import e_1, e_2
            >>> ((1 * e_1) < (e_1 * e_2)) == 1 * e_2
            True
        """
        return self.left_contraction(other)

    def __gt__(self, other: typing.Self) -> typing.Self:
        """Operator form of the right contraction: a > b == a.right_contraction(b).

        Args:
            other: the right operand.

        Returns:
            Self: the right contraction ``a ⌊ b``.

        Examples:
            Parenthesize the ``>``: Python would otherwise chain it with ``==``.

            >>> from gacalc.gn import e_1, e_2
            >>> ((e_1 * e_2) > (1 * e_2)) == 1 * e_1
            True
        """
        return self.right_contraction(other)

    @staticmethod
    def outer_product_of_vectors(
        *vectors: MultiVectorBase,
    ) -> MultiVectorBase:
        """Outer product of several vectors  a₁ ∧ a₂ ∧ … ∧ a_r  — a simple r-blade.

        Args:
            *vectors: the grade-1 vectors to wedge together.

        Returns:
            MultiVectorBase: the simple r-blade ``a₁ ∧ … ∧ a_r``.

        Examples:
            The three basis vectors span the unit cube ``e_1 * e_2 * e_3``; scaling
            the edges scales the volume; three vectors in one plane give 0:

            >>> from gacalc.gn import e_1, e_2, e_3, MultiVector
            >>> MultiVector.outer_product_of_vectors(1 * e_1, 1 * e_2, 1 * e_3) == (
            ...     e_1 * e_2 * e_3
            ... )
            True
            >>> MultiVector.outer_product_of_vectors(2 * e_1, 3 * e_2) == 6 * e_1 * e_2
            True
            >>> MultiVector.outer_product_of_vectors(
            ...     1 * e_1, 1 * e_2, 1 * e_1 + 1 * e_2
            ... ) == MultiVector.zero()
            True
        """
        MultiVectorBase.require_vectors(vectors)
        return functools.reduce(lambda a, b: a ^ b, vectors)

    def r_vector_part(self, r: int) -> typing.Self:
        """Grade-r part  ⟨A⟩ᵣ  — the r-vector (grade-r) component of A.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 4

        Args:
            r: the grade to extract.

        Returns:
            Self: the grade-``r`` part of A (zero if A has no grade-``r`` blades).

        Examples:
            Each grade is picked out separately; a missing grade gives 0:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2, MultiVector
            >>> from gacalc.gn import Gn
            >>> M: Gn = 2 + 3 * e_1 + 4 * e_1 * e_2
            >>> M.r_vector_part(0) == MultiVector.from_real(2)
            True
            >>> M.r_vector_part(1) == 3 * e_1
            True
            >>> M.r_vector_part(2) == 4 * e_1 * e_2
            True
            >>> M.r_vector_part(3) == MultiVector.zero()
            True

            The product of two vectors has a grade-0 part (the dot) and a grade-2
            part (the wedge):

            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> (u * v).r_vector_part(2) == u.wedge(v)
            True
        """
        d: Mapping[Blade, Real] = self.to_blade_dict()
        return type(self).from_blade_dict(
            {blade: d[blade] for blade in d.keys() if len(blade) == r}
        )

    def is_homogeneous_of_grade_r(self, r: int) -> bool:
        """True iff A is homogeneous of grade ``r`` (all present blades have grade r).

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 4

        The zero multivector has no present blades, so it is trivially homogeneous of
        EVERY grade -- consistent with ``is_scalar(zero) == True``.

        Args:
            r: the grade to test for.

        Returns:
            bool: ``True`` iff every present blade has grade ``r`` (``zero`` is
            homogeneous of every grade).

        Examples:
            >>> from gacalc.gn import e_1, e_2, MultiVector
            >>> (1 * e_1 + 2 * e_2).is_homogeneous_of_grade_r(1)  # all grade 1
            True
            >>> (2 + 1 * e_1).is_homogeneous_of_grade_r(1)  # a scalar part too
            False
            >>> [MultiVector.zero().is_homogeneous_of_grade_r(r) for r in range(3)]
            [True, True, True]
        """
        grades: list[int] = self.grades()
        return not grades or (max(grades) == r and self.is_r_vector())

    def is_scalar(self) -> bool:
        """True iff A is a scalar (grade 0) — equal to its own grade-0 part.

        Returns:
            bool: ``True`` iff A has only a grade-0 (scalar) part (``zero``
            qualifies).

        Examples:
            A vector is not a scalar, but a vector times itself is:

            >>> from gacalc.gn import e_1, MultiVector
            >>> MultiVector.from_real(5).is_scalar()
            True
            >>> (1 * e_1).is_scalar()
            False
            >>> ((2 * e_1) * (2 * e_1)).is_scalar()
            True
        """
        return self == self.r_vector_part(0)

    def is_r_vector(self) -> bool:
        """True iff A is homogeneous of some single grade (an r-vector) — equal to
        its own top-grade part.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 4

        Returns:
            bool: ``True`` iff A is homogeneous of a single grade (``zero``
            qualifies).

        Examples:
            >>> from gacalc.gn import e_1, e_2
            >>> (e_1 * e_2).is_r_vector()  # a pure bivector
            True
            >>> (2 + 1 * e_1 * e_2).is_r_vector()  # grades 0 and 2 mixed
            False
            >>> ((1 * e_1) * (1 * e_1 + 1 * e_2)).is_r_vector()  # dot + wedge
            False
        """
        return self == self.r_vector_part(self.max_grade())

    def is_vector(self) -> bool:
        """True iff A is homogeneous of grade 1 (a vector); ``zero`` qualifies.

        Returns:
            bool: ``True`` iff A is homogeneous of grade 1.

        Examples:
            >>> from gacalc.gn import e_1, e_2
            >>> (1 * e_1).is_vector()
            True
            >>> (e_1 * e_2).is_vector()  # a bivector is not
            False

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> a.is_vector()
            True
            >>> (a * a).is_vector()      # a*a lands on a scalar, not a vector
            False
        """
        return self.is_homogeneous_of_grade_r(r=1)

    @staticmethod
    @validation_guard
    def require_vector(value: MultiVectorBase) -> None:
        """Raise ``ValueError`` unless ``value`` is a vector (grade 1).

        The shared guard for every operation defined on vectors only: it raises
        instead of asserting, so it still guards under ``python -O``.  The message
        names the calling function and its call site, read from the Python stack
        (:func:`describe_caller`): ``"<caller> (<file>:<line>) takes a vector
        (grade 1); got a non-vector: …"``.

        Args:
            value: the value to check.

        Raises:
            ValueError: if ``value`` is not homogeneous of grade 1.

        Examples:
            >>> from gacalc.gn import Gn, e_1, e_2
            >>> def double(v: Gn) -> Gn:
            ...     Gn.require_vector(v)
            ...     return 2 * v
            >>> double(1 * e_1) == 2 * e_1
            True
            >>> double(e_1 ^ e_2)  # doctest: +ELLIPSIS
            Traceback (most recent call last):
                ...
            ValueError: double (...) takes a vector (grade 1); got a non-vector: ...
        """
        if not value.is_vector():
            raise ValueError(
                f"{describe_caller()} takes a vector (grade 1); "
                f"got a non-vector: {value!r}"
            )

    @staticmethod
    @validation_guard
    def require_vectors(vectors: Sequence[MultiVectorBase]) -> None:
        """Raise ``ValueError`` unless ``vectors`` is a non-empty sequence of vectors.

        :meth:`require_vector` applied to each member, after a check that the
        sequence is not empty.  The message names the calling function, as
        :meth:`require_vector`'s does.

        Args:
            vectors: the values to check.

        Raises:
            ValueError: on an empty sequence, or on the first member that is not
                homogeneous of grade 1.

        Examples:
            >>> from gacalc.gn import Gn, e_1, e_2
            >>> def total(vectors: list[Gn]) -> Gn:
            ...     Gn.require_vectors(vectors)
            ...     return sum(vectors, start=Gn.zero())
            >>> total([1 * e_1, 1 * e_2]) == 1 * e_1 + 1 * e_2
            True
            >>> total([])  # doctest: +ELLIPSIS
            Traceback (most recent call last):
                ...
            ValueError: total (...) needs at least one vector
        """
        if len(vectors) == 0:
            raise ValueError(f"{describe_caller()} needs at least one vector")
        value: MultiVectorBase
        for value in vectors:
            MultiVectorBase.require_vector(value)

    @staticmethod
    @validation_guard
    def require_rotation_endpoints(
        from_vector: MultiVectorBase,
        to_vector: MultiVectorBase,
    ) -> None:
        """Raise ``ValueError`` unless ``from_vector`` and ``to_vector`` can bound a
        rotation: both vectors, and either both zero or both nonzero.

        The shared rule for every "rotate ``a`` to ``b``" factory.  A rotation from
        the zero vector to the zero vector is the identity (each factory handles that
        case).  A rotation from the zero vector to a nonzero vector, or from a nonzero
        vector to zero, has no direction at one end, so it is an error.

        Args:
            from_vector: the vector the rotation starts from.
            to_vector: the vector the rotation ends at.

        Raises:
            ValueError: if either is not a vector, or exactly one of them is zero.

        Examples:
            >>> from gacalc.g3 import Vector, e_1
            >>> Vector.require_rotation_endpoints(1 * e_1, 2 * e_1)
            >>> Vector.require_rotation_endpoints(Vector.zero(), Vector.zero())
            >>> Vector.require_rotation_endpoints(Vector.zero(), 1 * e_1)
            ... # doctest: +ELLIPSIS
            Traceback (most recent call last):
                ...
            ValueError: <module> (...): cannot rotate between the zero vector and ...
        """
        MultiVectorBase.require_vectors((from_vector, to_vector))
        from_is_zero: bool = from_vector == type(from_vector).zero()
        to_is_zero: bool = to_vector == type(to_vector).zero()
        if from_is_zero != to_is_zero:
            raise ValueError(
                f"{describe_caller()}: cannot rotate between the zero vector and a "
                "nonzero vector -- the zero vector has no direction (a rotation from "
                "zero to zero is the identity)"
            )

    @staticmethod
    @validation_guard
    def require_not_opposite(
        from_vector: MultiVectorBase,
        to_vector: MultiVectorBase,
    ) -> None:
        """Raise ``ValueError`` if the two nonzero vectors point in opposite directions.

        A rotation from ``a`` to ``b`` turns in the plane the two span.  Opposite
        vectors are a half turn apart and span no plane, so every plane through them
        would do and none is singled out: the versor ``b * a + |a| * |b|`` is zero.
        Vectors known to be parallel whose signs are not known (two unsigned symbols
        on one axis) pass, since they may point the same way.

        Args:
            from_vector: the nonzero vector the rotation starts from.
            to_vector: the nonzero vector the rotation ends at.

        Raises:
            ValueError: if ``to_vector`` is a negative multiple of ``from_vector``.

        Examples:
            >>> from gacalc.g3 import Vector, e_1, e_2
            >>> Vector.require_not_opposite(1 * e_1, 2 * e_1)
            >>> Vector.require_not_opposite(1 * e_1, 1 * e_2)
            >>> Vector.require_not_opposite(1 * e_1, -2 * e_1)
            ... # doctest: +ELLIPSIS
            Traceback (most recent call last):
                ...
            ValueError: <module> (...): from_vector and to_vector point in opposite ...
        """
        product: MultiVectorBase = to_vector * from_vector
        # A bivector part means the two span a plane; the scalar part is their dot
        # product, negative exactly when parallel vectors point opposite ways.
        if all(blade == () for blade in product.to_blade_dict()) and (
            sympy.sympify(product.scalar_part()).is_negative
        ):
            raise ValueError(
                f"{describe_caller()}: from_vector and to_vector point in opposite "
                "directions (a half turn apart), so they single out no plane of "
                f"rotation: {from_vector!r}, {to_vector!r}"
            )

    def implied_minimal_number_of_dimensions(self) -> int:
        """The dimension of the smallest coordinate space that holds this vector.

        That is the highest basis index the vector uses: ``3 * e_1 + 4 * e_3`` needs
        ``e_1 … e_3``, so 3.  A coefficient of ``0`` does not count, so the zero vector
        gives 0.  The result depends only on the value, not on its type: a 𝒢₃ vector
        lying along ``e_1`` gives 1.  The dimension-agnostic ``Gn`` uses this as its
        ``n`` where a specialized type would use its fixed ``DIMENSION``.

        Returns:
            int: the highest basis index with a nonzero coefficient, or 0 for zero.

        Raises:
            ValueError: if the value is not a vector (grade 1).

        Examples:
            >>> from gacalc.gn import e_1, e_2, e_3
            >>> (3 * e_1 + 4 * e_3).implied_minimal_number_of_dimensions()
            3
            >>> (2 * e_2).implied_minimal_number_of_dimensions()
            2
            >>> (e_1 * e_2).implied_minimal_number_of_dimensions()  # doctest: +ELLIPSIS
            Traceback (most recent call last):
                ...
            ValueError: ...implied_minimal_number_of_dimensions (...) takes a vector ...
        """
        MultiVectorBase.require_vector(self)
        # A vector's blades are the one-index tuples (i,), one per nonzero coefficient.
        return max((index for (index,) in self.to_blade_dict()), default=0)

    def is_bivector(self) -> bool:
        """True iff A is homogeneous of grade 2 (a bivector); ``zero`` qualifies.

        Returns:
            bool: ``True`` iff A is homogeneous of grade 2.

        Examples:
            >>> from gacalc.gn import e_1, e_2
            >>> (e_1 * e_2).is_bivector()  # the unit plane
            True
            >>> (1 * e_1).is_bivector()
            False

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> (a * e_2).is_bivector()  # the geometric product is scalar + bivector
            False
            >>> a.wedge(e_2).is_bivector()   # but the wedge is a pure bivector
            True
        """
        return self.is_homogeneous_of_grade_r(r=2)

    def is_trivector(self) -> bool:
        """True iff A is homogeneous of grade 3 (a trivector); ``zero`` qualifies.

        Returns:
            bool: ``True`` iff A is homogeneous of grade 3.

        Examples:
            >>> from gacalc.gn import e_1, e_2, e_3
            >>> (e_1 * e_2 * e_3).is_trivector()  # the unit volume
            True
            >>> (e_1 * e_2).is_trivector()
            False
            >>> (1 * e_1).wedge(1 * e_1 + 1 * e_2).wedge(1 * e_3).is_trivector()
            True
        """
        return self.is_homogeneous_of_grade_r(r=3)

    def is_orthogonal_to(
        self,
        other: typing.Self,
        float_close_to_zero: bool | None = None,
    ) -> bool:
        """True iff vectors A and B are orthogonal (perpendicular) — the cosine of
        the angle between them is zero.

        For a geometry/trig student: perpendicular vectors meet at a right angle, so
        ``cos(θ) = 0`` (see :meth:`cosine`).  The test is implemented with the inner
        product ``A · B`` — the robust, division-free primitive — because
        ``cos(θ) = 0 ⟺ A · B = 0`` for (nonzero) vectors, without ``cosine``'s 0/0
        edge case.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 9,
        between equations 1.32 and 1.33

        Args:
            other: the other vector.
            float_close_to_zero: ``True`` tests the inner product with a
                floating-point tolerance, ``False`` exactly; ``None`` (the default)
                uses the tolerance when either vector holds floats
                (:func:`resolve_float_tolerance`).  The tolerance is relative to
                the vectors' lengths, ``|A · B| <= 1e-5 * |A| * |B|``, which is
                ``|cos(θ)| <= 1e-5`` (:func:`is_negligible_product`).

        Returns:
            bool: ``True`` iff ``A · B`` is (approximately) zero.

        Examples:
            Perpendicular basis vectors are orthogonal whatever their lengths:

            >>> from gacalc.gn import e_1, e_2
            >>> (1 * e_1).is_orthogonal_to(1 * e_2)
            True
            >>> (1 * e_1).is_orthogonal_to(5 * e_2)
            True
            >>> (1 * e_1).is_orthogonal_to(1 * e_1 + 1 * e_2)  # 45 degrees apart
            False

            >>> (3 * e_1 + 4 * e_2).is_orthogonal_to(-4 * e_1 + 3 * e_2)  # right angle
            True
            >>> (3 * e_1 + 4 * e_2).is_orthogonal_to(1 * e_1)  # not perpendicular
            False

        Raises:
            ValueError: if either operand is the zero vector — the angle is undefined,
                so orthogonality is too (matches the Lean proofs' nonzero hypothesis).
            ValueError: if either operand is not a vector (grade 1).
        """

        # TODO - defined for vectors only right now, it's probably defined more
        # generally later in the book
        MultiVectorBase.require_vectors((self, other))
        if self == type(self).zero() or other == type(other).zero():
            raise ValueError(
                "orthogonality (the angle) is undefined for the zero vector"
            )

        return bool(
            is_negligible_product(self.inner_product(other), (self, other))
            if resolve_float_tolerance(float_close_to_zero, (self, other))
            else (self.inner_product(other) == type(self).zero())
        )

    def is_parallel_to(
        self,
        other: typing.Self,
        float_close_to_zero: bool | None = None,
    ) -> bool:
        """True iff vectors A and B are parallel — the sine of the angle between
        them is zero (equivalently, their outer product ``A ∧ B`` is zero: they are
        linearly dependent).

        For a geometry/trig student: parallel vectors point the same way (or exactly
        opposite), so they enclose no angle and ``sin(θ) = 0`` (see :meth:`abs_sin`).
        The test is implemented with the outer product ``A ∧ B`` — the robust,
        division-free primitive — since ``sin(θ) = 0 ⟺ A ∧ B = 0``.  ``A ∧ B = 0``
        iff A and B span no area, so this holds for both same-direction and
        anti-parallel vectors. For vectors with ``A ≠ 0``, the equivalence
        ``A ∧ B = 0 ⟺ B = k * A`` is machine-checked as ``wedge_eq_zero_iff_parallel``
        in ``proofs/GacalcProofs/Predicates3D.lean`` (and its 2D twin in
        ``Predicates2D.lean``).

        Args:
            other: the other vector.
            float_close_to_zero: ``True`` tests the wedge with a floating-point
                tolerance, ``False`` exactly; ``None`` (the default) uses the
                tolerance when either vector holds floats
                (:func:`resolve_float_tolerance`).

        Returns:
            bool: ``True`` iff ``A ∧ B`` is (approximately) zero.

        Examples:
            A basis vector is parallel to any multiple of itself, and not to a
            different basis vector:

            >>> from gacalc.gn import e_1, e_2
            >>> (1 * e_1).is_parallel_to(3 * e_1)
            True
            >>> (1 * e_1).is_parallel_to(-2 * e_1)
            True
            >>> (1 * e_1).is_parallel_to(1 * e_2)
            False

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> a.is_parallel_to(2 * a)        # same direction
            True
            >>> a.is_parallel_to(-1 * a)       # anti-parallel still counts (sin = 0)
            True
            >>> a.is_parallel_to(-4 * e_1 + 3 * e_2)   # perpendicular -> not parallel
            False
            >>> af: Gn = 3.0 * e_1 + 4.0 * e_2
            >>> af.is_parallel_to(-2.0 * af, float_close_to_zero=True)
            True

        Raises:
            ValueError: if either operand is the zero vector — parallelism is framed via
                the angle (sine 0), which is undefined there (matches the Lean proofs'
                nonzero hypothesis).
            ValueError: if either operand is not a vector (grade 1).
        """

        # TODO - defined for vectors only right now, it's probably defined more
        # generally later in the book
        MultiVectorBase.require_vectors((self, other))
        if self == type(self).zero() or other == type(other).zero():
            raise ValueError("parallelism (the angle) is undefined for the zero vector")

        wedge: typing.Self = self.outer_product(other)
        if resolve_float_tolerance(float_close_to_zero, (self, other)):
            return is_negligible_product(wedge, (self, other))
        return bool(wedge == type(self).zero())

    def scalar_part(self) -> Real:
        """Scalar part  ⟨A⟩  =  ⟨A⟩₀  — the grade-0 (scalar) component of A.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 4

        Returns:
            Real: the grade-0 coefficient of A (0 if absent).

        Examples:
            A vector has no scalar part; the product of two parallel vectors is
            all scalar part:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2
            >>> (2 + 3 * e_1).scalar_part() == 2
            True
            >>> (1 * e_1).scalar_part() == 0
            True
            >>> ((2 * e_1) * (3 * e_1)).scalar_part() == 6
            True

            In general the scalar part of ``u * v`` is the dot product:

            >>> from gacalc.gn import Gn
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> (u * v).scalar_part() == a_1 * b_1 + a_2 * b_2
            True
        """
        return self.to_blade_dict().get(tuple(), 0)

    def grades(self) -> list[int]:
        """The distinct grades present in A, lowest first: the blade lengths that
        carry a nonzero coefficient (a versor gives ``[0, 2]``).  Empty for ``zero``.

        Returns:
            list[int]: the distinct grades present, in increasing order; empty for
            ``zero``.

        Examples:
            >>> from gacalc.gn import e_1, e_2, MultiVector
            >>> (1 * e_1).grades()
            [1]
            >>> (2 + 3 * e_1 * e_2).grades()
            [0, 2]
            >>> (3 * e_1 * e_2 + 1 * e_1 + 2).grades()
            [0, 1, 2]
            >>> MultiVector.zero().grades()
            []
        """
        return sorted({len(blade) for blade in self.to_blade_dict()})

    def max_grade(self) -> int:
        """The highest grade present in A (its top blade's grade); 0 for ``zero``.

        Returns:
            int: the highest grade present (0 for ``zero``).

        Examples:
            >>> from gacalc.gn import e_1, e_2, e_3, MultiVector
            >>> (2 + 3 * e_1 * e_2).max_grade()
            2
            >>> (1 * e_1 + 1 * e_1 * e_2 * e_3).max_grade()
            3
            >>> MultiVector.zero().max_grade()
            0
        """
        # The zero multivector has no present blades; its max grade is 0 (it is
        # homogeneous of every grade -- see is_homogeneous_of_grade_r) rather than a
        # crash on max([]).
        return max(self.grades(), default=0)

    def reverse(self) -> typing.Self:
        """Reverse  Ã  — reverses the order of the vector factors in each blade,
        giving the grade-``r`` part the reversion sign
        :func:`~gacalc.base.pseudoscalar_squared_sign` (of the grade ``r``;
        ``= (−1)^(r * (r−1)/2)``).

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 5,
        equation 1.19

        Returns:
            Self: the reverse ``Ã`` (each grade-``r`` part scaled by
            :func:`~gacalc.base.pseudoscalar_squared_sign`).

        Examples:
            A vector is unchanged; the unit plane ``e_1 * e_2`` reverses to
            ``e_2 * e_1``, which is its negative:

            >>> from gacalc.gn import e_1, e_2, e_3, a_1, a_2, a_3, b_1, b_2, b_3
            >>> (1 * e_1).reverse() == 1 * e_1
            True
            >>> (e_1 * e_2).reverse() == e_2 * e_1
            True
            >>> (e_1 * e_2).reverse() == -(e_1 * e_2)
            True

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> (a * a).reverse() == a * a      # a scalar is its own reverse
            True
            >>> b: Gn = 5 * e_1 + 10 * e_2
            >>> (b * a).reverse() == a * b      # reversing b*a gives a*b
            True

            For general vectors, reverse flips the order of the factors in every
            blade -- in 2-D and 3-D alike:

            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> (v * u).reverse() == u * v
            True
            >>> u3: Gn = a_1 * e_1 + a_2 * e_2 + a_3 * e_3
            >>> v3: Gn = b_1 * e_1 + b_2 * e_2 + b_3 * e_3
            >>> (v3 * u3).reverse() == u3 * v3
            True
        """

        # supposedly, 1.19 works for simple r-vectors, but because of linearity
        # of the grade operator, it works for all multivectors
        return sum(
            [
                pseudoscalar_squared_sign(r) * self.r_vector_part(r)
                for r in self.grades()
            ],
            start=type(self).zero(),
        )

    def inverse(self) -> typing.Self:
        """Inverse  A⁻¹  =  Ã / ``|A|²``  — for a **blade or versor** (see scope).

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 18

        Scope (this is NOT the general multivector inverse): the formula
        ``Ã/|A|²`` is exact only when ``Ã * A`` is a **scalar** — true for a
        **blade** (a grade-pure simple element: scalar, vector, bivector, or
        trivector/pseudoscalar) and for a **versor** (a product of invertible
        vectors, e.g. a rotor), where ``(Ã/|A|²) * A = Ã * A / |A|² = 1``.  For a
        **general mixed-grade multivector**, ``Ã * A`` has non-scalar parts, so
        this returns a WRONG "inverse".  A general low-dimensional closed form
        exists for 𝒢₂ and 𝒢₃ (Hitzer & Sangwine 2017, via the grade involution
        and the Clifford conjugate) and is proved in
        ``proofs/GacalcProofs/GeneralInverse.lean``, but is not implemented
        here.  ``A A⁻¹ = 1`` is
        machine-checked for the vector, versor, bivector and trivector cases in
        the Lean proof layer (``proofs/GacalcProofs/``).

        (The method is correct for the subset above; the general case is
        unimplemented and **guarded** — a mixed-grade ``A`` raises
        ``RuntimeError`` instead of returning a wrong answer.  The guard is the
        exact condition "``Ã * A`` is a scalar", which subsumes scalar/vector/blade/
        versor in every dimension — unlike a grade-shape test, which cannot spot a
        versor and would wrongly accept a non-simple grade-pure element in 𝒢₄/𝒢₅.
        A good alternative NOT used: trust the graded subtypes — a ``Vector``/
        ``Bivector``/``Trivector``/``Versor`` is a blade/versor by construction, so
        no runtime check is needed on those types; only a raw mixed-grade ``Gn``/
        ``G`` is unsafe.  The general low-dim closed form is proved in
        ``proofs/GacalcProofs/GeneralInverse.lean``.)

        Returns:
            Self: the inverse ``A⁻¹ = Ã / |A|²`` (valid for a blade or versor).

        Raises:
            ZeroDivisionError: if ``|A|²`` is zero (A has no inverse).
            RuntimeError: if ``A`` is a mixed-grade multivector (``Ã * A`` not a
                scalar) — the general inverse is not implemented.

        Examples:
            A unit basis vector is its own inverse; the inverse of ``2 * e_1``
            points the same way with length 1/2; the unit plane inverts to its
            negative, because it squares to -1:

            >>> import sympy
            >>> from gacalc.gn import e_1, e_2, a_1, a_2, MultiVector
            >>> (1 * e_1).inverse() == 1 * e_1
            True
            >>> (2 * e_1).inverse() == sympy.Rational(1, 2) * e_1
            True
            >>> (e_1 * e_2).inverse() == -(e_1 * e_2)
            True

            A vector's inverse is the vector divided by its squared length, and
            multiplying back gives 1:

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> a.inverse() == (
            ...     sympy.Rational(3, 25) * e_1 + sympy.Rational(4, 25) * e_2
            ... )
            True
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> u * u.inverse() == MultiVector.one()
            True
            >>> (2 + 1 * e_1).inverse()  # doctest: +ELLIPSIS
            Traceback (most recent call last):
                ...
            RuntimeError: inverse() supports a blade or versor ...
        """
        # Compute the full product Ã * A once — reverse on the LEFT, matching
        # :meth:`magnitude_squared` (= ``self.reverse().scalar_product(self)``
        # = ⟨Ã * A⟩) and the returned inverse ``Ã / |A|²``.  We keep the *whole* product
        # rather than just its scalar part so the non-scalar part is available for the
        # gate below; its scalar part (via :meth:`scalar_part`) is exactly ``|A|²``,
        # and ``a_reverse`` is reused for the returned inverse.
        a_reverse: typing.Self = self.reverse()
        reverse_times_self: typing.Self = a_reverse * self
        # Gate: ``Ã / |A|²`` is a genuine inverse iff ``Ã * A`` is a scalar — then
        # ``A⁻¹ * A = Ã * A / |A|² = 1`` — which holds for a blade or versor.  A
        # non-scalar product means A is a mixed-grade element whose (general) inverse
        # is not implemented.  See :meth:`is_scalar`.  Float input is held to a
        # tolerance (:func:`_is_scalar_up_to_rounding`): a float versor's ``Ã * A``
        # carries rounding residue in its non-scalar coefficients.
        if not (
            reverse_times_self.is_scalar()
            or _is_scalar_up_to_rounding(reverse_times_self)
        ):
            raise RuntimeError(
                "inverse() supports a blade or versor (where Ã * A is a scalar); the "
                "general mixed-grade multivector inverse is not implemented "
                "(the general 𝒢₂/𝒢₃ form is proved in "
                "proofs/GacalcProofs/GeneralInverse.lean)"
            )
        # Keep numeric input numeric: a ``float`` |A|² stays a float so the
        # reciprocal doesn't leak sympy into numeric pipelines.  For an ``int``
        # (e.g. a unit blade, |A|² == 1) sympify first, so ``int ** -1`` keeps the
        # exact Rational instead of silently degrading to a float; symbolic |A|²
        # stays symbolic.  (Mirrors the numeric/symbolic split in ``magnitude``.)
        mag_sq: Real = reverse_times_self.scalar_part()
        if not isinstance(mag_sq, float):
            mag_sq = sympy.sympify(mag_sq)
        if mag_sq == 0:
            raise ZeroDivisionError("cannot invert a zero-magnitude multivector")
        return a_reverse * (mag_sq ** (-1))

    # dual returns MultiVectorBase (not Self) for the same reason as even_part/
    # odd_part below: it maps grade r -> grade n−r, a *different* grade, so a
    # fixed-dimension graded override narrows the return to the resolved type
    # (Bivector.dual -> Vector) -- an override that -> Self would forbid.  The
    # full class G_n keeps -> Self (all grades); Gn inherits this base.
    def dual(self, n: int) -> MultiVectorBase:
        """Dual  A* =  A * I⁻¹  — multiplication by the inverse unit pseudoscalar I,
        mapping a grade-r part to grade n−r.

        Args:
            n: the dimension of the algebra (fixes the pseudoscalar I).

        Returns:
            MultiVectorBase: the dual ``A * I⁻¹`` (grade r ↦ grade n−r).

        Examples:
            In 3-D the dual of the plane ``e_1 * e_2`` is its normal ``e_3``, and
            the dual of a vector is the plane perpendicular to it:

            >>> from gacalc.gn import e_1, e_2, e_3
            >>> (e_1 * e_2).dual(3) == 1 * e_3
            True
            >>> (1 * e_1).dual(3) == -(e_2 * e_3)
            True

            In 2-D the dual of a vector is again a vector, turned a quarter turn:

            >>> (1 * e_1).dual(2) == -1 * e_2
            True
        """
        return self * type(self).unit_pseudoscalar(n).inverse()

    # even_part/odd_part return MultiVectorBase (not Self): the even/odd part of a
    # single-grade type is a *different* grade (e.g. a vector's even part is the
    # scalar 0), so the generated graded overrides narrow the return to that
    # resolved type (Vector.even_part -> Scalar) -- an override that -> Self
    # would forbid.  Gn/the full class G_n stay their own type via their overrides.
    def even_part(self) -> MultiVectorBase:
        """Even part  A⁺  =  ⟨A⟩₀ + ⟨A⟩₂ + …  — the sum of the even-grade parts.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 8

        Returns:
            MultiVectorBase: the sum of the even-grade (0, 2, …) parts of A.

        Examples:
            The scalar and bivector parts are kept, the vector part dropped; the
            product of two vectors is all even:

            >>> from gacalc.gn import e_1, e_2
            >>> (2 + 3 * e_1 + 4 * e_1 * e_2).even_part() == 2 + 4 * e_1 * e_2
            True
            >>> from gacalc.gn import Gn
            >>> R: Gn = (1 * e_1) * (1 * e_1 + 1 * e_2)
            >>> R.even_part() == R
            True
        """
        return sum(
            [self.r_vector_part(g) for g in self.grades() if g % 2 == 0],
            start=type(self).zero(),
        )

    def odd_part(self) -> MultiVectorBase:
        """Odd part  A⁻  =  ⟨A⟩₁ + ⟨A⟩₃ + …  — the sum of the odd-grade parts.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 8

        Returns:
            MultiVectorBase: the sum of the odd-grade (1, 3, …) parts of A.

        Examples:
            Only the vector (and trivector) parts are kept:

            >>> from gacalc.gn import e_1, e_2, e_3, MultiVector
            >>> (2 + 3 * e_1 + 4 * e_1 * e_2).odd_part() == 3 * e_1
            True
            >>> ((1 * e_1) * (1 * e_1 + 1 * e_2)).odd_part() == MultiVector.zero()
            True
            >>> (1 * e_1 + 5 * e_1 * e_2 * e_3).odd_part() == (
            ...     1 * e_1 + 5 * e_1 * e_2 * e_3
            ... )
            True
        """
        return sum(
            [self.r_vector_part(g) for g in self.grades() if g % 2 == 1],
            start=type(self).zero(),
        )

    def cosine(self, other: MultiVectorBase) -> Real:
        """Cosine of the angle between A and B:  cos(θ) = (Ã ∗ B) / (``|A|`` * ``|B|``).

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 14,
        equation 1.53b

        Args:
            other: the other multivector.

        Returns:
            Real: the cosine ``cos(θ) = (Ã ∗ B) / (|A| * |B|)``.

        Examples:
            Only the directions matter, not the lengths: perpendicular gives 0,
            same direction 1, opposite -1, and 45 degrees ``sqrt(2)/2``:

            >>> import sympy
            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2, MultiVector
            >>> (1 * e_1).cosine(1 * e_2) == 0
            True
            >>> (1 * e_1).cosine(5 * e_1) == 1
            True
            >>> (1 * e_1).cosine(-2 * e_1) == -1
            True
            >>> (1 * e_1).cosine(1 * e_1 + 1 * e_2) == sympy.sqrt(2) / 2
            True

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> a.cosine(a) == 1                    # a vector with itself -> 1
            True
            >>> a.cosine(-4 * e_1 + 3 * e_2) == 0   # a right angle -> 0
            True
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> MultiVector.from_real(u.cosine(v) * abs(u) * abs(v)) == u.dot(v)
            True

        Raises:
            ValueError: if ``self`` or ``other`` is the zero vector — the angle (hence
                its cosine) is undefined there; mirrors the Lean proofs' nonzero
                hypothesis on the sine/cosine theorems.
        """
        if self == type(self).zero() or other == type(other).zero():
            raise ValueError("cosine (the angle) is undefined for the zero vector")
        return (
            self.reverse().scalar_product(other)
            * (abs(self) ** (-1))
            * (abs(other) ** (-1))
        )

    def abs_sin(self, other: MultiVectorBase) -> Real:
        """Unsigned sine of the angle between A and B:  ``|A ∧ B| / (|A| * |B|)``.

        The non-negative, any-dimension companion to :meth:`cosine`.  By Lagrange's
        identity ``‖A ∧ B‖² = ‖A‖²‖B‖² − (A ∗ B)²`` the two satisfy
        ``cosine² + abs_sin² == 1`` for vectors
        (<https://en.wikipedia.org/wiki/Lagrange%27s_identity>; the Hestenes dot/
        magnitude relation ``|A ∧ B| = |A| * |B| * sin(θ)`` is the companion of
        ``cosine``'s H&S p. 14, eq. 1.53b).  Float input stays a float; int and
        symbolic stay exact (via :meth:`magnitude`).

        The *signed* (oriented) sine exists only in 𝒢₂, where two vectors have a
        single turn direction; see ``gacalc.g2.Vector.sine``.

        Args:
            other: the other multivector.

        Returns:
            Real: the unsigned sine ``|A ∧ B| / (|A| * |B|)``.

        Examples:
            Only the directions matter: perpendicular gives 1, parallel 0, and
            45 degrees ``sqrt(2)/2``:

            >>> import sympy
            >>> from gacalc.gn import e_1, e_2
            >>> (1 * e_1).abs_sin(3 * e_2) == 1
            True
            >>> (1 * e_1).abs_sin(4 * e_1) == 0
            True
            >>> (1 * e_1).abs_sin(1 * e_1 + 1 * e_2) == sympy.sqrt(2) / 2
            True

            With :meth:`cosine` it satisfies ``cos(θ)**2 + sin(θ)**2 = 1``:

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> b: Gn = 1 * e_1 + 2 * e_2
            >>> sympy.simplify(a.cosine(b) ** 2 + a.abs_sin(b) ** 2) == 1
            True

        Raises:
            ValueError: if ``self`` or ``other`` is the zero vector — the angle (hence
                its sine) is undefined there (matches :meth:`cosine` and the Lean
                proofs' nonzero hypothesis).
        """
        if self == type(self).zero() or other == type(other).zero():
            raise ValueError("abs_sin (the angle) is undefined for the zero vector")
        return (
            abs(self.outer_product(other)) * (abs(self) ** (-1)) * (abs(other) ** (-1))
        )

    @classmethod
    def project(
        cls,
        onto: MultiVectorBase | Sequence[MultiVectorBase],
    ) -> ComposableFunction[MultiVectorBase]:
        """Projection  P_B(A)  =  (A · B) * B⁻¹  — the component of A lying in the
        subspace represented by the blade B (``onto``).

        A projection discards the rejected part, so it is **not invertible**: this
        returns a :class:`~gacalc.functions.ComposableFunction` (labelled, composable
        into a pipeline) — not an ``InvertibleFunction``.  The return is typed at
        ``MultiVectorBase`` (the closure acts generically); a caller wanting the
        concrete type (``ComposableFunction[Vector]``) can cast at the use site.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 18,
        equations 2.9a, 2.9b, 2.9c.  For an r-vector A and an s-blade B, the
        closed form 2.9c ``(A · B) * B⁻¹`` holds when ``r ≤ s``; when ``r > s``, A has
        no part inside B and the projection is 0.

        Args:
            onto: the blade B to project onto — a multivector, or a sequence of
                vectors (wedged into a blade first).

        Returns:
            gacalc.functions.ComposableFunction[MultiVectorBase]: the
            (non-invertible) projection ``A ↦ (A · B) * B⁻¹``.

        Raises:
            TypeError: if ``onto`` is neither a multivector nor a sequence of them.
            ValueError: if ``onto`` is zero, a plain number or of several grades, or
                a sequence that is empty or holds a non-vector.

        Examples:
            Projecting onto the natural basis keeps one coordinate. Only the
            direction of ``onto`` matters, not its length (or its sign), so
            projecting onto ``3 * e_1`` or ``-1 * e_1`` gives the same result:

            >>> from gacalc.gn import e_1, e_2, a_1, a_2, b_1, b_2, MultiVector
            >>> MultiVector.project(onto=e_1)(1 * e_1 + 2 * e_2) == 1 * e_1
            True
            >>> MultiVector.project(onto=3 * e_1)(1 * e_1 + 2 * e_2) == 1 * e_1
            True
            >>> MultiVector.project(onto=-1 * e_1)(1 * e_1 + 2 * e_2) == 1 * e_1
            True
            >>> MultiVector.project(onto=e_2)(1 * e_1 + 2 * e_2) == 2 * e_2
            True

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> MultiVector.project(onto=e_1)(a) == 3 * e_1       # the e_1 component
            True
            >>> MultiVector.project(onto=2 * e_1)(a) == 3 * e_1  # axis scale ignored
            True
            >>> MultiVector.project(onto=e_1)(2 * a) == 6 * e_1  # linear in the input
            True
            >>> MultiVector.project(onto=[1 * e_1])(a) == 3 * e_1  # a one-vector span
            True
            >>> MultiVector.project(onto=[1 * e_1, 1 * e_2])(a) == a  # whole plane
            True

            A blade of higher grade than B has no part inside B, so it projects to 0:

            >>> MultiVector.project(onto=e_1)(e_1 ^ e_2) == MultiVector.zero()
            True

            A value of several grades projects grade by grade:

            >>> MultiVector.project(onto=e_1)(2 + 1 * e_1 + 3 * e_2) == 2 + 1 * e_1
            True

            Projection and rejection split a vector into its parallel and
            perpendicular parts, which sum back to it (shown for general 2-D vectors):

            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> v == MultiVector.project(onto=u)(v) + MultiVector.reject(away_from=u)(v)
            True
        """
        if isinstance(onto, Sequence):

            def is_multivector_sequence(
                val: Sequence[object],
            ) -> TypeIs[Sequence[MultiVectorBase]]:
                return all(isinstance(x, MultiVectorBase) for x in val)

            if is_multivector_sequence(onto):
                return cls.project(cls.outer_product_of_vectors(*onto))

        if not isinstance(onto, MultiVectorBase):
            raise TypeError(
                "project projects onto a multivector or a sequence of vectors; "
                f"got {onto!r}"
            )
        if onto == type(onto).zero() or onto.is_scalar() or not onto.is_r_vector():
            raise ValueError(
                f"project projects onto a nonzero blade of grade 1 or more; got {onto}"
            )

        blade: MultiVectorBase = onto

        def project_r_vector(part: MultiVectorBase, r: int) -> MultiVectorBase:
            if r == 0:  # 2.9b
                return part
            if r > blade.max_grade():
                # An r-vector has no part inside a blade of lower grade s: the
                # projection is an outermorphism, so it maps the r-vector to a
                # wedge of r vectors in an s-dimensional subspace, which is 0.
                # Eq. 2.9c does not apply here, because the Hestenes inner
                # product A · B is the nonzero grade-(r - s) part of A * B.
                return type(part).zero()
            # 2.9c, for r <= s.  The generic product type can widen (Vector *
            # Bivector -> G, since that product could carry a grade-3 part, which
            # is identically zero for a projection), so keep grade r only.
            return ((part.dot(blade)) * blade.inverse()).r_vector_part(r)

        def fn(value: MultiVectorBase) -> MultiVectorBase:
            # Projection is linear, so a value of several grades projects grade by
            # grade.  It preserves each grade, so the result fits the value's type.
            blades: dict[Blade, Real] = {}
            r: int
            for r in value.grades():
                blades.update(
                    project_r_vector(value.r_vector_part(r), r).to_blade_dict()
                )
            return type(value).from_blade_dict(blades)

        return ComposableFunction(
            fn,
            latex_repr=function_label(
                r"\operatorname{proj}",
                [onto._repr_latex_().strip("$")],
            ),
            linearity=Linearity.LINEAR,
        )

    @classmethod
    def reject(
        cls,
        away_from: MultiVectorBase | Sequence[MultiVectorBase],
    ) -> ComposableFunction[MultiVectorBase]:
        """Rejection  P_B^⊥(A)  =  (A ∧ B) B⁻¹  — the component of A orthogonal to
        the subspace represented by the blade B (``away_from``).

        Like :meth:`project`, a rejection discards information and is **not
        invertible**: it returns a :class:`~gacalc.functions.ComposableFunction`.

        from Hestenes and Sobczyk, Clifford Algebra to Geometric Calculus, page 18

        Args:
            away_from: the blade B to reject from — a multivector, or a sequence
                of vectors (wedged into a blade first).

        Returns:
            gacalc.functions.ComposableFunction[MultiVectorBase]: the
            (non-invertible) rejection ``A ↦ (A ∧ B) B⁻¹``.

        Examples:
            Rejecting from a basis vector drops that coordinate and keeps the
            perpendicular rest. As with :meth:`project`, only the direction of
            ``away_from`` matters, so ``e_1`` and ``3 * e_1`` agree:

            >>> from gacalc.gn import e_1, e_2, MultiVector
            >>> MultiVector.reject(away_from=e_1)(1 * e_1 + 2 * e_2) == 2 * e_2
            True
            >>> MultiVector.reject(away_from=3 * e_1)(1 * e_1 + 2 * e_2) == 2 * e_2
            True
            >>> MultiVector.reject(away_from=e_1)(1 * e_1 + 2 * e_2).is_orthogonal_to(
            ...     1 * e_1
            ... )
            True

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2
            >>> MultiVector.reject(away_from=e_1)(a) == 4 * e_2  # orthogonal to e_1
            True
            >>> MultiVector.reject(away_from=e_1)(2 * a) == 8 * e_2  # linear in input
            True
            >>> MultiVector.reject(away_from=[1 * e_1])(a) == 4 * e_2  # one-vector span
            True
            >>> MultiVector.reject(
            ...     away_from=[1 * e_1, 1 * e_2]
            ... )(a) == MultiVector.zero()
            True

            For general 2-D vectors the rejection is perpendicular to ``away_from``:

            >>> from gacalc.gn import a_1, a_2, b_1, b_2
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> MultiVector.reject(away_from=u)(v).dot(u) == MultiVector.zero()
            True

        Raises:
            ValueError: if ``away_from`` is neither a vector nor a bivector.
        """

        def r(value: MultiVectorBase) -> MultiVectorBase:
            MultiVectorBase.require_vector(value)
            assert isinstance(away_from, MultiVectorBase)  # to satisfy type checking
            rejected: MultiVectorBase = (value.wedge(away_from)) * away_from.inverse()
            # Rejection of a vector is a vector, but the raw product widens the
            # container in 3D+ (e.g. Vector wedge Vector -> Bivector, times a
            # vector inverse -> the odd part G with an identically-zero grade-3
            # term).  Narrow back to the operand's grade and rebuild as its type --
            # the same grade-preservation base.project does -- so reject stays in
            # the operand's type (Vector, not G) as documented.
            return type(value).from_blade_dict(
                rejected.r_vector_part(1).to_blade_dict()
            )

        def rejection(blade: MultiVectorBase) -> ComposableFunction[MultiVectorBase]:
            return ComposableFunction(
                r,
                latex_repr=function_label(
                    r"\operatorname{rej}",
                    [blade._repr_latex_().strip("$")],
                ),
                linearity=Linearity.LINEAR,
            )

        match away_from:
            case [*sequence]:
                return cls.reject(cls.outer_product_of_vectors(*sequence))
            case MultiVectorBase() as away_from_vector if away_from_vector.is_vector():
                return rejection(away_from_vector)
            case MultiVectorBase() as away_from_bivector if (
                away_from_bivector.is_bivector()
            ):
                return rejection(away_from_bivector)
            case _:
                raise ValueError(
                    f"reject rejects away from a vector or a bivector; got {away_from}"
                )

    @classmethod
    def reflect(
        cls,
        across: MultiVectorBase | Sequence[MultiVectorBase],
    ) -> InvertibleFunction[MultiVectorBase]:
        """Reflection across the subspace (blade) ``across``  —  the projection
        minus the rejection,  P_B(A) − P_B^⊥(A).

        A reflection is an **involution** (reflecting twice is the identity), so
        unlike :meth:`project` / :meth:`reject` it *is* invertible: this returns an
        :class:`~gacalc.functions.InvertibleFunction` whose inverse is itself.

        Args:
            across: the blade to reflect across — a multivector, or a sequence of
                vectors (wedged into a blade first).

        Returns:
            gacalc.functions.InvertibleFunction[MultiVectorBase]: the reflection
            ``P_B(A) − P_B^⊥(A)``, an involution (its own inverse).

        Examples:
            Reflecting across ``e_1`` in the plane flips the other component; only
            the direction of ``across`` matters, and reflecting twice gives back
            the original:

            >>> from gacalc.gn import e_1, e_2, e_3, MultiVector
            >>> MultiVector.reflect(across=e_1)(1 * e_1 + 2 * e_2) == 1 * e_1 - 2 * e_2
            True
            >>> MultiVector.reflect(across=5 * e_1)(1 * e_1 + 2 * e_2) == (
            ...     1 * e_1 - 2 * e_2
            ... )
            True
            >>> MultiVector.reflect(across=e_1)(1 * e_1 - 2 * e_2) == 1 * e_1 + 2 * e_2
            True

            >>> from gacalc.gn import Gn
            >>> a: Gn = 3 * e_1 + 4 * e_2 + 5 * e_3
            >>> MultiVector.reflect(across=e_1)(a) == 3 * e_1 - 4 * e_2 - 5 * e_3
            True
            >>> MultiVector.reflect(across=e_2)(a) == -3 * e_1 + 4 * e_2 - 5 * e_3
            True
            >>> MultiVector.reflect(across=e_3)(a) == -3 * e_1 - 4 * e_2 + 5 * e_3
            True

            Across a plane -- a bivector, or a sequence of vectors wedged into one
            (a one-vector span reflects across that vector's line):

            >>> MultiVector.reflect(across=e_1 * e_2)(a) == 3 * e_1 + 4 * e_2 - 5 * e_3
            True
            >>> MultiVector.reflect(across=[1 * e_2, 1 * e_3])(a) == (
            ...     -3 * e_1 + 4 * e_2 + 5 * e_3
            ... )
            True
            >>> MultiVector.reflect(across=[1 * e_1])(a) == MultiVector.reflect(
            ...     across=e_1
            ... )(a)
            True

            For general 2-D vectors a reflection keeps the length:

            >>> from gacalc.gn import a_1, a_2, b_1, b_2
            >>> u: Gn = a_1 * e_1 + a_2 * e_2
            >>> v: Gn = b_1 * e_1 + b_2 * e_2
            >>> w: MultiVectorBase = MultiVector.reflect(across=u)(v)
            >>> w.dot(w) == v.dot(v)
            True

        Raises:
            ValueError: if ``across`` is neither a vector nor a bivector, or (when the
                reflection is applied) if the value reflected is not a vector.
        """

        def reflection(blade: MultiVectorBase) -> InvertibleFunction[MultiVectorBase]:
            components_in_plane: ComposableFunction[MultiVectorBase] = cls.project(
                blade
            )
            components_exterior_to_plane: ComposableFunction[MultiVectorBase] = (
                cls.reject(blade)
            )

            def r(value: MultiVectorBase) -> MultiVectorBase:
                MultiVectorBase.require_vector(value)
                return components_in_plane(value) - components_exterior_to_plane(value)

            label: str = function_label(
                r"\operatorname{ref}",
                [blade._repr_latex_().strip("$")],
            )
            # an involution: r is its own inverse, same label for both directions.
            return InvertibleFunction(
                func=r,
                latex_repr=label,
                inverse=r,
                latex_repr_inv=label,
                linearity=Linearity.LINEAR,
            )

        match across:
            case [*sequence]:
                return cls.reflect(cls.outer_product_of_vectors(*sequence))
            case MultiVectorBase() as across_vector if across_vector.is_vector():
                return reflection(across_vector)
            case MultiVectorBase() as across_bivector if across_bivector.is_bivector():
                return reflection(across_bivector)
            case _:
                raise ValueError(
                    f"reflect reflects across a vector or a bivector; got {across}"
                )

    # -- project/reject/reflect pass-through sugar (apply the factory to this value) --
    # ``project``/``reject``/``reflect`` are *factories* returning a function; these
    # apply that function to ``self`` in one call, so ``v.rejected_away_from(b)`` reads
    # better than ``type(v).reject(away_from=b)(v)`` at a one-shot call site.  The
    # factories stay for compose/label/pipeline/Cayley uses.  Typed ``->
    # MultiVectorBase`` here; the generated vector types narrow the return to the
    # concrete vector type (grade-preserving) via @overload -- see
    # tools/gen_specialized.py ``passthrough_method_overrides``.
    def projected_onto(
        self,
        onto: MultiVectorBase | Sequence[MultiVectorBase],
    ) -> MultiVectorBase:
        """Project this value onto the blade ``onto`` — sugar for
        ``project(onto)(self)`` (see :meth:`project`).

        Args:
            onto: the blade to project onto (a multivector or a sequence of
                vectors).

        Returns:
            MultiVectorBase: the projection of ``self`` onto ``onto``.

        Examples:
            Only the direction of ``onto`` matters, not its length:

            >>> from gacalc.g3 import e_1, e_2, e_3
            >>> (1 * e_1 + 2 * e_2).projected_onto(e_1) == 1 * e_1
            True
            >>> (1 * e_1 + 2 * e_2).projected_onto(3 * e_1) == 1 * e_1
            True
            >>> (1 * e_1 + 2 * e_2 + 3 * e_3).projected_onto([1 * e_1, 1 * e_2]) == (
            ...     1 * e_1 + 2 * e_2
            ... )
            True
        """
        return type(self).project(onto)(self)

    def rejected_away_from(
        self,
        away_from: MultiVectorBase | Sequence[MultiVectorBase],
    ) -> MultiVectorBase:
        """Reject this value from the blade ``away_from`` — sugar for
        ``reject(away_from)(self)`` (see :meth:`reject`).

        Args:
            away_from: the blade to reject from (a multivector or a sequence of
                vectors).

        Returns:
            MultiVectorBase: the rejection of ``self`` from ``away_from``.

        Examples:
            What is left after removing the ``away_from`` direction; its length
            does not matter:

            >>> from gacalc.g3 import e_1, e_2, e_3
            >>> (1 * e_1 + 2 * e_2).rejected_away_from(e_1) == 2 * e_2
            True
            >>> (1 * e_1 + 2 * e_2).rejected_away_from(3 * e_1) == 2 * e_2
            True
            >>> (1 * e_1 + 2 * e_2 + 3 * e_3).rejected_away_from(
            ...     [1 * e_1, 1 * e_2]
            ... ) == 3 * e_3
            True
        """
        return type(self).reject(away_from)(self)

    def reflected_across(
        self,
        across: MultiVectorBase | Sequence[MultiVectorBase],
    ) -> MultiVectorBase:
        """Reflect this value across the blade ``across`` — sugar for
        ``reflect(across)(self)`` (see :meth:`reflect`).

        Args:
            across: the blade to reflect across (a multivector or a sequence of
                vectors).

        Returns:
            MultiVectorBase: ``self`` reflected across ``across``.

        Examples:
            The component along ``across`` stays, the rest flips sign:

            >>> from gacalc.g3 import e_1, e_2, e_3
            >>> (1 * e_1 + 2 * e_2).reflected_across(e_1) == 1 * e_1 - 2 * e_2
            True
            >>> (1 * e_1 + 2 * e_2).reflected_across(5 * e_1) == 1 * e_1 - 2 * e_2
            True
            >>> (1 * e_1 + 2 * e_2 + 3 * e_3).reflected_across(
            ...     [1 * e_1, 1 * e_2]
            ... ) == 1 * e_1 + 2 * e_2 - 3 * e_3
            True
        """
        return type(self).reflect(across)(self)

    # -- named measures (pass-through sugar for gacalc.measure; see that module) ----
    # These delegate to the free functions in ``gacalc.measure`` so the high-school
    # measures are discoverable on a vector (``v.area(w)``).  Deferred imports keep the
    # module graph acyclic (``measure`` imports ``base``).  Only the fixed-arity ones
    # are methods; ``content`` takes a sequence and stays a free function.

    def area(self, other: MultiVectorBase) -> Real:
        """The area of the parallelogram on ``self`` and ``other`` -- the student's
        ``|a| * |b| * sin(θ)`` (see :meth:`abs_sin`), computed as ``|a ∧ b|`` (the
        method form of :func:`gacalc.measure.area`).

        Args:
            other: the second vector spanning the parallelogram.

        Returns:
            Real: the (unsigned) area ``|a ∧ b|``.

        Example:
            The unit square has area 1; parallel vectors enclose no area:

            >>> from gacalc.g2 import e_1, e_2
            >>> (1 * e_1).area(1 * e_2)
            1
            >>> (1 * e_1).area(4 * e_1)
            0

            >>> (3 * e_1).area(2 * e_2)
            6
            >>> (3 * e_1).area(2 * e_2) == (2 * e_2).area(3 * e_1)  # unsigned
            True
        """
        from gacalc import measure

        return measure.area(self, other)

    def volume(self, b: MultiVectorBase, c: MultiVectorBase) -> Real:
        """The volume of the parallelepiped on ``self``, ``b``, ``c`` -- the method
        form of :func:`gacalc.measure.volume`.

        Args:
            b: the second edge vector.
            c: the third edge vector.

        Returns:
            Real: the (unsigned) volume of the parallelepiped.

        Examples:
            The unit cube has volume 1, a 2-by-3-by-4 box 24, and three vectors in
            one plane enclose no volume:

            >>> from gacalc.g3 import e_1, e_2, e_3
            >>> (1 * e_1).volume(1 * e_2, 1 * e_3)
            1
            >>> (2 * e_1).volume(3 * e_2, 4 * e_3)
            24
            >>> (1 * e_1).volume(1 * e_2, 1 * e_1 + 1 * e_2)
            0

            Shearing an edge along another does not change the volume:

            >>> (1 * e_1).volume(1 * e_1 + 1 * e_2, 1 * e_3)
            1
        """
        from gacalc import measure

        return measure.volume(self, b, c)

    def signed_area(self, other: MultiVectorBase) -> Real:
        """The signed (oriented) area of ``self`` and ``other`` -- the method form of
        :func:`gacalc.measure.signed_area` (the 2-D determinant; needs 2-D vectors).

        Args:
            other: the second vector.

        Returns:
            Real: the signed area (the 2-D determinant; negative when ``other`` is
            clockwise from ``self``).

        Example:
            Counterclockwise from ``e_1`` to ``e_2`` is positive; the other way
            round is negative:

            >>> from gacalc.g2 import e_1, e_2
            >>> (1 * e_1).signed_area(1 * e_2)
            1
            >>> (1 * e_2).signed_area(1 * e_1)
            -1

            >>> from gacalc.g2 import Vector
            >>> a: Vector = 2 * e_1 + 1 * e_2
            >>> b: Vector = 1 * e_1 + 3 * e_2
            >>> a.signed_area(b)
            5
            >>> b.signed_area(a)
            -5
        """
        from gacalc import measure

        return measure.signed_area(self, other)

    def signed_volume(self, b: MultiVectorBase, c: MultiVectorBase) -> Real:
        """The signed (oriented) volume of ``self``, ``b``, ``c`` -- the method form
        of :func:`gacalc.measure.signed_volume` (3-D determinant; needs 3-D vectors).

        Args:
            b: the second edge vector.
            c: the third edge vector.

        Returns:
            Real: the signed volume (the 3-D determinant).

        Examples:
            The right-handed order ``e_1, e_2, e_3`` is positive; swapping two edges
            flips the sign:

            >>> from gacalc.g3 import e_1, e_2, e_3
            >>> (1 * e_1).signed_volume(1 * e_2, 1 * e_3)
            1
            >>> (1 * e_2).signed_volume(1 * e_1, 1 * e_3)
            -1
            >>> (1 * e_1 + 2 * e_2).signed_volume(3 * e_2, 1 * e_1 + 4 * e_3)
            12
        """
        from gacalc import measure

        return measure.signed_volume(self, b, c)

    # -- vector calculus (pass-through sugar for gacalc.vectorcalc) -----------------

    def cross(self, other: MultiVectorBase) -> MultiVectorBase:
        """The cross product ``self × other`` -- the method form of
        :func:`gacalc.vectorcalc.cross` (``= (self ∧ other) I₃⁻¹``; 3-D vectors).

        Args:
            other: the second vector.

        Returns:
            MultiVectorBase: the cross product ``self × other`` (a 3-D vector).

        Example:
            >>> from gacalc.g3 import e_1, e_2, e_3
            >>> (1 * e_1).cross(1 * e_2) == 1 * e_3
            True

            Swapping the order flips the result, and parallel vectors give zero:

            >>> from gacalc.g3 import Vector
            >>> (1 * e_2).cross(1 * e_1) == -1 * e_3
            True
            >>> (1 * e_1).cross(2 * e_1) == Vector.zero()
            True
            >>> (1 * e_1 + 2 * e_2 + 3 * e_3).cross(4 * e_1 + 5 * e_2 + 6 * e_3) == (
            ...     -3 * e_1 + 6 * e_2 - 3 * e_3
            ... )
            True
        """
        from gacalc import vectorcalc

        return vectorcalc.cross(self, other)

    @staticmethod
    def identity() -> InvertibleFunction[MultiVectorBase]:
        """The identity transform — its own inverse, ``LINEAR``, labelled ``I``.

        Returns:
            gacalc.functions.InvertibleFunction[MultiVectorBase]: the identity map
            (its own inverse).

        Examples:
            Every input comes back unchanged:

            >>> from gacalc.gn import e_1, e_2, MultiVector
            >>> MultiVector.identity()(1 * e_1 + 2 * e_2) == 1 * e_1 + 2 * e_2
            True
            >>> MultiVector.identity()(e_1 * e_2) == e_1 * e_2
            True
        """

        def i(value: MultiVectorBase) -> MultiVectorBase:
            return value

        return InvertibleFunction(
            func=i,
            latex_repr="I",
            inverse=i,
            latex_repr_inv="I",
            linearity=Linearity.LINEAR,
        )

    @classmethod
    def versor_from_vectors(
        cls,
        from_vector: MultiVectorBase,
        to_vector: MultiVectorBase,
    ) -> MultiVectorBase:
        r"""The versor ``R`` taking ``from_vector`` toward ``to_vector``, built from
        the angle bisector.  (``A * B`` is the geometric product, not an
        inner product.)

        Derivation (write ``a = from_vector``, ``b = to_vector``).  Scale each
        input by the *other's* length and add -- this is the half-angle, or
        angle-bisector, vector (:meth:`halfway_vector`)::

            h  =  |b| * a  +  |a| * b

        Both ``|b| * a`` and ``|a| * b`` have length ``|a| * |b|``, so their sum ``h``
        bisects the a->b angle -- it sits the same angle θ/2 from each of ``a``
        and ``b`` (drawn with ``h`` straight up, ``a`` and ``b`` mirror-imaged;
        their lengths may differ, only the directions matter here)::

                            ^   h = |b| * a + |a| * b
            b = to  \       |       / a = from
                     \      |      /
                      \     |     /
                       \θ/2 |θ/2 /
                        \   |   /
                         \  |  /
                          \ | /
                           \|/
                            O

        A versor is the geometric product of two vectors separated by *half* the
        target angle -- so the versor is the bisector times the from-vector::

            h * a  =  (|b| * a + |a| * b) * a
                 =  |b| * (a * a)  +  |a| * (b * a)    # a * a = |a|^2  (a scalar)
                 =  |b| * |a|^2  +  |a| * (b * a)
                 =  |a| * ( |a| * |b|  +  b * a )
                 =  |a| * R

        so  ``R = b * a + |a| * |b|`` = ``h * a / |a|``  -- the leading ``|a|`` is just
        a positive scale that cancels in the sandwich.  And because
        ``|a| * |b| = |b * a|`` (the magnitude of a product of two vectors is the
        product of their magnitudes), this is the compact ``product + |product|``
        form built below -- but that form hides the bisector ``h`` it came from.

        ``R`` is thus the (un-normalized) even multivector ``|a| * |b| + b * a``
        (scalar + bivector): a vector ``v`` rotates by ``R * v * R.inverse()``, which
        equals ``projection_rotation(from, to)(v)`` (in ``transforms``).  Because
        ``R`` is un-normalized, the bare
        ``R * v * R.reverse()`` would also *scale* by ``R.magnitude_squared()``;
        ``R.inverse()`` (= ``R.reverse() / |R|^2``) divides that out, leaving a
        pure rotation.

        Opposite vectors are a half turn apart and single out no plane, so ``R``
        would be zero: that is a ``ValueError`` (:meth:`require_not_opposite`).

        A rotation from the zero vector to the zero vector is the identity, so its
        versor is ``1``; from zero to a nonzero vector (or back) is an error
        (:meth:`require_rotation_endpoints`).

        Args:
            from_vector: the vector the versor rotates *from*.
            to_vector: the vector the versor rotates *toward*.

        Returns:
            MultiVectorBase: the un-normalized versor ``|a| * |b| + b * a`` (scalar +
            bivector); apply it with ``R * v * R.inverse()``.  ``1`` when both
            vectors are zero.

        Raises:
            ValueError: if either argument is not a vector (grade 1), or exactly one
                of them is zero.

        Examples:
            A quarter turn, ``e_1`` to ``e_2``: the versor is ``1 + e_2 * e_1``, and
            it carries ``e_1`` onto ``e_2``:

            >>> from gacalc.g3 import Vector, Versor, e_1, e_2
            >>> R: Versor = Vector.versor_from_vectors(1 * e_1, 1 * e_2)
            >>> R == Versor.one() + (1 * e_2) * (1 * e_1)
            True
            >>> R * (1 * e_1) * R.inverse() == 1 * e_2
            True

            Only the directions matter: aiming at ``3 * e_2`` still carries ``e_1``
            onto ``e_2`` (a rotation does not stretch):

            >>> R = Vector.versor_from_vectors(1 * e_1, 3 * e_2)
            >>> R * (1 * e_1) * R.inverse() == 1 * e_2
            True

            From zero to zero is the identity; from zero to a direction is an error:

            >>> Vector.versor_from_vectors(Vector.zero(), Vector.zero()) == Versor.one()
            True
            >>> Vector.versor_from_vectors(Vector.zero(), 1 * e_2)  # doctest: +ELLIPSIS
            Traceback (most recent call last):
                ...
            ValueError: ...versor_from_vectors (...): cannot rotate between the zero ...
        """
        MultiVectorBase.require_rotation_endpoints(from_vector, to_vector)
        if from_vector == type(from_vector).zero():
            # From zero to zero: the identity rotation, whose versor is 1 (at the
            # versor's own type, the type of the product of two vectors).
            return type(to_vector * from_vector).one()
        MultiVectorBase.require_not_opposite(from_vector, to_vector)
        # |from| * |to| -- the versor's scalar part, making it the half-angle versor.
        # Kept as the *product of two magnitudes* (two simple sqrts), NOT
        # |to from| = sqrt(|to|^2 * |from|^2): the latter is mathematically equal
        # but sympy leaves it as a nested radical it cannot simplify through the
        # sandwich, breaking the symbolic R * v * R^-1 == projection_rotation
        # identity.  No cast
        # needed now that magnitude() is typed Real (int | float | sympy.Expr).
        # (Why the two are equal -- |ab| = |a| * |b| via |a^b| = |a| * |b| * sin(θ) --
        # is demonstrated in notebooks/displayg2areas.py and displayg3measures.py;
        # that the |to from| form regresses this identity was re-confirmed
        # empirically.)
        scale: Real = from_vector.magnitude() * to_vector.magnitude()
        # scalar + bivector -- the versor's grade
        product: MultiVectorBase = to_vector * from_vector
        return product + type(product).from_blade_dict({(): scale})

    @classmethod
    def rotor_from_vectors(
        cls,
        from_vector: MultiVectorBase,
        to_vector: MultiVectorBase,
    ) -> MultiVectorBase:
        r"""The **rotor** taking ``from_vector`` toward ``to_vector``: the versor of
        :meth:`versor_from_vectors`, normalized to unit magnitude, ``R̂ = R / |R|``.

        gacalc's vocabulary: a *versor* is even of any magnitude
        (``R * v * R.inverse()`` rotates); a *rotor* is a unit versor, for which the
        inverse is the reverse, so the textbook sandwich ``R̂ * v * R̂.reverse()``
        rotates with no division.  The two agree exactly --
        ``(R/|R|) * v * (R/|R|)~  =  R * v * R~ / |R|²  =  R * v * R.inverse()`` --
        machine-checked as ``rotorSandwich_normalize`` in
        ``proofs/GacalcProofs/Rotor.lean``, which also proves the rotor sandwich equals
        ``projection_rotation`` and carries ``from`` to ``to``.

        The magnitude divided out has a closed form, by Lagrange's identity
        (<https://en.wikipedia.org/wiki/Lagrange%27s_identity>)
        ``(a·b)² + |a∧b|² = |a|² * |b|²``::

            |R|²  =  2 * |a| * |b| * ( |a| * |b| + a·b )

        so ``R`` is zero exactly when ``a``, ``b`` are antiparallel (or one is
        zero), and for unit ``a``, ``b`` at angle θ the rotor is the half-angle
        ``cos(θ/2) - sin(θ/2) * i`` that ``transforms.plane_rotation`` builds
        (``|R|² = 2 + 2 * cos(θ) = 4 * cos²(θ/2)``).  With symbolic inputs ``normalize``
        leaves ``sqrt(|R|²)`` unevaluated; substitute this closed form to simplify
        (see ``tests/test_rotor_from_vectors.py``).

        Args:
            from_vector: the vector the rotor rotates *from*.
            to_vector: the vector the rotor rotates *toward*.

        Returns:
            MultiVectorBase: the unit rotor ``R̂``; apply it with ``R̂ v R̂.reverse()``
            (or ``sandwich`` -- for a rotor the inverse is the reverse).

        Raises:
            ValueError: if either argument is not a vector (grade 1), or exactly one
                of them is zero (from zero to zero is the identity rotor 1).
            ValueError: if the vectors point in opposite directions (the versor
                would be zero; :meth:`require_not_opposite`).

        Examples:
            The quarter-turn rotor from ``e_1`` to ``e_2`` has length 1 and needs
            only the reverse to undo; it keeps lengths, so ``3 * e_1`` lands on
            ``3 * e_2``:

            >>> from gacalc.g3 import Vector, e_1, e_2, e_3
            >>> from gacalc.g3 import Versor
            >>> R: Versor = Vector.rotor_from_vectors(1 * e_1, 1 * e_2)
            >>> R.magnitude()
            1
            >>> R * (1 * e_1) * R.reverse() == 1 * e_2
            True
            >>> R * (3 * e_1) * R.reverse() == 3 * e_2
            True

            The lengths of the two inputs do not matter, only their directions:

            >>> Vector.rotor_from_vectors(2 * e_1, 5 * e_2) == R
            True
            >>> import sympy
            >>> S: Versor = (
            ...     Vector.rotor_from_vectors(1 * e_1, 1 * e_1 + 1 * e_2 + 1 * e_3)
            ... )
            >>> sympy.simplify(S.magnitude()) == 1  # a unit rotor, once simplified
            True
        """
        return cls.versor_from_vectors(
            from_vector=from_vector,
            to_vector=to_vector,
        ).normalize()

    def plane_of_rotation(self) -> typing.Self:
        """The unit bivector plane ``I`` this versor rotates in -- its bivector part,
        normalized (Macdonald's ``I`` in ``R = r * (cos(θ) + I * sin(θ))``; the
        generated ``Versor`` classes override this with a ``Bivector``-typed version).

        Returns:
            Self: the unit bivector ``⟨R⟩₂ / |⟨R⟩₂|``.

        Raises:
            ZeroDivisionError: if the bivector part is zero (a pure scalar has no
            plane).

        Examples:
            A turn from ``e_1`` toward ``e_2`` happens in the ``e_1 * e_2`` plane
            (here with the orientation ``e_2 * e_1 = -e_12``), whatever the
            vectors' lengths:

            >>> from gacalc.g3 import Bivector, Vector, e_1, e_2, e_3
            >>> from gacalc.g3 import Versor
            >>> R: Versor = Vector.versor_from_vectors(1 * e_1, 1 * e_2)
            >>> R.plane_of_rotation() == -1 * Bivector.e_12
            True
            >>> Vector.versor_from_vectors(2 * e_1, 5 * e_2).plane_of_rotation() == (
            ...     -1 * Bivector.e_12
            ... )
            True
            >>> Vector.versor_from_vectors(1 * e_2, 1 * e_3).plane_of_rotation() == (
            ...     -1 * Bivector.e_23
            ... )
            True
        """
        return self.r_vector_part(2).normalize()

    def angle(self) -> Real:
        """The angle ``θ`` of a versor ``R = r * (cos(θ) + I * sin(θ))`` -- the angle
        between the two vectors whose product it is (``R = u * v`` gives
        ``θ = ∠(u, v)``), read off its scalar and bivector parts:
        ``θ = atan2(|⟨R⟩₂|, ⟨R⟩₀) ∈ [0, π]``.

        The other two factors are already methods: ``r`` is :meth:`magnitude` and
        ``I`` is :meth:`plane_of_rotation`, so ``R == r * (cos(θ) + sin(θ) * I)``
        exactly.  Mind the half angle: the sandwich ``R * v * R⁻¹`` rotates ``v`` by
        ``2θ``, so for the half-angle rotor ``plane_rotation`` builds
        (``cos(φ/2) - sin(φ/2) * I``) this returns ``φ/2``.  Defined for a
        **scalar + bivector** versor (an even element of 𝒢₂ or 𝒢₃, or ``u * v`` in
        any dimension); numeric input gives a ``float``,
        symbolic input a ``sympy.atan2``.

        Returns:
            Real: ``θ`` in ``[0, π]``.

        Raises:
            ValueError: if ``R`` has a grade other than 0 or 2.

        Examples:
            The product ``u * v`` remembers the angle between ``u`` and ``v``:
            perpendicular basis vectors give π/2, parallel ones 0, and the lengths
            do not matter:

            >>> import math
            >>> import sympy
            >>> from gacalc.g3 import e_1, e_2
            >>> ((1 * e_1) * (1 * e_2)).angle() == sympy.pi / 2
            True
            >>> ((1 * e_1) * (3 * e_1)).angle() == 0
            True
            >>> ((1 * e_1) * (1 * e_1 + 1 * e_2)).angle() == sympy.pi / 4
            True
            >>> math.isclose(((2.0 * e_1) * (5.0 * e_2)).angle(), math.pi / 2)
            True
        """
        self._require_scalar_plus_bivector("angle")
        scalar: Real = self.scalar_part()
        bivector_magnitude: Real = self.r_vector_part(2).magnitude()
        if isinstance(scalar, sympy.Basic) or isinstance(
            bivector_magnitude,
            sympy.Basic,
        ):
            return sympy.atan2(bivector_magnitude, scalar)
        return math.atan2(bivector_magnitude, scalar)

    def conjugate(self) -> typing.Self:
        """The complex conjugate of a scalar + bivector versor:
        ``R = r * (cos(θ) + I * sin(θ))  ↦  R̄ = r * (cos(θ) - I * sin(θ))`` -- the
        bivector part negated, exactly as ``a + bi ↦ a - bi``, since ``I² = -1``.  For
        such a versor this coincides with :meth:`reverse` (``R * R̄ = r² = |R|²``); it
        is kept as its own name for the complex-number reading, and is restricted to
        the scalar + bivector case where the two notions agree.

        Returns:
            Self: the conjugate versor.

        Raises:
            ValueError: if ``R`` has a grade other than 0 or 2.

        Examples:
            Like ``3 + 4i ↦ 3 - 4i``, and ``(3 + 4i) * (3 - 4i) = 25``:

            >>> from gacalc.g2 import Bivector
            >>> from gacalc.g2 import Versor
            >>> R: Versor = 3 + 4 * Bivector.e_12
            >>> R.conjugate() == 3 - 4 * Bivector.e_12
            True
            >>> (R * R.conjugate()).scalar_part()
            25
        """
        self._require_scalar_plus_bivector("conjugate")
        return self.reverse()

    def _require_scalar_plus_bivector(self, method_name: str) -> None:
        """Raise unless this multivector is a scalar + bivector (grades ⊆ {0, 2})."""
        stray: list[int] = [grade for grade in self.grades() if grade not in (0, 2)]
        if stray:
            raise ValueError(
                f"{method_name}() is defined for a scalar + bivector versor; "
                f"this value also has grade(s) {stray}"
            )

    @classmethod
    def halfway_vector(cls, a: _OperandT, b: _OperandT) -> _OperandT:
        r"""The vector halfway between ``a`` and ``b``: ``h = |b| * a + |a| * b``.

        Scale each vector by the *other's* length and add.  Both ``|b| * a`` and
        ``|a| * b`` have length ``|a| * |b|``, so the two and their sum make a
        rhombus, and ``h`` is its diagonal: it makes the same angle with ``a`` as
        with ``b``, half of the angle between them.  Its length is
        ``2 * |a| * |b| * cos(θ/2)``, so it is *not* a unit vector; lighting wants
        :meth:`halfway_vector_normalized`.  The sum ``a + b`` alone is halfway only
        when ``|a| = |b|``.

        This is the ``h`` that :meth:`versor_from_vectors` is derived from
        (``h * a = |a| * R``).  For opposite vectors ``h`` is the zero vector: a half
        turn has no halfway direction.

        Args:
            a: one vector.
            b: the other vector.

        Returns:
            the vector ``|b| * a + |a| * b``, of the arguments' own type.

        Raises:
            ValueError: if either argument is not a vector (grade 1).

        Examples:
            Halfway between ``e_1`` and ``e_2`` is their diagonal:

            >>> from gacalc.g3 import Vector, e_1, e_2
            >>> Vector.halfway_vector(1 * e_1, 1 * e_2) == 1 * e_1 + 1 * e_2
            True

            The lengths change the length of the result and not its direction,
            which ``a + b`` would not manage:

            >>> h: Vector = Vector.halfway_vector(1 * e_1, 3 * e_2)
            >>> h == 3 * e_1 + 3 * e_2
            True
            >>> 1 * e_1 + 3 * e_2 == h
            False

            Opposite vectors have no halfway direction:

            >>> Vector.halfway_vector(1 * e_1, -2 * e_1) == Vector.zero()
            True
        """
        MultiVectorBase.require_vectors((a, b))
        return a * b.magnitude() + b * a.magnitude()

    @classmethod
    def halfway_vector_normalized(cls, a: _OperandT, b: _OperandT) -> _OperandT:
        r"""The unit vector halfway between ``a`` and ``b``:
        :meth:`halfway_vector` rescaled to length 1.

        It equals ``(â + b̂)`` normalized, for the unit vectors ``â`` and ``b̂``.  In
        Blinn-Phong lighting it is ``H``: with ``L`` the direction to the light and
        ``V`` the direction to the eye, ``H`` is halfway between them, and the
        highlight is brightest where the surface normal ``N`` lines up with ``H``
        (the specular term is a power of ``N · H``).

        Args:
            a: one nonzero vector.
            b: the other nonzero vector, not opposite to ``a``.

        Returns:
            the unit vector in the direction of ``|b| * a + |a| * b``, of the
            arguments' own type.

        Raises:
            ValueError: if either argument is not a vector (grade 1), or if no
                direction is halfway between them: one of them is zero, or they
                point in opposite directions.

        Examples:
            The light is along ``e_1`` and the eye along ``e_2``, at any distances;
            ``H`` is the unit diagonal:

            >>> import sympy
            >>> from gacalc.g3 import Vector, e_1, e_2, e_3
            >>> L: Vector = 5 * e_1
            >>> V: Vector = 2 * e_2
            >>> H: Vector = Vector.halfway_vector_normalized(L, V)
            >>> H == (1 * e_1 + 1 * e_2) / sympy.sqrt(2)
            True
            >>> H.magnitude()
            1

            ``N · H``, the number the specular term raises to a power, for a
            surface that faces the eye:

            >>> N: Vector = 1 * e_2
            >>> N.dot(H).scalar_part() == 1 / sympy.sqrt(2)
            True

            Floats in, floats out:

            >>> F: Vector = Vector.halfway_vector_normalized(1.0 * e_1, 1.0 * e_3)
            >>> round(F.coefficient(e_1), 6), round(F.coefficient(e_3), 6)
            (0.707107, 0.707107)

            Opposite vectors have no halfway direction:

            >>> Vector.halfway_vector_normalized(1 * e_1, -1 * e_1)
            ... # doctest: +ELLIPSIS
            Traceback (most recent call last):
                ...
            ValueError: halfway_vector_normalized: no direction is halfway ...
        """
        h: _OperandT = cls.halfway_vector(a, b)
        # _coef_eq simplifies a symbolic magnitude, so a zero is found here and
        # not handed to normalize
        if _coef_eq(h.magnitude_squared(), 0):
            raise ValueError(
                "halfway_vector_normalized: no direction is halfway between a zero "
                f"vector and another, or between opposite vectors: {a!r}, {b!r}"
            )
        return h.normalize()

    def halfway_to(self, other: typing.Self) -> typing.Self:
        """The vector halfway between this vector and ``other``:
        ``|other| * self + |self| * other`` (:meth:`halfway_vector`, as a method of
        the vector).

        Args:
            other: the other vector.

        Returns:
            Self: the halfway vector, not of unit length.

        Raises:
            ValueError: if either is not a vector (grade 1).

        Examples:
            >>> from gacalc.g2 import Vector, e_1, e_2
            >>> a: Vector = 1 * e_1
            >>> a.halfway_to(3 * e_2) == 3 * e_1 + 3 * e_2
            True
        """
        return type(self).halfway_vector(self, other)

    def halfway_to_normalized(self, other: typing.Self) -> typing.Self:
        """The unit vector halfway between this vector and ``other``
        (:meth:`halfway_vector_normalized`, as a method of the vector).

        Args:
            other: the other nonzero vector, not opposite to this one.

        Returns:
            Self: the unit halfway vector.

        Raises:
            ValueError: if either is not a vector (grade 1), or if no direction is
                halfway between them (one is zero, or they are opposite).

        Examples:
            >>> import sympy
            >>> from gacalc.g2 import Vector, e_1, e_2
            >>> L: Vector = 5 * e_1
            >>> L.halfway_to_normalized(2 * e_2) == (1 * e_1 + 1 * e_2) / sympy.sqrt(2)
            True
        """
        return type(self).halfway_vector_normalized(self, other)

    @classmethod
    def bivector_from_vectors(
        cls,
        a: MultiVectorBase,
        b: MultiVectorBase,
    ) -> MultiVectorBase:
        r"""The bivector ``a`` ∧ ``b`` -- the oriented plane the two vectors span.

        Its magnitude is the area of the parallelogram on ``a`` and ``b``.  Its
        *normalized* form is the plane's **unit bivector** ``i`` (with
        ``i * i == -1``), built by the ``i(a, b)`` classmethod on the concrete
        classes (Gn, G2, G3, Vector).  Parallel vectors span no plane, so their
        wedge is the **zero** bivector -- this builder does not raise on that;
        the ``i`` builder does, when it normalizes.  Companion to
        :meth:`versor_from_vectors` (which builds the *versor* from two vectors;
        this builds the *plane*).

        Args:
            a: the first vector.
            b: the second vector.

        Returns:
            MultiVectorBase: the bivector ``a ∧ b`` (the zero bivector if ``a``
            and ``b`` are parallel).

        Raises:
            ValueError: if either argument is not a vector (grade 1).

        Examples:
            Two perpendicular basis vectors span the unit plane; parallel vectors
            span nothing; the magnitude is the parallelogram's area:

            >>> from gacalc.gn import e_1, e_2, MultiVector
            >>> MultiVector.bivector_from_vectors(1 * e_1, 1 * e_2) == e_1 * e_2
            True
            >>> MultiVector.bivector_from_vectors(1 * e_1, 2 * e_1) == (
            ...     MultiVector.zero()
            ... )
            True
            >>> abs(MultiVector.bivector_from_vectors(2 * e_1, 3 * e_2)) == 6
            True
            >>> abs(MultiVector.bivector_from_vectors(2 * e_1, 1 * e_1 + 3 * e_2)) == 6
            True
        """
        MultiVectorBase.require_vectors((a, b))
        return a.outer_product(b)

    def sandwich(self, x: _OperandT) -> _OperandT:
        r"""Versor conjugation  :math:`R\,x\,R^{-1}`  — apply the versor ``self``
        to ``x``, returning a value of ``x``'s own type.

        For a *versor* ``R`` (a geometric product of invertible vectors — every
        invertible even element of 𝒢₂/𝒢₃ is one, up to scale), the conjugation
        ``R * x * R⁻¹`` is **grade-preserving**: a vector goes to a vector, a
        bivector to a bivector, and so on.  The raw product
        ``self * x * self.inverse()`` carries the higher grade *structurally*
        (e.g. ``Versor * Vector`` carries a trivector when ``x`` is off the
        versor's plane — in the generated 𝒢₃ to 𝒢₅ that is the named ``Odd``
        type, on ``Gn`` the full multivector), but for a versor those extra grades are
        zero, so the result is rebuilt as ``type(x)`` — whose ``from_blade_dict``
        keeps only ``x``'s blades.  ``zero`` conjugates to ``zero`` (no
        ``is_vector`` assertion, unlike the projection-based
        ``projection_rotation``).

        ``self`` is assumed to be a versor; for a non-versor even element in
        dimension ≥ 4 the conjugation is not grade-preserving and this is lossy.

        Args:
            x: the operand to conjugate; the result is rebuilt as ``type(x)``.

        Returns:
            _OperandT: the conjugate ``R * x * R⁻¹``, of ``x``'s own type.

        Examples:
            The quarter turn from ``e_1`` to ``e_2`` keeps lengths and leaves the
            axis ``e_3`` alone:

            >>> from gacalc.g3 import Bivector, Vector, e_1, e_2, e_3
            >>> from gacalc.g3 import Versor
            >>> R: Versor = Vector.rotor_from_vectors(1 * e_1, 1 * e_2)
            >>> R.sandwich(1 * e_1) == 1 * e_2
            True
            >>> R.sandwich(3 * e_1) == 3 * e_2
            True
            >>> R.sandwich(1 * e_3) == 1 * e_3
            True

            A bivector stays a bivector: the plane ``e_1 * e_3`` turns into
            ``e_2 * e_3``:

            >>> R.sandwich(Bivector.e_13) == Bivector.e_23
            True
        """
        conjugated: MultiVectorBase = self * x * self.inverse()
        return type(x).from_blade_dict(conjugated.to_blade_dict())

    def exp(self) -> MultiVectorBase:
        r"""Exponential  e^A  =  Σ Aᵏ/k!  — defined here when A² is a scalar:
        for a scalar, or for a simple (homogeneous) blade, where the Euclidean
        signature closes the series in one trig identity.

        For a grade-``r`` blade,  ``A² = pseudoscalar_squared_sign(r) * |A|²``
        (:func:`~gacalc.base.pseudoscalar_squared_sign`) — the *sign of the
        square is decided by the grade*, never by inspecting a (possibly
        symbolic) coefficient, so no branch hint is ever needed (galgebra's
        ``hint`` parameter exists only for signatures this library doesn't
        have).  The series then sums to:

        * scalar ``s``                              →  ``e^s``
        * A² < 0  (a bivector; the 𝒢₃ pseudoscalar) →  ``cos(|A|) + sin(|A|) * Â``

        This is the **exponential map onto the rotors** (Dorst, Fontijne &
        Mann, *Geometric Algebra for Computer Science*, §7.4): for a unit
        bivector ``i`` (an oriented plane),  ``exp(−(θ/2) i)``  is exactly the
        half-angle rotor that ``transforms.plane_rotation`` /
        ``transforms.bivector_rotation`` build — "a rotor is the exponential of
        a bivector" — and it is automatically unit (cos²(θ) + sin²(θ) = 1).
        The Lean proofs state it as ``GacalcProofs.G2.rotor_eq_expBivector``
        (``rotor θ = expBivector (-(θ / 2))``, in ``proofs/GacalcProofs/Exp.lean``)
        and, for the 𝒢₃ plane of ``e_1`` and ``e_2``,
        ``GacalcProofs.G3.planeRotor_eq_expBivector12``.

        Defined **only** for the scalar and negative-square (A² < 0) cases;
        raises ``ValueError`` otherwise.  That covers A² not scalar at all (a
        rotor, or a non-simple bivector of 𝒢ₙ for n ≥ 4) and — deliberately —
        A² > 0 (a **vector**, the case
        :func:`~gacalc.base.pseudoscalar_squared_is_positive` guards).  A
        positive-square blade would exponentiate by
        the hyperbolic ``cosh(|A|) + sinh(|A|) * Â``, which is a *Minkowski boost*: it
        has no meaning in this Euclidean library (early Hestenes; no
        conformal / projective / spacetime signature), so ``exp`` rejects it
        rather than silently applying a spacetime formula to a Euclidean vector.

        Follows the numeric-preservation convention of ``magnitude`` /
        ``inverse``: float coefficients use ``math`` trig and stay float; int
        coefficients go through sympy exactly; symbolic stays symbolic.

        The result is built with *dispatching arithmetic* (``A * k + c``), never
        ``from_blade_dict``, so a graded operand returns the resolved type
        that can hold the scalar part (Bivector → Versor; a Bivector cannot
        represent its own exponential).

        Returns:
            MultiVectorBase: e^A — a scalar for a scalar A, otherwise the rotor
            ``cos(|A|) + sin(|A|) * Â`` (a bivector / the 𝒢₃ pseudoscalar).

        Raises:
            ValueError: if A² is not a scalar (a rotor or a non-simple bivector),
                or if A² > 0 (a vector — the hyperbolic/boost case, meaningless in
                this Euclidean library).

        Example:
            ``exp`` of ``θ * e_12`` is ``cos(θ) + sin(θ) * e_12``, like Euler's
            formula; at θ = π/2 only the bivector is left:

            >>> import sympy
            >>> from gacalc.g2 import Bivector, Versor
            >>> (sympy.pi / 2 * Bivector.e_12).exp() == Versor.e_12
            True
            >>> (sympy.pi * Bivector.e_12).exp() == Versor(coeff_scalar=-1)
            True

            >>> (0 * Bivector.e_12).exp()
            g2.Versor(coeff_scalar=1, coeff_e_12=0)
            >>> (0 * Bivector.e_12).exp() == Versor(coeff_scalar=1)
            True
            >>> Bivector.e_12.exp()
            g2.Versor(coeff_scalar=cos(1), coeff_e_12=sin(1))
            >>> Bivector.e_12.exp() == Versor.e_12 * sympy.sin(1) + sympy.cos(1)
            True
            >>> theta: sympy.Symbol = sympy.Symbol("theta", positive=True)
            >>> (Bivector.e_12 * (-theta / 2)).exp()  # the half-angle rotor
            g2.Versor(coeff_scalar=cos(theta/2), coeff_e_12=-sin(theta/2))
            >>> R: Versor = (Bivector.e_12 * (-theta / 2)).exp()
            >>> R == Versor.e_12 * -sympy.sin(theta / 2) + sympy.cos(theta / 2)
            True
        """
        if self.is_scalar():
            s: Real = self.scalar_part()
            exp_s: Real = math.exp(s) if isinstance(s, float) else sympy.exp(s)
            # zero() + exp_s routes through the dispatching add (see docstring)
            return type(self).zero() + exp_s
        if not self.is_r_vector() or not (self * self).is_scalar():
            raise ValueError(
                "exp is defined when A**2 is a scalar: a scalar or a simple "
                f"(homogeneous) blade; got grades {sorted(self.grades())}"
            )
        r: int = self.max_grade()
        if pseudoscalar_squared_is_positive(r):
            # A**2 > 0 (a vector, or any positive-square blade): the series
            # would sum to the hyperbolic cosh(|A|) + sinh(|A|) * Â -- the Minkowski
            # boost, meaningful only in a spacetime metric this Euclidean
            # library does not have.  Rejected rather than silently applied
            # (see the docstring); exp needs A**2 < 0.
            raise ValueError(
                f"exp is not defined for a grade-{r} blade: its square is "
                "positive (A**2 > 0, the hyperbolic/boost case), which has no "
                "Euclidean meaning; exp needs A**2 < 0 (a bivector or the 𝒢₃ "
                f"pseudoscalar). got grades {sorted(self.grades())}"
            )
        # the one remaining case: A**2 < 0 (bivector / pseudoscalar) -> a rotor.
        θ: Real = self.magnitude()
        numeric: bool = isinstance(θ, float)
        cos_t: Real = math.cos(θ) if numeric else sympy.cos(θ)
        sin_t: Real = math.sin(θ) if numeric else sympy.sin(θ)
        #   Â * sin(|A|) + cos(|A|)   with   Â = A / |A|
        return self * (sin_t / θ) + cos_t

    def symbolically_equal(
        self,
        other: MultiVectorBase,
        *,
        subs: SymbolicSubstitution | None = None,
    ) -> bool:
        """Exact equality of **values**, blade by blade, with sympy deciding symbolic
        coefficients: two multivectors are symbolically equal when every blade's
        coefficients are equal numbers, or -- if either is a sympy expression --
        when ``simplify(left - right) == 0``.  This is value equality independent of
        the *form* a coefficient happens to be in (``(x + 1)**2`` vs
        ``x**2 + 2*x + 1``), the test the structural ``==`` cannot make; it is the
        one home for the ``simplify(a - b) == 0`` idiom, so tests don't re-roll it.

        Representation-agnostic: ``other`` may be any gacalc multivector (``Gn`` vs a
        generated ``g2``/``g3`` value), compared through the blade-dict interchange.

        ``subs`` hands sympy a relation it cannot find by itself -- e.g. the
        Pythagorean ``{s**2: 1 - c**2}`` that lets ``sqrt(4*c**4 + 4*s**2*c**2)``
        collapse to ``2*c`` (see ``tasks/reference/symbolic-equality.md``, "Square
        roots").  It is applied to each blade's *difference* before ``simplify``.

        Conservative, like ``==``: a ``False`` means "not proven equal" -- ``simplify``
        is a heuristic and can fail on hard forms (nested radicals); it never reports
        two unequal values as equal.  Floating-point values are compared exactly; for
        tolerances use :meth:`isclose`.

        Args:
            other: the multivector to compare against (any representation).
            subs: optional substitution applied to each blade's difference before
                simplifying.

        Returns:
            bool: ``True`` iff every blade's coefficients are provably equal.

        Example:
            >>> import sympy
            >>> from gacalc.g2 import Vector
            >>> x: sympy.Symbol = sympy.Symbol("x")
            >>> ((x + 1) ** 2 * Vector.e_1).symbolically_equal(
            ...     (x**2 + 2 * x + 1) * Vector.e_1
            ... )
            True
        """
        left: Mapping[Blade, Real] = self.to_blade_dict()
        right: Mapping[Blade, Real] = other.to_blade_dict()
        blade: tuple[int, ...]
        for blade in set(left) | set(right):
            left_coef: Real = left.get(blade, 0)
            right_coef: Real = right.get(blade, 0)
            if subs is None:
                if not _coef_eq(left_coef, right_coef):
                    return False
            else:
                difference: sympy.Expr = (
                    sympy.sympify(left_coef) - sympy.sympify(right_coef)
                ).subs(subs)
                if sympy.simplify(difference) != 0:
                    return False
        return True

    def isclose(
        self,
        other: typing.Self,
        rel_tol: float = 0.0,
        abs_tol: float = 0.0,
    ) -> bool:
        """Approximate **floating-point** equality, blade by blade: the symmetric
        PEP 485 / ``math.isclose`` test
        ``abs(a - b) <= max(rel_tol * max(|a|, |b|), abs_tol)`` over the union of
        present blades (a blade absent on one side counts as ``0``).

        Floating-point only.  A symbolic (non-numeric) coefficient raises a
        ``TypeError`` -- use ``==`` for exact/symbolic equality.  **Both
        tolerances default to ``0.0``**, so with no arguments this is *exact*
        equality; a caller states the tolerance it wants (``rel_tol`` for the
        general case, ``abs_tol`` for values near zero -- a rotated basis
        vector's off-axis components, a product that cancels to 0, ...).  Every
        in-tree caller passes ``rel_tol=1e-5, abs_tol=1e-5``.

        Args:
            other: the multivector to compare against.
            rel_tol: relative tolerance (default ``0.0`` — exact).
            abs_tol: absolute tolerance, for values near zero (default ``0.0``).

        Returns:
            bool: ``True`` iff every blade coefficient is within tolerance.

        Raises:
            TypeError: if any coefficient is symbolic (non-numeric) — use ``==``
                for exact/symbolic equality.

        Examples:
            ``0.1 + 0.2`` is not exactly ``0.3`` in floating point, so ``==`` and
            the default (exact) ``isclose`` say no; a tolerance says yes:

            >>> from gacalc.g2 import e_1, e_2
            >>> (0.1 * e_1 + 0.2 * e_1) == 0.3 * e_1
            False
            >>> (0.1 * e_1 + 0.2 * e_1).isclose(0.3 * e_1)
            False
            >>> (0.1 * e_1 + 0.2 * e_1).isclose(0.3 * e_1, rel_tol=1e-9)
            True
            >>> (1.0 * e_1 + 1e-12 * e_2).isclose(1.0 * e_1, abs_tol=1e-9)
            True
        """
        left: Mapping[Blade, Real] = self.to_blade_dict()
        right: Mapping[Blade, Real] = other.to_blade_dict()
        # ``blade`` is a genexpr var (separate scope) so it stays inferred.
        return all(
            math.isclose(
                _require_float(left.get(blade, 0)),
                _require_float(right.get(blade, 0)),
                rel_tol=rel_tol,
                abs_tol=abs_tol,
            )
            for blade in (left.keys() | right.keys())
        )

    def __repr__(self) -> str:
        """A module-qualified repr, e.g. ``g2.Vector(coeff_e_1=1.5, coeff_e_2=2.0)``.

        The generated value types are ``@dataclass(repr=False)`` and inherit this,
        so the module short name (``g1``/``g2``/``g3``) carries the algebra's
        dimension that the unsuffixed class name (``Vector``, ``Versor``, ``G``) no
        longer does. (``Gn`` keeps its own dataclass repr — it isn't renamed.)
        Assumes the concrete type is a dataclass, which every representation is.

        Returns:
            str: a module-qualified constructor-style repr.

        Examples:
            >>> import gacalc.g2 as g2
            >>> 1 * g2.e_1 + 2 * g2.e_2
            g2.Vector(coeff_e_1=1, coeff_e_2=2)
            >>> 3 + 4 * g2.Bivector.e_12
            g2.Versor(coeff_scalar=3, coeff_e_12=4)
        """
        module: str = type(self).__module__.rsplit(".", 1)[-1]
        # every concrete representation is a dataclass; base itself is abstract, so
        # cast past dataclasses.fields' DataclassInstance bound.
        instance: typing.Any = self
        fields: str = ", ".join(
            f"{f.name}={getattr(self, f.name)!r}" for f in dataclasses.fields(instance)
        )
        return f"{module}.{type(self).__name__}({fields})"

    def _repr_latex_(self) -> str:
        """Render A as LaTeX for Jupyter's rich display (the name Jupyter looks up).

        Shows the simplified view so the lazy classes don't display un-reduced
        coefficients; the stored fields are left untouched.

        Returns:
            str: the LaTeX rendering of the simplified value (``$...$``).
        """
        # Display the simplified view: the lazy classes (G, graded subtypes)
        # don't eager-simplify, so a raw coefficient may not be in lowest terms
        # (e.g. a bivector times its dual whose terms should cancel).  Simplifying
        # only the rendered form leaves the stored fields untouched.  (`Gn` already
        # eager-simplifies, so this is a cheap no-op there; display is not hot.)
        return blade_dict_latex(self.simplified().to_blade_dict())


def _coef_eq(left: Real, right: Real) -> bool:
    """Coefficient equality: exact for plain numbers, ``simplify``-backed for symbols.

    Native ``==`` settles *both* plain-number outcomes on its own -- equal numbers
    are equal, and ``simplify`` can never turn two *unequal* numbers into equal
    ones -- so when neither side is symbolic the answer is already known and the
    sympy branch is pure cost.  That cost is not small: a differing numeric
    comparison (``Vector(3.0, 4.0) == Vector(1.5, -2.0)``) measured 48 us against
    0.018 us for the equivalent tuple comparison, and dominated a
    modelviewprojection game profile (2026-09-06).

    sympy is therefore reached only when at least one side is a symbolic
    expression, where structurally-different-but-equal forms (``(x + 1)**2`` vs
    ``x**2 + 2*x + 1``) must still compare equal.  Float ``==`` stays EXACT on
    purpose (``0.1 + 0.2 != 0.3``); tolerance is ``isclose``'s job, not ``==``'s.

    Shared by every generated ``__eq__`` -- the same-type field comparison and the
    cross-type blade-dict fallback both call it (``tools/gen_specialized.py``,
    ``eq_method``), so the rule lives in one hand-written, gate-checked place
    rather than being emitted twice as inline AST.
    """
    if left == right:
        return True
    if not (isinstance(left, sympy.Basic) or isinstance(right, sympy.Basic)):
        return False
    return bool(sympy.simplify(sympy.sympify(left) - sympy.sympify(right)) == 0)


def _require_float(coef: Real) -> float:
    """A coefficient as a ``float`` for ``isclose``; raise a clear
    error on a symbolic (non-numeric) coefficient.

    ``isclose`` is floating-point only, so a coefficient carrying a
    free symbol (``x``, ``2*t``, ...) has no meaningful float value.  Numeric
    sympy (``Integer``/``Rational``/``Float``/``sqrt(2)``) is ``float``-able and
    passes through; only a genuinely symbolic expression raises -- and it raises
    *here*, with a message that names the value, instead of the opaque
    ``TypeError`` a bare ``float(expr)`` would throw.
    """
    if isinstance(coef, sympy.Expr) and not coef.is_number:
        raise TypeError(
            "isclose is floating-point only; got the symbolic "
            f"coefficient {coef!r} -- use == for exact/symbolic equality"
        )
    return float(coef)


def _coerce[T: MultiVectorBase](x: MultiVectorBase | Real, cls: type[T]) -> T:
    """Coerce a scalar or multivector to ``cls`` (the full type).

    The shared widen helper for the generated dispatch methods' ``case _:``
    fallback arms (g1/g2/g3 import it): an operand no closed-form arm matched
    is rebuilt in the algebra's full class via the blade-dict interchange, and
    a bare number/``sympy.Expr`` becomes the scalar part.  (One definition
    here rather than a copy per generated module.)
    """
    match x:
        case MultiVectorBase():
            return cls.from_blade_dict(x.to_blade_dict())
        case _:
            return cls.from_blade_dict({(): x})


def _require_own_blades(
    blade_coef: Mapping[Blade, Real],
    blades: tuple[Blade, ...],
    cls: type[MultiVectorBase],
    wider: str,
) -> None:
    """Raise ``ValueError`` if ``blade_coef`` has a blade that ``cls`` has no field for.

    The check every generated ``from_blade_dict`` makes: a graded type holds only
    its own grades' blades, and a full class only its dimension's.  Dropping
    another blade would return a value that is not the one asked for.

    >>> import gacalc.g3 as g3
    >>> g3.Vector.from_blade_dict({(1,): 2, (1, 2): 5})
    Traceback (most recent call last):
        ...
    ValueError: Vector cannot hold the basis blade e_12; use the full class
    >>> g3.Vector.unit_pseudoscalar(3)
    Traceback (most recent call last):
        ...
    ValueError: Vector cannot hold the basis blade e_123; use the full class
    >>> g3.G.from_blade_dict({(4,): 1})
    Traceback (most recent call last):
        ...
    ValueError: G cannot hold the basis blade e_4; use Gn

    Args:
        blade_coef: the mapping given to ``from_blade_dict``.
        blades: the blades ``cls`` has a field for.
        cls: the class being built.
        wider: what can hold the value instead, for the message.

    Raises:
        ValueError: on the first blade of ``blade_coef`` not in ``blades``.
    """
    blade: Blade
    for blade in blade_coef:
        if blade not in blades:
            label: str = "1" if blade == () else "e_" + "".join(map(str, blade))
            raise ValueError(
                f"{cls.__name__} cannot hold the basis blade {label}; use {wider}"
            )


def _coerce_operand[T: MultiVectorBase](
    x: MultiVectorBase | Real,
    cls: type[T],
) -> T | MultiVectorBase:
    """Coerce the other operand to ``cls``, unless it is of another representation.

    The right operand of the generated dispatch methods' ``case _:`` fallback
    arms.  A number, or a value of ``cls``'s own module, becomes a ``cls`` (see
    :func:`_coerce`).  A value of another representation (a ``Gn``, or a class of
    another dimension's module) is returned as it is: ``cls`` may be unable to
    hold its blades, and the full class's own method widens both operands to
    ``Gn`` when it meets one.

    Args:
        x: the operand.
        cls: the algebra's full class.

    Returns:
        ``x`` as a ``cls``, or ``x`` itself when it is of another representation.
    """
    match x:
        case MultiVectorBase() if type(x).__module__ != cls.__module__:
            return x
        case _:
            return _coerce(x, cls)


def _reciprocal(x: Real) -> Real:
    """``1 / x``, keeping an ``int`` exact.

    The shared reciprocal for the generated closed forms (g1/g2/g3 import it):
    a ``float`` stays a float, an ``int`` becomes an exact ``sympy.Rational``
    (so integer input never degrades to a float), and a symbolic value stays
    symbolic -- the same numeric/exact split as :meth:`MultiVectorBase.inverse`.

    Args:
        x: the value to invert.

    Returns:
        Real: ``1 / x``.

    Raises:
        ZeroDivisionError: if ``x`` is zero (an ``int``, a ``float``, or a
            symbolic value sympy knows to be zero), with a message that says a
            zero magnitude was inverted.

    Examples:
        >>> _reciprocal(2)
        1/2
        >>> _reciprocal(0.5)
        2.0
        >>> _reciprocal(sympy.Integer(0))
        Traceback (most recent call last):
            ...
        ZeroDivisionError: cannot invert a zero magnitude
    """
    is_zero: bool
    match x:
        case int() | float():
            is_zero = x == 0
        case _:
            is_zero = x.is_zero is True
    if is_zero:
        raise ZeroDivisionError("cannot invert a zero magnitude")
    match x:
        case int():
            return sympy.Rational(1, x)
        case _:
            return 1 / x


def _require_canonical_blades(blade_coef: Mapping[Blade, object]) -> None:
    """Raise ``ValueError`` on a non-canonical blade key (see ``MultiVectorBase``).
    Only the keys are read, so any blade-keyed mapping qualifies (a blade dict,
    or ``set_blade_symbols``'s blade -> LaTeX-string map).

    A canonical key's indices are strictly increasing (``(1, 2)``, never
    ``(2, 1)`` or ``(1, 1)``).  ``e₂ * e₁`` is a legal algebra *element* but not
    a legal *key*: it equals ``−e₁ * e₂``, so it belongs under the sorted key
    with the sign folded into the coefficient (and a repeated index contracts
    away entirely, ``eᵢeᵢ = 1``).  Shared by every representation's
    ``from_blade_dict`` (the generated modules import it), so a bad key is one loud
    error rather than ``Gn`` storing it raw or a specialized class dropping it
    (decision (a) of ``tasks/archive/2026/07/29/validate-blade-dict-keys.md``).
    """
    blade: Blade
    for blade in blade_coef:
        if any(a >= b for a, b in zip(blade, blade[1:])):
            raise ValueError(
                f"blade key {blade!r} is not canonical: indices must be "
                "strictly increasing -- e.g. e2 e1 = -e1 e2 belongs under "
                "key (1, 2) with a negated coefficient, and a repeated "
                "index contracts (e_i e_i = 1)"
            )
