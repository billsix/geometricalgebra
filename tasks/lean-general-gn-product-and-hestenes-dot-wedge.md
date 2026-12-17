# Lean — 𝒢ₙ for every dimension, and the angle formulas for dot and wedge

**Relates to:** `tasks/lean-prove-dot-and-wedge-angle-formulas-any-dimension.md` (the
angle formulas; the prototype here proves them too), the Lean-proofs program (its
umbrella is done: `tasks/archive/2026/10/04/investigate-lean-proofs-for-ga.md`; the live
map is `tasks/reference/lean-ga-proof-architecture.md`) and the per-component algebras
`proofs/GacalcProofs/G2.lean`, `G3.lean`.

**Status:** approved; the three design questions are decided (see "Decisions"), and the
plan below is ready to start. Nothing is in the library yet (William Emerison Six
<billsix@gmail.com>, 2026-12-17)

**Priority:** 4

**Difficulty:** 6

**Created:** 2026-09-28 **Updated:** 2026-12-17 (William Emerison Six
<billsix@gmail.com>)

## BLUF

Yes, it is feasible, and the prototype does it. One Lean type `Gn n` represents 𝒢ₙ for
every `n` the way gacalc's `Gn` does, and `a · b = |a| * |b| * cos(θ)` and
`|a ∧ b| = |a| * |b| * sin(θ)` are theorems in every dimension, with `θ` defined by a
right triangle and no mention of the dot or the wedge. The prototype is
`tasks/adhoc/lean-general-gn/GnPrototype.lean`: it compiles with no warning and no
`sorry`, on the three standard axioms. The maintainer approved the design on 2026-12-17.
Done = it is in `proofs/GacalcProofs/` beside `G2` and `G3`, with its Python checks and
a book page.

## The request (2026-12-17, the maintainer's words)

> is it feasible to make a lean data structure to represent an arbitrary dimension
> algebra like in hestenes? can we prove the dot product is equal to the magnitude of
> the two vectors times the cos of the angle between them, and the analogous properties
> for wedge, for arbitrary number of dimensions? if so, I'd like to be able to do that,
> perhaps make a prototype after researching and updating the task, for me to review

This replaces the 2026-09-28 decision to defer. The reason given then still shapes the
plan: the written-out `G2` and `G3` are easier to learn from, so 𝒢ₙ goes beside them and
does not replace them.

## How to review the prototype

From the repository root, in a full image (`make shell`):

```
cd proofs && lake env lean ../tasks/adhoc/lean-general-gn/GnPrototype.lean
```

It prints only the axioms of seven main theorems. Read it in this order:

1. **Section 1, the data structure.** A blade is a set of basis-vector indices
   (`Finset (Fin n)`), and a multivector is one real coefficient for each of the `2ⁿ`
   blades. That is gacalc's blade dictionary with the missing keys stored as zeros.
2. **Section 2, `mul_assoc'`.** Why the product is associative.
3. **Section 6, `IsAngleBetween`** and the two formulas. This definition is the one most
   worth reading closely (decision 1).
4. Sections 3, 5, 7 to 10 as you like.

| What is proved, for every `n` | Theorem |
| -- | -- |
| `e_S * e_T = ± e_{S ∆ T}` | `e_mul_e` |
| The product is associative | `mul_assoc'` |
| `I² = (−1)^(n(n−1)/2)` | `I_sq` |
| `\|A\|²` is the sum of the squared coefficients | `normSq_eq_sum` |
| `a * b = a · b + a ∧ b`, and the two halves `½(ab ± ba)` | `mul_eq_dot_add_wedge`, `dot_is_sym_part`, `wedge_is_antisym_part` |
| Hestenes' inner and outer products by grade agree with them on vectors | `inner_vec`, `outer_vec` |
| `(a · b)² + \|a ∧ b\|² = \|a\|² * \|b\|²` | `lagrange` |
| Two nonzero vectors have exactly one angle | `existsUnique_angle` |
| `a · b = \|a\| * \|b\| * cos(θ)` | `dot_eq_magnitude_mul_cos` |
| `\|a ∧ b\| = \|a\| * \|b\| * sin(θ)` | `magnitude_wedge_eq_magnitude_mul_sin` |
| `\|a₁ ∧ … ∧ aₖ ∧ b\| = \|a₁ ∧ … ∧ aₖ\| * \|r\|`, base times height for any number of vectors | `magnitude_wedgeList_cons` |

