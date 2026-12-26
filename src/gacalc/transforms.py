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

"""Representation-agnostic transform layer.

``InvertibleFunction`` wraps a function and its inverse (plus LaTeX labels) and
composes via ``compose`` / ``@``.  The transform *factories* (``translate``,
``uniform_scale``, ``scale_non_uniform``, ...) are **representation preserving**:
each derives any basis vectors it needs from the *type of the value it is applied
to* (via the ``MultiVectorBase`` interchange protocol --
``type(vector).basis_vector(i)``), so a ``G`` in yields a ``G`` out, a ``Gn``
in yields a ``Gn`` out, and so on.  Nothing here closes over a specific
representation's basis constants.

This module imports only ``base`` (the abstract base), never a concrete
representation, so it stays free of any single algebra.  ``gn.py`` re-exports
these names, so ``from gacalc.gn import translate`` also works.

Rotation is *derived from* the algebra, and packaged here three ways, all
free functions:  :func:`projection_rotation` is the from-vector/to-vector
*projection* formula (split the operand into in-plane + perpendicular parts,
turn the in-plane part), kept for teaching;  :func:`versor_rotation` wraps the
same from/to rotation as a *versor* sandwich (one fixed rotation);  and
:func:`plane_rotation` separates the two concerns the from/to form conflates
-- it takes two vectors that *define a plane* (their normalized wedge is the
plane's unit bivector ``i``) and returns a function of the angle, so one plane
established once yields any rotation angle on demand (and interpolation for
free).  The versor *builder* ``MultiVectorBase.versor_from_vectors(from, to)``
remains the algebra-level primitive.  Every rotation here names its plane, so a
vector with an ``e_3`` (or higher) component is never silently mis-transformed.

This is the module to import from: it re-exports the leaf
:mod:`gacalc.functions` (``ComposableFunction``, ``InvertibleFunction``,
``compose``, ``inverse``, ``identity``, :class:`Linearity`), including their
*animation* layer (``at`` / ``steps`` plus the ``interpolate`` / ``components``
fields, ported from the author's *modelviewprojection* book), and adds
:func:`to_matrix` (the homogeneous matrix of a linear/affine function).
"""

__all__ = [
    "ComposableFunction",
    "InvertibleFunction",
    "Linearity",
    "MatrixBackend",
    "NotInvertibleError",
    "inverse",
    "compose",
    "function_label",
    "ROTATION_NAME",
    "compose_intermediate_fns",
    "compose_intermediate_fns_and_fn",
    "identity",
    "translate",
    "projection_rotation",
    "coordinate_along",
    "line_to_line_projection",
    "line_to_line_rejection",
    "line_to_plane_projection",
    "line_from_plane_rejection",
    "require_on_line",
    "versor_rotation",
    "plane_rotation",
    "bivector_rotation",
    "uniform_scale",
    "scale_non_uniform",
    "to_matrix",
    "MatrixTemplate",
    "to_matrix_template",
    "MultiVectorFn",
]


import dataclasses
import math
import typing
from collections.abc import Mapping, Sequence

import numpy as np
import sympy

from gacalc.base import (
    Blade,
    MultiVectorBase,
    MultiVectorFn,
    Real,
    describe_caller,
    resolve_float_tolerance,
    validation_guard,
)
from gacalc.functions import (
    ROTATION_NAME,
    ComposableFunction,
    InvertibleFunction,
    Linearity,
    MatrixBackend,
    NotInvertibleError,
    compose,
    function_label,
    identity,
    inverse,
)

#: Type variable for the values the GA-specific transform factories produce.
#: Bound to ``MultiVectorBase`` (each derives a basis from the value's own type);
#: the underlying ``functions`` layer uses an unbounded ``V``.
V = typing.TypeVar("V", bound=MultiVectorBase)


def compose_intermediate_fns(
    functions: Sequence[InvertibleFunction[V]],
    relative_basis: bool = False,
) -> typing.Iterable[InvertibleFunction[V]]:
    """Like ``compose``, but returns each of the partial compositions.

    Example:
        >>> from gacalc.transforms import (
        ...     compose_intermediate_fns,
        ...     InvertibleFunction,
        ... )
        >>> add2: InvertibleFunction[float] = (
        ...     InvertibleFunction(lambda x: x + 2, "", lambda x: x - 2, "")
        ... )
        >>> scale5: InvertibleFunction[float] = (
        ...     InvertibleFunction(lambda x: x * 5, "", lambda x: x / 5, "")
        ... )
        >>> # natural basis: scale5(add2(x))
        >>> fns: list[InvertibleFunction[float]] = list(
        ...     compose_intermediate_fns([add2, scale5])
        ... )
        >>> len(fns)
        3
        >>> [fns[0](1), fns[1](1), fns[2](1)]
        [1, 5, 7]
        >>> # relative basis
        >>> fns = compose_intermediate_fns([add2, scale5], relative_basis=True)
        >>> [fns[0](1), fns[1](1), fns[2](1)]
        [1, 3, 7]
    """
    # Unpacking rather than ``+``: ``functions`` is a read-only Sequence (any
    # sequence of transforms is acceptable here), and ``list + Sequence`` is not a
    # supported operation -- ``[a, *b]`` is, and builds the same list.
    functions_with_identity_fn: list[InvertibleFunction[V]] = (
        [identity(), *functions] if relative_basis else [*functions, identity()]
    )

    return [
        compose(fs)
        for fs in (
            [
                functions_with_identity_fn[i:]
                for i in reversed(range(len(functions_with_identity_fn)))
            ]
            if not relative_basis
            else [
                functions_with_identity_fn[:i]
                for i in range(1, len(functions_with_identity_fn) + 1)
            ]
        )
    ]


def compose_intermediate_fns_and_fn(
    functions: Sequence[InvertibleFunction[V]],
    relative_basis: bool = False,
) -> list[tuple[InvertibleFunction[V], InvertibleFunction[V]]]:
    """Like ``compose_intermediate_fns``, paired with the function applied at each step.

    Example:
        >>> from gacalc.transforms import (
        ...     compose_intermediate_fns_and_fn,
        ...     InvertibleFunction,
        ... )
        >>> add2: InvertibleFunction[float] = (
        ...     InvertibleFunction(lambda x: x + 2, "", lambda x: x - 2, "")
        ... )
        >>> scale5: InvertibleFunction[float] = (
        ...     InvertibleFunction(lambda x: x * 5, "", lambda x: x / 5, "")
        ... )
        >>> for aggregate_fn, current_fn in compose_intermediate_fns_and_fn(
        ...         [add2, scale5]):
        ...     print(aggregate_fn(1), current_fn(1))
        1 5
        5 3
        7 1
    """
    return list(
        zip(
            compose_intermediate_fns(functions, relative_basis=relative_basis),
            [identity(), *functions]
            if relative_basis
            else reversed([identity(), *functions]),
        )
    )


# doc-region-begin translate signature
def translate(b: V) -> InvertibleFunction[V]:
    # doc-region-end translate signature
    """Translate by ``b``.  The result has the same representation as ``b``.

    The parameter is named ``b`` on purpose: in ``f(x) = m*x + b`` it is the
    **intercept** -- the part that shifts without stretching.  Call it by name
    (``translate(b=3 * e_1)``) in teaching code, so the line-equation link is
    visible where the transform is used.  See also :func:`uniform_scale` for the
    ``m`` half.

    Examples:
        Translating by ``3 * e_1`` moves the origin to ``3 * e_1`` and shifts every
        other point by the same amount; the inverse shifts it back:

        >>> from gacalc.g2 import Vector, e_1, e_2
        >>> translate(b=3 * e_1)(Vector.zero()) == 3 * e_1
        True
        >>> translate(b=3 * e_1)(1 * e_2) == 3 * e_1 + 1 * e_2
        True
        >>> inverse(translate(b=3 * e_1))(3 * e_1) == Vector.zero()
        True

        General symbolic vectors show it adds coordinate by coordinate:

        >>> import sympy
        >>> x_1: sympy.Symbol
        >>> x_2: sympy.Symbol
        >>> b_1: sympy.Symbol
        >>> b_2: sympy.Symbol
        >>> x_1, x_2, b_1, b_2 = sympy.symbols("x_1 x_2 b_1 b_2")
        >>> translate(b=b_1 * e_1 + b_2 * e_2)(x_1 * e_1 + x_2 * e_2) == (
        ...     (x_1 + b_1) * e_1 + (x_2 + b_2) * e_2
        ... )
        True
    """

    # doc-region-begin translate body
    def f(vector: V) -> V:
        return vector + b

    def f_inv(vector: V) -> V:
        return vector - b

    return InvertibleFunction(
        func=f,
        latex_repr=function_label("T", [b._repr_latex_()[1:-1]]),
        inverse=f_inv,
        latex_repr_inv=function_label("T", [(-b)._repr_latex_()[1:-1]]),
        interpolate=lambda t: translate(b * t),
        linearity=Linearity.AFFINE,
    )
    # doc-region-end translate body


