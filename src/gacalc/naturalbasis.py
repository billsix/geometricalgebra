"""Natural-basis (frame-reduction) definitions of projection and rejection.

These are **deliberate duplicate definitions** alongside the canonical Hestenes
``project`` / ``reject`` in :mod:`gacalc.base` (see
``tasks/reference/reduction-to-natural-basis.md``).  To project a vector ``a``
onto a vector ``b``, rotate ``b`` onto the ``e_1`` axis (reduction to the natural
basis) using **elementary coordinate-plane rotations**, keep the x-component of the
aligned ``a`` (projecting onto the x-axis is just reading off a coordinate), and rotate
back::

    project_nb(a, b) = unalign( x-component of align(a) · e_1 ),
        where align rotates b's xy-part onto the x-axis (zeroing b_y), then its
        xz-part onto the x-axis (zeroing b_z), so align(b) = |b| * e_1.

**No versors, no geometric product, no matrices** -- only the high-school 2D
rotation applied to a coordinate plane, one plane at a time ("break the vector into
its components, rotate the plane, add the axis component back").  Using a versor
would be circular: a versor *is* a geometric product, and the point of the
natural basis is to bootstrap the geometric product from projection/rejection using only
operations trusted independently of it.  This mirrors the matrix-free change-of-frame
in ``multivariate-math/proofs/crossproduct.tex``.

Each plane rotation copies that plane's two coordinates into a 𝒢₂ vector, rotates it
there, and writes the pair back, leaving the third coordinate alone.  The 2D rotation
is the book's ``eq-rotate-formula`` (``book/docs/proof-rotate.rst``), a blend of the
vector and its quarter turn::

    rotate(v) = cos * v + sin * v.rotate_90_degrees(),

with ``cos`` and ``sin`` read off the coordinates of the two vectors the rotation
turns between (``book/docs/proof-rotate-from-a-to-b.rst``); no angle is computed.
The quarter turn is :meth:`gacalc.g2.Vector.rotate_90_degrees`, ``(x, y) -> (-y, x)``.

Proven **equal** to the canonical operations in
``proofs/GacalcProofs/NaturalBasis.lean``: ``projectNB_eq_project`` and
``rejectNB_eq_reject`` transcribe this module (``projectNB`` / ``rejectNB``, built
on the same 2D rotation) and prove it equals the Hestenes ``proj`` / ``reject``, via
``project_onto_x_axis`` (keep-the-x-component IS the projection onto ``|b| * e_1``),
projection-equivariance under each plane rotation, and the rotations' inverses.  The
derived variants carry an ``_nb`` / ``NB`` suffix in both languages (the stand-in for a
prime, which is not a legal Python identifier character).

When ``b`` lies along the ``e_3`` axis its xy shadow is the zero vector, and the
first rotation, from zero to zero, is the identity; ``project_nb`` / ``reject_nb`` are
defined for every nonzero ``b``.
"""

import typing
from collections.abc import Callable

from gacalc import g2, g3
from gacalc.base import MultiVectorBase, Real
from gacalc.functions import (
    ROTATION_NAME,
    InvertibleFunction,
    Linearity,
    function_label,
)


