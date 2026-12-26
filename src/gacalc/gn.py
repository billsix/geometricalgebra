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

import dataclasses
import itertools
import typing
from collections.abc import Mapping
from typing import NamedTuple

import sympy

from gacalc.base import (
    Blade,
    MultiVectorBase,
    Real,
    _coef_eq,
    _require_canonical_blades,
)

# The representation-agnostic transform layer (InvertibleFunction, translate,
# scale, compose, ...) lives in gacalc.transforms; it derives any basis
# it needs from the value's own type, so it preserves Gn / G / ... .
# Re-exported here for backward compatibility with existing imports
# (`from gacalc.gn import translate, scale_non_uniform, ...`).
from gacalc.transforms import (  # noqa: F401
    InvertibleFunction,
    Linearity,
    bivector_rotation,
    compose,
    compose_intermediate_fns,
    compose_intermediate_fns_and_fn,
    identity,
    inverse,
    plane_rotation,
    projection_rotation,
    scale_non_uniform,
    to_matrix,
    translate,
    uniform_scale,
)


class BladeDictionaryEntry(NamedTuple):
    blade: Blade
    coefficient: Real

    def as_multivector(self) -> Gn:
        """Promote this single (blade, coefficient) pair to a one-term ``Gn``.

        Returns:
            Gn: a ``Gn`` carrying just this blade's coefficient.

        Example:
            >>> from gacalc.gn import e_1
            >>> BladeDictionaryEntry(blade=(1,), coefficient=3).as_multivector() == (
            ...     3 * e_1
            ... )
            True
        """
        return Gn(coefficient_of_blade=dict([(self.blade, self.coefficient)]))

    def reduce_grade(self) -> BladeDictionaryEntry:
        """Reduce this entry's blade to the canonical sorted, repeat-free blade.

        The blade is a product of basis vectors, possibly with repeats or out of
        order (from concatenating two blades in a geometric product). Adjacent
        equal indices annihilate (Euclidean signature, eᵢeᵢ = 1) and an
        adjacent out-of-order pair swaps with a sign (eₐe_c = -e_c eₐ); the
        coefficient carries the sign.

        Returns:
            BladeDictionaryEntry: the same product, as a canonical blade and
            its signed coefficient.

        Example:
            >>> BladeDictionaryEntry(blade=(), coefficient=5).reduce_grade()
            BladeDictionaryEntry(blade=(), coefficient=5)
            >>> BladeDictionaryEntry(blade=(2,), coefficient=5).reduce_grade()
            BladeDictionaryEntry(blade=(2,), coefficient=5)
            >>> BladeDictionaryEntry(blade=(1, 1, 2), coefficient=5).reduce_grade()
            BladeDictionaryEntry(blade=(2,), coefficient=5)
            >>> BladeDictionaryEntry(blade=(2, 1), coefficient=5).reduce_grade()
            BladeDictionaryEntry(blade=(1, 2), coefficient=-5)
            >>> BladeDictionaryEntry(blade=(1, 2, 1), coefficient=5).reduce_grade()
            BladeDictionaryEntry(blade=(2,), coefficient=-5)
        """
        match self.blade:
            case ():
                # The empty product is the scalar 1 -- already canonical.
                return self
            case (_,):
                # A single basis vector is already canonical.
                return self
            case (a, c, *rest) if a == c:
                # Adjacent equal indices square to 1: drop the pair, keep the sign.
                return BladeDictionaryEntry(
                    blade=(*rest,),
                    coefficient=self.coefficient,
                ).reduce_grade()
            case (a, c, *rest) if a > c:
                # Adjacent out-of-order pair: swap and negate (e_a e_c = -e_c e_a).
                return BladeDictionaryEntry(
                    blade=(c, a, *rest),
                    coefficient=-(self.coefficient),
                ).reduce_grade()
            case (a, c, *rest) if a < c:
                # `a` already precedes `c`: canonicalize the tail, then re-insert
                # `a` at the front -- a binary test.  If `a` belongs there (tail
                # non-empty and `a` strictly below its head) keep the recombined
                # blade as is (identity); otherwise `a` collided with or outranks
                # the head, so reduce it again (recursion), handling the
                # e_i e_i = 1 cancellation or the swap-and-negate.
                sorted_tail: BladeDictionaryEntry = BladeDictionaryEntry(
                    blade=(c, *rest),
                    coefficient=self.coefficient,
                ).reduce_grade()
                recombined: BladeDictionaryEntry = BladeDictionaryEntry(
                    blade=(a, *sorted_tail.blade),
                    coefficient=sorted_tail.coefficient,
                )
                if sorted_tail.blade and a < sorted_tail.blade[0]:
                    return recombined
                return recombined.reduce_grade()
            case _:
                # Unreachable: a tuple is empty, a singleton, or has a head pair
                # a/c with a == c / a > c / a < c (trichotomy).  Kept as the total
                # default because neither ty nor basedpyright proves the guarded
                # match exhaustive; without it both report a missing return.
                raise ValueError("unreachable: non-canonical blade not handled")