def projection_rotation(
    from_vector: V,
    to_vector: V,
) -> MultiVectorFn:
    r"""A rotation built by the **projection** formula: split the operand into its
    part *in* the ``from_vector ^ to_vector`` plane and its part perpendicular to
    it, turn the in-plane part through the angle from ``from_vector`` to
    ``to_vector``, and leave the perpendicular part fixed.

    Each of ``from_vector`` / ``to_vector`` is divided by its own magnitude
    *inside* the turn (not normalized up front), so their lengths cancel and this
    is a *pure* rotation (no scaling) whatever the inputs' magnitudes.  It is the
    projection formulation of the same rotation
    that :func:`versor_rotation` produces via the versor sandwich
    ``R * v * R.inverse()`` (``R = versor_from_vectors(from_vector, to_vector)``); both
    agree.  This form is kept for teaching -- it makes the in-plane / perpendicular
    split explicit -- while ``versor_rotation`` is the faster, more general path.
    Like every factory here it is representation-agnostic: the operand's own type
    supplies the basis, so a ``G`` in yields a ``G`` out, ``Gn`` yields ``Gn``.

    A rotation from the zero vector to the zero vector is the identity; from zero
    to a nonzero vector (or back) raises ``ValueError``
    (:meth:`~gacalc.base.MultiVectorBase.require_rotation_endpoints`).

    Example:
        A quarter turn from ``e_1`` to ``e_2`` sends ``e_1`` to ``e_2`` and ``e_2``
        to ``-e_1``; the lengths of the two vectors do not matter, only their
        directions:

        >>> from gacalc.g3 import e_1, e_2, e_3
        >>> f: MultiVectorFn = projection_rotation(e_1, e_2)
        >>> f(1 * e_1) == 1 * e_2, f(1 * e_2) == -1 * e_1, f(1 * e_3) == 1 * e_3
        (True, True, True)
        >>> projection_rotation(5 * e_1, 2 * e_2)(1 * e_1) == 1 * e_2
        True
        >>> from gacalc.g3 import Vector
        >>> zero: Vector = 0 * e_1
        >>> projection_rotation(zero, zero)(3 * e_1) == 3 * e_1  # 0 -> 0: identity
        True
        >>> projection_rotation(zero, 1 * e_2)  # doctest: +ELLIPSIS
        Traceback (most recent call last):
            ...
        ValueError: projection_rotation (...): cannot rotate between the zero ...

        A general angle:

        >>> import math
        >>> from gacalc.transforms import projection_rotation
        >>> from gacalc.g3 import Vector
        >>> to: Vector = math.cos(1.0) * Vector.e_1 + math.sin(1.0) * Vector.e_2
        >>> f = projection_rotation(Vector.e_1, to)
        >>> f(Vector.e_1).isclose(to, rel_tol=1e-5, abs_tol=1e-5)  # from -> to
        True
        >>> f(Vector.e_3).isclose(Vector.e_3, rel_tol=1e-5, abs_tol=1e-5)
        True
    """
    MultiVectorBase.require_rotation_endpoints(from_vector, to_vector)
    plane: MultiVectorBase = from_vector ^ to_vector
    cls: type[V] = type(from_vector)
    if plane == type(plane).zero():
        # Parallel vectors span no plane. Both zero, or pointing the same way, the
        # rotation is the identity (as versor_rotation gives); pointing opposite
        # ways, no plane of rotation is singled out.
        both_zero: bool = from_vector == cls.zero()
        same_way: bool | None = (
            both_zero
            or sympy.sympify(from_vector.dot(to_vector).scalar_part()).is_positive
        )
        if not both_zero:
            MultiVectorBase.require_not_opposite(from_vector, to_vector)
        if same_way is not True:
            raise ValueError(
                "projection_rotation: from_vector and to_vector are parallel, and "
                "their coordinates cannot tell whether they point the same way (the "
                "identity) or opposite ways (no rotation); give the symbols a sign: "
                f"{from_vector!r}, {to_vector!r}"
            )

        def identity_on_vectors(value: MultiVectorBase) -> MultiVectorBase:
            MultiVectorBase.require_vector(value)
            return value

        return identity_on_vectors

    components_in_plane: ComposableFunction[MultiVectorBase] = cls.project(plane)
    components_exterior_to_plane: ComposableFunction[MultiVectorBase] = cls.reject(
        plane
    )

    def r(value: MultiVectorBase) -> MultiVectorBase:
        MultiVectorBase.require_vector(value)
        return (
            components_in_plane(value) * from_vector.normalize() * to_vector.normalize()
        ) + components_exterior_to_plane(value)

    return r


@validation_guard
def require_on_line(
    vector: MultiVectorBase,
    along: MultiVectorBase,
    float_close_to_zero: bool | None = None,
) -> None:
    """Raise ``ValueError`` unless ``vector`` lies on the line of ``along``.

    The zero vector is on every line.  The message names the caller and its call
    site (:func:`~gacalc.base.describe_caller`).

    Args:
        vector: the vector to check.
        along: the nonzero vector spanning the line.
        float_close_to_zero: when ``True``, test with the tolerance of
            :meth:`~gacalc.base.MultiVectorBase.is_parallel_to`.
            ``None`` (the default) does so when the inputs hold floats.

    Raises:
        ValueError: if ``vector`` is nonzero and not parallel to ``along``.

    Examples:
        >>> from gacalc.g2 import e_1, e_2
        >>> require_on_line(2 * e_1 + 2 * e_2, along=1 * e_1 + 1 * e_2)  # on it
        >>> require_on_line(0 * e_1, along=1 * e_2)  # the origin is on every line
        >>> require_on_line(1 * e_2, along=1 * e_1)  # doctest: +ELLIPSIS
        Traceback (most recent call last):
        ...
        ValueError: ... is not on the line of ...
    """
    if vector != type(vector).zero() and not vector.is_parallel_to(
        along,
        float_close_to_zero,
    ):
        raise ValueError(f"{describe_caller()}: {vector} is not on the line of {along}")


def coordinate_along(
    vector: MultiVectorBase,
    along: MultiVectorBase,
    *,
    float_close_to_zero: bool | None = None,
) -> Real:
    """The coordinate ``c`` of ``vector`` on the line of ``along``: ``c * along``.

    ``c`` is read off the projection of ``vector`` onto ``along``.  The projection
    is ``P(v) = (v · a) * a⁻¹``, and for a vector ``a⁻¹ = a / |a|²``, so
    ``P(v) = (v · a⁻¹) * a``.  ``vector`` lies on the line, so it is its own
    projection, and its coordinate is that factor: ``c = v · a⁻¹ = (v · a) / |a|²``.
    Since ``v · a = |v| * |a| * cos(θ)``, this is the signed ratio of the
    magnitudes, ``c = (|v| / |a|) * cos(θ)``, where ``cos(θ)`` is ``+1`` when
    ``vector`` points the same way as ``along`` and ``-1`` when it points the other
    way.  The dot-product form needs no square root, and ``a⁻¹`` comes from
    ``inverse``, so exact input stays exact (ints become exact rationals), float
    stays float, and symbolic input stays a rational expression.

    Args:
        vector: a vector on the line of ``along`` (the zero vector gives 0).
        along: the nonzero vector spanning the line.
        float_close_to_zero: when ``True``, test "on the line" with the tolerance
            of :meth:`~gacalc.base.MultiVectorBase.is_parallel_to`.
            ``None`` (the default) does so when the inputs hold floats.

    Returns:
        Real: the scalar ``c`` with ``vector = c * along``.

    Raises:
        ValueError: if either argument is not a vector, ``along`` is zero, or
            ``vector`` is off the line of ``along``.

    Examples:
        Along a basis direction the coordinate is just the coefficient; along a
        longer vector on the same line it is smaller, in proportion:

        >>> from gacalc.g2 import e_1, e_2
        >>> coordinate_along(3 * e_1, along=e_1)
        3
        >>> coordinate_along(-2 * e_2, along=e_2)
        -2
        >>> coordinate_along(3 * e_1, along=3 * e_1)
        1

        A line in a general direction:

        >>> coordinate_along(6 * e_1 + 3 * e_2, along=2 * e_1 + 1 * e_2)
        3
        >>> coordinate_along(1 * e_1, along=2 * e_1)
        1/2
        >>> coordinate_along(1 * e_2, along=2 * e_1)  # doctest: +ELLIPSIS
        Traceback (most recent call last):
        ...
        ValueError: coordinate_along (...): ... is not on the line of ...
    """
    MultiVectorBase.require_vectors((vector, along))
    if along == type(along).zero():
        raise ValueError("coordinate_along: the zero vector spans no line")
    require_on_line(vector, along, float_close_to_zero)
    # The factor of the projection (v · a) * a⁻¹ = (v · a⁻¹) * a, computed in the
    # algebra so each representation keeps its exact/float/symbolic arithmetic.
    return vector.dot(along.inverse()).scalar_part()


