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

"""Domain-agnostic composable-function layer -- a **leaf** module.

This module holds the function-composition abstraction, split by *capability*:

* :class:`ComposableFunction` -- a function you can **compose** (via ``@`` /
  :func:`compose`) and **label with LaTeX** (``latex_repr``, ``_repr_latex_``),
  plus a linear/affine/non-linear :class:`Linearity` classification and an
  animation layer (``at`` / ``steps``).  It makes **no** promise of an inverse.
* :class:`InvertibleFunction` -- the ``ComposableFunction`` *subtype* that adds
  an ``inverse`` (and ``latex_repr_inv``).  This is the type consumers that
  require invertibility (e.g. a Cayley-graph edge, traversed backward) must ask
  for; a non-invertible function simply is not one, which is a *type* error at
  that boundary rather than a runtime surprise.

**Algebraic identity** (the standard math names for this structure; depth in
``tasks/reference/composable-function-algebraic-identity.md`` in the repo):

* A ``ComposableFunction[V]`` is a self-map ``V -> V`` -- an **endomorphism**;
  under composition, with :func:`identity` as the unit, they form the
  *endomorphism monoid* End(V).
* An ``InvertibleFunction[V]`` is an invertible endomorphism -- an
  **automorphism**; the invertibles form the *automorphism group* Aut(V), the
  group of units inside End(V).  The subclass relation *is* "Aut(V) sits
  inside End(V)".
* :func:`compose` keeps the generator sequence (``components``) -- the element
  as a **word in its generators** -- and ``steps`` / ``latex_repr`` / ``at`` /
  :func:`inverse` are each interpretations of that word (the free-structure
  pattern; inversion reverses the word and inverts each letter).
* :meth:`ComposableFunction.at` is a **one-parameter subgroup** (flow):
  ``at(0)`` is the identity, ``at(1)`` the function, and interpolation
  commutes with inversion.
* The :class:`Linearity` lattice mirrors the subgroup chain
  GL(V) < Aff(V) < (all bijections).

The working names are kept on purpose: they say what a student can *do* with
the value (compose it; invert it), where "endomorphism" / "automorphism" would
demand vocabulary before intuition.

It **imports nothing internal** -- that is what keeps the package's core
dependency graph acyclic and lets ``base.py`` import it (so ``project`` /
``reject`` can return a ``ComposableFunction``).  Consequently its type variable
``V`` is **unbounded** (binding it to ``MultiVectorBase`` would force this module
to import ``base`` and reintroduce a cycle); the abstraction is
domain-agnostic anyway (the doctests below run it on plain ``int``s).  See the
"Layering" note in ``CLAUDE.md``.
"""

import dataclasses
import typing
from enum import Enum, IntEnum

if typing.TYPE_CHECKING:
    # Type-only names for the to_matrix / to_matrix_template method forms.  A
    # runtime import of these would make this leaf module depend on base and
    # transforms (which depend on IT); under TYPE_CHECKING the load-time graph
    # stays acyclic and the methods import lazily inside their bodies.
    import numpy as np
    import sympy

    from gacalc.base import MultiVectorBase
    from gacalc.transforms import MatrixTemplate

#: Unbounded type variable for the value a function transforms.  Unbounded on
#: purpose: this module must not import ``base`` (see the module docstring), so
#: ``V`` cannot be bound to ``MultiVectorBase``.
V = typing.TypeVar("V")


class Linearity(IntEnum):
    """How structured a transform is, as a total order ``LINEAR < AFFINE <
    NONLINEAR``.  Int-backed so the *join* (the class of a composite) is just
    ``max(...)``: a composite is as general as its most-general part.

    * ``LINEAR``    -- fixes the origin, ``f(x) = A * x`` (rotations, scales).
    * ``AFFINE``    -- linear + a translation, ``f(x) = A * x + b``.
    * ``NONLINEAR`` -- anything else (e.g. a perspective divide).  Also the
      conservative default for a hand-built function with no declared class.
    """

    LINEAR = 0
    AFFINE = 1
    NONLINEAR = 2


class MatrixBackend(Enum):
    """Which library :func:`gacalc.transforms.to_matrix` builds its matrix with.

    * ``NUMPY`` -- an ``np.float32`` array, the shape OpenGL wants (the default).
    * ``SYMPY`` -- an exact ``sympy.Matrix``, which stays symbolic for a symbolic
      function.
    """

    NUMPY = "numpy"
    SYMPY = "sympy"