And three checks that this is the right algebra:

- At `n = 2` and `3` the product is the one written out in `G2.lean` and `G3.lean`
  (`toG2_mul`, `toG3_mul`).
- 𝒢ₙ is Mathlib's `CliffordAlgebra` of `ℝⁿ` (`ofClifford_bijective`).
- The triangle's angle is Mathlib's angle (`isAngleBetween_iff_angle`).

The blade rule was also compared with gacalc's `Gn` on every pair of blades for `n = 4`
and `5` (256 and 1,024 pairs); all agree.

## What made it work

**The sign is easier than it looked.** This task used to call the sign-per-transposition
rule "the hard part". It is the product, over each index of `S` and each index of `T`,
of `−1` when the two are out of order. Written that way it is multiplicative:
`sign(S ∆ T, U) = sign(S, U) * sign(T, U)`, because an index in both sets is counted
twice and its sign squares to `1`. The same holds on the right. Associativity, the
reverse of a product and the sign of `I²` all follow in a few lines, with no
permutations and no sorting.

**The type is a ring**, so `+`, `*` and `noncomm_ring` work on multivectors, which the
hand-written `G2` and `G3` do not have.

**The angle has its own definition.** `IsAngleBetween θ a b` says `0 ≤ θ ≤ π` and

```
b = (|b| * cos(θ)) * a / |a| + r,    |r| = |b| * sin(θ),    r perpendicular to a
```

where "perpendicular" means Pythagoras holds, `|a + r|² = |a|² + |r|²`. Then:

- the dot formula: dot both sides with `a`, and `r` contributes nothing;
- the wedge formula: `a ∧ b = a ∧ r`, because the wedge ignores the part along `a`;
  `a ∧ r = a * r`, because they are perpendicular; and `|a * r| = |a| * |r|`.

Both are the arguments `book/docs/product-from-projection.rst` makes in the plane.

## Limits of the prototype

- **Euclidean only**, as gacalc is: `eᵢ * eᵢ = 1`.
- **Coefficients are real numbers**, so nothing is computed by running it; `sign` is an
  integer and can be evaluated.
- **`magnitude_wedgeList_cons` is given the split `b = p + r`** with `p` in the span of
  the `aᵢ`. That such a split always exists is not proved here for `k > 1` (for one
  vector, `existsUnique_angle` proves it). No angle between a vector and a
  `k`-dimensional subspace is defined.
- **The two bridges to `G2` and `G3` are generated text**, long and mechanical (an 8 by
  8 table for `G3`). They cover the product; the sum, reverse and wedge are not bridged.
- **No associativity for the general `outer`**, and no proof that the wedge of a list is
  `outer` applied again and again beyond one step (`wedgeVec_eq_outer`).

## What others have done

- **John Harrison's HOL Light** has the same construction: coefficients indexed by
  subsets of `1..N`, the product by symmetric difference, the sign by counting
  out-of-order pairs. The file is
  <https://github.com/jrh13/hol-light/blob/master/Multivariate/clifford.ml> (1998–2008;
  `geom_mul`, `GEOM_ASSOC`). Read for this task. His inner product, like Hestenes', is
  zero when a factor is a plain number.