def line_to_line_projection(
    from_vector: MultiVectorBase,
    to_vector: MultiVectorBase,
    *,
    float_close_to_zero: bool | None = None,
) -> InvertibleFunction[MultiVectorBase]:
    """Projection onto the line of ``to_vector``, restricted to the line of
    ``from_vector``: invertible, because it sends one line onto the other.

    Projecting the whole space onto a line throws the rejected part away, so
    :meth:`~gacalc.base.MultiVectorBase.project` has no inverse.  On the single line
    of ``from_vector`` nothing is thrown away: ``c * from_vector`` goes to
    ``c * P(from_vector)``, with ``P`` the projection onto ``to_vector``, and the
    inverse sends ``d * P(from_vector)`` back to ``d * from_vector``.  Each direction
    checks that its input is on its line.  ``from_vector`` and ``to_vector`` must
    not be perpendicular, or the projection squashes the line to a point.

    Args:
        from_vector: spans the line the function takes input on.
        to_vector: spans the line the function projects onto.
        float_close_to_zero: when ``True``, test "on the line" and "perpendicular"
            with a floating-point tolerance.
            ``None`` (the default) does so when the inputs hold floats.

    Returns:
        gacalc.functions.InvertibleFunction[MultiVectorBase]: the projection from
        one line to the other, and its inverse.

    Raises:
        ValueError: if either argument is not a vector or is zero, or they are
            perpendicular; and, when the function or its inverse is applied, if the
            input is off its line.

    Examples:
        From the diagonal line of ``1 * e_1 + 1 * e_2`` onto the ``e_1`` axis: each
        point of the diagonal drops straight down to the axis, and the inverse
        climbs back up to the diagonal:

        >>> from gacalc.g2 import e_1, e_2
        >>> P: InvertibleFunction[MultiVectorBase] = line_to_line_projection(
        ...     from_vector=1 * e_1 + 1 * e_2, to_vector=1 * e_1
        ... )
        >>> P(1 * e_1 + 1 * e_2) == 1 * e_1
        True
        >>> P(2 * e_1 + 2 * e_2) == 2 * e_1
        True
        >>> P.inverse(3 * e_1) == 3 * e_1 + 3 * e_2
        True

        The frame ``v_1 = 2 * e_1``, ``v_2 = 1 * e_1 + 3 * e_2``, and ``y = 1 * v_1 +
        1 * v_2``.  ``e_2`` is perpendicular to ``v_1``, so ``y``'s projection onto
        it comes from ``v_2`` alone, and the inverse returns ``y``'s ``v_2`` part:

        >>> from gacalc.g2 import e_1, e_2
        >>> from gacalc.g2 import Vector
        >>> v_2: Vector = 1 * e_1 + 3 * e_2
        >>> y: Vector = 3 * e_1 + 3 * e_2
        >>> P = line_to_line_projection(from_vector=v_2, to_vector=1 * e_2)
        >>> P(v_2) == 3 * e_2
        True
        >>> P.inverse(y.projected_onto(1 * e_2)) == v_2
        True
        >>> P(y)  # y is not on v_2's line  # doctest: +ELLIPSIS
        Traceback (most recent call last):
        ...
        ValueError: ...forward (...): ... is not on the line of ...
    """
    MultiVectorBase.require_vectors((from_vector, to_vector))
    if from_vector.is_orthogonal_to(to_vector, float_close_to_zero):
        raise ValueError(
            "line_to_line_projection: from_vector and to_vector are perpendicular, "
            "so the projection squashes the line to a point"
        )
    # The projection of from_vector: it spans the line the function maps onto.
    shadow_vector: MultiVectorBase = from_vector.projected_onto(to_vector)

    def forward(x: MultiVectorBase) -> MultiVectorBase:
        # On the line of from_vector the restriction is the projection itself.
        require_on_line(x, from_vector, float_close_to_zero)
        return x.projected_onto(to_vector)

    def backward(z: MultiVectorBase) -> MultiVectorBase:
        return from_vector * coordinate_along(
            z,
            along=shadow_vector,
            float_close_to_zero=float_close_to_zero,
        )

    constants: list[str] = [to_vector._repr_latex_().strip("$")]
    return InvertibleFunction(
        func=forward,
        latex_repr=function_label(r"\operatorname{proj}", constants),
        inverse=backward,
        latex_repr_inv=function_label(r"\operatorname{proj}", constants, inverse=True),
        linearity=Linearity.LINEAR,
    )


def line_to_line_rejection(
    from_vector: MultiVectorBase,
    away_from: MultiVectorBase,
    *,
    float_close_to_zero: bool | None = None,
) -> InvertibleFunction[MultiVectorBase]:
    """Rejection away from ``away_from``, restricted to the line of ``from_vector``:
    invertible, because it sends one line onto the other.

    Rejecting the whole space away from a vector throws the projected part away, so
    :meth:`~gacalc.base.MultiVectorBase.reject` has no inverse.  On the single line
    of ``from_vector`` nothing is thrown away: ``c * from_vector`` goes to
    ``c * R(from_vector)``, with ``R`` the rejection away from ``away_from``, and the
    inverse sends ``d * R(from_vector)`` back to ``d * from_vector``.  Each direction
    checks that its input is on its line.  ``from_vector`` must not be parallel to
    ``away_from``, or the rejection squashes the line to a point.

    Args:
        from_vector: spans the line the function takes input on.
        away_from: the vector whose direction the rejection removes.
        float_close_to_zero: when ``True``, test "on the line" and "parallel" with
            a floating-point tolerance.
            ``None`` (the default) does so when the inputs hold floats.

    Returns:
        gacalc.functions.InvertibleFunction[MultiVectorBase]: the rejection from
        one line to the other, and its inverse.

    Raises:
        ValueError: if either argument is not a vector or is zero, or they are
            parallel; and, when the function or its inverse is applied, if the
            input is off its line.

    Examples:
        From the diagonal line of ``1 * e_1 + 1 * e_2``, rejecting away from the
        ``e_1`` axis: each point of the diagonal keeps only its height, and the
        inverse moves back out along the diagonal:

        >>> from gacalc.g2 import e_1, e_2
        >>> R: InvertibleFunction[MultiVectorBase] = (
        ...     line_to_line_rejection(from_vector=1 * e_1 + 1 * e_2, away_from=1 * e_1)
        ... )
        >>> R(1 * e_1 + 1 * e_2) == 1 * e_2
        True
        >>> R(2 * e_1 + 2 * e_2) == 2 * e_2
        True
        >>> R.inverse(3 * e_2) == 3 * e_1 + 3 * e_2
        True
        >>> R(1 * e_1)  # not on the diagonal  # doctest: +ELLIPSIS
        Traceback (most recent call last):
        ...
        ValueError: ...forward (...): ... is not on the line of ...
    """
    MultiVectorBase.require_vectors((from_vector, away_from))
    if from_vector.is_parallel_to(away_from, float_close_to_zero):
        raise ValueError(
            "line_to_line_rejection: from_vector is parallel to away_from, "
            "so the rejection squashes the line to a point"
        )
    # The rejection of from_vector: it spans the line the function maps onto.
    shadow_vector: MultiVectorBase = from_vector.rejected_away_from(away_from)

    def forward(x: MultiVectorBase) -> MultiVectorBase:
        # On the line of from_vector the restriction is the rejection itself.
        require_on_line(x, from_vector, float_close_to_zero)
        return x.rejected_away_from(away_from)

    def backward(z: MultiVectorBase) -> MultiVectorBase:
        return from_vector * coordinate_along(
            z,
            along=shadow_vector,
            float_close_to_zero=float_close_to_zero,
        )

    constants: list[str] = [away_from._repr_latex_().strip("$")]
    return InvertibleFunction(
        func=forward,
        latex_repr=function_label(r"\operatorname{rej}", constants),
        inverse=backward,
        latex_repr_inv=function_label(r"\operatorname{rej}", constants, inverse=True),
        linearity=Linearity.LINEAR,
    )


def _require_plane(plane: MultiVectorBase, caller: str) -> None:
    """Raise ``ValueError`` unless ``plane`` is a nonzero bivector."""
    if plane.grades() != [2]:
        raise ValueError(f"{caller}: the plane must be a nonzero bivector, got {plane}")


def _is_zero(value: MultiVectorBase, float_close_to_zero: bool | None) -> bool:
    """Whether ``value`` is zero, with ``is_parallel_to``'s tolerance when asked (or,
    for ``None``, when ``value`` holds floats)."""
    if resolve_float_tolerance(float_close_to_zero, (value,)):
        return value.isclose(type(value).zero(), rel_tol=1e-5, abs_tol=1e-5)
    return value == type(value).zero()


def line_to_plane_projection(
    from_vector: MultiVectorBase,
    to_plane: MultiVectorBase,
    *,
    float_close_to_zero: bool | None = None,
) -> InvertibleFunction[MultiVectorBase]:
    """Projection onto the plane ``to_plane``, restricted to the line of
    ``from_vector``: invertible, because it sends that line onto a line in the plane.

    Projecting the whole space onto a plane throws the part along the plane's normal
    away, so :meth:`~gacalc.base.MultiVectorBase.project` has no inverse.  On the
    single line of ``from_vector`` nothing is thrown away: ``c * from_vector`` goes to
    ``c * P(from_vector)``, with ``P`` the projection onto the plane (H&S eq 2.9), and
    the inverse sends ``d * P(from_vector)`` back to ``d * from_vector``.  Each
    direction checks that its input is on its line.  ``from_vector`` must not be
    perpendicular to the plane, or the projection squashes the line to a point.

    Args:
        from_vector: spans the line the function takes input on.
        to_plane: the plane, a bivector.
        float_close_to_zero: when ``True``, test "on the line" and "perpendicular"
            with a floating-point tolerance.
            ``None`` (the default) does so when the inputs hold floats.

    Returns:
        gacalc.functions.InvertibleFunction[MultiVectorBase]: the projection from
        the line to its image in the plane, and its inverse.

    Raises:
        ValueError: if ``from_vector`` is not a nonzero vector, ``to_plane`` is not
            a nonzero bivector, or ``from_vector`` is perpendicular to the plane;
            and, when the function or its inverse is applied, if the input is off
            its line.

    Examples:
        From the line of ``1 * e_1 + 1 * e_3`` onto the ``e_1``-``e_2`` plane: each
        point drops straight down to the plane, and the inverse climbs back up:

        >>> from gacalc.g3 import Bivector, e_1, e_2, e_3
        >>> P: InvertibleFunction[MultiVectorBase] = line_to_plane_projection(
        ...     from_vector=1 * e_1 + 1 * e_3, to_plane=1 * Bivector.e_12
        ... )
        >>> P(2 * e_1 + 2 * e_3) == 2 * e_1
        True
        >>> P.inverse(3 * e_1) == 3 * e_1 + 3 * e_3
        True
        >>> line_to_plane_projection(  # doctest: +ELLIPSIS
        ...     from_vector=1 * e_3, to_plane=1 * Bivector.e_12
        ... )
        Traceback (most recent call last):
        ...
        ValueError: line_to_plane_projection: from_vector is perpendicular ...
    """
    MultiVectorBase.require_vector(from_vector)
    _require_plane(to_plane, "line_to_plane_projection")
    # The projection of from_vector: it spans the line the function maps onto.
    shadow_vector: MultiVectorBase = from_vector.projected_onto(to_plane)
    if _is_zero(shadow_vector, float_close_to_zero):
        raise ValueError(
            "line_to_plane_projection: from_vector is perpendicular to the plane, "
            "so the projection squashes the line to a point"
        )

    def forward(x: MultiVectorBase) -> MultiVectorBase:
        # On the line of from_vector the restriction is the projection itself.
        require_on_line(x, from_vector, float_close_to_zero)
        return x.projected_onto(to_plane)

    def backward(z: MultiVectorBase) -> MultiVectorBase:
        return from_vector * coordinate_along(
            z,
            along=shadow_vector,
            float_close_to_zero=float_close_to_zero,
        )

    constants: list[str] = [to_plane._repr_latex_().strip("$")]
    return InvertibleFunction(
        func=forward,
        latex_repr=function_label(r"\operatorname{proj}", constants),
        inverse=backward,
        latex_repr_inv=function_label(r"\operatorname{proj}", constants, inverse=True),
        linearity=Linearity.LINEAR,
    )