class NotInvertibleError(Exception):
    """Raised when :func:`inverse` is asked for the inverse of a function that
    does not have one -- a bare :class:`ComposableFunction` (e.g. a labelled
    projection or rejection), or a :func:`compose` pipeline containing one.
    Invertibility is a *type* distinction (``InvertibleFunction`` vs
    ``ComposableFunction``); this is the runtime backstop when that distinction
    is bypassed."""


# doc-region-begin composable function class signature
@dataclasses.dataclass
class ComposableFunction(typing.Generic[V]):
    # doc-region-end composable function class signature
    """A composable, LaTeX-labelled function ``V -> V`` with **no** inverse.

    Compose with ``@`` / :func:`compose`, render with ``_repr_latex_``,
    interpolate with :meth:`at`, flatten with :meth:`steps`.  ``InvertibleFunction``
    extends this with an inverse; anything that only needs "compose + label"
    (e.g. a labelled ``project`` / ``reject``) is exactly this base type.

    Also known as: an **endomorphism** of ``V`` (a self-map ``V -> V``); under
    composition these form the endomorphism monoid End(V).  ``project`` /
    ``reject`` are its idempotent elements (p after p = p) -- the literal
    linear-algebra *projections*, which is why they cannot be
    ``InvertibleFunction``\\ s.  See the module docstring's "Algebraic
    identity" note.

    Example:
        Wrap a function and a label; calling the wrapper calls the function, and
        ``@`` chains two of them:

        >>> double: ComposableFunction[float] = ComposableFunction(lambda x: 2 * x, "D")
        >>> double(3)
        6
        >>> (double @ double)(3)
        12
    """

    # doc-region-begin composable function members
    func: typing.Callable[[V], V]  #: The wrapped function
    latex_repr: str  #: The LaTeX representation of the function
    #: Optional interpolation law: maps ``t`` in ``[0, 1]`` to the
    #: partially-applied function, with ``at(0)`` the identity and ``at(1)``
    #: this function.  Bound by the transform primitives; ``None`` otherwise.
    interpolate: typing.Callable[[float], "ComposableFunction[V]"] | None = (
        dataclasses.field(default=None, kw_only=True)
    )
    #: For composites built by :func:`compose`: the constituent functions, in
    #: application order (lets :meth:`at` / :meth:`steps` recurse).
    components: typing.Sequence["ComposableFunction[V]"] | None = dataclasses.field(
        default=None,
        kw_only=True,
    )
    #: linear / affine / non-linear classification (see :class:`Linearity`).
    linearity: Linearity = dataclasses.field(default=Linearity.NONLINEAR, kw_only=True)
    # doc-region-end composable function members

    # doc-region-begin composable function call signature
    def __call__(self, x: V) -> V:
        # doc-region-end composable function call signature
        """Execute the wrapped function on ``x`` (result has the same type as ``x``).

        Example:
            >>> from gacalc.functions import ComposableFunction
            >>> double: ComposableFunction[float] = (
            ...     ComposableFunction(lambda x: 2 * x, "D")
            ... )
            >>> double(5)
            10
        """
        # doc-region-begin composable function call body
        return self.func(x)
        # doc-region-end composable function call body

    # doc-region-begin composable function compose signature
    def __matmul__(self, f2: "ComposableFunction[V]") -> "ComposableFunction[V]":
        # doc-region-end composable function compose signature
        """Override ``@`` for function composition (``self`` after ``f2``).

        Example:
            ``f @ g`` applies ``g`` first: scale ``1 * e_1`` by 2, then move it by
            ``1 * e_1``, to land on ``3 * e_1``:

            >>> from gacalc.g2 import e_1
            >>> from gacalc.transforms import translate, uniform_scale
            >>> (translate(b=1 * e_1) @ uniform_scale(m=2))(1 * e_1) == 3 * e_1
            True
            >>> (uniform_scale(m=2) @ translate(b=1 * e_1))(1 * e_1) == 4 * e_1
            True

            Composition with inverses:

            >>> from gacalc.functions import InvertibleFunction, inverse
            >>> foo: InvertibleFunction[float] = (
            ...     InvertibleFunction(lambda x: 2 + x, "", lambda x: x - 2, "")
            ... )
            >>> (foo @ foo)(5)
            9
            >>> inverse(foo @ foo)(5)
            1
            >>> (foo @ inverse(foo))(5)
            5
        """
        if not isinstance(f2, ComposableFunction):
            return NotImplemented
        # doc-region-begin composable function compose body
        return compose([self, f2])
        # doc-region-end composable function compose body

    def __rmatmul__(self, f2: "ComposableFunction[V]") -> "ComposableFunction[V]":
        """Reflected ``@`` — composition when this function is the right operand;
        defers to the left operand's own composition (see ``__matmul__``).
        """
        if not isinstance(f2, ComposableFunction):
            return NotImplemented
        return compose([f2, self])

    def _repr_latex_(self) -> str:
        """Render this function's LaTeX label as inline math for Jupyter's rich
        display (the name Jupyter looks up).
        """
        return "$" + self.latex_repr + "$"

    def at(self, t: float) -> "ComposableFunction[V]":
        """The function interpolated at parameter ``t`` in ``[0, 1]``, where
        ``at(0)`` is the identity and ``at(1)`` is the function itself.

        Resolution order: a primitive carries an :attr:`interpolate` law -> use
        it; a composite (from :func:`compose`) has no law -> recurse into its
        :attr:`components`, interpolating each and re-composing; otherwise (a
        hand-built function with neither) -> a step: the identity until
        ``t >= 1``, then the function itself.

        Example:
            ``at(0)`` leaves the origin where it is and ``at(1)`` moves it all the
            way to ``2 * e_1``:

            >>> from gacalc.g3 import Vector, e_1
            >>> from gacalc.transforms import translate
            >>> translate(b=2 * e_1).at(0)(Vector.zero()) == Vector.zero()
            True
            >>> translate(b=2 * e_1).at(1)(Vector.zero()) == 2 * e_1
            True

            Halfway, a translation by ``10 * e_1`` has moved the origin by
            ``5 * e_1``:

            >>> from gacalc.transforms import translate, compose, uniform_scale
            >>> from gacalc.g3 import Vector
            >>> T: InvertibleFunction[Vector] = translate(b=10 * Vector.e_1)
            >>> got: Vector = T.at(0.5)(Vector.zero())
            >>> got.isclose(5 * Vector.e_1, rel_tol=1e-5, abs_tol=1e-5)
            True
        """
        if self.interpolate is not None:
            return self.interpolate(t)
        if self.components is not None:
            return compose([c.at(t) for c in self.components])
        return self if t >= 1.0 else identity()

    def to_matrix(
        self,
        cls: "type[MultiVectorBase]",
        n: int | None = None,
        *,
        backend: MatrixBackend = MatrixBackend.NUMPY,
    ) -> "np.ndarray | sympy.Matrix":
        """Method form of :func:`gacalc.transforms.to_matrix`: this (linear or
        affine) function as a homogeneous ``(n+1) x (n+1)`` matrix, probed in
        the representation ``cls``.  See that function for the conventions
        (translation in the last column; ``backend=MatrixBackend.SYMPY`` stays
        symbolic).

        Example:
            A uniform scale by 2 in 𝒢₂ is the diagonal ``3 x 3`` matrix:

            >>> from gacalc.g2 import Vector
            >>> from gacalc.transforms import uniform_scale
            >>> uniform_scale(m=2).to_matrix(Vector, backend=MatrixBackend.SYMPY)
            Matrix([
            [2, 0, 0],
            [0, 2, 0],
            [0, 0, 1]])
        """
        # Imported here, not at module level: this module is an import-free
        # leaf (see the module docstring) and transforms builds ON it; the
        # lazy import keeps the load-time graph acyclic.
        from gacalc.transforms import to_matrix

        return to_matrix(self, cls, n, backend=backend)

    def to_matrix_template(
        self,
        cls: "type[MultiVectorBase]",
        params: "typing.Sequence[sympy.Symbol]",
        n: int | None = None,
    ) -> "MatrixTemplate":
        """Method form of :func:`gacalc.transforms.to_matrix_template`: compile
        this function, built over the sympy symbols ``params``, into a
        :class:`~gacalc.transforms.MatrixTemplate` whose ``fill(*numbers)`` is a
        few array assignments per call.  See that function for the details.

        Example:
            A scale by the symbol ``m``, filled with ``3.0``, is diagonal:

            >>> import sympy
            >>> from gacalc.g2 import Vector
            >>> from gacalc.transforms import uniform_scale
            >>> m: sympy.Symbol = sympy.Symbol("m")
            >>> uniform_scale(m=m).to_matrix_template(Vector, (m,)).fill(3.0).tolist()
            [[3.0, 0.0, 0.0], [0.0, 3.0, 0.0], [0.0, 0.0, 1.0]]

            A translation by two symbols, filled per call:

            >>> from gacalc.transforms import translate
            >>> TX: sympy.Symbol
            >>> TY: sympy.Symbol
            >>> TX, TY = sympy.symbols("tx ty")
            >>> move: InvertibleFunction[Vector] = (
            ...     translate(b=TX * Vector.e_1 + TY * Vector.e_2)
            ... )
            >>> from gacalc.transforms import MatrixTemplate
            >>> T: MatrixTemplate = move.to_matrix_template(Vector, (TX, TY))
            >>> [float(x) for x in T.fill(3.0, 4.0)[:, 2]]   # 3 x 3; last column
            [3.0, 4.0, 1.0]
        """
        from gacalc.transforms import to_matrix_template  # lazy, as in to_matrix

        return to_matrix_template(self, cls, params, n)

    def steps(self) -> "typing.Iterator[ComposableFunction[V]]":
        """Yield the leaf primitives in application order, flattening nested
        compositions.  A primitive yields itself; a composite yields its
        components' leaves recursively.

        Example:
            A primitive is one step; a composite of two primitives is two:

            >>> from gacalc.g3 import e_1
            >>> from gacalc.transforms import translate
            >>> len(list(translate(b=1 * e_1).steps()))
            1

            >>> from gacalc.transforms import compose, translate, uniform_scale
            >>> from gacalc.g3 import Vector
            >>> f: InvertibleFunction[Vector] = (
            ...     compose([translate(b=1 * Vector.e_1), uniform_scale(m=2.0)])
            ... )
            >>> len(list(f.steps()))
            2
        """
        if self.components is None:
            yield self
        else:
            c: ComposableFunction[V]
            for c in self.components:
                yield from c.steps()