- **Wieser and Song, "Formalizing Geometric Algebra in Lean"**
  (<https://arxiv.org/abs/2110.03551>, 2021) take the other route: the algebra is a
  quotient of the tensor algebra, with no basis. That became Mathlib's
  `CliffordAlgebra`. It is the better foundation for general theory and the worse one
  for a student, since a multivector has no coefficients to look at. Their project, Lean
  3, was last pushed in October 2023 (<https://github.com/pygae/lean-ga>).
- **Mathlib** has an angle for every inner product space, defined as
  `arccos(⟨x, y⟩ / (‖x‖ * ‖y‖))`. The dot formula is true by definition there, the
  situation `Trig.lean` is in now. Mathlib has no wedge formula for the Clifford algebra
  that this search found.
- **"Clifford Analysis in Lean"** (<https://zenodo.org/records/25070339>, version 0.5.0,
  2026-12-11) describes a large Lean 4 library with a monomial basis and multiplication
  table. Only its description was read, not its code.

## Plan

1. Split the prototype into modules under `proofs/GacalcProofs/`: the algebra (sections
   1 to 5), the angle (6), the wedge of `k` vectors (10), and the bridges to `G2`/`G3`
   and Mathlib (7 to 9). Build with `lake build --wfail`; run `make lean`.
2. Show that `Trig.lean`'s `cos_between` and `sin_between` are the cosine and sine of
   this angle at `n = 2, 3`, and bridge the sum, reverse and wedge.
3. Prove that the split `b = p + r` always exists, so base times height needs no
   hypothesis.
4. Symbolic Python: both angle formulas with gacalc's `Gn` at `n = 4` and `5`, in a
   notebook and a test, each with its `twin:` comment.
5. A book page stating the triangle definition and the two formulas.
6. The inventory, coverage map and program decisions in
   `tasks/reference/lean-ga-proof-architecture.md`, and `proofs/README.md`. Then archive
   this task and the angle task together.

## Added scope (2026-10-04): the general-n pseudoscalar sign

`tasks/archive/2026/10/04/lean-proof-pseudoscalar-square-sign.md` (archived) covers n =
1, 2, 3; the general statement `Iₙ² = (−1)^(n(n−1)/2)` belongs here, once a
dimension-general blade model exists. What is already known:

- The Python closed form `base.pseudoscalar_squared_sign(r)` replaced a body that
  squared the unit pseudoscalar through the `Gn` oracle (commits `45dcdc9` → `3a98012`);
  `tests/test_pseudoscalar_square_sign.py` gates the two equal for a range of `r`, and
  `tests/test_conformance.py` checks each generated algebra's
  `unit_pseudoscalar_squared` against `Gn`. So a *computed* general-n check exists in
  Python.
- The *written* general proof is `tasks/reference/pseudoscalar-square-sign.md`: count
  the adjacent swaps needed to reverse `e₁…eₙ` (the triangular number `n(n−1)/2`), or
  the one-liner via `reverse`.
- In Lean the natural statement is on the blade model this task picks: a basis blade is
  a sorted index list (or `Finset (Fin n)`), the product of blades is the merged list
  with the sign of the sorting permutation, and `Iₙ² ` is the sign of reversing
  `[0, …, n−1]`, i.e. `(−1)^(n(n−1)/2)` by induction on `n` (`Iₙ₊₁ = Iₙ eₙ`, and moving
  `eₙ` through `Iₙ` costs `n` swaps). Mathlib's `CliffordAlgebra` is the reference for
  the general statement but is not the standalone route this corpus uses.

## Added scope (2026-10-04): the `gn.py` coverage phase

The archived coverage task
`tasks/archive/2026/10/04/lean-coverage-extend-transforms-frame-gn.md` brought
`transforms`, `standardposition`, `functions` and `g1` into the Lean coverage map; its
last phase — `gn.py` (`Gn`, `bases(n)`, `basis_vector`, `unit_pseudoscalar(n)`,
`dual(n)` for `n ∉ {2,3}`, `symbolic_multivector`) — needs the dimension-general
representation this task would build, so it lives here. Once the general `Gn` exists,
that phase reduces to open question 3 below: prove `G1`/`G2`/`G3` ≃ the `n = 1, 2, 3`
instances.

**Both added scopes (2026-12-17):** the sign is proved in the prototype (`I_sq`). For
`gn.py`, `G2` and `G3` are tied to `n = 2, 3` by their products; `G1`, and the methods
`bases(n)`, `unit_pseudoscalar(n)` and `dual(n)`, remain.

## Decisions

All three on 2026-12-17 (William Emerison Six <billsix@gmail.com>), each a "yes" to the
recommendation.

1. **The angle is defined by the right triangle**, `IsAngleBetween` above, the book's
   own picture. Not chosen: rotating to standard position, which needs a chain of
   `n`-dimensional rotations, and the law of cosines, which follows from this one.
2. **𝒢ₙ goes into the library beside `G2` and `G3`**, by the plan above. `G2` and `G3`
   stay as they are.
3. **The 𝒢ₙ files use `+`, `*` and `•`**, where the rest of the proofs write `add`,
   `mul` and `smul`. It keeps the proofs short and reads like the book.

The three questions this task asked on 2026-09-28 are settled by the prototype. The
representation is a function on `Finset (Fin n)`. The proofs are short finite-sum
arguments, not `ext <;> ring`. The bridge to `G2` and `G3` is proved for the product.

## Open questions

None.