def line_from_plane_rejection(
    from_vector: MultiVectorBase,
    away_from_plane: MultiVectorBase,
    *,
    float_close_to_zero: bool | None = None,
) -> InvertibleFunction[MultiVectorBase]:
    """Rejection away from the plane ``away_from_plane``, restricted to the line of
    ``from_vector``: invertible, because it sends that line onto a line.

    Rejecting the whole space away from a plane throws the part in the plane away, so
    :meth:`~gacalc.base.MultiVectorBase.reject` has no inverse.  On the single line of
    ``from_vector`` nothing is thrown away: ``c * from_vector`` goes to
    ``c * R(from_vector)``, with ``R`` the rejection away from the plane, and the
    inverse sends ``d * R(from_vector)`` back to ``d * from_vector``.  Each direction
    checks that its input is on its line.  ``from_vector`` must not lie in the plane,
    or the rejection squashes the line to a point.

    Args:
        from_vector: spans the line the function takes input on.
        away_from_plane: the plane, a bivector.
        float_close_to_zero: when ``True``, test "on the line" and "in the plane"
            with a floating-point tolerance.
            ``None`` (the default) does so when the inputs hold floats.

    Returns:
        gacalc.functions.InvertibleFunction[MultiVectorBase]: the rejection from
        the line to its image, and its inverse.

    Raises:
        ValueError: if ``from_vector`` is not a nonzero vector, ``away_from_plane``
            is not a nonzero bivector, or ``from_vector`` lies in the plane; and,
            when the function or its inverse is applied, if the input is off its
            line.

    Examples:
        From the line of ``1 * e_1 + 1 * e_3``, rejecting away from the
        ``e_1``-``e_2`` plane: each point keeps only its height above the plane:

        >>> from gacalc.g3 import Bivector, e_1, e_2, e_3
        >>> R: InvertibleFunction[MultiVectorBase] = line_from_plane_rejection(
        ...     from_vector=1 * e_1 + 1 * e_3, away_from_plane=1 * Bivector.e_12
        ... )
        >>> R(2 * e_1 + 2 * e_3) == 2 * e_3
        True
        >>> R.inverse(3 * e_3) == 3 * e_1 + 3 * e_3
        True
    """
    MultiVectorBase.require_vector(from_vector)
    _require_plane(away_from_plane, "line_from_plane_rejection")
    # The rejection of from_vector: it spans the line the function maps onto.
    shadow_vector: MultiVectorBase = from_vector.rejected_away_from(away_from_plane)
    if _is_zero(shadow_vector, float_close_to_zero):
        raise ValueError(
            "line_from_plane_rejection: from_vector lies in the plane, "
            "so the rejection squashes the line to a point"
        )

    def forward(x: MultiVectorBase) -> MultiVectorBase:
        # On the line of from_vector the restriction is the rejection itself.
        require_on_line(x, from_vector, float_close_to_zero)
        return x.rejected_away_from(away_from_plane)

    def backward(z: MultiVectorBase) -> MultiVectorBase:
        return from_vector * coordinate_along(
            z,
            along=shadow_vector,
            float_close_to_zero=float_close_to_zero,
        )

    constants: list[str] = [away_from_plane._repr_latex_().strip("$")]
    return InvertibleFunction(
        func=forward,
        latex_repr=function_label(r"\operatorname{rej}", constants),
        inverse=backward,
        latex_repr_inv=function_label(r"\operatorname{rej}", constants, inverse=True),
        linearity=Linearity.LINEAR,
    )


def versor_rotation(
    from_vector: V,
    to_vector: V,
    *,
    interpolate: typing.Callable[[float], "InvertibleFunction[V]"] | None = None,
) -> InvertibleFunction[V]:
    r"""A rotation packaged as an :class:`InvertibleFunction`, built from the
    **versor** ``R = versor_from_vectors(from, to)``.

    The forward is the versor sandwich ``R * v * R^-1``; the inverse is ``R^-1 v R``
    (see ``MultiVectorBase.sandwich``).  Both return ``v``'s own type.
    ``linearity`` is ``LINEAR`` (a rotation fixes the origin), and it handles
    ``zero`` for free.  This is the *versor* formulation of a rotation; the
    *projection* formulation lives at :func:`projection_rotation`.

    Its LaTeX label is fixed as ``R`` / ``R^{-1}`` (the versor and its inverse).
    ``interpolate`` lets a caller (e.g. an angle-parameterized rotation) supply
    an interpolation law that from/to vectors alone can't express.

    From the zero vector to the zero vector is the identity; from zero to a
    nonzero vector (or back) raises ``ValueError``.

    Example:
        A quarter turn from ``e_1`` to ``e_2``, and the zero-to-zero identity:

        >>> from gacalc.g3 import e_1, e_2
        >>> versor_rotation(e_1, e_2)(1 * e_1) == 1 * e_2
        True
        >>> from gacalc.g3 import Vector
        >>> zero: Vector = 0 * e_1
        >>> versor_rotation(zero, zero)(3 * e_1) == 3 * e_1
        True

        A general angle:

        >>> import math
        >>> from gacalc.transforms import versor_rotation
        >>> from gacalc.g3 import Vector
        >>> to: Vector = math.cos(1.0) * Vector.e_1 + math.sin(1.0) * Vector.e_2
        >>> R: InvertibleFunction[Vector] = versor_rotation(Vector.e_1, to)
        >>> R.linearity.name
        'LINEAR'
        >>> R(Vector.zero()).isclose(Vector.zero(), rel_tol=1e-5, abs_tol=1e-5)
        True
        >>> R.inverse(R(Vector.e_1)).isclose(Vector.e_1, rel_tol=1e-5, abs_tol=1e-5)
        True
    """
    versor: MultiVectorBase = type(from_vector).versor_from_vectors(
        from_vector=from_vector,
        to_vector=to_vector,
    )
    versor_inv: MultiVectorBase = versor.inverse()

    def forward(v: V) -> V:
        return versor.sandwich(v)

    def backward(v: V) -> V:
        return versor_inv.sandwich(v)

    constants: list[str] = [from_vector._repr_latex_().strip("$")]
    superscript: str = to_vector._repr_latex_().strip("$")
    return InvertibleFunction(
        func=forward,
        latex_repr=function_label(ROTATION_NAME, constants, superscript=superscript),
        inverse=backward,
        latex_repr_inv=function_label(
            ROTATION_NAME, constants, superscript=superscript, inverse=True
        ),
        interpolate=interpolate,
        linearity=Linearity.LINEAR,
    )