# doc-region-begin invertible function class signature
@dataclasses.dataclass
class InvertibleFunction(ComposableFunction[V]):
    # doc-region-end invertible function class signature
    """A :class:`ComposableFunction` that also carries an ``inverse``.

    Same interface as the base (compose, label, ``at`` / ``steps``), plus a real
    inverse -- so it is the type to require where a function must be reversible
    (a Cayley-graph edge walked backward, an animation played in reverse).

    Also known as: an **automorphism** of ``V`` (an invertible endomorphism);
    under composition these form the automorphism group Aut(V), the group of
    units inside End(V) -- the subclass relation is exactly that inclusion.
    See the module docstring's "Algebraic identity" note.

    Note the constructor is keyword-friendliest as
    ``InvertibleFunction(func=..., latex_repr=..., inverse=..., latex_repr_inv=...)``;
    positionally the order is ``(func, latex_repr, inverse, latex_repr_inv)`` with
    ``linearity`` / ``interpolate`` / ``components`` keyword-only.

    Example:
        Adding 1 and subtracting 1 undo each other:

        >>> add1: InvertibleFunction[float] = InvertibleFunction(
        ...     func=lambda x: x + 1,
        ...     latex_repr="A",
        ...     inverse=lambda x: x - 1,
        ...     latex_repr_inv="A^{-1}",
        ... )
        >>> add1(1), add1.inverse(add1(1))
        (2, 1)
    """

    # doc-region-begin invertible function members
    inverse: typing.Callable[[V], V]  #: The inverse of the wrapped function
    latex_repr_inv: str  #: The LaTeX representation of the inverse
    # doc-region-end invertible function members

    def at(self, t: float) -> "InvertibleFunction[V]":
        """Interpolate — narrower return than the base: an invertible function's
        interpolation (its law, its inverted components, or the identity) is
        itself invertible, so callers can keep inverting without a cast."""
        return typing.cast("InvertibleFunction[V]", super().at(t))

    @typing.overload
    def __matmul__(self, f2: "InvertibleFunction[V]") -> "InvertibleFunction[V]": ...
    @typing.overload
    def __matmul__(self, f2: "ComposableFunction[V]") -> "ComposableFunction[V]": ...
    def __matmul__(self, f2: "ComposableFunction[V]") -> "ComposableFunction[V]":
        """Compose — same narrowing as :meth:`at`, and the operator form of what
        :func:`compose` already promises via *its* overloads: invertible @
        invertible is invertible.  Without this, ``a @ b`` on two
        ``InvertibleFunction``s typed as a bare ``ComposableFunction``, so
        assigning it to an ``InvertibleFunction`` was a type error even though
        the value returned at runtime *is* invertible (``__matmul__`` delegates
        to ``compose``, which resolves invertibility from the parts).  Composing
        with a non-invertible function still yields a ``ComposableFunction``.

        Example:
            >>> from gacalc.functions import InvertibleFunction, inverse
            >>> foo: InvertibleFunction[float] = (
            ...     InvertibleFunction(lambda x: 2 + x, "", lambda x: x - 2, "")
            ... )
            >>> isinstance(foo @ foo, InvertibleFunction)
            True
            >>> inverse(foo @ foo)(9)
            5
        """
        return super().__matmul__(f2)