@dataclasses.dataclass(eq=False, slots=True, frozen=True)
class Gn(MultiVectorBase):
    """An element (multivector) of 𝒢ₙ, the geometric algebra of n-dimensional
    Euclidean space ℝⁿ (Hestenes' notation).

    𝒢ₙ has 2ⁿ basis blades.  This is the general, dimension-agnostic
    representation, storing a dict from blade (a tuple of basis-vector indices,
    e.g. ``(1, 2)`` ≙ e₁ * e₂) to coefficient.  The generated ``g1.G``/``g2.G``/
    ``g3.G`` are the specialized, faster representations of 𝒢₁, 𝒢₂ and 𝒢₃.

    Terminology: 𝒢ₙ denotes the *algebra*; an instance of this class is an
    *element of* 𝒢ₙ.  The class is named after its algebra as a shorthand.

    A ``Gn`` is immutable, as the generated classes are: "changing a coefficient"
    means building a new value.  Its blade keys are canonical (indices strictly
    increasing); the constructor raises ``ValueError`` on any other key.

    This representation eagerly ``sympy.simplify``s every coefficient in
    ``__post_init__``.  That is the dominant cost (profiling shows ~100%), and
    it is kept here on purpose: Gn is allowed to be slow.  The specialized
    G simplify lazily instead.

    Gn is also what the code generator *runs on sympy symbols* (not numbers) to
    derive those specialized closed forms -- so the fast paths are provably
    consistent with this reference.  See the module docstring of
    ``tools/gen_specialized.py`` for that pipeline.

    Example:
        Build elements from the basis constants.  A basis vector squares to ``1``,
        and two different ones anticommute; their product is the plane ``e_1 ^ e_2``:

        >>> from gacalc.gn import e_1, e_2, one
        >>> e_1 * e_1 == one
        True
        >>> e_1 * e_2 == -1 * (e_2 * e_1)
        True
        >>> e_1 * e_2 == e_1 ^ e_2
        True

        Any basis index works, with no dimension fixed in advance:

        >>> from gacalc.gn import e_7
        >>> (1 * e_1 + 2 * e_7).to_blade_dict()
        frozendict({(1,): 1, (7,): 2})
    """

    coefficient_of_blade: Mapping[Blade, Real]

    def __post_init__(self) -> None:
        """Normalize the stored coefficients: eagerly ``sympy.simplify`` every one
        and drop any that reduce to exact zero.

        This eager simplify is ``Gn``'s dominant cost and is deliberate — it keeps
        ``Gn`` the slow-but-obviously-correct oracle (the specialized ``G`` classes
        simplify lazily instead).

        A coefficient that is a floating-point number is stored as a Python
        ``float``, so float input gives float output (``magnitude``, ``inverse``),
        as in the generated classes.  An ``int`` becomes a ``sympy.Integer`` and
        stays exact.

        Raises:
            ValueError: on a non-canonical blade key.

        Examples:
            >>> Gn({(2, 1): 1})  # doctest: +ELLIPSIS
            Traceback (most recent call last):
            ...
            ValueError: ...
            >>> type((3.0 * e_1 + 4.0 * e_2).magnitude())
            <class 'float'>
        """
        _require_canonical_blades(self.coefficient_of_blade)

        def simplified_coefficient(coefficient: Real) -> Real:
            reduced: sympy.Expr = sympy.simplify(sympy.sympify(coefficient))
            return float(reduced) if reduced.is_Float else reduced

        # simplify every coefficient, prune the zeros, and store the result
        # immutably: every Gn, and every to_blade_dict() handed out, shares this one
        # frozendict.  The class is frozen, so the field is set through object.
        object.__setattr__(
            self,
            "coefficient_of_blade",
            frozendict(
                {
                    blade: reduced
                    for blade, reduced in (
                        (blade, simplified_coefficient(coefficient))
                        for blade, coefficient in self.coefficient_of_blade.items()
                    )
                    if reduced != 0
                },
            ),
        )

    def __eq__(self, other: object) -> bool:
        """Equality  A == B, blade by blade.

        Exact for plain-number coefficients; symbolic coefficients are compared
        after simplifying their difference (``base._coef_eq``), as in the generated
        classes, so two spellings of one polynomial are equal.

        Args:
            other: the value to compare against.

        Returns:
            bool: ``True`` iff the two multivectors are equal (``NotImplemented``
            for a non-multivector, so a bare number never compares equal).

        Examples:
            >>> x: sympy.Symbol = sympy.Symbol("x")
            >>> Gn.from_real((x + 1) ** 2) * e_1 == Gn.from_real(x**2 + 2 * x + 1) * e_1
            True
            >>> 2 * e_1 == 2
            False
        """
        if not isinstance(other, MultiVectorBase):
            return NotImplemented
        left: Mapping[Blade, Real] = self.to_blade_dict()
        right: Mapping[Blade, Real] = other.to_blade_dict()
        return all(
            _coef_eq(left.get(blade, 0), right.get(blade, 0))
            for blade in set(left.keys()) | set(right.keys())
        )

    __hash__ = None  # type: ignore[assignment] -- equal values may print differently

    @classmethod
    def from_blade_dict(cls, blade_coef: Mapping[Blade, Real]) -> Gn:
        """Build a ``Gn`` from a canonical blade → coefficient mapping.

        The interchange constructor (see ``MultiVectorBase.from_blade_dict``).
        ``Gn`` keeps every blade given; non-canonical keys raise ``ValueError``.

        Args:
            blade_coef: a canonical blade -> coefficient mapping.

        Returns:
            Gn: a ``Gn`` holding those coefficients.

        Raises:
            ValueError: on a non-canonical blade key.

        Examples:
            A blade is a tuple of basis indices, so ``(1,)`` is ``e_1`` and
            ``(1, 2)`` is ``e_1 ^ e_2``:

            >>> from gacalc.gn import e_1, e_2
            >>> Gn.from_blade_dict({(1,): 3}) == 3 * e_1
            True
            >>> Gn.from_blade_dict({(1,): 1, (1, 2): 2}) == 1 * e_1 + 2 * (e_1 ^ e_2)
            True
            >>> Gn.from_blade_dict({(2, 1): 1})  # doctest: +ELLIPSIS
            Traceback (most recent call last):
            ...
            ValueError: ...
        """
        _require_canonical_blades(blade_coef)
        return cls(coefficient_of_blade=dict(blade_coef))

    @classmethod
    def bivector_from_vectors(cls, a: MultiVectorBase, b: MultiVectorBase) -> Gn:
        """The bivector ``a ∧ b`` (the plane the two vectors span), as a ``Gn``.

        Same logic as :meth:`MultiVectorBase.bivector_from_vectors`; this
        hand-written override narrows the return from the base ``MultiVectorBase``
        to ``Gn``, so a ``Gn``-typed binding is not downgraded (the generated graded
        classes narrow to ``Bivector`` the same way). No new logic.

        Args:
            a: the first vector.
            b: the second vector.

        Returns:
            Gn: the bivector ``a ∧ b`` (zero if ``a`` and ``b`` are parallel).

        Examples:
            The unit square on ``e_1`` and ``e_2`` is the unit bivector, and scaling
            the sides scales the area:

            >>> from gacalc.gn import e_1, e_2
            >>> Gn.bivector_from_vectors(1 * e_1, 1 * e_2) == 1 * (e_1 ^ e_2)
            True
            >>> biv: Gn = Gn.bivector_from_vectors(3 * e_1, 4 * e_2)
            >>> biv == 12 * (e_1 ^ e_2)      # the area bivector
            True
            >>> abs(biv) == 12               # magnitude = the parallelogram area
            True
            >>> Gn.bivector_from_vectors(e_1, 2 * e_1) == Gn.zero()  # parallel -> zero
            True

            General symbolic vectors give the 2-D determinant times ``e_1 ^ e_2``:

            >>> import sympy
            >>> a_1: sympy.Symbol
            >>> a_2: sympy.Symbol
            >>> b_1: sympy.Symbol
            >>> b_2: sympy.Symbol
            >>> a_1, a_2, b_1, b_2 = sympy.symbols("a_1 a_2 b_1 b_2")
            >>> Gn.bivector_from_vectors(
            ...     a_1 * e_1 + a_2 * e_2, b_1 * e_1 + b_2 * e_2
            ... ) == (a_1 * b_2 - a_2 * b_1) * (e_1 ^ e_2)
            True

        Raises:
            ValueError: if either argument is not a vector (grade 1).
        """
        return typing.cast(Gn, super().bivector_from_vectors(a, b))

    @classmethod
    def i(cls, a: MultiVectorBase, b: MultiVectorBase) -> Gn:
        r"""The **unit bivector** ``i`` of the plane spanned by vectors ``a``,
        ``b`` (``i * i == -1``) -- the normalized wedge ``a`` ∧ ``b``.

        ``= bivector_from_vectors(a, b).normalize()``.  Raises ``ValueError`` if
        ``a`` and ``b`` are parallel (their wedge is the zero bivector, which spans
        no plane), rather than leaking ``normalize``'s low-level
        ``ZeroDivisionError``.  This is the plane you feed a rotor builder /
        ``exp`` to rotate in -- it is a bivector, never a rotor.

        Args:
            a: the first vector spanning the plane.
            b: the second vector spanning the plane.

        Returns:
            Gn: the unit bivector ``i`` of the a∧b plane (``i * i == -1``).

        Raises:
            ValueError: if ``a`` and ``b`` are parallel (their wedge is zero, so
                they span no plane).

        Examples:
            The plane of ``e_1`` and ``e_2`` is ``e_1 ^ e_2``, whatever the lengths
            of the two vectors; swapping them flips the orientation, and ``i``
            squares to ``-1``:

            >>> from gacalc.gn import e_1, e_2, one
            >>> Gn.i(e_1, e_2) == 1 * (e_1 ^ e_2)
            True
            >>> Gn.i(3 * e_1, 5 * e_2) == 1 * (e_1 ^ e_2)
            True
            >>> Gn.i(e_2, e_1) == -1 * (e_1 ^ e_2)
            True
            >>> Gn.i(e_1, e_2) * Gn.i(e_1, e_2) == -1 * one
            True

            Any two non-parallel vectors in the plane give the same ``i``; parallel
            vectors give none:

            >>> Gn.i(1 * e_1, 1 * e_1 + 1 * e_2) == 1 * (e_1 ^ e_2)
            True
            >>> Gn.i(e_1, 2 * e_1)  # doctest: +ELLIPSIS
            Traceback (most recent call last):
            ...
            ValueError: the two vectors are parallel ...
        """
        plane: Gn = cls.bivector_from_vectors(a, b)
        if plane == type(plane).zero():
            raise ValueError(
                "the two vectors are parallel (their wedge is zero): "
                "they span no plane of rotation"
            )
        return plane.normalize()

    def to_blade_dict(self) -> Mapping[Blade, Real]:
        """Return the canonical blade → coefficient mapping ``Gn`` stores.

        It is the stored ``frozendict`` itself, not a copy: it is immutable, so a
        caller can't change this value (or a shared constant like ``e_1``) through
        it.  Copy it with ``dict(...)`` to edit one.

        Returns:
            Mapping[Blade, Real]: the stored, immutable blade -> coefficient mapping.

        Example:
            Each blade maps to its coefficient; blades with a zero coefficient are
            left out:

            >>> from gacalc.gn import e_1, e_2
            >>> (3 * e_1 + 4 * e_2).to_blade_dict() == {(1,): 3, (2,): 4}
            True
            >>> (3 * e_1 + 0 * e_2).to_blade_dict() == {(1,): 3}
            True
        """
        return self.coefficient_of_blade

    def _geometric_product(self, rhs: MultiVectorBase) -> typing.Self:
        """Reference geometric product  A * B  for ``Gn``.

        For each pair of blades it concatenates their index sequences and reduces
        the result to a signed canonical blade
        (``BladeDictionaryEntry.reduce_grade``: adjacent equal indices annihilate
        via eᵢeᵢ = +1, out-of-order indices swap with a sign), summing
        coefficient products over all pairs.  Correct-by-construction and slow —
        the oracle the specialized closed forms are checked against.

        Args:
            rhs: the right operand (any multivector, via the blade-dict
                interchange).

        Returns:
            Self: the geometric product ``self * rhs`` as a ``Gn``.
        """

        product: MultiVectorBase = sum(
            [
                BladeDictionaryEntry(
                    blade=(*blade_left, *blade_right),
                    coefficient=scalar_left * scalar_right,
                )
                .reduce_grade()
                .as_multivector()
                for (blade_left, scalar_left), (
                    blade_right,
                    scalar_right,
                ) in itertools.product(
                    self.coefficient_of_blade.items(),
                    rhs.to_blade_dict().items(),
                )
            ],
            start=type(self).zero(),
        )
        return typing.cast(typing.Self, product)