def _unit_bivector_rotor_factory(
    i: MultiVectorBase,
) -> typing.Callable[[Real], MultiVectorBase]:
    """Given a **unit** bivector ``i`` (``i * i == -1``), return *angle -> the
    half-angle rotor* ``R = cos(theta/2) - sin(theta/2) * i``.

    Shared by :func:`bivector_rotation` and :func:`plane_rotation`, so the
    half-angle rotor construction -- and its numeric-preservation dance -- live
    in exactly one place.  Built directly, never via ``exp``: ``exp`` works
    through the magnitude ``|-(theta/2) * i| = sqrt(theta**2)/2``, which only
    collapses to ``theta/2`` under a positivity assumption, so a symbolic
    ``theta`` would render ``cos(sqrt(theta**2)/2)`` instead of ``cos(theta/2)``.

    Numeric preservation (base.py's contract: a purely numeric pipeline stays
    numeric).  Normalizing an exact unit bivector (e.g. ``e_1 ^ e_2``) yields
    sympy ``Rational``/``One`` coefficients, and ``float * One`` is a
    ``sympy.Float`` -- so a float-trig rotor built on the exact plane would
    silently turn ALL downstream arithmetic into sympy object math (measured
    2026-07-09: ~6x per add, and it spreads to everything the rotated value
    later touches).  So keep TWO copies of the plane: the exact one, and -- when
    every coefficient is a plain number (no free symbols) -- a float-coerced
    one.  A numeric ``theta`` uses the float plane (float rotor, float results);
    a symbolic ``theta`` keeps the exact plane so notebook output stays
    ``cos(theta)``, not ``1.0*cos(theta)``.  A purely symbolic plane never
    coerces.  ``i`` is assumed already unit -- callers normalize before calling.
    """
    i_coefs: Mapping[Blade, Real] = i.to_blade_dict()
    i_numeric: MultiVectorBase | None = None
    if all(
        isinstance(c, (int, float)) or bool(getattr(c, "is_number", False))
        for c in i_coefs.values()
    ):
        i_numeric = type(i).from_blade_dict(
            {blade: float(c) for blade, c in i_coefs.items()}
        )

    def rotor_for(θ: Real) -> MultiVectorBase:
        # sympy trig for a symbolic angle, math trig for a numeric one -- keep a
        # purely numeric pipeline numeric (magnitude()/inverse() convention).
        cos_half: Real
        sin_half: Real
        plane_i: MultiVectorBase
        if isinstance(θ, sympy.Expr):
            cos_half = sympy.cos(θ / 2)
            sin_half = sympy.sin(θ / 2)
            plane_i = i
        else:
            cos_half = math.cos(θ / 2)
            sin_half = math.sin(θ / 2)
            # numeric theta: use the float-coerced plane (see above)
            plane_i = i_numeric if i_numeric is not None else i
        return plane_i * (-sin_half) + cos_half

    return rotor_for


def bivector_rotation(
    i: MultiVectorBase,
    *,
    latex_repr: typing.Callable[[Real], str] | None = None,
    latex_repr_inv: typing.Callable[[Real], str] | None = None,
) -> typing.Callable[[Real], InvertibleFunction[MultiVectorBase]]:
    r"""Establish a plane of rotation from a **bivector**; get back *angle ->
    rotation*.

    The bivector-first sibling of :func:`plane_rotation`: instead of two vectors
    whose wedge defines the plane, take the plane's bivector ``i`` directly (from
    ``Vector.i(a, b)``, a value's ``.i()``, or any grade-2 element).  ``i`` is
    **normalized internally** to the unit bivector (``i * i == -1``), so a
    bivector that has drifted off unit length (floating point) or is simply
    unnormalized still yields the correct angle.  It must be a *bivector* (grade
    2) -- and a *simple* one (``i * i == -1``, true of every 𝒢₂/𝒢₃ bivector); a
    non-simple bivector (only possible in 𝒢₄+, e.g. ``e_1 * e_2 + e_3 * e_4``) spans
    no single plane and is out of scope.

    The returned function takes an angle ``theta`` and packages the rotation as
    an :class:`InvertibleFunction` whose forward is the half-angle rotor sandwich

    .. math:: R \, v \, \tilde{R}, \qquad
              R = \cos(\theta/2) - \sin(\theta/2) * i

    and whose inverse is the same with ``-theta``;  ``rotation(theta).at(t)`` is
    ``rotation(t * theta)`` (interpolation).  Positive ``theta`` turns in ``i``'s
    orientation.  The operand keeps its own type at runtime (the rotor sandwich
    is grade-preserving); the *static* operand type is ``MultiVectorBase``,
    because -- unlike :func:`plane_rotation`, which ties it to the input vectors
    -- there is nothing here to infer the operand type from.  A symbolic
    ``theta`` stays symbolic; a ``float`` theta stays numeric.

    Example:
        A quarter turn in the ``e_1 ^ e_2`` plane sends ``e_1`` to ``e_2`` and keeps
        lengths; the bivector's size does not matter, only its plane and
        orientation:

        >>> import sympy
        >>> from gacalc.g3 import e_1, e_2, e_3
        >>> quarter_turn: InvertibleFunction[MultiVectorBase] = (
        ...     bivector_rotation(e_1 ^ e_2)(sympy.pi / 2)
        ... )
        >>> quarter_turn(1 * e_1) == 1 * e_2, quarter_turn(3 * e_1) == 3 * e_2
        (True, True)
        >>> quarter_turn(1 * e_3) == 1 * e_3                # off the plane: fixed
        True
        >>> bivector_rotation(2 * (e_1 ^ e_2))(sympy.pi / 2)(1 * e_1) == 1 * e_2
        True

        A float angle and the inverse:

        >>> import math
        >>> from gacalc.transforms import bivector_rotation
        >>> from gacalc.g3 import Vector
        >>> turn: typing.Callable[[Real], InvertibleFunction[MultiVectorBase]] = (
        ...     bivector_rotation(Vector.i(Vector.e_1, Vector.e_2))
        ... )
        >>> f: InvertibleFunction[MultiVectorBase] = turn(math.radians(90))
        >>> f(Vector.e_1).isclose(Vector.e_2, rel_tol=1e-5, abs_tol=1e-5)
        True
        >>> f(Vector.e_3).isclose(Vector.e_3, rel_tol=1e-5, abs_tol=1e-5)
        True
        >>> f.inverse(f(Vector.e_1)).isclose(Vector.e_1, rel_tol=1e-5, abs_tol=1e-5)
        True
    """
    if i == type(i).zero():
        raise ValueError("the bivector is zero: it spans no plane of rotation")
    if not i.is_bivector():
        raise ValueError(
            f"bivector_rotation takes a bivector (grade-2); got grades {i.grades()}"
        )
    rotor_for: typing.Callable[[Real], MultiVectorBase] = _unit_bivector_rotor_factory(
        i.normalize()
    )

    def rotation(theta: Real) -> InvertibleFunction[MultiVectorBase]:
        rotor: MultiVectorBase = rotor_for(theta)

        def forward(v: MultiVectorBase) -> MultiVectorBase:
            return rotor.sandwich(v)

        def backward(v: MultiVectorBase) -> MultiVectorBase:
            # the rotor is unit, so the inverse rotor is its reverse
            # (= the -theta rotor).
            return rotor.reverse().sandwich(v)

        return InvertibleFunction(
            func=forward,
            inverse=backward,
            latex_repr=latex_repr(theta)
            if latex_repr
            else function_label(ROTATION_NAME, [sympy.latex(theta)]),
            latex_repr_inv=latex_repr_inv(theta)
            if latex_repr_inv
            else function_label(ROTATION_NAME, [sympy.latex(theta)], inverse=True),
            interpolate=lambda t: rotation(theta * t),
            linearity=Linearity.LINEAR,
        )

    return rotation


def plane_rotation(
    a: V,
    b: V,
    *,
    latex_repr: typing.Callable[[Real], str] | None = None,
    latex_repr_inv: typing.Callable[[Real], str] | None = None,
) -> typing.Callable[[Real], InvertibleFunction[V]]:
    r"""Establish a plane of rotation from two vectors; get back *angle ->
    rotation*.

    The from/to versor form (:func:`versor_rotation`,
    :func:`projection_rotation`) conflates two concerns: choosing the *plane*
    and choosing the *angle* (locked to the angle between the two vectors).
    This factory separates them.  ``a`` and ``b``'s only job is to define the
    plane: their wedge ``a ^ b`` is a simple bivector, and normalizing it
    gives the plane's unit bivector ``i`` (the "imaginary unit" of that
    plane: ``i * i == -1``).  The returned function takes an angle ``theta``
    and packages the rotation as an :class:`InvertibleFunction` whose forward
    is the half-angle rotor sandwich

    .. math:: R \, v \, \tilde{R}, \qquad
              R = \cos(\theta/2) - \sin(\theta/2) * i

    and whose inverse is the same with ``-theta``.  Positive ``theta`` turns
    **from a toward b** (the wedge's orientation), so argument order is
    meaningful.  The perpendicular part of the operand is left fixed, in any
    dimension and any representation; the operand keeps its own type.
    Because the angle is a free parameter, interpolation falls out:
    ``rotation(theta).at(t)`` is ``rotation(t * theta)``.

    ``a`` and ``b`` must be (nonzero, non-parallel) *vectors*: a zero wedge
    means the two vectors span no plane -- the wedge-is-zero test IS the
    linear-dependence test.  A symbolic ``theta`` (a sympy expression) stays
    symbolic; a ``float`` theta stays numeric (see the coercion note in the
    body).  ``latex_repr`` / ``latex_repr_inv`` optionally map ``theta`` to
    the label of the returned function (a facade can brand its rotations,
    e.g. mvp's ``RX_{<theta>}``); the default is ``R_{theta}``, and
    ``R_{theta}^{-1}`` for the inverse.

    Example:
        A quarter turn in the plane of ``e_1`` and ``e_2`` sends ``e_1`` to ``e_2``
        and ``e_2`` to ``-e_1``, keeps lengths, and leaves ``e_3`` alone; the two
        vectors only name the plane, so their lengths do not matter:

        >>> import sympy
        >>> from gacalc.g3 import e_1, e_2, e_3
        >>> quarter_turn: InvertibleFunction[typing.Any] = (
        ...     plane_rotation(e_1, e_2)(sympy.pi / 2)
        ... )
        >>> quarter_turn(1 * e_1) == 1 * e_2, quarter_turn(1 * e_2) == -1 * e_1
        (True, True)
        >>> quarter_turn(3 * e_1) == 3 * e_2, quarter_turn(1 * e_3) == 1 * e_3
        (True, True)
        >>> plane_rotation(2 * e_1, 5 * e_2)(sympy.pi / 2)(1 * e_1) == 1 * e_2
        True

        A float angle, the inverse, and interpolation:

        >>> import math
        >>> from gacalc.transforms import plane_rotation
        >>> from gacalc.g3 import Vector
        >>> turn: typing.Callable[[Real], InvertibleFunction[Vector]] = plane_rotation(
        ...     Vector.e_1, Vector.e_2
        ... )
        >>> f: InvertibleFunction[Vector] = turn(math.radians(90))
        >>> f(Vector.e_1).isclose(Vector.e_2, rel_tol=1e-5, abs_tol=1e-5)
        True
        >>> f(Vector.e_3).isclose(Vector.e_3, rel_tol=1e-5, abs_tol=1e-5)
        True
        >>> f.inverse(f(Vector.e_1)).isclose(Vector.e_1, rel_tol=1e-5, abs_tol=1e-5)
        True
        >>> f.at(0.5)(Vector.e_1).isclose(               # interpolation
        ...     turn(math.radians(45))(Vector.e_1), rel_tol=1e-5, abs_tol=1e-5)
        True
    """
    MultiVectorBase.require_vectors((a, b))
    plane: MultiVectorBase = a.outer_product(b)
    if plane == type(plane).zero():
        raise ValueError(
            "the two vectors are parallel (their wedge is zero): "
            "they span no plane of rotation"
        )
    # The plane's unit bivector feeds the shared half-angle rotor factory (the
    # same one :func:`bivector_rotation` uses) -- the direct, non-exp
    # cos(theta/2)/sin(theta/2) construction and the numeric-preservation live
    # there.  Kept separate from ``bivector_rotation`` (rather than delegating to
    # it) so this factory preserves the precise operand type ``V``: rotating a
    # ``Vector3`` returns a ``Vector3``, not a ``MultiVectorBase``.
    rotor_for: typing.Callable[[Real], MultiVectorBase] = _unit_bivector_rotor_factory(
        plane.normalize()
    )

    def rotation(theta: Real) -> InvertibleFunction[V]:
        rotor: MultiVectorBase = rotor_for(theta)

        def forward(v: V) -> V:
            return rotor.sandwich(v)

        def backward(v: V) -> V:
            # the rotor is unit, so the inverse rotor is its reverse
            # (= the -theta rotor).
            return rotor.reverse().sandwich(v)

        return InvertibleFunction(
            func=forward,
            inverse=backward,
            latex_repr=latex_repr(theta)
            if latex_repr
            else function_label(ROTATION_NAME, [sympy.latex(theta)]),
            latex_repr_inv=latex_repr_inv(theta)
            if latex_repr_inv
            else function_label(ROTATION_NAME, [sympy.latex(theta)], inverse=True),
            interpolate=lambda t: rotation(theta * t),
            linearity=Linearity.LINEAR,
        )

    return rotation