def rotation_from_to(
    from_vector: g2.Vector,
    to_vector: g2.Vector,
) -> InvertibleFunction[g2.Vector]:
    r"""The 2D rotation turning ``from_vector``'s direction onto ``to_vector``'s.

    The book's rotation from one direction to another
    (``book/docs/proof-rotate-from-a-to-b.rst``), written as the book writes it: a
    blend of the vector and its quarter turn, ``cos * v + sin * v.rotate_90_degrees()``,
    with ``cos`` and ``sin`` read off the coordinates of the two vectors.  No angle is
    computed, and it uses no general projection and no geometric product, so the
    natural-basis projection can be built on it.  Only the directions matter, not
    the lengths.  The inverse is the rotation from ``to_vector`` to ``from_vector``.
    From the zero vector to the zero vector is the identity; from zero to nonzero, or
    nonzero to zero, raises ``ValueError``.

    Args:
        from_vector: the vector the rotation starts from.
        to_vector: the vector whose direction it ends at.

    Returns:
        gacalc.functions.InvertibleFunction[g2.Vector]: the rotation, labelled
        :math:`R_{from}^{to}`, and its inverse, labelled
        :math:`(R_{from}^{to})^{-1}`.

    Raises:
        ValueError: if exactly one of ``from_vector`` and ``to_vector`` is zero.

    Examples:
        >>> from gacalc.functions import inverse
        >>> from gacalc.g2 import Vector, e_1, e_2
        >>> R: InvertibleFunction[g2.Vector] = rotation_from_to(1 * e_1, 2 * e_2)
        >>> R(3 * e_1 + 4 * e_2) == -4 * e_1 + 3 * e_2
        True
        >>> inverse(R)(-4 * e_1 + 3 * e_2) == 3 * e_1 + 4 * e_2
        True
        >>> rotation_from_to(Vector.zero(), Vector.zero())(3 * e_1) == 3 * e_1
        True
        >>> rotation_from_to(Vector.zero(), 1 * e_1)  # doctest: +ELLIPSIS
        Traceback (most recent call last):
            ...
        ValueError: ...cannot rotate between the zero vector and a nonzero vector...
    """
    MultiVectorBase.require_rotation_endpoints(from_vector, to_vector)
    constants: list[str] = [from_vector._repr_latex_().strip("$")]
    superscript: str = to_vector._repr_latex_().strip("$")
    if from_vector == g2.Vector.zero():
        return InvertibleFunction(
            func=lambda v: v,
            latex_repr=function_label(
                ROTATION_NAME, constants, superscript=superscript
            ),
            inverse=lambda v: v,
            latex_repr_inv=function_label(
                ROTATION_NAME, constants, superscript=superscript, inverse=True
            ),
            linearity=Linearity.LINEAR,
        )
    scale: Real = from_vector.magnitude() * to_vector.magnitude()
    cos: Real = (
        from_vector.coeff_e_1 * to_vector.coeff_e_1
        + from_vector.coeff_e_2 * to_vector.coeff_e_2
    ) / scale
    sin: Real = (
        from_vector.coeff_e_1 * to_vector.coeff_e_2
        - from_vector.coeff_e_2 * to_vector.coeff_e_1
    ) / scale

    # rotate_90_degrees swaps coordinates, (x, y) -> (-y, x); it does not multiply by
    # e_12, so neither direction uses the geometric product.
    def forward(v: g2.Vector) -> g2.Vector:
        return g2.G.from_real(cos) * v + g2.G.from_real(sin) * v.rotate_90_degrees()

    def backward(v: g2.Vector) -> g2.Vector:
        return g2.G.from_real(cos) * v - g2.G.from_real(sin) * v.rotate_90_degrees()

    return InvertibleFunction(
        func=forward,
        latex_repr=function_label(ROTATION_NAME, constants, superscript=superscript),
        inverse=backward,
        latex_repr_inv=function_label(
            ROTATION_NAME, constants, superscript=superscript, inverse=True
        ),
        linearity=Linearity.LINEAR,
    )