# Backward-compatible alias: ``MultiVector`` is the general representation Gn.
# (Gn is the canonical name; MultiVectorBase is the shared base type.)
MultiVector = Gn


e_1: MultiVector = MultiVector({(1,): 1})
e_2: MultiVector = MultiVector({(2,): 1})
e_3: MultiVector = MultiVector({(3,): 1})
e_4: MultiVector = MultiVector({(4,): 1})
e_5: MultiVector = MultiVector({(5,): 1})
e_6: MultiVector = MultiVector({(6,): 1})
e_7: MultiVector = MultiVector({(7,): 1})
e_8: MultiVector = MultiVector({(8,): 1})
e_9: MultiVector = MultiVector({(9,): 1})
e_10: MultiVector = MultiVector({(10,): 1})
zero: MultiVector = MultiVector.from_real(0)
one: MultiVector = MultiVector.from_real(1)

a_1: sympy.Symbol
a_2: sympy.Symbol
a_3: sympy.Symbol
b_1: sympy.Symbol
b_2: sympy.Symbol
b_3: sympy.Symbol
a_1, a_2, a_3, b_1, b_2, b_3 = sympy.symbols("a_1 a_2 a_3 b_1 b_2 b_3")

sym_vec2_1: MultiVector = Gn.from_real(a_1) * e_1 + Gn.from_real(a_2) * e_2
sym_vec2_2: MultiVector = Gn.from_real(b_1) * e_1 + Gn.from_real(b_2) * e_2

sym_vec3_1: MultiVector = (
    Gn.from_real(a_1) * e_1 + Gn.from_real(a_2) * e_2 + Gn.from_real(a_3) * e_3
)
sym_vec3_2: MultiVector = (
    Gn.from_real(b_1) * e_1 + Gn.from_real(b_2) * e_2 + Gn.from_real(b_3) * e_3
)

sym_vec_plane: MultiVector = sym_vec3_1.wedge(sym_vec3_2)