# doc-region-begin uniform scale signature
def _plain_number(value: Real) -> Real:
    """``value``, with a numpy scalar turned into the Python number it holds, which
    is what multivector division takes."""
    return value.item() if isinstance(value, np.generic) else value


def uniform_scale(m: Real) -> InvertibleFunction[V]:
    # doc-region-end uniform scale signature
    """Scale uniformly by ``m`` (representation preserving -- just ``vector * m``).

    The parameter is named ``m`` on purpose: in ``f(x) = m*x + b`` it is the
    **slope** -- the part that stretches without shifting.  Call it by name
    (``uniform_scale(m=2.0)``) in teaching code.  See also :func:`translate` for
    the ``b`` half.  (Rotation has no counterpart in ``m*x + b``, which is
    exactly why it is introduced separately.)

    Examples:
        Scaling by ``m=2`` doubles every vector and keeps the origin where it is;
        the inverse halves:

        >>> from gacalc.g2 import Vector, e_1, e_2
        >>> uniform_scale(m=2)(1 * e_1) == 2 * e_1
        True
        >>> uniform_scale(m=2)(1 * e_1 + 3 * e_2) == 2 * e_1 + 6 * e_2
        True
        >>> uniform_scale(m=2)(Vector.zero()) == Vector.zero()
        True
        >>> inverse(uniform_scale(m=2))(2 * e_1) == 1 * e_1
        True

        A symbolic factor multiplies every coordinate:

        >>> import sympy
        >>> m: sympy.Symbol
        >>> x_1: sympy.Symbol
        >>> x_2: sympy.Symbol
        >>> m, x_1, x_2 = sympy.symbols("m x_1 x_2")
        >>> uniform_scale(m=m)(x_1 * e_1 + x_2 * e_2) == m * x_1 * e_1 + m * x_2 * e_2
        True
    """

    # doc-region-begin uniform scale body
    def f(vector: MultiVectorBase) -> MultiVectorBase:
        return vector * m

    def f_inv(vector: MultiVectorBase) -> MultiVectorBase:
        if m == 0.0:
            raise ValueError("Not invertible.  Scaling factor cannot be zero.")

        # gacalc's division: ints stay exact, floats float, symbols symbolic
        return vector / _plain_number(m)

    # linear interpolation 1 -> m, so at(0) is the identity scale.
    # Representation-preserving (scales the value in place), so the result
    # carries the caller's concrete V; cast because ty can't see that through
    # the grade-general scalar product.
    return typing.cast(
        InvertibleFunction[V],
        InvertibleFunction(
            func=f,
            latex_repr=function_label("S", [sympy.latex(m)]),
            inverse=f_inv,
            latex_repr_inv=function_label("S", [rf"\frac{{1}}{{{sympy.latex(m)}}}"]),
            interpolate=lambda t: uniform_scale(1.0 + (m - 1.0) * t),
            linearity=Linearity.LINEAR,
        ),
    )
    # doc-region-end uniform scale body


# doc-region-begin scale non-uniform signature
def scale_non_uniform(*factors: Real) -> InvertibleFunction[V]:
    # doc-region-end scale non-uniform signature
    """Scale axis ``i`` by ``factors[i]`` (1-indexed e_1, e_2, ...), in any dimension.

    Representation preserving: the basis vectors are taken from the type of the
    value being transformed, so a ``G``/``Gn`` value scales to its own
    type.  Pass two factors for the 2D case (``scale_non_uniform(m_x, m_y)``); an
    axis with no factor (``e_3`` of a 𝒢₃ vector, there) is left unchanged.

    Example:
        Each basis vector is stretched by its own factor:

        >>> from gacalc.g3 import e_1, e_2, e_3
        >>> scale_non_uniform(2, 3)(1 * e_1) == 2 * e_1
        True
        >>> scale_non_uniform(2, 3)(1 * e_2) == 3 * e_2
        True

        A vector mixing all three axes, the third left unchanged:

        >>> scale_non_uniform(2, 3)(1 * e_1 + 2 * e_2 + 3 * e_3) == (
        ...     2 * e_1 + 6 * e_2 + 3 * e_3
        ... )
        True

        Floats in, floats out (integers stay exact, as fractions where needed):

        >>> list(scale_non_uniform(2.0, 4.0)(1.0 * e_1 + 1.0 * e_2))
        [2.0, 4.0, 0]
    """

    def keeping_floats(
        scale: typing.Callable[[MultiVectorBase], MultiVectorBase],
    ) -> typing.Callable[[MultiVectorBase], MultiVectorBase]:
        """``scale``, answering in Python floats when it was given plain numbers with
        a float among them (the projection inside works in sympy numbers)."""

        def scaled(vector: MultiVectorBase) -> MultiVectorBase:
            result: MultiVectorBase = scale(vector)
            numbers: list[Real] = [*factors, *vector]
            if any(isinstance(number, sympy.Basic) for number in numbers) or not any(
                isinstance(number, float) for number in numbers
            ):
                return result
            return type(result).from_blade_dict(
                {
                    blade: float(coefficient)
                    for blade, coefficient in result.to_blade_dict().items()
                },
            )

        return scaled

    # doc-region-begin scale non-uniform body
    def f(vector: MultiVectorBase) -> MultiVectorBase:
        # Start from the vector; scaling axis i by m adds (m - 1) times its own
        # component, so an axis with no factor keeps its component.
        cls: type[MultiVectorBase] = type(vector)
        return vector + sum(
            (
                (m - 1) * cls.project(onto=cls.basis_vector(i + 1))(vector)
                for i, m in enumerate(factors)
            ),
            start=cls.zero(),
        )

    def f_inv(vector: MultiVectorBase) -> MultiVectorBase:
        if any(m == 0.0 for m in factors):
            raise ValueError("Not invertible.  Scaling factors cannot be zero.")

        cls: type[MultiVectorBase] = type(vector)

        def correction(i: int, m: Real) -> MultiVectorBase:
            """What turns axis ``i``'s component into that component over ``m``."""
            component: MultiVectorBase = cls.project(onto=cls.basis_vector(i + 1))(
                vector
            )
            return component / _plain_number(m) - component

        return vector + sum(
            (correction(i=i, m=m) for i, m in enumerate(factors)),
            start=cls.zero(),
        )

    # Representation-preserving (see uniform_scale); cast so the result carries
    # the caller's concrete V past the grade-general product.
    return typing.cast(
        InvertibleFunction[V],
        InvertibleFunction(
            func=keeping_floats(f),
            latex_repr=function_label("S", [sympy.latex(m) for m in factors]),
            inverse=keeping_floats(f_inv),
            latex_repr_inv=function_label(
                "S",
                [rf"\frac{{1}}{{{sympy.latex(m)}}}" for m in factors],
            ),
            interpolate=lambda t: scale_non_uniform(
                *[1.0 + (m - 1.0) * t for m in factors]
            ),
            linearity=Linearity.LINEAR,
        ),
    )
    # doc-region-end scale non-uniform body