@typing.overload
def in_plane(
    rotation: Callable[[g2.Vector], g2.Vector],
    first: g3.Vector,
    second: g3.Vector,
    v: g3.Vector,
) -> g3.Vector: ...
@typing.overload
def in_plane(
    rotation: Callable[[g2.Vector], g2.Vector],
    first: MultiVectorBase,
    second: MultiVectorBase,
    v: MultiVectorBase,
) -> MultiVectorBase: ...
def in_plane(
    rotation: Callable[[g2.Vector], g2.Vector],
    first: MultiVectorBase,
    second: MultiVectorBase,
    v: MultiVectorBase,
) -> MultiVectorBase:
    """A 2D ``rotation`` applied to ``v`` in the plane of two basis vectors.

    ``v``'s coordinates along ``first`` and ``second`` are copied into a 𝒢₂ vector,
    rotated there, and written back; every other coordinate is left alone.  This is
    how the natural-basis constructions turn one coordinate plane at a time.

    Args:
        rotation: a 2D rotation, such as :func:`rotation_from_to`.
        first: the basis vector whose coordinate plays the 2D ``e_1``.
        second: the basis vector whose coordinate plays the 2D ``e_2``.
        v: the vector to rotate.

    Returns:
        MultiVectorBase: ``v`` with that plane's coordinates rotated.

    Examples:
        >>> from gacalc import g2
        >>> from gacalc.g3 import e_1, e_2, e_3
        >>> quarter_turn: InvertibleFunction[g2.Vector] = (
        ...     rotation_from_to(1 * g2.e_1, 1 * g2.e_2)
        ... )
        >>> in_plane(quarter_turn, e_1, e_3, 1 * e_1 + 2 * e_2) == 2 * e_2 + 1 * e_3
        True
    """
    x: Real = v.coefficient(first)
    y: Real = v.coefficient(second)
    turned: g2.Vector = rotation(
        g2.G.from_real(x) * g2.e_1 + g2.G.from_real(y) * g2.e_2
    )
    return (
        v
        - first * x
        - second * y
        + first * turned.coeff_e_1
        + second * turned.coeff_e_2
    )


def _project_via_natural_basis(
    a: MultiVectorBase,
    b: MultiVectorBase,
) -> MultiVectorBase:
    MultiVectorBase.require_vectors([a, b])
    cls: type[MultiVectorBase] = type(b)
    # The two turns are in the e_1 e_2 and e_1 e_3 planes: a type without e_3 cannot
    # make them, and a coordinate past e_3 would be dropped without a word.
    if getattr(cls, "DIMENSION", 3) < 3 or any(
        v.implied_minimal_number_of_dimensions() > 3 for v in (a, b)
    ):
        raise ValueError(
            "project_nb / reject_nb: the natural-basis construction is written for "
            f"three dimensions (e_1, e_2, e_3); got {a!r} and {b!r}"
        )
    if b == cls.zero():
        raise ValueError("project_nb: cannot project onto the zero vector")
    e_1: MultiVectorBase = cls.basis_vector(1)
    e_2: MultiVectorBase = cls.basis_vector(2)
    e_3: MultiVectorBase = cls.basis_vector(3)

    def coordinates(v: MultiVectorBase) -> tuple[Real, Real, Real]:
        # The three coordinates, zeros included (iterating a Gn omits them).
        return v.coefficient(e_1), v.coefficient(e_2), v.coefficient(e_3)

    b_x: Real
    b_y: Real
    b_z: Real
    b_x, b_y, b_z = coordinates(b)
    # First the xy plane: b's shadow there swings onto the x axis.  Then the xz
    # plane: the pair (|shadow|, b_z) swings onto the x axis, so align(b) = |b| * e_1.
    shadow: g2.Vector = g2.G.from_real(b_x) * g2.e_1 + g2.G.from_real(b_y) * g2.e_2
    shadow_on_x_axis: g2.Vector = g2.G.from_real(shadow.magnitude()) * g2.e_1
    tilt: g2.Vector = (
        g2.G.from_real(shadow.magnitude()) * g2.e_1 + g2.G.from_real(b_z) * g2.e_2
    )
    tilt_on_x_axis: g2.Vector = g2.G.from_real(b.magnitude()) * g2.e_1

    def align(v: MultiVectorBase) -> MultiVectorBase:
        return in_plane(
            rotation_from_to(tilt, tilt_on_x_axis),
            e_1,
            e_3,
            in_plane(rotation_from_to(shadow, shadow_on_x_axis), e_1, e_2, v),
        )

    def rotate_back(v: MultiVectorBase) -> MultiVectorBase:
        # Each rotation is undone by the one between the same vectors, the other
        # way round; the two are undone in the reverse order.
        return in_plane(
            rotation_from_to(shadow_on_x_axis, shadow),
            e_1,
            e_2,
            in_plane(rotation_from_to(tilt_on_x_axis, tilt), e_1, e_3, v),
        )

    # align(b) = |b| * e_1, so projecting onto it is "keep the x-component":
    # no dot product, no geometric product -- just read off a coordinate.
    projected_in_natural_basis: MultiVectorBase = e_1 * align(a).coefficient(e_1)
    return rotate_back(projected_in_natural_basis)


