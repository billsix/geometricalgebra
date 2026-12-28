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

"""Conformance suite: every concrete representation must agree with the general
reference `Gn` on every operation.

Inputs are built in `Gn`, converted to the implementation under test via the
blade-dict interchange, and the result is compared back to the `Gn` result.
Equality goes through the (simplify-aware) `__eq__`, so it is exact even though
the specialized classes do not eagerly simplify.
"""

import dataclasses
from collections.abc import Mapping
from itertools import chain, combinations
from types import ModuleType

import pytest
import sympy
from _helpers import (
    RELEASE_ONLY_DIMENSIONS,
    release_only_modules,
    require_release_only_dimension,
)

import gacalc.g1 as g1
import gacalc.g2 as g2
import gacalc.g3 as g3
import gacalc.gn as gn
from gacalc.base import Blade, MultiVectorBase, Real
from gacalc.gn import Gn
from gacalc.transforms import projection_rotation

# g1--g3 are always generated (the dev default); g4/g5 are release-only and exist
# only when generated with GACALC_DIMS=1,2,3,4,5 (make generate-all / dist / the
# full-dim gate).  Include whichever specialized modules are present, so the
# default suite covers g1--g3 and the full-dim gate additionally covers g4/g5.
MODULES: dict[int, ModuleType] = {1: g1, 2: g2, 3: g3} | release_only_modules()

SPECIALIZED: dict[int, type[MultiVectorBase]] = {n: mod.G for n, mod in MODULES.items()}

# Every (dimension, specialized class) pair. Each test compares the class against the
# Gn reference, so a Gn row would only compare Gn with itself.
CASES: list[tuple[int, type[MultiVectorBase]]] = [
    (n, SPECIALIZED[n]) for n in sorted(MODULES)
]


def to(cls: type[MultiVectorBase], g: Gn):
    """Convert a Gn multivector into representation ``cls``.

    Deliberately unannotated return: callers invoke dimension-defaulting methods
    like ``dual()`` / ``unit_pseudoscalar()`` on the result, which only the
    concrete specialized classes provide (the abstract ``MultiVectorBase`` requires
    an explicit ``n``), so declaring ``-> MultiVectorBase`` would report
    missing-argument on those calls.

    Narrowed 2026-09-09: this used to say it matched "the parametrized ``cls``
    params these tests also leave unannotated", but that was broader than the
    facts.  Every parametrized ``cls`` here is now ``type[MultiVectorBase]``
    except ``test_implicit_dimension_methods``, which documents its own reason.
    """
    return cls.from_blade_dict(g.to_blade_dict())


def blades(n: int) -> list[Blade]:
    idx: range = range(1, n + 1)
    return list(chain.from_iterable(combinations(idx, r) for r in range(n + 1)))


def field_name(b: Blade) -> str:
    return "scalar" if b == () else "e_" + "".join(str(i) for i in b)


def full(n: int, base: int) -> Gn:
    """A dense multivector with distinct nonzero integer coefficients on every blade."""
    return Gn.from_blade_dict({b: base + i + 1 for i, b in enumerate(blades(n))})


def vec(n: int, base: int) -> Gn:
    """A grade-1 vector with distinct nonzero integer coefficients."""
    return Gn.from_blade_dict({(i,): base + i for i in range(1, n + 1)})


def scalar_eq(a: Real, b: Real) -> bool:
    return sympy.simplify(sympy.sympify(a) - sympy.sympify(b)) == 0