@validation_guard
def require_linear_or_affine(fn: ComposableFunction[typing.Any]) -> None:
    """Raise ``ValueError`` unless ``fn`` is linear or affine.

    The guard for building a matrix from a function: a non-linear ``fn`` (a
    perspective divide, say) has a projective part that probing points in R^n
    cannot recover.

    Args:
        fn: the function a matrix is wanted for.

    Raises:
        ValueError: if ``fn.linearity`` is ``Linearity.NONLINEAR``.

    Examples:
        >>> from gacalc.g3 import Vector
        >>> require_linear_or_affine(uniform_scale(m=2.0))
        >>> perspective: ComposableFunction[Vector] = (
        ...     ComposableFunction(func=lambda v: v, latex_repr="P")
        ... )
        >>> perspective.linearity  # the default: nothing promised
        <Linearity.NONLINEAR: ...>
        >>> to_matrix(perspective, Vector)  # doctest: +ELLIPSIS
        Traceback (most recent call last):
            ...
        ValueError: to_matrix (...) is defined for linear/affine functions only; ...
    """
    if fn.linearity == Linearity.NONLINEAR:
        raise ValueError(
            f"{describe_caller()} is defined for linear/affine functions only; this "
            "one is non-linear (e.g. a perspective divide) -- its projective "
            "matrix cannot be recovered by probing points in R^n."
        )


@validation_guard
def require_dimension(cls: type[MultiVectorBase], n: int | None) -> int:
    """The dimension ``n`` to probe ``cls`` in; ``ValueError`` if it is unknown.

    A specialized class fixes its dimension as ``cls.DIMENSION``; the
    dimension-agnostic ``Gn`` has none, so its caller must pass ``n``.

    Args:
        cls: the representation to probe in.
        n: the dimension the caller passed, or ``None`` to take ``cls.DIMENSION``.

    Returns:
        int: ``n`` when given, else ``cls.DIMENSION``.

    Raises:
        ValueError: if ``n`` is ``None`` and ``cls`` has no ``DIMENSION``.

    Examples:
        >>> from gacalc.g3 import Vector
        >>> from gacalc.gn import Gn
        >>> require_dimension(Vector, None)
        3
        >>> require_dimension(Gn, 2)
        2
        >>> to_matrix(uniform_scale(m=2.0), Gn)  # doctest: +ELLIPSIS
        Traceback (most recent call last):
            ...
        ValueError: to_matrix (...): n could not be inferred (Gn has no fixed ...
    """
    resolved: int | None = n if n is not None else getattr(cls, "DIMENSION", None)
    if resolved is None:
        raise ValueError(
            f"{describe_caller()}: n could not be inferred (Gn has no fixed "
            "DIMENSION); pass n explicitly, e.g. to_matrix(fn, Gn, n=3)."
        )
    return resolved


@validation_guard
def require_distinct_params(params: typing.Sequence[sympy.Symbol]) -> None:
    """Raise ``ValueError`` if a symbol appears twice in ``params``.

    Args:
        params: the parameter symbols, in fill order.

    Raises:
        ValueError: if ``params`` repeats a symbol.

    Examples:
        >>> import sympy
        >>> X: sympy.Symbol
        >>> Y: sympy.Symbol
        >>> X, Y = sympy.symbols("x y")
        >>> require_distinct_params((X, Y))
        >>> require_distinct_params((X, X))  # doctest: +ELLIPSIS
        Traceback (most recent call last):
            ...
        ValueError: <module> (...): params has a repeated symbol: (x, x)
    """
    if len(set(params)) != len(params):
        raise ValueError(
            f"{describe_caller()}: params has a repeated symbol: {tuple(params)}"
        )


@validation_guard
def require_params_cover(
    matrix: sympy.Matrix,
    params: typing.Sequence[sympy.Symbol],
) -> None:
    """Raise ``ValueError`` unless every symbol in ``matrix`` is one of ``params``.

    A template can only be filled with the parameters it was given, so a matrix
    entry over a symbol not among them could never be evaluated.

    Args:
        matrix: the symbolic matrix the template is compiled from.
        params: the parameter symbols.

    Raises:
        ValueError: naming the first entry (row-major) with a symbol not in
            ``params``.

    Examples:
        >>> import sympy
        >>> X: sympy.Symbol
        >>> Y: sympy.Symbol
        >>> X, Y = sympy.symbols("x y")
        >>> require_params_cover(sympy.Matrix([[X, 1], [0, 1]]), (X,))
        >>> require_params_cover(sympy.Matrix([[X, Y], [0, 1]]), (X,))
        ... # doctest: +ELLIPSIS
        Traceback (most recent call last):
            ...
        ValueError: <module> (...): matrix entry (0, 1) = y depends on ['y'], ...
    """
    known: set[sympy.Basic] = set(params)
    row: int
    col: int
    for row in range(matrix.rows):
        for col in range(matrix.cols):
            entry: sympy.Expr = sympy.sympify(matrix[row, col])
            stray: set[sympy.Basic] = entry.free_symbols - known
            if stray:
                raise ValueError(
                    f"{describe_caller()}: matrix entry ({row}, {col}) = {entry} "
                    f"depends on {sorted(map(str, stray))}, not among params "
                    f"{tuple(map(str, params))}; every symbol the transform was "
                    "built over must be a parameter"
                )


def to_matrix(
    fn: ComposableFunction[typing.Any],
    cls: type[MultiVectorBase],
    n: int | None = None,
    *,
    backend: MatrixBackend = MatrixBackend.NUMPY,
) -> "np.ndarray | sympy.Matrix":
    r"""The homogeneous ``(n+1) x (n+1)`` matrix of a linear or affine ``fn``.

    Always homogeneous (4x4 for 3D), even for a purely linear map -- a linear
    map simply gets a zero translation column.  That is what graphics wants:
    one uniform matrix shape for the whole stack.

    Built by probing the basis and the origin (representation-agnostic, via the
    ``MultiVectorBase`` protocol)::

        column i (i < n) = fn(e_i) - fn(0)   # the linear part
        last column      = fn(0)             # translation (zero when linear)
        last row         = (0, ..., 0, 1)

    The translation lands in the **last column** (column-vector / premultiply
    convention), matching mvp's ``matrix_stack``.

    ``cls`` is the representation to probe in (``G`` / ``Gn`` / ...).
    ``n`` is taken from ``cls.DIMENSION`` for the specialized classes; pass it
    explicitly for the dimension-agnostic ``Gn``.

    ``backend=MatrixBackend.NUMPY`` (default) returns an ``np.float32`` array for
    GL; ``backend=MatrixBackend.SYMPY`` returns an exact ``sympy.Matrix`` (stays
    symbolic for a symbolic ``fn``).  Any other value raises ``TypeError``.

    Raises ``ValueError`` if ``fn`` is non-linear: its projective part (e.g. a
    perspective divide) is not recoverable by probing points in R^n.

    Example:
        In 𝒢₂ the matrix is ``3 x 3``.  A uniform scale is diagonal (the factor on
        the diagonal, ``1`` in the corner); a translation is the identity with the
        offset in the last column:

        >>> from gacalc.g2 import Vector, e_1, e_2
        >>> to_matrix(uniform_scale(m=2), Vector, backend=MatrixBackend.SYMPY)
        Matrix([
        [2, 0, 0],
        [0, 2, 0],
        [0, 0, 1]])
        >>> T: InvertibleFunction[Vector] = translate(b=3 * e_1 + 4 * e_2)
        >>> to_matrix(T, Vector, backend=MatrixBackend.SYMPY)
        Matrix([
        [1, 0, 3],
        [0, 1, 4],
        [0, 0, 1]])

        The default ``np.float32`` backend in 𝒢₃, ``4 x 4``:

        >>> from gacalc.transforms import translate, uniform_scale, to_matrix
        >>> from gacalc.g3 import Vector
        >>> T = translate(b=2 * Vector.e_1 + 3 * Vector.e_2 + 4 * Vector.e_3)
        >>> import numpy
        >>> M: numpy.ndarray | sympy.Matrix = to_matrix(T, Vector)
        >>> M.shape
        (4, 4)
        >>> [float(M[i, 3]) for i in range(4)]   # translation in the last column
        [2.0, 3.0, 4.0, 1.0]
        >>> # a linear map (scale) -> 4x4 with a ZERO translation column
        >>> S: numpy.ndarray | sympy.Matrix = to_matrix(uniform_scale(m=2.0), Vector)
        >>> [float(S[i, 3]) for i in range(4)]
        [0.0, 0.0, 0.0, 1.0]
        >>> [float(S[i, i]) for i in range(4)]
        [2.0, 2.0, 2.0, 1.0]
    """
    require_linear_or_affine(fn)
    n = require_dimension(cls, n)

    # image of the origin -> the translation column
    origin_vector: MultiVectorBase = fn(cls.zero())
    # images of the unit directions -> the first columns (the linear part)
    direction_vectors: list[MultiVectorBase] = [
        fn(cls.basis_vector(i + 1)) - origin_vector for i in range(n)
    ]
    # These are vectors: typed MultiVectorBase only because to_matrix serves every
    # dimension and representation. They come from the caller's fn, so check it:
    # coords below reads only grade-1 coefficients, and a non-vector would give a
    # wrong matrix silently.
    MultiVectorBase.require_vectors([origin_vector, *direction_vectors])

    def coords(v: MultiVectorBase, bottom: int) -> list[Real]:
        # one full column: the n coordinates of v -- read straight from its
        # blade-dict (the coefficient each representation already stores; no
        # product to compute, no dependence on component/scalar_product) -- plus
        # the column's bottom entry (0 for a direction column, 1 for translation).
        d: Mapping[Blade, Real] = v.to_blade_dict()
        return [d.get((j + 1,), 0) for j in range(n)] + [bottom]

    # the matrix's columns: each unit-direction image (bottom 0), then the origin
    # (translation, bottom 1).
    columns: list[list[Real]] = [coords(d, 0) for d in direction_vectors] + [
        coords(origin_vector, 1)
    ]

    match backend:
        case MatrixBackend.SYMPY:
            return sympy.Matrix.hstack(*(sympy.Matrix(c) for c in columns))
        case MatrixBackend.NUMPY:
            return np.column_stack(
                [np.array([float(x) for x in c], dtype=np.float32) for c in columns]
            )
        case _:
            raise TypeError(f"backend must be a MatrixBackend; got {backend!r}")