# doc-region-begin inverse signature
def inverse(f: InvertibleFunction[V]) -> InvertibleFunction[V]:
    # doc-region-end inverse signature
    """Get the inverse of an :class:`InvertibleFunction`.

    Raises :class:`NotInvertibleError` if ``f`` is a bare
    :class:`ComposableFunction` (no inverse) -- e.g. a labelled projection, or a
    :func:`compose` pipeline that contains one.

    Example:
        The inverse of moving by ``2 * e_1`` moves back by ``2 * e_1``; the inverse
        of doubling halves:

        >>> from gacalc.g2 import Vector, e_1
        >>> from gacalc.transforms import translate, uniform_scale
        >>> inverse(translate(b=2 * e_1))(2 * e_1) == Vector.zero()
        True
        >>> inverse(uniform_scale(m=2))(2 * e_1) == 1 * e_1
        True

        >>> from gacalc.functions import InvertibleFunction, inverse
        >>> foo: InvertibleFunction[float] = (
        ...     InvertibleFunction(lambda x: 2 + x, "", lambda x: x - 2, "")
        ... )
        >>> inverse(foo)(foo(5))
        5
    """
    # doc-region-begin inverse body
    if not isinstance(f, InvertibleFunction):
        raise NotInvertibleError(
            f"{getattr(f, 'latex_repr', f)!r} is not invertible; it has no inverse "
            "(a bare ComposableFunction, or a pipeline containing one)"
        )
    f_inverse: InvertibleFunction[V] = InvertibleFunction(
        func=f.inverse,
        latex_repr=f.latex_repr_inv,
        inverse=f.func,
        latex_repr_inv=f.latex_repr,
        linearity=f.linearity,
    )
    # Make inverse commute with at():  inverse(f).at(t) == inverse(f.at(t)) for
    # all t.  A primitive carries its law (inverted); a composite carries its
    # components reversed and each inverted -- the inverse-of-a-composition rule
    # -- so interpolation/iteration recurse correctly through an inverse.
    if f.interpolate is not None:
        # The annotation IS the narrowing: `interpolate` is declared
        # `... | None`, and binding it to a non-optional local is what lets the
        # closure below call it without re-checking for None on every call.
        law: typing.Callable[[float], ComposableFunction[V]] = f.interpolate
        f_inverse.interpolate = lambda t: inverse(
            typing.cast("InvertibleFunction[V]", law(t))
        )
    if f.components is not None:
        f_inverse.components = [
            inverse(typing.cast("InvertibleFunction[V]", c))
            for c in reversed(f.components)
        ]
    return f_inverse
    # doc-region-end inverse body