def project_nb(a: MultiVectorBase, b: MultiVectorBase) -> MultiVectorBase:
    """Natural-basis projection of vector ``a`` onto vector ``b`` (𝒢₃).

    Rotates ``b`` onto the ``e_1`` axis with elementary plane rotations, keeps the
    x-component of the aligned ``a``, and rotates back.  Equal to
    ``a.projected_onto(b)`` (the canonical Hestenes projection); the equality is the
    theorem ``projectNB_eq_project`` in ``proofs/GacalcProofs/NaturalBasis.lean``.

    Args:
        a: the vector being projected.
        b: the nonzero vector projected onto.

    Returns:
        MultiVectorBase: the component of ``a`` along ``b`` — equal to
        ``a.projected_onto(b)``.

    Raises:
        ValueError: if ``a`` or ``b`` is not a vector, or ``b`` is zero.

    Examples:
        Projecting onto a coordinate axis keeps that one coordinate; only the
        direction of ``b`` matters, not its length:

        >>> from gacalc.g3 import e_1, e_2, e_3
        >>> project_nb(3 * e_1 + 4 * e_2, 1 * e_1) == 3 * e_1
        True
        >>> project_nb(3 * e_1 + 4 * e_2, 5 * e_1) == 3 * e_1
        True
        >>> project_nb(3 * e_1 + 4 * e_2 + 5 * e_3, 2 * e_2) == 4 * e_2
        True

        A general ``b`` agrees with the canonical projection:

        >>> b: g3.Vector = 3 * e_1 + 4 * e_2 + 12 * e_3
        >>> a: g3.Vector = 1 * e_1 + 2 * e_2 + 3 * e_3
        >>> project_nb(a, b) == a.projected_onto(b)
        True

        Along the ``e_3`` axis the first rotation turns zero into zero, the
        identity, so ``b`` may lie there too:

        >>> project_nb(a, 1 * e_3) == a.projected_onto(e_3)
        True
        >>> project_nb(a, 0 * e_3)  # doctest: +ELLIPSIS
        Traceback (most recent call last):
            ...
        ValueError: project_nb: cannot project onto the zero vector
    """
    return _project_via_natural_basis(a, b)


def reject_nb(a: MultiVectorBase, b: MultiVectorBase) -> MultiVectorBase:
    """Natural-basis rejection of vector ``a`` from vector ``b`` (𝒢₃).

    The perpendicular component ``a − project_nb(a, b)`` — equal to the canonical
    vector rejection ``a.rejected_away_from(b)`` (for vectors); the theorem is
    ``rejectNB_eq_reject`` in ``proofs/GacalcProofs/NaturalBasis.lean``.

    Args:
        a: the vector being split.
        b: the nonzero vector rejected from.

    Returns:
        MultiVectorBase: the component of ``a`` orthogonal to ``b``.

    Raises:
        ValueError: if ``a`` or ``b`` is not a vector, or ``b`` is zero.

    Examples:
        Rejecting from a coordinate axis drops that one coordinate and keeps the
        rest; as with projection, the length of ``b`` does not matter:

        >>> from gacalc.g3 import e_1, e_2, e_3
        >>> reject_nb(3 * e_1 + 4 * e_2, 1 * e_1) == 4 * e_2
        True
        >>> reject_nb(3 * e_1 + 4 * e_2, 5 * e_1) == 4 * e_2
        True

        A general ``b`` agrees with the canonical rejection:

        >>> b: g3.Vector = 3 * e_1 + 4 * e_2 + 12 * e_3
        >>> a: g3.Vector = 1 * e_1 + 2 * e_2 + 3 * e_3
        >>> reject_nb(a, b) == a.rejected_away_from(b)
        True
    """
    return a - project_nb(a, b)