# doc-region-begin matrix template class
@dataclasses.dataclass(frozen=True, slots=True)
class MatrixTemplate:
    """A homogeneous matrix compiled **once** from a transform built over sympy
    symbols, then filled **per call** with numbers -- the compile-once /
    fill-per-frame pattern.  Build one with :func:`to_matrix_template` (or the
    method form ``fn.to_matrix_template(cls, params)``); never by hand.

    Every entry of the symbolic matrix is classified at compile time by its
    ``free_symbols`` into one of three kinds:

    * a **constant** -- no symbols; stored, as a float, in :attr:`constants`
      (the matrix with every varying entry zeroed);
    * a **slot** -- an entry that *is* one of the parameters; recorded as
      ``(row, col, k)`` in :attr:`slots`, so :meth:`fill` just copies its
      ``k``-th argument into place (no arithmetic at all);
    * an **expression** -- anything else over the parameters (``cos(theta)``,
      ``2/w``, ...); its cell is in :attr:`expression_cells` and the expression
      in :attr:`expressions`, and all of them are evaluated per fill through
      ONE ``sympy.lambdify`` of the whole list (:attr:`evaluate_expressions`).

    So a template whose varying entries are all bare symbols -- a game's model
    matrix ``translate(tx e_1 + ty e_2) @ scale_non_uniform(w, h, 1)`` -- never
    touches sympy in :meth:`fill`: a ``copy`` plus a few assignments.  A template
    with a symbolic rotation angle pays one lambdified call on top.
    """

    #: the parameters, in :meth:`fill`'s argument order
    params: tuple[sympy.Symbol, ...]
    #: the ``(n+1) x (n+1)`` ``np.float32`` matrix with every varying entry zeroed
    constants: np.ndarray
    #: ``(row, col, k)`` for each entry that is exactly parameter ``k``
    slots: tuple[tuple[int, int, int], ...]
    #: ``(row, col)`` for each entry that is a compound expression, in the order
    #: :attr:`expressions` / :attr:`evaluate_expressions` produce them
    expression_cells: tuple[tuple[int, int], ...]
    #: the compound entries themselves (kept exactly as ``to_matrix`` built them)
    expressions: tuple[sympy.Expr, ...]
    #: ``sympy.lambdify(params, expressions)``; ``None`` when there are none
    evaluate_expressions: typing.Callable[..., typing.Sequence[float]] | None

    @property
    def shape(self) -> tuple[int, ...]:
        """The matrix shape, ``(n+1, n+1)``."""
        return self.constants.shape

    # doc-region-begin matrix template fill
    def fill(self, *values: float) -> np.ndarray:
        """The matrix for these parameter values (one per :attr:`params`, in
        order): a fresh ``np.float32`` array, translation in the last column.
        """
        if len(values) != len(self.params):
            raise TypeError(
                f"fill() takes {len(self.params)} values "
                f"({', '.join(str(p) for p in self.params)}); got {len(values)}"
            )
        m: np.ndarray = self.constants.copy()
        row: int
        col: int
        k: int
        for row, col, k in self.slots:
            m[row, col] = values[k]
        if self.evaluate_expressions is not None:
            x: float
            for (row, col), x in zip(
                self.expression_cells,
                self.evaluate_expressions(*values),
            ):
                m[row, col] = x
        return m

    # doc-region-end matrix template fill

    def __call__(self, *values: float) -> np.ndarray:
        """Same as :meth:`fill`."""
        return self.fill(*values)


# doc-region-end matrix template class


# doc-region-begin to matrix template function
def to_matrix_template(
    fn: ComposableFunction[typing.Any],
    cls: type[MultiVectorBase],
    params: typing.Sequence[sympy.Symbol],
    n: int | None = None,
) -> MatrixTemplate:
    r"""Compile a linear or affine ``fn``, built over the sympy symbols
    ``params``, into a :class:`MatrixTemplate` -- ``to_matrix(fn, cls,
    backend=MatrixBackend.SYMPY)`` read off once, so that
    ``template.fill(*numbers)`` is a few array assignments instead of a fresh probe
    of the basis (roughly a thousand times cheaper per call; the per-sprite model
    matrix of a 2-D game is the motivating case).

    Works in any dimension ``to_matrix`` does: 𝒢₂ gives a ``3 x 3`` (linear or
    affine -- the shape is always homogeneous, a linear map just has a zero
    translation column), 𝒢₃ a ``4 x 4``, ``Gn`` with ``n`` passed explicitly an
    ``(n+1) x (n+1)``.  Entries may be bare parameters (a translation
    coordinate, a scale factor -- filled by plain assignment) or expressions in
    them (a symbolic rotation angle yields ``cos``/``sin`` entries -- evaluated
    per fill through one lambdified call); see :class:`MatrixTemplate`.

    ``params`` fixes :meth:`MatrixTemplate.fill`'s argument order.  Every symbol
    the matrix depends on must be listed (``ValueError`` otherwise, naming the
    stray symbol); a listed symbol the matrix does not use is simply ignored.
    Raises ``ValueError`` for a non-linear ``fn``, like ``to_matrix``.

    Example (the simplest template: a uniform scale by a symbol ``m``, filled with
    ``3.0``, gives the ``3 x 3`` diagonal matrix of a scale by 3):

        >>> import sympy
        >>> from gacalc.g2 import Vector
        >>> m: sympy.Symbol = sympy.Symbol("m")
        >>> SCALE: MatrixTemplate = to_matrix_template(uniform_scale(m=m), Vector, (m,))
        >>> SCALE.fill(3.0).tolist()
        [[3.0, 0.0, 0.0], [0.0, 3.0, 0.0], [0.0, 0.0, 1.0]]

    Example (a sprite's model matrix: scale the unit quad to ``w x h``, then
    move it to ``(tx, ty)`` -- translation as a linear combination of basis
    vectors, every coefficient explicit):

        >>> import sympy
        >>> from gacalc.g3 import Vector
        >>> from gacalc.transforms import compose, scale_non_uniform, translate
        >>> from gacalc.transforms import to_matrix_template
        >>> TX: sympy.Symbol
        >>> TY: sympy.Symbol
        >>> W: sympy.Symbol
        >>> H: sympy.Symbol
        >>> TX, TY, W, H = sympy.symbols("tx ty w h")
        >>> MODEL: MatrixTemplate = to_matrix_template(
        ...     compose(
        ...         [
        ...             translate(b=TX * Vector.e_1 + TY * Vector.e_2),
        ...             scale_non_uniform(W, H, 1),
        ...         ]
        ...     ),
        ...     Vector,
        ...     (TX, TY, W, H),
        ... )
        >>> MODEL.shape, len(MODEL.slots), MODEL.expressions
        ((4, 4), 4, ())
        >>> filled: np.ndarray = MODEL.fill(100.0, 50.0, 32.0, 16.0)   # per draw
        >>> [float(x) for x in filled[:, 3]]               # translation, last column
        [100.0, 50.0, 0.0, 1.0]
        >>> [float(filled[i, i]) for i in range(4)]
        [32.0, 16.0, 1.0, 1.0]
    """
    # doc-region-end to matrix template function
    symbols: tuple[sympy.Symbol, ...] = tuple(params)
    require_distinct_params(symbols)
    matrix: sympy.Matrix | np.ndarray = to_matrix(
        fn,
        cls,
        n,
        backend=MatrixBackend.SYMPY,
    )
    assert isinstance(matrix, sympy.Matrix)  # the sympy backend's return
    require_params_cover(matrix, symbols)
    size: int = matrix.rows
    constants: np.ndarray = np.zeros((size, size), dtype=np.float32)
    slots: list[tuple[int, int, int]] = []
    cells: list[tuple[int, int]] = []
    expressions: list[sympy.Expr] = []
    row: int
    col: int
    for row in range(size):
        for col in range(size):
            entry: sympy.Expr = sympy.sympify(matrix[row, col])
            free: set[sympy.Basic] = entry.free_symbols
            if not free:
                constants[row, col] = float(entry)
            elif entry.is_Symbol:
                slots.append(
                    (row, col, symbols.index(typing.cast(sympy.Symbol, entry)))
                )
            else:
                cells.append((row, col))
                expressions.append(entry)
    evaluate: typing.Callable[..., typing.Sequence[float]] | None = (
        sympy.lambdify(symbols, expressions, "math") if expressions else None
    )
    return MatrixTemplate(
        params=symbols,
        constants=constants,
        slots=tuple(slots),
        expression_cells=tuple(cells),
        expressions=tuple(expressions),
        evaluate_expressions=evaluate,
    )