@typing.overload
def compose(functions: "list[InvertibleFunction[V]]") -> "InvertibleFunction[V]": ...
@typing.overload
def compose(functions: "list[ComposableFunction[V]]") -> "ComposableFunction[V]": ...
def compose(
    functions: "list[ComposableFunction[V]]",
) -> "ComposableFunction[V]":
    r"""Compose a sequence of functions.

    For two functions :math:`f` and :math:`g`, ``compose([f, g])`` is
    :math:`(f \circ g)(x) = f(g(x))` -- i.e. the last function in the list is
    applied first.  The result is an :class:`InvertibleFunction` **iff every part
    is invertible**; if any part is a bare :class:`ComposableFunction` the
    composite is one too (it has no inverse).

    Example:
        The last function in the list runs first, so order matters: doubling
        ``1 * e_1`` then moving it by ``1 * e_1`` gives ``3 * e_1``, the other order
        ``4 * e_1``:

        >>> from gacalc.g2 import e_1
        >>> from gacalc.transforms import translate, uniform_scale
        >>> compose([translate(b=1 * e_1), uniform_scale(m=2)])(1 * e_1) == 3 * e_1
        True
        >>> compose([uniform_scale(m=2), translate(b=1 * e_1)])(1 * e_1) == 4 * e_1
        True

        >>> from gacalc.functions import compose, InvertibleFunction, inverse
        >>> add2: InvertibleFunction[float] = (
        ...     InvertibleFunction(lambda x: x + 2, "", lambda x: x - 2, "")
        ... )
        >>> scale3: InvertibleFunction[float] = (
        ...     InvertibleFunction(lambda x: x * 3, "", lambda x: x / 3, "")
        ... )
        >>> fn: InvertibleFunction[float] = (
        ...     compose([scale3, add2])
        ... )  # scale3(add2(x)) = 3 * (x + 2)
        >>> fn(1)
        9
        >>> inverse(fn)(9)
        1.0
    """
    fns: list[ComposableFunction[V]] = list(functions)

    def composed_fn(x: V) -> V:
        f: ComposableFunction[V]
        for f in reversed(fns):
            x = f(x)
        return x

    tex_str: str = ""
    f: ComposableFunction[V]
    for f in reversed(fns):
        tex_str = f.latex_repr if not tex_str else f.latex_repr + r" \circ " + tex_str
    linearity: Linearity = max((f.linearity for f in fns), default=Linearity.LINEAR)

    inv_fns: list[InvertibleFunction[V]] = [
        f for f in fns if isinstance(f, InvertibleFunction)
    ]
    if len(inv_fns) != len(fns):
        # some part has no inverse -> the whole composite has none
        return ComposableFunction(
            composed_fn,
            tex_str,
            components=list(fns),
            linearity=linearity,
        )

    def inv_composed_fn(x: V) -> V:
        f: InvertibleFunction[V]
        for f in inv_fns:
            x = inverse(f)(x)
        return x

    inv_str: str = ""
    invertible_fn: InvertibleFunction[V]
    for invertible_fn in inv_fns:
        step: str = inverse(invertible_fn).latex_repr
        inv_str = step if not inv_str else step + r" \circ " + inv_str

    return InvertibleFunction(
        func=composed_fn,
        latex_repr=tex_str,
        inverse=inv_composed_fn,
        latex_repr_inv=inv_str,
        components=list(fns),
        linearity=linearity,
    )