# --------------------------------------------------------------------------
# the geometric product, derived directly from the symbolic Gn product
# --------------------------------------------------------------------------
@pytest.mark.parametrize("n,cls", [(1, g1.G), (2, g2.G)])
def test_symbolic_product_matches_gn(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = Gn.symbolic_multivector(n, "a")
    b: Gn = Gn.symbolic_multivector(n, "b")
    assert to(cls, a) * to(cls, b) == a * b


def test_symbolic_vector_product_3d() -> None:
    # full symbolic 𝒢₃ product is intentionally slow on Gn; vectors stay cheap
    a: Gn = Gn.symbolic_multivector(3, "a").r_vector_part(1)
    b: Gn = Gn.symbolic_multivector(3, "b").r_vector_part(1)
    assert to(g3.G, a) * to(g3.G, b) == a * b


@pytest.mark.parametrize("n,cls", CASES)
def test_geometric_product(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = full(n, 0), full(n, 10)
    assert to(cls, a) * to(cls, b) == a * b


# --------------------------------------------------------------------------
# linear structure
# --------------------------------------------------------------------------
@pytest.mark.parametrize("n,cls", CASES)
def test_add_sub_neg(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = full(n, 0), full(n, 10)
    assert to(cls, a) + to(cls, b) == a + b
    assert to(cls, a) - to(cls, b) == a - b
    assert -to(cls, a) == -a


@pytest.mark.parametrize("n,cls", CASES)
def test_scalar_multiplication(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = full(n, 0)
    assert 3 * to(cls, a) == 3 * a
    assert to(cls, a) * 3 == a * 3


# --------------------------------------------------------------------------
# grade operations
# --------------------------------------------------------------------------
@pytest.mark.parametrize("n,cls", CASES)
def test_r_vector_part_and_scalar_part(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = full(n, 0)
    r: int
    for r in range(n + 1):
        assert to(cls, a).r_vector_part(r) == a.r_vector_part(r)
    assert scalar_eq(to(cls, a).scalar_part(), a.scalar_part())
    assert sorted(to(cls, a).grades()) == sorted(a.grades())


@pytest.mark.parametrize("n,cls", CASES)
def test_even_odd_part(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = full(n, 0)
    assert to(cls, a).even_part() == a.even_part()
    assert to(cls, a).odd_part() == a.odd_part()


@pytest.mark.parametrize("n,cls", CASES)
def test_reverse(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = full(n, 0)
    assert to(cls, a).reverse() == a.reverse()


@pytest.mark.parametrize("n,cls", CASES)
def test_dual(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = full(n, 0)
    assert to(cls, a).dual(n) == a.dual(n)


# --------------------------------------------------------------------------
# products / norms
# --------------------------------------------------------------------------
@pytest.mark.parametrize("n,cls", CASES)
def test_inner_outer_product(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = full(n, 0), full(n, 10)
    assert to(cls, a).inner_product(to(cls, b)) == a.inner_product(b)
    assert to(cls, a).outer_product(to(cls, b)) == a.outer_product(b)


@pytest.mark.parametrize("n,cls", CASES)
def test_left_right_contraction(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = full(n, 0), full(n, 10)
    assert to(cls, a).left_contraction(to(cls, b)) == a.left_contraction(b)
    assert to(cls, a).right_contraction(to(cls, b)) == a.right_contraction(b)
    # the ``<`` / ``>`` operators delegate to the named methods
    assert (to(cls, a) < to(cls, b)) == a.left_contraction(b)
    assert (to(cls, a) > to(cls, b)) == a.right_contraction(b)


@pytest.mark.parametrize("n,cls", CASES)
def test_dot_wedge_vectors(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = vec(n, 0), vec(n, 10)
    assert to(cls, a).dot(to(cls, b)) == a.dot(b)
    assert to(cls, a).wedge(to(cls, b)) == a.wedge(b)
    assert (to(cls, a) ^ to(cls, b)) == (a ^ b)


@pytest.mark.parametrize("n,cls", CASES)
def test_magnitude_squared_and_inverse(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = vec(n, 0)
    assert scalar_eq(to(cls, a).magnitude_squared(), a.magnitude_squared())
    assert to(cls, a).inverse() == a.inverse()


@pytest.mark.parametrize("n,cls", CASES)
def test_magnitude_and_normalize(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = vec(n, 0)
    assert scalar_eq(to(cls, a).magnitude(), a.magnitude())
    assert to(cls, a).normalize() == a.normalize()
    assert scalar_eq(to(cls, a).normalize().magnitude(), 1)


@pytest.mark.parametrize("n,cls", CASES)
def test_scalar_product(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = full(n, 0), full(n, 20)
    assert scalar_eq(to(cls, a).scalar_product(to(cls, b)), a.scalar_product(b))


@pytest.mark.parametrize("n,cls", CASES)
def test_cosine_and_abs_sin(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = vec(n, 0), vec(n, 10)
    assert scalar_eq(to(cls, a).cosine(to(cls, b)), a.cosine(b))
    assert scalar_eq(to(cls, a).abs_sin(to(cls, b)), a.abs_sin(b))
    # Lagrange: the two are the legs of a right triangle with hypotenuse 1
    assert scalar_eq(
        to(cls, a).cosine(to(cls, b)) ** 2 + to(cls, a).abs_sin(to(cls, b)) ** 2,
        1,
    )


@pytest.mark.parametrize("n,cls", CASES)
@pytest.mark.parametrize("name", ["cosine", "abs_sin"])
def test_the_angle_with_the_zero_vector_is_refused(
    n: int,
    cls: type[MultiVectorBase],
    name: str,
) -> None:
    a: MultiVectorBase = to(cls, vec(n, 0))
    with pytest.raises(ValueError, match="undefined for the zero vector"):
        getattr(a, name)(cls.zero())


@pytest.mark.parametrize("n,cls", [(n, cls) for (n, cls) in CASES if n >= 2])
def test_sandwich(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = vec(n, 0)
    R: Gn = gn.e_1 * (1 * gn.e_1 + 1 * gn.e_2)
    assert to(cls, R).sandwich(to(cls, a)) == R.sandwich(a)


# --------------------------------------------------------------------------
# geometric transformations (defined on vectors)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("n,cls", CASES)
def test_project_reject(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = vec(n, 0), vec(n, 10)
    assert cls.project(to(cls, b))(to(cls, a)) == Gn.project(b)(a)
    assert cls.reject(to(cls, b))(to(cls, a)) == Gn.reject(b)(a)
    # the parts reconstruct the original vector
    parallel: MultiVectorBase = cls.project(to(cls, b))(to(cls, a))
    perp: MultiVectorBase = cls.reject(to(cls, b))(to(cls, a))
    assert parallel + perp == to(cls, a)


@pytest.mark.parametrize("n,cls", CASES)
def test_reflect(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = vec(n, 0), vec(n, 10)
    assert cls.reflect(to(cls, b))(to(cls, a)) == Gn.reflect(b)(a)


@pytest.mark.parametrize("n,cls", CASES)
def test_reject_away_from_a_scalar_raises(n: int, cls: type[MultiVectorBase]) -> None:
    with pytest.raises(ValueError, match="reject"):
        cls.reject(to(cls, 3 * gn.one))


@pytest.mark.parametrize("n,cls", CASES)
def test_reflect_across_a_scalar_raises(n: int, cls: type[MultiVectorBase]) -> None:
    with pytest.raises(ValueError, match="reflect"):
        cls.reflect(to(cls, 3 * gn.one))


@pytest.mark.parametrize("n,cls", [(n, cls) for (n, cls) in CASES if n >= 2])
def test_reflect_of_a_non_vector_raises(n: int, cls: type[MultiVectorBase]) -> None:
    with pytest.raises(ValueError, match="reflect"):
        cls.reflect(to(cls, gn.e_1))(to(cls, 2 * gn.e_1 * gn.e_2))


@pytest.mark.parametrize("n,cls", [(n, cls) for (n, cls) in CASES if n >= 2])
def test_rotate(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn = vec(n, 0)
    got: MultiVectorBase = projection_rotation(
        from_vector=to(cls, gn.e_1),
        to_vector=to(cls, gn.e_2),
    )(to(cls, a))
    assert got == projection_rotation(from_vector=gn.e_1, to_vector=gn.e_2)(a)


@pytest.mark.parametrize("n,cls", CASES)
def test_exp(n: int, cls: type[MultiVectorBase]) -> None:
    # exp is defined for a scalar and any negative-square blade (bivector /
    # pseudoscalar); every representation must agree with Gn on each kind it can
    # hold, and reject a vector (A**2 > 0) the same way.
    s: Gn = Gn.from_real(2)
    assert to(cls, s).exp() == s.exp()
    v: Gn = vec(n, 0)
    with pytest.raises(ValueError):
        v.exp()
    with pytest.raises(ValueError):
        to(cls, v).exp()
    if n >= 2:
        B: Gn = Gn.bivector_from_vectors(vec(n, 0), vec(n, 10))
        assert to(cls, B).exp() == B.exp()


@pytest.mark.parametrize("n,cls", CASES)
def test_coefficient_readback(n: int, cls: type[MultiVectorBase]) -> None:
    # coefficient(blade) reads each blade's stored coefficient, and summing
    # coefficient * blade over the basis reconstructs the value (decomposition)
    g: Gn = full(n, 0)
    x: MultiVectorBase = to(cls, g)
    coefs: Mapping[Blade, Real] = g.to_blade_dict()
    recon: MultiVectorBase = cls.zero()
    b: Blade
    for b in blades(n):
        unit: MultiVectorBase = cls.from_blade_dict({b: 1})
        assert scalar_eq(x.coefficient(unit), coefs.get(b, 0))
        recon = recon + x.coefficient(unit) * unit
    assert recon == x


# --------------------------------------------------------------------------
# representation invariants
# --------------------------------------------------------------------------
@pytest.mark.parametrize("n,cls", CASES)
def test_result_type_is_preserved(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = full(n, 0), full(n, 10)
    assert type(to(cls, a) * to(cls, b)) is cls
    assert type(to(cls, a).reverse()) is cls
    assert type(to(cls, a).dual(n)) is cls
    assert type(to(cls, a) + to(cls, b)) is cls


@pytest.mark.parametrize("n,cls", [(1, g1.G), (2, g2.G), (3, g3.G)])
def test_mixing_with_gn_coerces_to_gn(n: int, cls: type[MultiVectorBase]) -> None:
    a: Gn
    b: Gn
    a, b = full(n, 0), full(n, 10)
    mixed: MultiVectorBase = to(cls, a) * b  # specialized * Gn
    assert isinstance(mixed, Gn)
    assert mixed == a * b


@pytest.mark.parametrize("module", [g1, g2, g3], ids=["g1", "g2", "g3"])
def test_full_class_with_a_graded_operand_stays_the_full_class(
    module: ModuleType,
) -> None:
    # A graded operand of the same algebra is rebuilt as G, not sent to the slow
    # Gn reference: G * Vector, G + Vector and G - Vector are all G.
    g: MultiVectorBase = module.G.e_1
    v: MultiVectorBase = module.Vector.e_1
    product: MultiVectorBase = g * v
    total: MultiVectorBase = g + v
    difference: MultiVectorBase = g - v
    assert type(product) is module.G
    assert type(total) is module.G
    assert type(difference) is module.G
    assert product == module.G.from_real(1)
    assert total == 2 * module.G.e_1
    assert difference == module.G.zero()


@pytest.mark.parametrize("n,cls", [(1, g1.G), (2, g2.G), (3, g3.G)])
def test_basis_constants(n: int, cls: type[MultiVectorBase]) -> None:
    # Module constants carry the GRADED type of their blade (reversed 2026-08-04:
    # they used to be the full class cls) -- zero/one -> Scalar_n, a vector blade
    # -> Vector_n, e_12 -> Bivector_n, e_123 -> g3.Trivector.  See
    # tasks/archive/2026/08/04/graded-typed-module-basis-constants.md.
    mod: ModuleType = MODULES[n]
    grade_prefix: dict[int, str] = {
        0: "Scalar",
        1: "Vector",
        2: "Bivector",
        3: "Trivector",
    }

    def graded_type(grade: int) -> type[MultiVectorBase]:
        return getattr(mod, grade_prefix[grade])

    assert type(mod.zero) is graded_type(0)
    assert type(mod.one) is graded_type(0)
    b: Blade
    for b in blades(n):
        if b == ():
            continue
        const: MultiVectorBase = getattr(mod, field_name(b))
        assert type(const) is graded_type(len(b))
        assert const == Gn.from_blade_dict({b: 1})
    # Summing same-grade module constants stays in that grade's graded type;
    # adding a scalar spans grades (no covering graded type) so it widens to the
    # algebra's full class cls.
    grade1: list[Blade] = [x for x in blades(n) if len(x) == 1]
    coeffs: dict[Blade, int] = {b: i + 2 for i, b in enumerate(grade1)}
    vector_sum: MultiVectorBase = sum(
        (coeffs[b] * getattr(mod, field_name(b)) for b in grade1),
        start=graded_type(1).zero(),
    )
    assert type(vector_sum) is graded_type(1)
    assert vector_sum == Gn.from_blade_dict(coeffs)
    assert type(3 * mod.one + vector_sum) is cls


@pytest.mark.parametrize("n,cls", [(1, g1.G), (2, g2.G), (3, g3.G)])
def test_implicit_dimension_methods(n: int, cls) -> None:
    """``cls`` is deliberately left inferred -- the ONLY parametrized ``cls`` in
    this file that is.

    This test exists to exercise the dimension-*defaulting* classmethods, which
    only the concrete specialized classes provide: on the abstract
    ``MultiVectorBase`` the ``n`` parameter of ``unit_pseudoscalar`` / ``bases`` /
    ``symbolic_multivector`` is required, so declaring
    ``cls: type[MultiVectorBase]`` makes ty (correctly) report four
    missing-argument errors on the very calls under test.  Annotating it would
    mean asserting a type that cannot express the behaviour being verified.
    """
    a: Gn = full(n, 0)
    # n defaults to the algebra's own dimension
    assert to(cls, a).dual() == a.dual(n)
    assert to(cls, a).dual() == to(cls, a).dual(n)
    assert cls.unit_pseudoscalar() == Gn.unit_pseudoscalar(n)
    assert cls.unit_pseudoscalar_squared() == Gn.unit_pseudoscalar_squared(n)
    assert len(list(cls.bases())) == 2**n
    assert type(cls.symbolic_multivector(prefix="z")) is cls


def test_is_close_numeric() -> None:
    a: g2.G = g2.G.from_blade_dict({(1,): 3.0, (2,): 4.0})
    b: g2.G = g2.G.from_blade_dict({(1,): 3.0 + 1e-9, (2,): 4.0})
    assert a.isclose(b, rel_tol=1e-5, abs_tol=1e-5)
    assert not a.isclose(
        g2.G.from_blade_dict({(1,): 3.5, (2,): 4.0}),
        rel_tol=1e-5,
        abs_tol=1e-5,
    )


@pytest.mark.parametrize("cls", [g1.G, g2.G, g3.G])
def test_simplified_and_expanded_form(cls: type[MultiVectorBase]) -> None:
    # On the lazy (specialized/graded) classes, expanded()/simplified() change the
    # coefficient *form*: distribute, and collapse to lowest terms.  (Gn eager-
    # simplifies in __post_init__, so it re-canonicalizes -- value test below.)
    a: sympy.Symbol
    b: sympy.Symbol
    t: sympy.Symbol
    a, b, t = sympy.symbols("a b t")
    v: MultiVectorBase = cls.from_blade_dict({(1,): (a + b) ** 2})
    assert v.expanded().to_blade_dict()[(1,)] == a**2 + 2 * a * b + b**2
    w: MultiVectorBase = cls.from_blade_dict(
        {(1,): sympy.sin(t) ** 2 + sympy.cos(t) ** 2}
    )
    assert w.simplified().to_blade_dict()[(1,)] == 1


def test_expand_numerators_dict_for_display() -> None:
    # nbdisplay._expand_numerators_dict (used by show_mult): expand each
    # coefficient's NUMERATOR, keep its denominator factored, and do NOT
    # rebuild the multivector, so the distributed form survives Gn's eager
    # __post_init__ simplify (which would otherwise re-factor it, e.g. back to
    # a0*(b0 + c0) -- the regression this fixed).
    from gacalc.nbdisplay import _expand_numerators_dict

    a: sympy.Symbol
    b: sympy.Symbol
    c: sympy.Symbol
    a, b, c = sympy.symbols("a b c")
    # survives Gn eager-simplify: a factored product is distributed for display
    v: Gn = Gn.from_blade_dict({(1,): a * (b + c)})
    assert _expand_numerators_dict(v)[(1,)] == a * b + a * c
    # numerator expanded, radical denominator left factored (not rationalized)
    den: Real = sympy.sqrt(a**2 + b**2)
    w: Gn = Gn.from_blade_dict({(1,): (a + b) ** 2 / den})
    num: Real
    d: Real
    num, d = sympy.fraction(sympy.together(_expand_numerators_dict(w)[(1,)]))
    assert num == a**2 + 2 * a * b + b**2
    assert d == den


@pytest.mark.parametrize("n,cls", CASES)
def test_simplified_and_expanded_preserve_value(
    n: int,
    cls: type[MultiVectorBase],
) -> None:
    # Same value on every representation -- only the coefficient form may change.
    a: sympy.Symbol
    b: sympy.Symbol
    t: sympy.Symbol
    a, b, t = sympy.symbols("a b t")
    v: MultiVectorBase = cls.from_blade_dict({(1,): (a + b) ** 2})
    assert v.expanded().symbolically_equal(v)
    assert v.simplified().symbolically_equal(v)
    w: MultiVectorBase = cls.from_blade_dict(
        {(1,): sympy.sin(t) ** 2 + sympy.cos(t) ** 2}
    )
    assert w.simplified().symbolically_equal(w)
    assert w.simplified().to_blade_dict()[(1,)] == 1


def test_project_vector_onto_bivector_2d() -> None:
    # the bivector e_12 spans the whole plane, so any 2D vector projects to itself
    v: g2.G = 3 * g2.G.e_1 + 4 * g2.G.e_2
    assert g2.G.project(onto=g2.G.e_12)(v) == v
    # Gn reference: same result onto the e_1 * e_2 bivector
    gv: Gn = 3 * gn.e_1 + 4 * gn.e_2
    assert Gn.project(onto=gn.e_1 * gn.e_2)(gv) == gv


def test_project_vector_onto_bivector_and_trivector_3d() -> None:
    # onto the e_12 plane: keep the in-plane part, drop the perpendicular e_3
    assert g3.G.project(onto=g3.G.e_12)(1 * g3.G.e_1 + 1 * g3.G.e_3) == 1 * g3.G.e_1
    assert g3.G.project(onto=g3.G.e_12)(1 * g3.G.e_3) == g3.G.zero()
    # onto the trivector e_123 (all of 3-space): a vector projects to itself
    assert (
        g3.G.project(onto=g3.G.e_123)(1 * g3.G.e_1 + 1 * g3.G.e_3)
        == 1 * g3.G.e_1 + 1 * g3.G.e_3
    )


@pytest.mark.parametrize(
    ("blade", "onto"),
    [
        pytest.param(gn.e_1 ^ gn.e_2, gn.e_1, id="bivector-onto-vector-2d"),
        pytest.param(
            gn.e_1 ^ gn.e_3,
            1 * gn.e_1 + 1 * gn.e_2,
            id="bivector-onto-vector-3d",
        ),
        pytest.param(
            gn.e_1 ^ gn.e_2 ^ gn.e_3,
            gn.e_1 ^ gn.e_2,
            id="trivector-onto-bivector",
        ),
    ],
)
@pytest.mark.parametrize("module", [g2, g3], ids=["g2", "g3"])
def test_project_higher_grade_onto_lower_grade_is_zero(
    blade: Gn,
    onto: Gn,
    module: ModuleType,
) -> None:
    # A blade of grade r has no part inside a blade of grade s < r: P_B(A) = 0.
    # Eq. 2.9c's (A · B) * B⁻¹ is not zero there, so `project` must not use it.
    dims: int = max(
        i for key in chain(blade.to_blade_dict(), onto.to_blade_dict()) for i in key
    )
    if dims > module.G.DIMENSION:
        pytest.skip("blade needs more dimensions than this algebra has")
    assert Gn.project(onto=onto)(blade) == Gn.zero()
    cls: type[MultiVectorBase] = module.G
    projected: MultiVectorBase = cls.project(onto=to(cls, onto))(to(cls, blade))
    assert projected == cls.zero()


def test_repr_latex_shows_simplified() -> None:
    # the lazy classes don't eager-simplify, but the display (_repr_latex_) renders
    # the simplified coefficient (sin^2 + cos^2 -> 1), not the raw stored form
    t: sympy.Symbol = sympy.symbols("t")
    v: g2.G = g2.G.from_blade_dict({(1,): sympy.sin(t) ** 2 + sympy.cos(t) ** 2})
    assert "sin" in str(v.to_blade_dict()[(1,)])  # stored coefficient is still raw
    latex: str = v._repr_latex_()
    assert "sin" not in latex and "cos" not in latex  # displayed form is simplified


@pytest.mark.parametrize("n,cls", [(2, g2.G), (3, g3.G)])
def test_equal_polynomials_spelled_differently_are_equal(
    n: int,
    cls: type[MultiVectorBase],
) -> None:
    """``==`` simplifies the difference, in ``Gn`` as in the generated classes."""
    x: sympy.Symbol = sympy.Symbol("x")
    factored: Gn = Gn.from_real((x + 1) ** 2) * gn.e_1 + Gn.from_real(x) * gn.e_2
    expanded: Gn = Gn.from_real(x**2 + 2 * x + 1) * gn.e_1 + Gn.from_real(x) * gn.e_2
    assert factored == expanded
    assert to(cls, factored) == to(cls, expanded)
    assert factored == to(cls, expanded)
    assert to(cls, factored) == expanded
    assert factored != expanded + 1 * gn.e_1
    assert factored - expanded == gn.zero


def test_gn_is_immutable_and_unhashable() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        gn.e_5.coefficient_of_blade = {}  # type: ignore[misc]  # ty: ignore[invalid-assignment]
    assert gn.e_5 == Gn.from_blade_dict({(5,): 1})
    with pytest.raises(TypeError):
        hash(gn.e_1)


def test_gn_constructor_rejects_a_non_canonical_key() -> None:
    with pytest.raises(ValueError, match="not canonical"):
        Gn({(2, 1): 1})


@pytest.mark.parametrize("n", RELEASE_ONLY_DIMENSIONS)
def test_release_only_dimension_was_tested(n: int) -> None:
    """A skip here means this file's 𝒢ₙ cases did not run."""
    require_release_only_dimension(n)