def function_label(
    name: str,
    constants: typing.Sequence[str],
    *,
    superscript: str | None = None,
    inverse: bool = False,
) -> str:
    r"""The LaTeX label of a function named without its input, ``name_{c_1, c_2}``.

    The book writes what a function holds constant as a subscript on its name, so a
    composition reads ``T_{b} \circ R_{\theta}``. A rotation from one direction to
    another puts its start in the subscript and its end in the superscript,
    ``R_{a}^{b}``. An inverse is raised to ``-1``, with the same constants.

    Args:
        name: the function's name in LaTeX, such as ``T`` or ``\operatorname{proj}``.
        constants: the LaTeX of each constant in the subscript, in order.
        superscript: the LaTeX of the constant written as a superscript, if any.
        inverse: whether to label the function's inverse.

    Returns:
        str: the label, without dollar signs.

    Example:
        A translate, and the inverse of a rotation from one direction to another:

        >>> function_label("T", ["b"])
        'T_{b}'
        >>> function_label("R", ["a"], superscript="b", inverse=True)
        '(R_{a}^{b})^{-1}'
        >>> function_label("R", [r"\theta"], inverse=True)
        'R_{\\theta}^{-1}'
    """
    label: str = name + "_{" + ", ".join(constants) + "}"
    match (superscript, inverse):
        case (None, False):
            return label
        case (None, True):
            return label + "^{-1}"
        case (str(), False):
            return label + "^{" + superscript + "}"
        case (str(), True):
            return "(" + label + "^{" + superscript + "})^{-1}"
        case _:
            raise TypeError(
                "function_label: superscript must be a str or None, "
                f"not {superscript!r}"
            )


#: The LaTeX name of a rotation, as the book writes it.
ROTATION_NAME: typing.Final[str] = "R"


def identity() -> InvertibleFunction[V]:
    """The identity function -- its own inverse, ``LINEAR``, labelled ``I``.

    Example:
        It returns its input unchanged, and so does its inverse:

        >>> from gacalc.g2 import e_1, e_2
        >>> identity()(1 * e_1 + 2 * e_2) == 1 * e_1 + 2 * e_2
        True
        >>> inverse(identity())(1 * e_1) == 1 * e_1
        True
    """

    def f(vector: V) -> V:
        return vector

    return InvertibleFunction(
        func=f,
        latex_repr="I",
        inverse=f,
        latex_repr_inv="I",
        interpolate=lambda t: identity(),
        linearity=Linearity.LINEAR,
    )
