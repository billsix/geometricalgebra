# Lean GA proofs — architecture, techniques, and what's proven

**What this is:** the durable "how it's built" companion to
`tasks/reference/lean-for-gacalc.md` (the beginner orientation). It records the
*architecture* of the from-scratch Lean proofs in `proofs/GacalcProofs/`, the techniques
that keep them tractable, and an inventory of what is proven. Read this before extending
the proofs. Updated in place (never archived).

**Status:** living document, updated in place. Written 2026-09-29 (William Emerison Six
<billsix@gmail.com>) from the versor / projection / algebra-law session; reconciled
2026-10-04 after the Mathlib bridges completed the original program (29 modules at
completion; 42 on 2026-12-26, counted with `ls proofs/GacalcProofs/*.lean`). The
inventory and coverage map below were rewritten from the files on 2026-11-22, after the
fit cleanup `tasks/archive/2026/11/23/lean-proofs-fit-cleanup.md`, and extended as the
frame and general-n files landed.

## The representation (settled)

- Each algebra `G2`/`G3` is a **coordinate struct** (`@[ext]`, one `ℝ` field per basis
  blade), with the basis blades exposed as genuine **elements** (`one`/`e_1`/…), NOT as
  real fields — a basis vector is a vector, not a real. (Inspiration: Mathlib
  `CliffordAlgebra` / pygae `lean-ga`; Wieser & Song, arXiv:2110.03551. See
  `lean-for-gacalc.md`.)
- **Correct-by-construction product:** `G3`'s `mul`/`wedge`/`reverse` were NOT
  hand-derived — they were emitted by running gacalc's `Gn` oracle on symbolic
  multivectors and transcribed verbatim. The derivation harness is
  **`tools/derive_lean_algebra.py [n]`** (promoted from an adhoc script; parallels
  `tools/gen_specialized.py`, which generates the *Python* specialized classes). The
  multiplication-table lemmas (`e_1_sq`, anticommutation, `I_sq`) then independently
  confirm the transcription.
- **Grade is a hypothesis, not a type** (decided 2026-10-04). A theorem takes
  `{a : G3} (ha : IsVector a)`. A grade `match`/classifier cannot replace that: the
  hypothesis is a precondition ("for vectors, `P`"), a `match` is dispatch that needs a
  vacuous branch for the other grades, and over `ℝ` it is `noncomputable` anyway. A
  per-grade type (`Vec3`, a subtype `{a : G3 // IsVector a}`, a grade-indexed algebra)
  is not cleaner either: GA operations mix grades (`wedge u v` is a bivector, `mul u v`
  scalar + bivector), so it puts a coercion at nearly every operator, and the flat `G3`
  mirrors the flat Python multivector the proofs verify. The repetition this leaves is
  in proof bodies: destructuring the hypothesis (`obtain ⟨has, ha12⟩ := ha`) and naming
  a vector's coordinates (`obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := …`). A custom
  tactic to collapse them was considered and declined (William Emerison Six
  <billsix@gmail.com>, 2026-12-10): nothing depends on it, and the slow step in these
  proofs is `field_simp`, which neither shape touches
  (`tasks/archive/2026/12/10/grade-simp-tactic-reduce-proof-boilerplate.md`).

## The general algebra `Gn n` (every dimension)

`proofs/GacalcProofs/Gn.lean` and the four `Gn*.lean` files beside it hold one type for
every dimension, next to the hand-written `G1`/`G2`/`G3` (which stay as they are; the
maintainer's decisions, William Emerison Six <billsix@gmail.com>, 2026-12-17). The
maintainer reopened how `G1`/`G2`/`G3` define their products on 2026-12-31; the
inventory and measurements are in the section after this one. Four definitions in `G1`,
`G2` and `G3` are written as the general formula with the dimension filled in: `mul` as
the sum over pairs of basis blades, and `wedge`, `inner` and `reverse` as sums over
grades. The coordinate form of each is a theorem (`mul_table`, `wedge_table`,
`inner_table`, `reverse_table`); the three subsections on them are there.

- **Representation.** A basis blade is a set of indices, `Gn.Blade n = Finset (Fin n)`,
  and a multivector is its coefficient function, `Gn n = Gn.Blade n → ℝ`. The product of
  two blades is their symmetric difference with a sign. Euclidean only, as gacalc is
  (`eᵢ*eᵢ = 1`), and the coefficients are real numbers, so nothing is computed by
  running it (`sign` is an integer and can be evaluated).
- **The sign is multiplicative.** `sign S T` is the product, over each index of `S` and
  each index of `T`, of `−1` when the two are out of order. Written that way
  `sign (S ∆ T) U = sign S U * sign T U`, because an index in both sets is counted twice
  and its sign squares to `1`; the same holds on the right. Associativity, the reverse
  of a product and the sign of `I²` follow in a few lines, with no permutations and no
  sorting.
- **The type is a ring** (and an `ℝ`-algebra), so these files write `+`, `*` and `•`,
  and `noncomm_ring` works on multivectors. The rest of the corpus writes `add`, `mul`
  and `smul` on the coordinate structs. The proofs are short finite-sum arguments, not
  `ext <;> ring`.
- **The angle has its own definition**, the right triangle of
  `book/docs/angle-in-any-dimension.rst`: `IsAngleBetween θ a b` says `0 ≤ θ ≤ π` and
  `b = (|b|*cos(θ)/|a|)*a + r` with `|r| = |b|*sin(θ)` and `r` perpendicular to `a`,
  where perpendicular (`Perp`) means Pythagoras holds, `|a + r|² = |a|² + |r|²`. Neither
  uses the dot or the wedge, so the two formulas are theorems. Not chosen: rotating onto
  `e₁`, which needs a chain of `n`-dimensional rotations, and the law of cosines, which
  follows from this definition.
- **Bridges.** `toG1`/`toG2`/`toG3` (and back, `ofG1`/`ofG2`/`ofG3`) carry the sum, the
  product, the reverse, the squared length, the grade part and the outer, inner and
  scalar products of any two multivectors to the hand-written structs, and show that
  `Trig.lean`'s `cosine`/`absSin` are the cosine and sine of the triangle angle. The
  product tables in `GnG2G3.lean` are long and mechanical (an 8 by 8 table for `G3`);
  they were written out once and have no generator. `GnMathlibBridge.lean` shows the
  triangle angle is Mathlib's `InnerProductGeometry.angle` and that `Gn n` is Mathlib's
  `CliffordAlgebra` of the sum of squares.
- **Not proved.** `outer` has no associativity theorem, and the wedge of a list is
  `outer` applied again for one step only (`wedgeVec_eq_outer`). The Hestenes `inner`
  and `outer` are defined for all grades and have theorems for vectors only. No angle
  between a vector and a `k`-dimensional subspace is defined (its height is:
  `exists_height_magnitude_wedgeList`).
- **Prior work.** John Harrison's HOL Light has the same construction: coefficients
  indexed by subsets of `1..N`, the product by symmetric difference, the sign by
  counting out-of-order pairs
  (<https://github.com/jrh13/hol-light/blob/master/Multivariate/clifford.ml>, 1998–2008;
  `geom_mul`, `GEOM_ASSOC`). Wieser and Song, "Formalizing Geometric Algebra in Lean"
  (<https://arxiv.org/abs/2110.03551>, 2021), take the other route, a quotient of the
  tensor algebra with no basis, which became Mathlib's `CliffordAlgebra`: the better
  foundation for general theory and the worse one for a student, since a multivector has
  no coefficients to look at. Mathlib's angle is `arccos(⟨x, y⟩ / (‖x‖ * ‖y‖))`, so the
  dot formula is true by definition there. "Clifford Analysis in Lean"
  (<https://zenodo.org/records/25070339>, version 0.5.0, 2026-12-11) describes a Lean 4
  library with a monomial basis and multiplication table; only its description was read.

## How each definition is written, against `Gn` (inventory, 2026-12-31)

Made for `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`, at
commit `e226e125`. It classifies every `def` of `proofs/GacalcProofs/` outside the
`Gn*.lean` files by how it is written, and records what was measured when the wedge was
redefined in a scratch copy. The decision "the hand-written `G1`/`G2`/`G3` stay as they
are" (2026-12-17) is reopened by that task. It is replaced for `wedge`, `inner`, `dot`,
`scalarProduct` and `reverse` (the next two subsections); the rows below are the
inventory as it was read, with those rows and `rVectorPart`'s brought up to date.

### `wedge` is the sum over grades, written out (2026-12-31)

In `G1.lean`, `G2.lean` and `G3.lean`, `wedge a b` is the nested `add` of
`rVectorPart (r + s) (mul (rVectorPart r a) (rVectorPart s b))` for every `r` and `s`
from 0 to the top grade (4, 9 and 16 terms), grouped by `r` the way a double sum
unrolls, with the grade written as `(1 + 2)` and not `3`. A term whose `r + s` is above
the top grade is a grade part the algebra does not have; it is written anyway, so that
the definition is the whole sum and nothing is left out by a judgment the reader cannot
see.

- **`rVectorPart` is defined above `wedge`** in each of the three files (`G1` has one
  now); `evenPart`, `oddPart` and the grade-part theorems stay in
  `GradeProjection.lean`.
- **The coefficient table is the theorem `wedge_table`,** directly below the definition,
  proved by unfolding the sum and `ext <;> ring`. A proof that needs coordinates names
  `wedge_table` in its lemma list where it used to name `wedge` (88 elements in 24
  files, changed by a script; no other proof changed).
- **A new proof about `wedge` in coordinates writes `wedge_table`, never `wedge`,** in
  `simp only [...]`: unfolding `wedge` itself gives the sixteen-term sum.
- **Decided by** the agent under the maintainer's conditional permission of 2026-12-31
  (William Emerison Six <billsix@gmail.com>), for him to overrule; record and the
  wording of the permission:
  `tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`.

### `scalarProduct`, `inner`, `dot` and `reverse` (2026-12-31)

The three product names mean in Lean what they mean in Python (`src/gacalc/base.py`), in
`G1`, `G2`, `G3` and `Gn`:

| Lean | Python | What it is | Its value |
| -- | -- | -- | -- |
| `scalarProduct a b` | `scalar_product` | `(mul a b).s`, the scalar part of the product (H&S eq. 1.44) | a real number |
| `inner a b` | `inner_product` | H&S eq. 1.21, the sum over the grades from 1 up | a multivector |
| `dot a b` | `dot` | `inner a b`, by definition | a multivector |

- **`dot` was the name of `(mul a b).s` until 2026-12-31.** Every theorem that said
  `dot` then says `scalarProduct` now, with the proof it had, and 53 theorem names
  changed with it (`mul_eq_dot_add_wedge`, `scalarProduct_comm`, `toG2_scalarProduct`).
  No theorem is stated with the new `dot` yet; which ones should be is
  `tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`.
- **`inner` is the sum over grades, written out:** the `sum` of
  `rVectorPart |r − s| (mul (rVectorPart r a) (rVectorPart s b))` for `r` and `s` from 1
  to the top grade (one term in `G1`, four in `G2`, nine in `G3`), grouped by `r`, the
  grade `|r − s|` written as the numeral it comes to. The sum starts at 1 because the
  inner product with a grade-0 part is zero, as in `Gn.inner`. `inner_table`, directly
  below, proves it equal to its coefficients; the tables are the output of
  `tools/derive_lean_algebra.py`.
- **`inner_vec`** (`G1`, `G2`, `G3`): for two vectors, `inner a b` is
  `scalar (scalarProduct a b)` (`smul (scalarProduct a b) one` in `G1`, which has no
  `scalar` constructor). **`inner_eq_rVectorPart_one`** (`Projection3D.lean`): for a
  vector and a bivector, `inner a B` is the grade-1 part of `mul a B`.
- **`reverse` is the signed sum of the grade parts, written out:**
  `sum [rVectorPart 0 a, rVectorPart 1 a, neg (rVectorPart 2 a), neg (rVectorPart 3 a)]`
  in `G3`; in `G2` and `G1`, where it has three terms and two, with `add`.
  `reverse_table`, directly below, proves it equal to the coordinate form that used to
  be the definition. The sign by grade is H&S eq. 1.19, page 5
  (`tasks/sources/hestenes-sobczyk.toml`, entry `reverse-sign-by-grade`).
- **A proof in coordinates names `inner_table` or `reverse_table`, never `inner` or
  `reverse`,** in `simp only [...]`, as for `wedge`. For `reverse` a script changed 99
  list elements; one proof, `G1.reverse_reverse`, was repaired by hand, and the build
  time did not change.
- **Inside `namespace G2` or `G3` a bare `inner` is this definition.** Mathlib's inner
  product is written `Inner.inner` there (`MathlibBridge.lean`).
- **Links from `Gn`:** `toG2_scalarProduct`, `toG3_scalarProduct`, `toG2_reverse` and
  `toG3_reverse`, `toG2_inner` and `toG3_inner`, and the `toG1_` set. `Gn.reverse` is a
  sign for each blade; `Gn.reverse_eq_sum_rVectorPart` states it as the signed sum over
  grades, for every `n`.
- **The rule** (the maintainer, William Emerison Six <billsix@gmail.com>, 2026-12-31):
  the definition in `G1`, `G2` or `G3` is the general formula with the grades filled in,
  and a theorem then proves that this written-out form equals the coordinate form. The
  coordinate table is a result a student can check, never the definition. `mul` follows
  it with basis blades in place of grades (the next subsection). Record, with what was
  measured: `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`.

### `mul` is the sum over pairs of basis blades (2026-12-31)

In `G1.lean`, `G2.lean` and `G3.lean`, `mul a b` is what a student gets by writing both
factors in the basis and distributing: 4, 16 and 64 terms, one for each pair of blades,
ordered by the blade of `a` and then the blade of `b`. A term is the product of the two
coefficients times the blade the pair comes to, `smul (-(a.c2 * b.c1)) e_12`, and the
comment beside it is the basis product it uses, `e₂*e₁ = −e₁₂`. It is `Gn`'s product
(`Gn.mul_apply`) with the dimension fixed.

- **It is a list of lists:** `sum [sum [ … ], … ]`, one inner list for each blade of
  `a`. One flat list of `G3`'s 64 terms reaches Lean's recursion limit in `mul_table`.
- **The terms are the output of `tools/derive_lean_algebra.py <n> --lean-mul`,** never
  typed by hand.
- **`mul_table`, directly below, proves the coefficient table.** Each coefficient is one
  case under a comment that lists the pairs of blades landing on it, closed by `ring`.
  The table is the one that used to be the definition, so `toG2_mul` and `toG3_mul` tie
  the sum to `Gn` through it.
- **A proof in coordinates names `mul_table`, never `mul`,** in `simp only [...]`:
  unfolding `mul` itself gives the 64-term sum in `G3`. A script changed 237 list
  elements.
- **`congr 1` on `smul k (mul a b) = smul k (mul c d)` runs out of heartbeats in `G3`,**
  since it tries `rfl` on the two products first. Write `refine congrArg (smul _) ?_`.
  Two proofs in `ProjectionRotation3D.lean` needed it; they were the only ones changed
  by hand.
- **The laws of the product show their reason.** `mul_add`, `add_mul`, `mul_sub`,
  `sub_mul`, `smul_mul`, `mul_smul`, `neg_mul`, `mul_neg` and `mul_assoc` go to
  coordinates by `mul_table`, then rewrite with the one law of the real numbers they
  rest on (`_root_.mul_add`, …), then reorder the terms with `abel`. `abel` knows
  nothing about `*`, so a proof that ends with it has named every fact about `*` that it
  uses. `mul_assoc` in `G3` is written the same way.
- **Not every basis product is a theorem.** The definition's comments show all 16 and
  64; as theorems `G2` states 7 (every pair but those with `1`, and `e₁₂*e₁` and
  `e₁₂*e₂`) and `G3` states 11, in "The geometric-product multiplication table", below
  the laws. Add one when a chain cites it.
- **Build time** did not change: the 44 modules build from nothing in about 70 s, and
  `G3.lean` in under 6 s.

Record: `tasks/archive/2026/12/31/lean-mul-as-the-sum-over-basis-blades.md`.

### A sum of four or more terms is a list (2026-12-31)

Each of `G1`, `G2` and `G3` has `sum : List G → G`, so `sum [x, y, z]` is
`x + (y + (z + 0))`. The definitions of `mul`, `wedge`, `inner` and `reverse` use it
when they have four terms or more, and a sum of two or three is written with `add` (the
maintainer, William Emerison Six <billsix@gmail.com>, 2026-12-31).

- **It is a `foldr`,** so `sum_nil` and `sum_cons` are true by `rfl`, and a chain's step
  from a definition to its list is `rfl` too.
- **A proof that unfolds such a definition** names `sum_cons`, `sum_nil` and `zero`
  beside `add`; only the `_table` theorems do.
- **`toG2_outer` and its siblings** turn `Gn`'s nested `+` into the list in one step, by
  `add_assoc` and `add_zero`.
- **A theorem's statement keeps `add`** whatever its length (`eq_sum_rVectorPart`,
  `eq_smul_basis`), since other proofs rewrite with it.

Record: `tasks/archive/2026/12/31/lean-sum-of-a-list-of-terms.md`.

The four ways a definition is written:

- **(a) as stated**: written the way Hestenes and `Gn` state it, from other operations.
- **(b) table**: a coefficient table that is the unrolled form of a rule `Gn` states.
- **(c) narrower**: more specific than it needs to be for another reason (grades passed
  in by the caller, one field read, a vector-only formula for a multivector operation,
  one name for a different operation).
- **(d) coordinates on purpose**: constructors, basis constants, predicates as field
  equations, the natural-basis rotations, the maps into Mathlib.

"Unfolded by" counts the theorems (of 888) whose proof names the definition in a
`simp`/`rw` lemma list or an `unfold`, so the proof depends on the definition's body;
`G2`/`G3`/`G1` namesakes are counted together. The count is a text match over the
tracked files, made with a throwaway script, and is not a build result.

### The algebra files

| Definition (`G1`, `G2`, `G3`) | Written | `Gn` has | Bridge in `GnG2G3.lean` | Unfolded by |
| -- | -- | -- | -- | -- |
| the structure, `zero`, `one`, `e_1`…`e_123`, `I`, `I_inv` | (d) | `Gn n`, `0`, `1`, `e S`, `I`; `inverse I` for `I_inv` | `toG2`/`ofG2`, `toG3`/`ofG3`, `toG1`/`ofG1`; `toG2_one`; `toG2_e1`…`toG2_e12` for the basis blades, and the `toG1_`, `toG3_` twins; `toG2_I` and `toG2_inverse_I`, with their twins | not counted |
| `vec`, `scalar` (`G2`, `G3`), `bivector`, `trivector` (`G3`) | (d) | `vec` (from `Fin n → ℝ`); a number is `k • 1` | `toG1_vec`, `toG2_vec`, `toG3_vec`; none for the others | `vec` 114, `scalar` 34 |
| `add`, `sub`, `neg`, `smul` | (b), one line per field | `+`, `-`, `•` of the function type | `toG2_add`/`_sub`/`_neg`/`_smul` and the `toG1_` and `toG3_` four, all `rfl` | 134, 55, 29, 196 |
| `mul` | (a) since 2026-12-31: the sum over pairs of blades, one term each, the table a theorem (`mul_table`) | the `Mul` instance | `toG1_mul`, `toG2_mul`, `toG3_mul`, all multivectors | 224 |
| `wedge` | (a) since 2026-12-31: `Gn.outer` (H&S eq. 1.22) with the grades filled in, the table a theorem (`wedge_table`) | `outer` (all grades), and `wedge`, a spelling of it; for two vectors `wedge a b` is `rVectorPart 2 (a * b)` (`Gn.wedge_vec`) | `toG1_outer`, `toG2_outer`, `toG3_outer`, `toG2_wedge`, `toG3_wedge`, all for all multivectors | 85 |
| `scalarProduct` | (a): `(mul a b).s`, the scalar product `⟨A*B⟩₀` of any two multivectors (H&S eq. 1.44), Python's `scalar_product`; its name was `dot` until 2026-12-31 | `scalarProduct`, the same formula `(a*b) ∅` | `toG1_scalarProduct`, `toG2_scalarProduct`, `toG3_scalarProduct`, all multivectors | 61 |
| `inner`, `dot` | (a) since 2026-12-31: `Gn.inner` (H&S eq. 1.21) with the grades filled in, the table a theorem (`inner_table`); `dot` is `inner` by definition, as in Python | `inner`, `dot` | `toG1_inner`, `toG2_inner`, `toG3_inner`, and `toG1_dot`, `toG2_dot`, `toG3_dot`, all multivectors | not counted |
| `reverse` | (a) since 2026-12-31: the grade parts summed with the sign `(−1)^(r*(r−1)/2)` on each, the table a theorem (`reverse_table`) | `reverse` (`sign S S * A S`, a sign for each blade) | `toG1_reverse`, `toG2_reverse`, `toG3_reverse` | 101, through `reverse_table` |
| `magnitudeSquared`, `magnitude` | (a), `(mul a (reverse a)).s` and its root | the same, with the factors in the other order | `toG2_magnitudeSquared`, `toG2_magnitude` and the `toG1_` and `toG3_` two | 58, 40 |
| `dual` | (a), `mul a I_inv` | `dual` (`GnOperations.lean`) | `toG1_dual`, `toG2_dual`, `toG3_dual` | 20 |
| `G1.inverse` | (a) | `inverse` (`GnOperations.lean`) | `toG1_inverse` | counted with `Sandwich.inverse` |
| `IsVector`, `IsBivector`, `IsTrivector` | (d), field equations | `IsVector` (`∀ S, S.card ≠ 1 → a S = 0`) | `isVector_toG1`, `isVector_toG2`, `isVector_toG3`, and back, `isVector_ofG1`, `isVector_ofG2`, `isVector_ofG3` | 4 (340 theorems take `IsVector` as a hypothesis and destructure it) |

### The files built on them

| Definition | File | Written | `Gn` has | Unfolded by |
| -- | -- | -- | -- | -- |
| `rVectorPart` (`G1`, `G2`, `G3`) | `G1.lean`, `G2.lean`, `G3.lean`, above `wedge` | (b): a `match` on `r`, the grade part per field | `rVectorPart` | 12 |
| `evenPart`, `oddPart` | `GradeProjection.lean` | (a) | `evenPart`, `oddPart`; `toG2_evenPart`, `toG2_oddPart` and the `toG3_` two | 2, 2 |
| `leftContraction`, `rightContraction` (`G2`, `G3`) | `Contractions.lean` | (a): the sum over the grades written out, six terms in `G2` and ten in `G3` | `toG2_leftContraction`, `toG2_rightContraction`, `toG3_leftContraction`, `toG3_rightContraction` | 5, 4 |
| `area`, `volume` | `Measures.lean` | (a), `magnitude (wedge …)` | `area`, `volume`; `toG2_area`, `toG3_area`, `toG3_volume` | 6, 2 |
| `signedArea`, `signedVolume`, `signed_absSin` | `Measures.lean`, `Cross.lean`, `TrigEquiv.lean` | (c): one field of a wedge (`.c12`, `.c123`) | `signedArea`, `signedVolume`; `toG2_signedArea`, `toG3_signedVolume` | 2, 2, — |
| `cross` | `Cross.lean` | (a), `dual (wedge a b)` | `cross`, `toG3_cross`; `Gn.Dim3.dual_outer_coords` is its coordinate formula from `dual (outer a b)` | 4 |
| `inverse`, `sandwich`, `IsRotor` | `Sandwich.lean` | (a) | `toG2_inverse`, `toG2_sandwich` and the `toG3_` two, from `Gn.inverse` and `Gn.sandwich`; `isRotor_iff_isRotor_toG2` and the `toG3` one, from `Gn.IsRotor` | 53, 24, — |
| `evenVersor`, `IsEvenVersor` | `Sandwich.lean` | (d) | `IsEven`, by `isEven_iff_isEvenVersor_toG2` and the `toG3` one; `evenVersor` is a constructor | — |
| `project` | `Projection2D.lean`, `Projection3D.lean` | (a), Hestenes' three cases by grade; for a vector it is `(b·a)*a⁻¹` (`project_of_isVector`), for two vectors `(b·a / a·a) * a` (`project_vec_eq`) | `toG2_project`, `toG3_project`, all multivectors, from `Gn.project` | 4; 36 proofs rewrite with `project_vec_eq` |
| `reject`, `project`, `project_plane` | the same two | (a), `(a∧B)*B⁻¹`, and the projection `(a·B)*B⁻¹` of a vector with `inner`; for a vector and a bivector the inner product is the grade-1 part of the product (`inner_eq_rVectorPart_one`) | `toG2_reject`, `toG3_reject`, `toG3_project` for `project`, `toG3_project_plane`, all for all multivectors | 15, 1, — |
| `reflect` | `Reflect.lean` | (a) | `toG2_reflect`, `toG3_reflect`, from `Gn.reflect` | 8, — |
| `cosine`, `absSin` | `Trig.lean` | (a) | `toG2_cosine`, `toG3_cosine`, from `Gn.cosine`; `toG2_absSin`, `toG3_absSin`, from `Gn.absSin` | 24, 9 |
| `halfwayVector`, `versorFromVectors`, `normalize`, `rotorSandwich`, `rotorFromVectors`, `normalize`, `projRotation`, `halfwayVectorNormalized`, `planeRotor`, `unitPlane`, `segmentMidpoint` | `Versor2D`, `Rotation3D`, `Rotor`, `ProjectionRotation2D`/`3D`, `HalfwayVector`, `PlaneRotation3D`, `GeometryObjects2D` | (a) | the same names, each with its `toG2_` and `toG3_` ties; none for `segmentMidpoint` | `versorFromVectors` 15, `halfwayVector` 9, the rest 5 or fewer |
| `recip1`…`recip3`, `vol3`, `comb`, `frameMap`, `invReciprocal`, `peelLast`/`Mid`/`First`, `invPeel` | `ReciprocalFrame2D.lean`, `ReciprocalFrame3D.lean` | (a) | `reciprocalVector`, `frameMap`, `invReciprocal`, `peelCoordinates`, `invPeel`, all tied; none for `comb` | not counted |
| `det3`, `crossSq` | `ReciprocalFrame3D.lean` | (d), real-number helpers | — | — |
| `involute`, `cliffordConjugate` | `GeneralInverse.lean` | (b): a sign per field | `involute`, tied by `toG2_involute` and `toG3_involute`; no Clifford conjugate | 4, 10 |
| `conjNorm`, `conjProduct`, `generalInverse` | `GeneralInverse.lean` | `conjNorm` (c), an `.s` read; the others (a) | none | 4, —, — |
| `expBivector`, `expBivector12`, `expBivectorGeneral`, `rotor`, `fullAngleRotor`, `fullAngleRotorFromTo`, `uvec`, `polar`, `rot` | `Exp.lean`, `Rotation2D.lean` | (d): built from angles and coordinates | `expBlade` for the first three (`toG2_expBlade`, `toG3_expBlade`, `toG3_expBlade_e12`); none for the rest | not counted |
| `rotPlane`, `rot90`, `rotXY`, `rotXZ`, `rotYZ`, `alignNB`, `unalignNB`, `projectNB`, `rejectNB`, `rejectNBByRotation`, `vecReject`, `xyMagnitude`, `xyCos`, `xySin`, `reduceToPlane`, `unreduceToPlane`, `rotateFromToProj`, `scaleNonUniform` | `NaturalBasis2D`, `NaturalBasis`, `CrossNaturalBasis`, `Bootstrap2D`, `VolumeChange2D` | (d): the natural-basis theme works in coordinates by design | none | not counted |
| `toE`, `toF`, `toC` | `MathlibBridge.lean` | (d) | — | — |

What the two tables say:

- Two kinds of definition are a table of a rule that `Gn` states (`mul`, `wedge` and
  `reverse` were three more until 2026-12-31): `rVectorPart`, and the two sign maps of
  `GeneralInverse.lean`. `mul` is the root: 224 theorems unfold it, and
  `toG2_mul`/`toG3_mul` already tie it to the rule.
- Two kinds are one field of a multivector: `signedArea`/`signedVolume`/`signed_absSin`
  and `conjNorm`.
- `project` is `Gn.project` with the grades filled in: the scalar part kept, a part of
  grade `r` up to the blade's (`maxGrade`) sent to `(A_r·B)*B⁻¹`, a higher one to 0 (H&S
  eqs. 2.9a to 2.9c). A proof about vectors rewrites with `project_vec_eq`
  (`project a b = (b·a / a·a) * a`, both vectors) or `project_of_isVector` (a vector and
  anything) before it does anything else, so it needs that `IsVector` hypothesis.
  Record: `tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md`.
- Everything else is either written from other operations, as Hestenes writes it, or is
  coordinates on purpose. So a change to `wedge`, and a new `inner`, reach the (a) rows
  through their definitions with no edit to those definitions.
- Every definition is tied to `Gn` or is listed with a reason in
  `tools/lean_gn_tie_exemptions.toml`. The live list, with each tie, is
  `python tools/check_lean_gn_ties.py --all`.

### Measurements: the wedge redefined in a scratch copy (2026-12-31)

All builds ran in the project's container (`make shell-exec`), on scratch copies under
`proofs/GacalcProofs/` that were deleted afterwards. Times are one run each on a machine
that another job was also using, so a difference of a few seconds means nothing.

The four shapes, on `G2.lean` alone (540 lines; its copy builds in 4 to 5 s once Mathlib
is in the page cache, and took 498 s the first time, reading 7 GB from disk):

| Shape | Builds | Proofs in `G2.lean` that break | Smallest repair |
| -- | -- | -- | -- |
| (A) `∑ r ∈ Finset.range 3, ∑ s ∈ Finset.range 3, …` | yes | 10 | `Add`, `Zero` and `AddCommMonoid G2` instances (`nsmul := nsmulRec`), placed after the four addition laws, so `wedge` moves below them; `add_def`/`zero_def` (`rfl`); `wedge_table`; then `wedge` → `wedge_table` in 10 lemma lists |
| (B) the six terms with `r + s ≤ 2` as nested `add` | yes | 10 | `rVectorPart` moved above `wedge`; `wedge_table`, proved by `simp only [wedge, rVectorPart, mul, add, smul, one, e_1, e_2, e_12]; ext <;> ring`; then the same 10 one-word edits |
| (C) `toG2 (Gn.outer (ofG2 a) (ofG2 b))` | as a second definition in a file after `GnG2G3.lean` | not measured as the definition | needs `Gn.lean` and the bridge before `G2.lean`'s products, which the present import graph forbids (`GnG2G3` imports `Trig`, which imports `G2`) |
| (D) the table stays, `wedge_eq_sum_of_grades` added | yes | 0 | none |

The 10 that break under (A) and (B) are exactly the 10 whose proof says
`simp only [wedge, …]`. With that word replaced by `wedge_table` all 10 pass with no
other change. Mathlib's `eqns` attribute (`attribute [eqns wedge_table] wedge`) was
tried as a way to leave the proofs untouched: the attribute is accepted and
`simp only [wedge]` still unfolds to the sum, so the same 10 break. A `@[simp]` on
`wedge_table` does not help either, because these proofs use `simp only`.

Shape (B) across the whole library, in a scratch copy of all 43 files:

- `rVectorPart` moved from `GradeProjection.lean` into `G2.lean` and `G3.lean`, and one
  written for `G1`; `wedge` as the unrolled sum in all three (3, 6 and 10 terms);
  `wedge_table` in all three.
- One mechanical edit: in every lemma list, the element `wedge` (or `G2.wedge`,
  `G3.wedge`) became `wedge_table`. 88 lists changed, in 24 files. In the `Gn*.lean`
  files only the qualified `G2.wedge`/`G3.wedge` were changed, since a bare `wedge`
  there is `Gn.wedge`.
- Result: all 43 files built, 0 errors, 0 warnings, with no other edit to any proof.
- Time: 69 s wall for the 43 files against 67 s for an unchanged copy; the sum of the
  per-file times was 218.5 s against 204.9 s. `G2` 4.7 s against 4.2 s, `G3` 6.2 s
  against 5.6 s.

The bridges as they were measured, in a scratch file. The ones in `GnG2G3.lean` are
chains in the shape of the last row, for all three algebras:

| Theorem | Statement | Proof | Heartbeats (`#count_heartbeats`; the limit is 200000) |
| -- | -- | -- | -- |
| `toG2_rVectorPart` | `toG2 (rVectorPart r A) = G2.rVectorPart r (toG2 A)` | cases on `r`, then `ext <;> simp` | 5630 |
| `toG2_outer` | `toG2 (outer A B) = G2.wedge (toG2 A) (toG2 B)`, all multivectors, against today's table | two `simp only`, then `ext <;> ring` | 3346 |
| `toG2_inner` | `toG2 (inner A B)` is the four-term unrolled sum over `r, s ∈ {1, 2}` | the same shape | 4682 |
| `toG2_outer9` | the same as `toG2_outer`, against a `wedge` written as all nine terms grouped as `∑` unrolls | the definition, the sum written out, `simp only [toG2_add, toG2_rVectorPart, toG2_mul]`, `rfl`; no coordinates | 279 |

The last row is the reason the shape of the definition matters to the chain task
(`tasks/reference/lean-one-step-proof-chains.md`): when the fixed-dimension definition
is the general one with the sum written out, the bridge is three rewrites.

Not built: shape (A) outside `G2.lean`.

## The key technique: leaf vs structural (the maintainer's "magnitude-squared" insight)

The proofs split into two layers, and keeping the split clean is what makes them short:

- **Leaf lemmas** connect a definition to the 8-field coordinate representation. Proved
  *once* by `ext <;> ring` (or `field_simp`): the multiplication table, the laws of the
  product (stated with each algebra in `G2.lean`/`G3.lean`; their proofs show the law of
  the real numbers each rests on), the `scalarProduct`/`wedge` bilinearity lemmas,
  `magnitudeSquared_evenVersor`, `mul_reverse_self_of_isEvenVersor`
  (`R R̃ = magnitudeSquared·1`, for every even versor, so the from-vectors versor needs
  only `isEvenVersor_versorFromVectors`), `magnitudeSquared_mul` (multiplicative). These
  are the bridge; there is nothing below them.
- **Structural layer** — everything built on the leaves — is **coordinate-free `rw`
  chains**: `inverse` (`R̃/magnitudeSquared`), `mul_inverse_self_of_isEvenVersor` with
  `isEvenVersor_versorFromVectors` (`R * R⁻¹ = 1`), `sandwich_carries_from_to`,
  `sandwich_comp`, `sandwich_add`/`_smul`, `project_eq_sub_reject`, `reject_perp` (both
  dims).

The **squared magnitude** `magnitudeSquared = ⟨A Ã⟩` (NOT the `√` magnitude — proofs
stay squared to avoid `√`) and the `scalarProduct`/`wedge` **bilinearity lemmas** are
what enable this. Concrete example: G2 `reject_perp_dot` went from a `vec`-form
`field_simp` bash to
`rw [scalarProduct_sub_left, project_vec_eq ha hb, scalarProduct_smul_left]; field_simp; ring`
— coordinate-free, for any two vectors `a`, `b`. **Write proofs structurally; let only
the leaves touch coordinates.** (Follow-up audit:
`tasks/archive/2026/09/30/lean-proofs-make-coordinate-free.md`.)

### Dot or scalar product in a statement about two vectors (2027-01-01)

`scalarProduct a b` is a real number, `(mul a b).s` (Hestenes and Sobczyk eq. 1.44);
`dot a b`, which is `inner a b`, is a multivector (eq. 1.21). For two vectors they hold
the same number (`inner_vec`). The book, the Python (`a.dot(b).scalar_part()`, 110
times, against 19 of `scalar_product(`) and Hestenes (`a · b`, eq. 1.1 to 1.8) all write
the dot product for two vectors, and so do the Lean statements.

**The rule (William Emerison Six <billsix@gmail.com>, 2027-01-01):** a statement about
two vectors is written with `dot`, in one of two forms.

- **`dot a b`**, a multivector, where the product is a multivector or is compared with
  zero: `mul a b = add (dot a b) (wedge a b)`, `dot (project a b) (reject a b) = zero`.
  It reads as the page does.
- **`(dot a b).s`**, the number read out, where the number enters arithmetic:
  `project a b = smul ((dot b a).s / (dot a a).s) a`. A sum compared with zero is
  arithmetic: `magnitude a * magnitude b + (dot a b).s ≠ 0`.

`scalarProduct a b` is for the statements that are about the scalar product: its laws
(for all multivectors), its links to `dot` and to coordinates, and a statement whose
operand is a product or a reverse, or that holds for any two multivectors
(`sandwich_preserves_scalarProduct`). A theorem named for the product it states says
`dot` in its name (`cross_perp_left_dot`, `dot_self_vec_eq_magnitudeSquared`,
`mul_eq_dot_add_wedge`), and so do its `twin:` tags and the book's citations.

**A theorem about vectors carries the `IsVector` hypotheses that `dot` needs**, one for
each vector of its statement (`rotPlane_preserves_dot`, `coord1_of_perp`, the peel's
`_eq_coordinate` theorems, `dot_eq_zero_of_cosine`).

**How a proof reaches the number.** Four links carry every such proof, in `G1`, `G2` and
`G3`, below `inner_vec`:

| Link | Statement, for two vectors |
| -- | -- |
| `dot_vec` | `dot a b = scalar (scalarProduct a b)` (`smul (scalarProduct a b) one` in `G1`) |
| `dot_s_vec` | `(dot a b).s = scalarProduct a b` |
| `dot_eq_zero_iff` | `dot a b = zero ↔ scalarProduct a b = 0` |
| `dot_ne_zero_iff` | `dot a b ≠ zero ↔ scalarProduct a b ≠ 0` |

`Gn` has `dot_vec` (`dot a b = scalarProduct a b • 1`). A proof starts by rewriting its
goal and its hypotheses with them (`rw [dot_s_vec ha hb]`,
`rw [dot_eq_zero_iff ha hb] at h`) and then runs in terms of `scalarProduct`, whose laws
(`scalarProduct_add_left`, `scalarProduct_comm`) and coordinate forms
(`scalarProduct_vec`) it uses. A proof that uses a theorem stated with `dot` rewrites
with the theorem and then with the link
(`rw [project_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha]`), or reads a fact back
(`(dot_eq_zero_iff hp hr).mp (project_perp_reject ha hb han)`).

**Each link needs both operands to be vectors**, by a hypothesis or by a theorem. Every
vector-valued operation has its theorem, so a proof calls it and does not derive the
fact inline: `isVector_project`, `isVector_reject`, `isVector_project_plane`,
`isVector_cross`, `isVector_comb`, `isVector_segmentMidpoint`,
`isVector_rotateFromToProj`, `isVector_rotorSandwich`, `isVector_rotPlane`,
`isVector_rotXY`, `isVector_rotXZ`, `isVector_recip1`, `isVector_recip2` and
`isVector_recip`, `isVector_dual` and `isVector_dual_of_isBivector`, `isVector_e_1` to
`isVector_e_3` (`G3`), `isVector_reject_of_frame` (`G2`: a frame's rejection, from the
frame's area hypothesis) and `isVector_reject_plane` (`G3`: a rejection from a plane
that is not degenerate). A new vector-valued operation gets its `isVector_` theorem
beside its definition, above the first statement that needs it.

**What still says `scalarProduct` though it is about two vectors** (2027-01-01): 14
theorems of `Gn`, where a multivector has no `.s` field and the form of "the number read
out" is undecided; `G3.scalarProduct_reject_plane_reject_line`, whose evidence is proved
in a file that imports its own; and the definitions `frameMap`, `invReciprocal`,
`peelLast`, `peelMid` and `peelFirst`, which take any multivector and are right only for
vectors. The list and the open questions:
`tasks/lean-restate-vector-theorems-with-dot.md`.

**A definition that takes every multivector states the formula that is right for every
multivector** (William Emerison Six <billsix@gmail.com>, 2027-01-01); the form for
vectors is a theorem with vector hypotheses. `cosine` is `⟨ã b⟩ / (|a| * |b|)` in `Gn`,
`G2` and `G3`, with `cosine_vec` for vectors, as `project` is Hestenes' three cases with
`project_of_isVector` and `project_vec_eq`. **A tie checks a coordinate definition
against `Gn`; it does not check `Gn`.** While `Gn.project`, `G2.project` and
`G3.project` were all `(A·B)*B⁻¹` they agreed with each other for every multivector and
differed from Python's `project` on a scalar part and on a grade above the blade's
(`tasks/review/2027/01/01/lean-g1-g2-g3-against-gn.md`, finding 1), so a new `Gn`
definition is read against the body of the Python operation and the page its docstring
cites, and a difference is tried with numbers, before anything is built on it.
`python tools/check_lean_gn_ties.py` lists each definition of the `G1`, `G2` and `G3`
namespaces that no theorem of the `Gn` files ties to `Gn` (`--all` lists every one with
its ties); a definition that needs no tie is in `tools/lean_gn_tie_exemptions.toml` with
its reason. It is a report and exits 0. Each Python operation's `Gn` definition and its
ties: `tasks/reference/lean-python-operation-map.md`; the audit of every `G1`, `G2` and
`G3` definition against this rule:
`tasks/archive/2027/01/01/lean-audit-g1-g2-g3-against-gn.md`.

The table of the 82 theorems that have `scalarProduct` in their statement, by class:
`tasks/reference/lean-scalar-product-statements.md`. The records:
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md` (the
investigation, when 177 said it),
`tasks/archive/2027/01/01/lean-dot-links-and-missing-vector-theorems.md`,
`tasks/archive/2027/01/01/lean-gn-wedge-as-a-spelling-of-outer.md` and
`tasks/archive/2027/01/01/lean-vector-hypotheses-for-scalar-product-theorems.md`.

### Coordinates only when needed: the rule in full

Prefer the **object/coordinate-free** form — a vector/multivector over its real
coefficients — in a **statement**, not just a proof: a Lean theorem takes `(a b : G3)` +
`IsVector` rather than `(a1 a2 a3 : ℝ)`, and Python works on multivectors, **unless
coordinates are genuinely needed**. Coordinates are fine where they are what's needed (a
leaf/bridge lemma, a fact inherently about components) — they are not a default. The
test is simply: *do we need the coordinates here?* If not, don't expose them.

**Geometric objects in, scalars in the body, geometric objects out** (in = the
function's parameters, out = its conclusion/return, in-the-body = the implementation). A
Lean theorem takes the **object** and a grade predicate as inputs
(`{a : G3} (ha : IsVector a)`, `{R} (hR : IsEvenVersor R)`, `{B} IsBivector`,
`{T} IsTrivector`), and its **conclusion is about objects** too; only **in the body**,
where the proof needs coordinates, does it drop to scalars —
`obtain ⟨hs, h12, …⟩ := ha; simp only [defs, those-zeros]; field_simp; ring`, computing
on the getters `a.c1`/`a.c12`. It does **NOT** take free scalars `(a1 a2 a3 : ℝ)` as
inputs and *construct* `vec a1 a2 a3` inside — that inverted "scalars in, build the
object" shape is what we are removing. So **avoid a separate scalar-taking `_coord`
leaf** (`foo_coord (reals) : P (vec reals)` bridged by
`foo {obj} := by have h := foo_coord …; rwa [← eq_vec] at h`): fold the computation into
the object theorem. **Shared computation is shared through OBJECT theorems** — a
composite (`cosine` preservation) composes the object `scalarProduct`/ `magnitude`
isometries, not a scalar leaf. A named `_coord` leaf is justified ONLY when a genuinely
fragile coordinate proof (`set`/`calc`/big `field_simp`) must be kept verbatim and is
shared by ≥2 object theorems. **Genuine scalars stay scalar** — angles (`θ`/`α`/`β`), a
rotation's `cos`/`sin`, a scalar multiple `k`, and pure-real identities
(`lagrange_2d/3d`); and the definitional `vec`-literal unfold leaves
(`magnitudeSquared_vec`, `scalarProduct_vec`, `cross_vec`, …) stay coordinate (their RHS
*is* coordinate arithmetic). **Carry only what the proof uses** — drop a grade
hypothesis or `simp` component the body never needs (some theorems are more general than
first stated — the reverse-sandwich isometries hold for ANY multivector in both grades);
**but a name being absent from the body does NOT prove it unused** (`field_simp`/`simp`
use `_ ≠ 0` hyps from context unnamed), and Lean flags only the signature kind
(`unusedVariables` warning), so decide by **delete-and-rebuild** — and read a failure: a
`ring` timeout means *this proof* needs the hypothesis (restructure it), only a
residual-goal failure means the *theorem* does. The corpus sweep is **done for the
polynomial tier** (2026-10-04); the method, final tier split, and reusable recipes live
in `tasks/reference/lean-ga-proof-architecture.md` (record:
`tasks/archive/2026/10/04/`).

**Coordinates only when needed — and this governs the STATEMENT, not just the proof.**
State a theorem over **objects** — a vector/multivector `(a b : G3)` with an `IsVector`
hypothesis — rather than over its real coefficients `(a1 a2 a3 : ℝ)`, *unless
coordinates are genuinely required*. Coordinates are fine when they are what's needed (a
leaf/bridge lemma proved by `ext <;> ring`; a fact that is inherently about components);
they are not a default. An object-level theorem is proved by dropping to its coordinate
leaf once (`eq_vec_of_isVector`), so the reader cites the object form while a single
coordinate leaf underneath carries the computation. The test: *do we need the
coordinates here?* If not, don't expose them in the statement. (Mirror of gacalc's
Python side; see `CLAUDE.md`.)

**The per-theorem judgment (A/B/C) when a theorem takes `ℝ` arguments.** Ask what each
`ℝ` arg *is*:

- **A — coordinate-free object.** The fact is structural (holds by algebra —
  bilinearity, assoc, `IsVector`). State it `{a b : G_n} (ha : IsVector a) …` and prove
  it with `rw`/property lemmas, no field access. Best. (E.g. `G3.mul_eq_dot_add_wedge`,
  the `sandwich_*` properties.)
- **B — object-in, pull-coords.** The fact is geometric but the proof needs the
  coordinate computation. Take the object + `IsVector`, then `obtain ⟨hs, …⟩ := ha` and
  `simp only [defs, those field-zeros]; ring` — the *statement* speaks objects; only the
  proof touches coordinates. (E.g. the perp/parallel `_scalarProduct` lemmas;
  `G2.dot_is_sym_part`/`wedge_is_antisym_part`.) **This is THE form: geometric objects
  in, scalars in the body, geometric objects out** (in = the theorem's parameters, out =
  its conclusion, in-the-body = the proof). The theorem takes the object and concludes
  about objects; only the body `obtain`s it to the getters and computes. Do **NOT** take
  free scalars `(a1 a2 a3 : ℝ)` and *construct* `vec a1 a2 a3` inside — that inverted
  "scalars in, build the object" shape is the thing being removed (maintainer,
  2026-10-03). So **do not mint a separate scalar-taking `_coord` leaf**
  (`foo_coord (reals) : P (vec reals)` bridged by
  `foo {obj} := by have h := foo_coord …; rwa [← eq_vec] at h`); fold the computation
  into the object theorem via `obtain`. **Share through OBJECT theorems, not scalar
  leaves** — a composite (`sandwich_preserves_cos`) composes the object
  `scalarProduct`/`magnitude` isometries directly (zero coords), which is also why the
  "sharing" that made `_coord` leaves look load-bearing dissolves once the whole chain
  is object-form. A named `_coord` leaf is justified ONLY for a genuinely fragile
  coordinate proof (`set`/`calc`/big `field_simp`) kept verbatim AND shared by ≥2 object
  theorems; otherwise inline. (`rw [eq_vec_of_isVector ha]` to reuse an existing
  vec-literal proof is a lighter alternative to `obtain`, but it re-mentions
  `vec a.c1 a.c2 a.c3`; prefer `obtain` so no object is reconstructed.) Corpus-wide
  conversion record + per-file inventory + reusable recipes:
  `tasks/archive/2026/10/04/lean-object-in-getters-out-proof-style.md` (DONE for the
  polynomial tier 2026-10-04; the sqrt/`magnitude`/degree-blowup/delicate tier keeps its
  coordinate core by decision).
- **C — genuine `ℝ`, keep.** (c1) a *pure scalar identity* with no GA object in the
  statement (`Lagrange.lean`'s `lagrange_2d`/`lagrange_3d`); or (c2) the `ℝ` is an
  irreducible scalar *parameter* — a rotation's `cos`/`sin`, a scalar multiple `k` — not
  a vector coordinate (lift only the vector args, if any; keep the scalar). A
  *coordinate-computation leaf* whose RHS is an explicit computed coordinate-vector
  (`rotXY_vec`-style `= vec (c*x−s*y) …`) also stays coordinate.

**Versor components are NOT a C-keep — they lift (B).** The `ℝ` tuple `(s c12 c13 c23)`
of a `sandwich (evenVersor s c12 c13 c23) …` theorem is the *versor's own coordinates*,
and an even versor is a geometric object, so these lift exactly like vector coordinates:
state `{R : G_n} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0)` and bridge with
`eq_evenVersor_of_isEvenVersor` (the versor twin of `eq_vec_of_isVector`).
`IsEvenVersor R` = the grade-0+2 predicate (`R.c1 = … = 0`, pseudoscalar too in G3); it
does **not** fix the magnitude — a *rotor* is a unit versor,
`IsRotor R := IsEvenVersor R ∧ magnitudeSquared R = 1` (`Sandwich.lean`, both grades),
for which `inverse_eq_reverse_of_isRotor` gives `R⁻¹ = R̃` and the headline
`sandwich_eq_reverse_sandwich_of_isRotor` gives `sandwich R v = R * v * R̃` — every
`sandwich_preserves_*` theorem applies to a rotor unchanged via
`magnitudeSquared_ne_zero_of_isRotor`, and transfers to the `R * v * R̃` form by one
`rw` (decision: the headline only, no per-theorem `_reverse` companions; William
Emerison Six <billsix@gmail.com>, 2026-10-05). Instances: `Rotation2D.isRotor_rotor`
(the half-angle 2D rotor), `Exp.isRotor_expBivector*`, `Rotor.isRotor_rotorFromVectors`.
**The rotor chain (`Rotor.lean`, 2026-10-05):** rather than re-prove the
projection-rotation story for rotors,
`rotorFromVectors a b := normalize (versorFromVectors a b)` and ONE algebraic bridge
`rotorSandwich_normalize : (R/|R|) * v * (R/|R|)~ = R * v * R⁻¹` (every `R`; the single
`√` fact is `magnitude_sq_eq_magnitudeSquared`, from
`magnitudeSquared_eq_sum_sq`/`magnitudeSquared_nonneg` — in `G2.lean`/`G3.lean` since
2026-10-05, so the whole magnitude tier can use them) transfer every versor theorem to
the reverse-sandwich form by one `rw`: `rotorSandwich_rotorFromVectors_eq_projRotation`,
`_carries_from_to`, `rotorSandwich_preserves_scalarProduct/magnitudeSquared/magnitude`.
**Lagrange** (`magnitudeSquared_versorFromVectors`:
`|versorFromVectors a b|² = 2 * |a| * |b| * (|a| * |b| + a·b)`) turns the chain's
`magnitudeSquared R ≠ 0` guard into "nonzero and not antiparallel"
(`magnitudeSquared_versorFromVectors_ne_zero`) — the identity the earlier Python-side
attempt to normalize the versor lacked. 2D coda:
`versorFromVectors (uvec α) (uvec β) = 2cos(θ/2) • rotor θ`, so
`rotorFromVectors_uvec = rotor (β − α)` for `cos(θ/2) > 0` and the from-vectors rotor
sandwich is `rot (β − α)`. **The 3D angle theorem (`PlaneRotation3D.lean`,
2026-10-05):** for a unit bivector `i` and `planeRotor θ i = cos(θ/2) − sin(θ/2) * i` (a
rotor),
`rotorSandwich_planeRotor : R * v * R̃ = reject i v + cos(θ) * project i v + sin(θ) * inner v i`
for every vector `v` — the perpendicular part fixed, the in-plane part rotated by θ with
orientation. Proven as a coordinate leaf: each vector component is a polynomial identity
modulo `cos²(θ/2) + sin²(θ/2) = 1` and `|i|² = 1`, closed by `linear_combination` with
cofactors computed offline (sympy `reduced` over gacalc's product — the harness is
recorded in the task); the other components vanish by `ring`. Corollaries:
`cosine_rotorSandwich_planeRotor` (student form, in-plane nonzero `v`) and
`rotorSandwich_planeRotor_fixes_normal`. Gotcha met on the way: inside
`namespace GacalcProofs.G3`, `cos_sq_add_sin_sq` resolves to the corpus's own angle
theorem (`Trig.lean`), not Mathlib's — write `Real.cos_sq_add_sin_sq`. **2D naming**
(same decision): `Rotation2D.rotor θ` is the half-angle sandwich object (matches
Python's `rotor_for`); the one-sided full-angle teaching operator
`cos(θ) + sin(θ) * e₁₂` is `fullAngleRotor θ` (and `fullAngleRotorFromTo`), kept because
in 2D a vector rotates by the full angle under a one-sided product and
`sandwich_rotor_eq_vec_mul_fullAngleRotor` proves the two agree. The whole
`sandwich_preserves_*` family is in object-versor form, getter-native
(`tasks/archive/2026/10/04/lean-object-in-getters-out-proof-style.md`). (This revises
the earlier note that listed "a versor component" under C.)

**Grade-structure predicates (the general pattern).** The same lift applies to any
coordinate tuple that is really a *grade-pure object's* own components. Three predicates
now exist, each with an `eq_…_of_is…` bridge (the `eq_vec_of_isVector` analog) and an
`is…_…` companion: **`IsVector`** (grade 1), **`IsEvenVersor`** (grades 0+2,
`Sandwich.lean`), **`IsBivector`** (grade 2, `G3.lean`). So a `bivector p q r` plane
argument lifts to `{B : G3} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0)` exactly
as a versor does (the `Projection3D` plane-projection cluster, Increment 16). Reach for
a new such predicate whenever a theorem's reals are a grade-pure object's coordinates.

**The grade-pure predicate set (2026-11-22).** 𝒢₂ carries `IsVector` (grade 1) and
`IsBivector` (grade 2, the pseudoscalar), each with its bridge (`eq_vec_of_isVector`
→`vec`) and recognizer (`isVector_vec`, `isBivector_I`); `G3` carries
`IsVector`/`IsBivector`/`IsTrivector`/`IsEvenVersor`/`IsRotor`, with
`IsVector.smul`/`IsVector.sub` and the bridges
`eq_vec_of_isVector`/`eq_bivector_of_isBivector`. An `IsScalar` predicate, its bridge
`eq_scalar_of_isScalar`, and the grade-of-result lemmas that used it
(`isScalar_mul_self_of_isVector`, `isBivector_wedge_of_isVector`) were once there and
were removed on 2026-11-22: nothing used them (a scalar is written with the `scalar`
constructor, `mul_vec_self` states `a a = scalar (magnitudeSquared a)` directly, and
`ProjectionRotation3D.isBivector_wedge` serves 𝒢₃). `wedge_I_eq_zero` (over `IsVector`)
is a corollary of the object-form `wedge_isVector_isBivector_eq_zero`. **Object-out
parity between the algebras:** `dot_is_sym_part` (`½(ab+ba) = scalar(a·b)`),
`wedge_is_antisym_part` (`½(ab−ba) = a∧b`) and `I_sq` (`= neg one`) conclude about
*objects* in both, and no public statement leaks raw coordinates except the deliberate
Mathlib bridges and the reals-in coordinate leaves. `IsEvenVersor`/`IsRotor`
(`Sandwich.lean`) cover the versor/rotor notions — Python has no `is_versor`/`is_rotor`
predicate (versor/rotor are generated *types*), so no bare `IsVersor` exists. There is
no grade-3 trivector in 2D. (Part 1 of the originating task — the products as functions
with their dot=sym-part / wedge=antisym-part characterizations — already existed; Part 3
— narrowing ℝ→G2 signatures — was already complete from the 2026-10-04 polynomial-tier
sweep and its 2026-10-20 follow-up, so the remaining ℝ-taking 2D theorems are genuine
scalars or coordinate leaves.)

Prefer A, then B; fall to C only for genuine scalars. The corpus-wide application is
**DONE for the polynomial tier** (2026-10-04) and recorded in
`tasks/archive/2026/10/04/lean-object-in-getters-out-proof-style.md` (which absorbed the
earlier statement-lift task). It was a cascade-aware, bottom-up incremental sweep
(converting a signature breaks its callers, so `make lean`-verify each step). **Final
outcome:** every *polynomial*-proof theorem is now object-in / getters-in-body
(Sandwich, Reflect, G3 self-products, Projection2D, Projection3D 3/4, Trig
`lagrange_property`, the pure-poly ProjectionRotation scaffold); the **coordinate core
is retained by decision** for the non-polynomial tier — sqrt/`magnitude`/ `normalize`
proofs, the divide-by-`magnitudeSquared(a∧b)` degree-blowup plane projections, the
cos/sin/angle and literal-then-instantiate exceptions, and the delicate `calc`/`set`
capstones (`projRotation_eq_sandwich`/ `_isometry`, bisector machinery, `reject_vec_eq`,
`cos_sq_add_sin_sq`, `absSin_eq_abs_signed_vec`, CrossNaturalBasis) — those public
statements are already object-in, only their private scaffold stays coordinate. Pushing
that tier (optional) is `tasks/push-delicate-coordinate-core-tier.md`.

**Nonzero guard for angle/trig theorems.** A theorem stated through `cosine` / `absSin`
(or any `/ (|a| * |b|)` quotient) carries nonzero hypotheses — `magnitude a ≠ 0`,
`magnitude b ≠ 0` (equivalently `magnitudeSquared a ≠ 0`, or `a ≠ zero`). This is what
makes the trig form **faithful**: with a nonzero denominator
`cos(θ) = 0 ⟺ scalarProduct = 0` (and `sin(θ) = 0 ⟺ wedge = 0`), so the `0/0` junk case
(Lean's `x/0 = 0`) is excluded and the cosine/sine statement is exactly as strong as the
dot/wedge primitive — not the weaker claim it would be without the guard. The
`cos(θ) = 0` proof often closes by `zero_div` without consuming the hypothesis, so the
guard is a "gate for meaning" (name it `_`-prefixed to keep the unused-variable linter
quiet); it still prevents the theorem from being applied to a zero vector. The Python
angle methods mirror this by **raising** on a zero operand (the angle is undefined),
rather than returning `0/0 → 0`.

## File organization & naming

The proofs are organized **by topic** (one concept per file: projection, rotation,
sandwich, cross, measures, grade projection, …), mirroring the Python library's
one-concept-per-file layout and the book — NOT by algebra. `G2.lean`/`G3.lean` hold only
each algebra's from-scratch core (struct, `mul`, basis, leaf lemmas); concept files
build on them and keep both dimensions together where the concept is
small/cross-dimensional (`Measures`, `Trig`, `Exp`, `GradeProjection`, `Lagrange`).

Naming rule: a dimension-specific file is suffixed `2D`/`3D`; a bare name means "both
dimensions" or a concept that exists in only one dimension (no sibling to confuse it
with). **Paired** concepts are both suffixed — `Projection2D`/`Projection3D`,
`Rotation2D`/`Rotation3D`, `ProjectionRotation2D`/`ProjectionRotation3D`,
`Predicates2D`/`Predicates3D`. Solo-dimension files stay bare (`Cross`, `Reflect`,
`NaturalBasis`, … are 3D-only; `TrigEquiv`, `Versor2D` are 2D-only). The root
`GacalcProofs.lean` imports every topic file; renaming one means updating that import
list, any sibling `import`, **and any prose pointer in these reference docs**. The
general algebra's files all start with `Gn` (`Gn`, `GnAngle`, `GnWedgeList`, `GnG2G3`,
`GnMathlibBridge`) and their declarations are in the namespace `GacalcProofs.Gn`.

**G2 `scalarProduct`/`wedge`/perpendicularity (relocated into `G2.lean`, 2026-10-28):**
`G2.scalarProduct`, `G2.wedge`, their bilinearity algebra, the split
`mul_eq_dot_add_wedge`/`mul_eq_wedge_of_perp`, and the wedge grade lemmas now live in
**`G2.lean`** alongside `mul`/`reverse`, matching `G3`/`G1` (which always defined
`scalarProduct`/`wedge` in-file). The earlier split (`scalarProduct` in `Versor2D.lean`,
`wedge` in `Projection2D.lean`) was reversed because both are pure coordinate formulas
depending only on `mul`/fields, so `G2.lean` keeps its Mathlib-only import discipline —
the move added no import. `Versor2D.lean` now holds only the versor-from-vectors
construction; `Projection2D.lean` only `project`/`reject`. The 2D sandwich-wedge
isometry lemmas sit in `Sandwich.lean` beside their G3 twins, and `G2.mul_vec_self` in
`G2.lean` beside `G3.mul_vec_self` (moved 2026-11-09). The `scalarProduct`-form
perpendicularity lemmas over `IsVector` objects still go in `Predicates2D.lean` (the 2D
twin of `Predicates3D.lean`): e.g. `dual_perp_dot` — `scalarProduct (dual v) v = 0` —
proved as the book proves it, by regrouping `v (v I⁻¹)` as `(v v) I⁻¹`. (Part of the
file-structure pass `tasks/archive/2026/10/28/study-and-reorder-lean-file-structure.md`,
now complete.)

**Within-file order of the algebra-core files (`G1`/`G2`/`G3`, normalized 2026-10-28).**
All three share one top-to-bottom shape, in the algebra teaching order
(`tasks/reference/algebra-teaching-order.md`, reordered 2026-10-29): basis blades &
grade constructors (right after the inner `namespace`) → addition and the vector-space
operations (`add`/`sub`/`neg`/`smul`) → the geometric product and the wedge
(`mul`/`wedge`, and `scalarProduct` in G2) and `reverse` → magnitude
(`magnitudeSquared`/`magnitude` + its √ facts) → the algebra laws
(`### The algebra laws`) → the scalar product (`scalarProduct`, in G1/G3), `I_inv`,
`dual` → the geometric-product multiplication table (packed as a visual table) → the
`scalarProduct` leaf lemmas → the `wedge` leaf lemmas → the coordinate-vector leaves
(`magnitudeSquared_vec`, `reverse_vec`, …) → the split `a b = a·b + a∧b` → the
grade-structure predicates with their `eq_…_of_is…` bridges → the object-form facts
(`mul_eq_dot_add_wedge`, `wedge_antisymm`, the self-products, `dot_is_sym_part`/
`wedge_is_antisym_part`) — each under a `/-! ### -/` header. Basis-first reflects the
module docstring, which introduces the basis before the product (maintainer,
2026-10-28). The ~28 concept files were audited at the same time and already conformed
(docstring → def(s) → concept-grouped lemmas), so only the core files were reordered.
The reorder was content-preserving — only relocations and `/-! -/` headers changed,
proven by an identical multiset of declaration blocks before vs. after. The reorder was
done by a one-shot block-reassembler driven by a per-file PLAN, `tools/reorder_lean.py`
(G2 was reordered by hand). Its PLANs went stale, and running it would have undone the
2026-10-29 teaching-order reorder, so it was removed
(`tasks/archive/2026/11/08/reorder-lean-tool-stale-plans.md`;
`git log --all -- tools/reorder_lean.py` recovers it). New declarations keep the order
by hand, per `CLAUDE.md` › "Dev workflow" (`make lean`) and
`tasks/reference/algebra-teaching-order.md`. Every proof file now carries `/-! -/`
navigation headers; the four that still lacked them — the top of `Rotation2D.lean`
(which already had two `## ` sections) and all of
`Rotation3D`/`StudentTrigForms`/`PlaneRotation3D` — were sectioned 2026-10-28 (header
lines only, `make lean` green).

**Naming: the geometric name is the student-facing (cosine/sine) theorem; the dot/wedge
form carries a `_scalarProduct` suffix.** Cosine is an implementation detail, so the
theorem a reader cites is named for the geometry — `dual_perp`, `cross_perp_left`,
`reject_perp`, `parallel_smul`, … (stated as `cosine … = 0` / `absSin … = 0`, in
`StudentTrigForms.lean`) — and the underlying scalar-product fact it rests on is the
`_scalarProduct` lemma (`dual_perp_dot`, `reject_perp_dot`, `cross_perp_left_dot`, …).
NOT a `_cos`/`_sin` suffix on the geometric theorem.

**Student-facing sine/cosine forms (`StudentTrigForms.lean`) rest on, never replace,
dot/wedge.** `cosine a b` is `⟨ã b⟩ / (|a| * |b|)` (Hestenes and Sobczyk eq. 1.53b),
which for two vectors is `(dot a b).s / (|a| * |b|)` (`cosine_vec`), and the division
carries a subtlety: in Lean/Mathlib `x / 0 = 0` (junk value), so for a zero vector
`cosine = 0/0 = 0` — true but meaningless (the angle is undefined). Thus
`scalarProduct a b = 0 → cos(θ) = 0` always, but `cos(θ) = 0 → scalarProduct = 0` only
for nonzero `|a|, |b|` — **`cos(θ) = 0` is logically weaker than `scalarProduct = 0`**
(same for `sin(θ) = 0` vs `wedge = 0`). So the `cos`/`sin` corollaries in
`StudentTrigForms.lean` are each proved FROM their dot/wedge lemma
(`simp only [cosine, <lemma>, zero_div]`), inheriting the primitive's full strength; the
dot/wedge form is kept as the robust underlying fact. This is also why the Python
predicates (`is_orthogonal_to` / `is_parallel_to`) keep their dot/wedge *implementation*
and only present cosine/sine in prose — reimplementing as `cos == 0` would import the
`0/0` degeneracy. (`CLAUDE.md` › "Presenting to students".)

**Grade-projection form:** G2's `rVectorPart` is written as a linear combination of the
basis blades (`add (smul a.c1 e_1) (smul a.c2 e_2)`, …, the Lean mirror of gacalc's
"build from the basis constants"); G3's stays a coordinate struct-literal — its grade-2
arm would be a noisier nested three-term `add`, and the basis form would push proof
churn into `Contractions.lean`. Per-case per the "spike decides each case" rule: basis
form only where it reads better and doesn't cost proof health.

## Leaf-node index (the coordinate bridge — reuse these, don't re-derive inline)

Every proof should reach for a *named* leaf, not a fresh `ext <;> ring`. The leaves, by
category (2D `G2` + 3D `G3` unless noted):

- **Multiplication table:** `e_1_sq`/`e_2_sq`/`e_3_sq`, `e_1_mul_e_2`/…, `e_2_mul_e_1`
  (anticommute), `e_12_mul_e_3`, `I_sq` (`I² = −1`), `reverse_reverse`.
- **Algebra laws** (folded into `G2.lean`/`G3.lean`, stated with each algebra):
  `mul_assoc`, `mul_add`/`add_mul`, `one_mul`/`mul_one`, `smul_mul`/`mul_smul`,
  `smul_smul`, `one_smul`, `vec_anticomm_perp` (**object-form in both `G2` and `G3`**:
  `{u v} (IsVector u) (IsVector v) (scalarProduct u v = 0) : mul u v = neg (mul v u)`;
  the `G2` twin was lifted from free `ℝ` coords to match `G3` on 2026-10-20, the
  lean-sweep follow-up to the 2026-10-04 tier —
  `tasks/archive/2026/10/20/lean-sweep-scalars-to-geometric-objects.md`).
- **Inner product `·`:** `scalarProduct_comm` (symmetry); **full bilinearity** —
  `scalarProduct_add`/`scalarProduct_sub`/`scalarProduct_smul` in both `_left` and
  `_right` forms; `scalarProduct_vec` (`a·b = a₁ * b₁+…`);
  `dot_self_vec_eq_magnitudeSquared` (`a·a = |a|²` — the bridge that reads a
  `scalarProduct a a` hypothesis as the `magnitudeSquared` primitive).
- **Outer product `∧`:** **full bilinearity** — `wedge_add`/`wedge_sub`/`wedge_smul` in
  both `_left` and `_right` forms; `wedge_antisymm` (`a∧b = −(b∧a)`), `wedge_self_vec`
  (`a∧a = 0`), `wedge_vec_eq_biv` (`a∧b` = the plane-bivector literal in coordinates).
- **Signs and parts:** `neg_mul`/`mul_neg`/`neg_neg`; `magnitudeSquared_add_of_perp` /
  `magnitudeSquared_sub_of_perp` (Pythagoras for two perpendicular vectors, G2 + G3);
  `isVector_project`; in 𝒢₃ `mul_wedge_self` (`a (a∧b) = |a|²*b − (a·b)*a`),
  `mul_biv_eq_inner_add_wedge` (`a B = a·B + a∧B`), `dual_mul_I`, `wedge_assoc`.
- **The split:** `mul_eq_dot_add_wedge` (`ab = a·b + a∧b`, over the `IsVector` grade-1
  predicate; 𝒢₃'s coordinate-literal twin `vec_mul_eq_dot_add_wedge` is gone, 𝒢₁ keeps
  its own, with `eq_vec_of_isVector` the bridge to a literal); the orthogonal corollary
  `mul_eq_wedge_of_perp` (`a⊥b ⟹ a*b = a∧b`; its coordinate twin `vec_mul_perp` was
  removed 2026-11-09). G2 + G3 (G2's split is `mul_eq_dot_add_wedge` in `G2.lean`).
  `IsVector` is closed under the operations used to build a rejection: `isVector_vec`,
  `IsVector.smul`, `IsVector.sub`.
- **Statement shape (2026-11-09):** `wedge_reject`, `mul_reject_eq_wedge` and
  `mul_vec_inverse_self` (`Projection3D`) and `wedge_I_eq_zero`/`reject_from_I_eq_zero`
  (`Projection2D`) take `IsVector` objects; they used to take free coordinates and build
  `vec …` inside.
- **Blade inverse (vectors):** `reverse_vec` (`reverse` fixes a vector), `mul_vec_self`
  (`a a = |a|² * 1`), and `mul_vec_inverse_self` (`a*a⁻¹ = 1` for `|a|² ≠ 0`) — the
  `B*B⁻¹ = 1` identity that turns a Hestenes `(…)*a⁻¹` proof structural. With these,
  `mul_reject_eq_wedge` (`a*(b − proj_a b) = a∧b`) and `reject_vec_eq`
  (`(b∧a)a⁻¹ = b − proj_a b`) are now structural `rw`-chains on the split, not
  `field_simp` bashes.
- **Magnitude (squared is the primitive):** `magnitudeSquared_vec` (`|a|² = a₁²+…`),
  `magnitudeSquared_wedge_vec` (`|a∧b|² = …`), `magnitudeSquared_evenVersor`,
  `mul_reverse_self_of_isEvenVersor` with `isEvenVersor_versorFromVectors`
  (`R R̃ = |R|² * 1`), `magnitudeSquared_mul` (multiplicative); `magnitude_sq_vec`
  (`|a|² = a₁²+…` via `magnitudeSquared_vec` under the `√`). There is **one** magnitude
  concept — `magnitude = √magnitudeSquared`, all grades; the old vector-only
  `mag = √(a·a)` was deleted and unified into `magnitude` (2026-09-29).
- **Sin/cos & Lagrange** (`Trig.lean`): `lagrange_property`
  (`(a·b)²+|a∧b|² = |a|² * |b|²`), `cosine`/`absSin`, `cos_sq_add_sin_sq`
  (`cos²(θ) + sin²(θ) = 1`), and `sandwich_preserves_cos` / `sandwich_preserves_sin` — a
  rotation preserves the cosine AND sine, hence the whole angle, coordinate-free (G2 +
  G3).
- **Sandwich isometry leaves** (`Sandwich.lean`, all for ANY `u`, `v` given
  `IsEvenVersor R`): the structural leaves `magnitudeSquared_eq_scalarProduct_reverse`,
  `mul_reverse_self_of_isEvenVersor`/`reverse_mul_self_of_isEvenVersor`
  (`R R̃ = R̃ * R = |R|² * 1`), `scalarProduct_reverse_conj`
  (`⟨R * X * R̃⟩₀ = |R|²⟨X⟩₀`), `scalarProduct_reverse_sandwich`
  (`(RuR̃)·(RvR̃) = |R|⁴ u·v`), `magnitudeSquared_reverse_sandwich`
  (`|RvR̃|² = |R|⁴|v|²`); the pure-`ring` `wedge_reverse_sandwich` and
  `magnitudeSquared_reverse_sandwich_wedge`; `magnitudeSquared_smul`,
  `magnitudeSquared_reverse`, `reverse_smul`; the isometries
  `sandwich_preserves_scalarProduct`, `sandwich_preserves_magnitudeSquared`,
  `magnitude_sandwich`, the outermorphism `sandwich_preserves_wedge`
  (`(RuR⁻¹)∧(RvR⁻¹) = R(u∧v)R⁻¹`, no `|R|² ≠ 0` guard: the identity holds at 0 because
  `1/0 = 0`), `sandwich_preserves_magnitudeSquared_of_wedge`; the inverse facts
  `inverse_inverse`,
  `inverse_mul_self_of_isEvenVersor`/`mul_inverse_self_of_isEvenVersor`, and the round
  trip `sandwich_inverse_sandwich` (`sandwich R⁻¹ ∘ sandwich R = id`).
- **Duals / pseudoscalar:** `I_inv`, `I_mul_I_inv`, `dual`,
  `dual_wedge_perp_left`/`_right`.

**Note:** the squared magnitude `magnitudeSquared_vec` is *the* "|a|²" primitive — "a
vector dotted with itself" is not its own leaf; route it through `magnitudeSquared` (and
phrase nondegeneracy as `magnitudeSquared (vec a) ≠ 0`).

**Note (versor-hypothesis convention, 2026-09-29; object-form update 2026-10-03):**
every sandwich lemma states its nondegeneracy as the versor's squared magnitude — "R is
invertible" — **never** the raw coordinate sum `s²+c12²+… ≠ 0`. The object form is
`magnitudeSquared R ≠ 0` (for `{R} (hR : IsEvenVersor R)`); the coordinate `_coord` leaf
states `magnitudeSquared (evenVersor …) ≠ 0`, and the coordinate sum is recovered inside
a proof only where `field_simp` needs it (`rw [magnitudeSquared_evenVersor] at hr`).
Likewise the grade-2 isometry leaves are stated on `wedge u v`, not a
bivector-coordinate literal. This is the interface half of the "carry the meaningful
quantity, not a coordinate sum" rule.

## Other techniques worth reusing

- **The even-versor bridge.** `versorFromVectors_eq_evenVersor` proves the a→b versor
  `= evenVersor …` (it is even: scalar + bivector). This lets the *general* `evenVersor`
  results (isometry `sandwich_preserves_scalarProduct`,
  `sandwich_fixes_own_bivector`/`_normal`) apply to the *actual* rotation
  `versorFromVectors a b` by instantiation — no re-proof.
- **Literal-then-instantiate, to avoid degree blow-up.** A coordinate proof about `a∧b`
  blows up (`field_simp` cross-multiplies degree-4 denominators → timeout) because
  `a∧b`'s entries are quadratic in `a,b`. Fix: prove the fact for a **literal bivector**
  `⟨0,0,0,0,p,q,r,0⟩` (free `p,q,r`, low degree), then instantiate at `a∧b`. Used in
  `project_plane_eq_project` (via `reject_eq_project_normal`, `project_eq_sub_reject`).
- **Matrix-free rotation.** "Rotates the oriented angle correctly" = *oriented
  isometry*: preserves the dot (angle magnitude) AND fixes the plane bivector
  (orientation). With "carries a→b" that pins the rotation — **no rotation matrix, no
  double angle** needed. (`Sandwich.lean`: `sandwich_preserves_scalarProduct`,
  `sandwich_fixes_own_bivector`.)
- **`field_simp` gotchas.** (1) Provide the nonzero denominator in the form `field_simp`
  normalizes to (usually `^2` sums); it matches up to `ring`-normalization but not
  always across two different denominators — **unify denominators first** (e.g.
  `scalarProduct (dual B) (dual B) = magnitudeSquared B`) to avoid a degree-8 blow-up.
  (2) `reverse` emits `-0` in negated slots; `simp` won't reduce `√(…-0…) = √(…0…)`, so
  peel with `congr 1; ring`. (3) A `G3`/`G2` algebra-law lemma name (`mul_smul`,
  `smul_smul`, `mul_one`, `one_smul`, `mul_assoc`) **clashes with Mathlib's ℝ version**
  — fully-qualify the G3/G2 one (`GacalcProofs.G3.mul_smul`) in `rw` chains.
- **Destructure, then atomize the denominator** (2026-11-07,
  `ReciprocalFrame2D/3D.lean`). Rewriting a vector in place with
  `rw [eq_vec_of_isVector ha]` leaves `a.c1`-style terms whose order `field_simp`
  reshuffles, so it can no longer match the nonzero hypothesis against the denominator.
  Instead `obtain ⟨p, q, rfl⟩ : ∃ p q, a = vec p q := ⟨_, _, eq_vec_of_isVector ha⟩`
  (fresh variables), then make the denominator an atom:
  `generalize hdd : p * t - q * r = d at hd ⊢` before `field_simp`, and `subst hdd`
  before the closing `ring`; or name it with a `def` (`det3`, `crossSq`) that
  `field_simp` cannot unfold, and `simp only [det3]` before `ring`. Give `|w|²` of a
  computed vector its own leaf (`magnitudeSquared_reject_plane_vec` = `det3²/crossSq`)
  so `field_simp` never sees a sum of squared fractions.
- **`first | ring1 | linear_combination …`, not `first | ring | …`.** `ring` that cannot
  close a goal falls back to `ring_nf` and *succeeds* with the goal open, so `first`
  never tries the next alternative; `ring1` fails properly.
- **Prove a back-substitution structurally, on a combination.** `invPeel_comb` states
  the peel on `x₁*a₁ + x₂*a₂ + x₃*a₃` and reads each `x_i` back with `scalarProduct`
  bilinearity and the rejections' orthogonality facts, instead of expanding the whole
  inverse in coordinates (12 variables). The round trips then follow by rewriting with
  `reconstruct`.

### Transfer a whole proof chain by normalize + bridge + `rw` — don't duplicate it (2026-10-05)

When a second formulation of an operation is "the first one, rescaled" (the rotor
sandwich `R * v * R̃` vs the versor sandwich `R * v * R⁻¹`; a unit-ized object vs the
raw one), do **not** re-prove the chain for the second form. Define the second object as
the normalization of the first (`rotorFromVectors := normalize ∘ versorFromVectors`),
prove ONE algebraic bridge with no hypothesis
(`rotorSandwich_normalize : (R/|R|) * v * (R/|R|)~ = R * v * R⁻¹` — six structural
rewrites, the single `√` fact `magnitude_sq_eq_magnitudeSquared`), and then every
theorem of the first chain becomes a theorem of the second by `rw [bridge, old_theorem]`
(`Rotor.lean`: `_eq_projRotation`, `_carries_from_to`, `_preserves_*`). The hypotheses
carry over unchanged; a closed form for the normalizing scalar (Lagrange:
`|versorFromVectors a b|² = 2 * |a| * |b| * (|a| * |b| + a·b)`) then turns the inherited
`magnitudeSquared R ≠ 0` guard into a geometric condition. Record:
`tasks/archive/2026/10/05/lean-rotor-from-vectors-chain.md`.

### State coordinate-level operations on the algebra struct, not on bare tuples (2026-10-05)

`Rotation2D.rot` was first defined on `ℝ × ℝ`, so every theorem that landed in 𝒢₂ read
`G2.vec (rot θ (x, y)).1 (rot θ (x, y)).2` — anonymous `.1`/`.2` the maintainer could
not read. A "from scratch, before the algebra" definition does not need a tuple:
`G2`/`G3` are coordinate structs, so define the operation on the struct's **named**
components (`v.c1`, `v.c2`) and return a `G2.vec`; the theorems then take
`{v} (hv : IsVector v)` like everything else, pair projections vanish, and the Mathlib
bridge reads the named components (`toC v := ⟨v.c1, v.c2⟩`). Record:
`tasks/archive/2026/10/05/lean-rot-on-g2-named-components.md`.

### Converting coordinate proofs to object/getter form — paths that DON'T work

Lessons from the "geometric objects in, scalars in the body, geometric objects out"
refactor (take `{a : G3} (ha : IsVector a)`, `obtain ⟨…⟩ := ha`, compute on `a.c1`,
`a.c12`, … — not scalar args + `vec`/`evenVersor` reconstruction). Three dead ends, each
with the fix that does work:

- **DON'T reference an object leaf that is defined textually below its consumer.** A
  composite's object proof `rw [leaf hR hv]` fails with *"Unknown identifier `leaf`"* if
  the object `leaf` sits lower in the file (e.g. in an end-of-namespace wrapper block).
  Lean resolution is top-down; the DAG being acyclic is not enough. **Fix:** convert
  each `_coord` leaf **in place** — rewrite its body to `obtain`-getters and rename it
  (drop `_coord`) where it already sits — and delete the end-block duplicate. Because
  the `_coord` definitions are already ordered leaf-before-composite, in-place
  conversion keeps the order correct for free; no leaf needs moving.

- **DON'T prove a divide-by-`magnitudeSquared` fact by a direct getter unfold.** For
  anything with `inverse` in it (dot/magnitudeSquared/wedge preservation under the
  *full* `sandwich R * v * R⁻¹`), the tactic
  `obtain …; simp only [magnitudeSquared, mul, reverse, <zeros>] at hr ⊢; field_simp [hr]; ring`
  leaves **`unsolved goals`**: the sandwich contributes `(magnitudeSquared R)²` in the
  denominator, the getter unfold **expands** it (`s⁴+2s²c²+c⁴`), and `field_simp` can't
  match the expansion to `hr : magnitudeSquared R ≠ 0`. The old `_coord` proofs only
  worked because `magnitudeSquared_evenVersor` keeps `magnitudeSquared R` *grouped*
  (`s²+c²`) and never expands it. **Fix (the atomic-`magnitudeSquared` leaf recipe):**
  state a leaf on the *reverse* sandwich `R * v * R̃` (no inverse) whose RHS keeps
  `magnitudeSquared R` **atomic** — e.g. `magnitudeSquared_reverse_sandwich`
  (`|R * v * R̃|² = magnitudeSquared R ² * |v|²`), `scalarProduct_reverse_sandwich`
  (`(R * u * R̃)·(R * v * R̃) = magnitudeSquared R ² * (u·v)`),
  `wedge_reverse_sandwich`. Prove the leaf without division — structurally where the
  identity has a reason (see "Structural proofs over brute `ring`"), else by
  `obtain`-getters + `ring`/`ext`. Then the composite pulls the inverse's
  `1/magnitudeSquared R` out (`mul_smul`), collects it through the bilinear op
  (`magnitudeSquared_smul`, `scalarProduct_smul_left/right`, `wedge_smul_left/right`),
  rewrites by the leaf, and `field_simp [hr]` cancels the now-**atomic**
  `magnitudeSquared R`. No "fighter" class remains — every division proof reduces this
  way.

- **For a divide-by-`scalarProduct d d` / `magnitudeSquared d` proof where `d` is a
  vector argument**, the clean denominator-nonzero hypothesis is
  `have hdd : d.c1^2 + d.c2^2 + d.c3^2 ≠ 0 := by rw [← magnitudeSquared_vec, ← eq_vec_of_isVector hd_isv]; exact hd`
  — this gives the **grouped `^2` form** `field_simp` normalizes to. Do **not** derive
  it by `simpa only [magnitudeSquared, mul, reverse, <zeros>] using hd`: that yields the
  raw `d.c1*d.c1 - 0*-0 - … ` form, which neither matches a stated `^2` goal (a `have`
  type-mismatch) nor `field_simp`'s normalized `^2` denominator (leftover `(…)⁻¹`,
  `ring` then fails). Worked: `Reflect.magnitudeSquared_reflect`.

- **DON'T assume an operation's helper lemmas live in the grade's main file.** Not
  everything about a grade sits in its main file — e.g. the 2D perpendicularity
  `_scalarProduct` lemmas live in `Predicates2D.lean`, and before the 2026-10-28
  consolidation `G2.scalarProduct`/`G2.scalarProduct_smul_left/right` lived in
  `Versor2D.lean`, so a `grep … G2.lean` falsely concluded "G2 lacks them." (That
  specific case is fixed — `scalarProduct`/`wedge` are in `G2.lean` now — but the hazard
  stands.) **Fix:** grep the whole `proofs/GacalcProofs/` tree (or `rg`), never a single
  file, before concluding a lemma is missing.

- **Two `simp`-set gotchas in `obtain`-getter proofs** (both bit the Projection3D
  bivector conversions): **(a)** when a def in the goal *constructs* a `vec` (e.g.
  `vecReject`), the proof reads back `(vec …).c12`/`.c23` etc., so **`vec` must be in
  the `simp only [...]` set** or those projections don't reduce to `0` (leftover
  `(vec …).c12` in the goal). **(b)** when the RHS is a bare object (`… = a`), `a`'s
  non-vector components (`a.s`, `a.c12`, …) appear only **after `ext`** splits the goal
  — so the grade-predicate zero-substitution must be **repeated after `ext`**:
  `ext <;> simp only [has, ha12, …] <;> field_simp [hdd] <;> ring` (a pre-`ext` `simp`
  with the zeros misses the RHS). Worked: `Projection3D.project_add_reject`.

### A law never takes a Mathlib name; a statement about grades uses the grade parts (2027-01-01)

- **A law of `G2` or `G3` named as Mathlib names one shadows Mathlib's inside the
  namespace.** A `G3.mul_zero` (`mul a zero = zero`) made every `simp [mul_zero]` in the
  files of namespace `G3` mean the new law, and `Predicates3D.lean` stopped building.
  The law is `mul_zero_right`. (`zero_mul`, `add_zero` and `zero_add` already have the
  Mathlib names in `G2` and `G3`; no proof there uses Mathlib's.)
- **Prove a statement about grades from the grade parts, not from the product table.**
  `leftContraction_of_grades` timed out as sixteen pairs of grades through `mul_table`.
  With `rVectorPart_of_ne` (a grade part has no part of another grade),
  `rVectorPart_zero`, `zero_mul` and `mul_zero_right`, all but one term of the sum over
  grades is `zero`, and no coordinate is named.
- **Two definitions with one body are merged, and then two theorems may want one name.**
  The theorem about a plane gets `_of_isBivector` (`project_perp_reject_of_isBivector`,
  `magnitudeSquared_reflect_of_isBivector`).
- **A Lean name is renamed from the declarations, not by the bare text:** `proj` is also
  the book's notation (`proj_a(x)`), and `project_onto` a Python function.

### Vacuous `simp` arguments and unused hypotheses

A getter proof's `simp only [defs, zeros]` list says nothing about what the proof relies
on: `simp` silently ignores a listed fact that never fires, and a hypothesis named
nowhere in the body may still be consumed by `field_simp`/`simp` from the local context.
The 2026-10-04 minimizer trimmed 73 vacuous components so each list now documents
exactly the components its proof touches
(`tasks/archive/2026/10/04/trim-unused-simp-components.md`). The text-search detector it
produced was deleted on 2026-11-09: Lean's `unusedVariables` lint and delete-and-rebuild
cover it. How to decide whether a hypothesis is needed — and how to read a failed
delete-and-rebuild — is the "Hypotheses" section below.

## Scalars into the algebra: the `scalar` constructor, and dot/wedge vs grade projection

Two linked conventions about how a **scalar** (`ℝ`) and a **grade** relate to a
multivector. (Decided and implemented 2026-10-28, William Emerison Six
<billsix@gmail.com> — both the `scalar` constructor and the `rVectorPart` bridging
lemmas; work record:
`tasks/archive/2026/10/28/lean-dot-wedge-grade-projection-faithfulness.md`.)

### Embed a scalar with the `scalar` constructor, not `smul k one`

`scalarProduct a b : ℝ`, `magnitudeSquared a : ℝ` and `(r : ℝ)` are genuine scalars (per
"Coordinates only when needed": genuine scalars stay scalar). To put one *into* the
algebra — needed whenever it appears in an object-valued conclusion, e.g. the
fundamental identity `a b = ⟨scalar part⟩ + a∧b` — use the grade-0 **constructor
`scalar : ℝ → Gₙ`**, as `vec` embeds a vector (the `IsScalar` predicate that was paired
with it was removed 2026-11-22, unused). Do **not** write `smul k one` ("multiply `one`
by `k` to change the type") — the maintainer's decision: a named constructor + predicate
reads as what it is, where `smul k one` reads as arithmetic.

- `scalar a` = `⟨a,0,…,0⟩`.
- **Algebra companion:** `G2.scalar_mul`/`G3.scalar_mul` (`mul (scalar k) b = smul k b`)
  — an embedded-scalar factor pulls out as a `smul` in one step (it replaces the older
  `smul k one` factor followed by `smul_mul` + `one_mul`).
- **State (2026-10-28):** G3 always had `scalar` (`{ zero with s := a }`). G2 gained
  `scalar` (named-fields, since G2 has no `zero`). All grade-0 embeddings of
  `scalarProduct`/`magnitudeSquared` in conclusions now read `scalar (…)`: `G2`/`G3`
  `mul_eq_dot_add_wedge`, `dot_is_sym_part`, `mul_vec_self` (G3 and
  `ProjectionRotation2D`), and the `hsplit`s in `Projection3D`/`NaturalBasis2D`. **G1
  was deliberately left on `smul k one`** (it has no `scalar`; it is the trivial
  algebra, and `GradeProjection`/the predicate set are G2/G3 only) — a small follow-up
  if parity is ever wanted. `eq_smul_basis` keeps its `smul g.s one` term on purpose:
  there every term is `smul coord basis` and `one` is the grade-0 *basis blade*, not a
  type-cast.

### dot/wedge/measures and `rVectorPart`: coordinate reads vs grade projection (decision: bridging lemmas)

In **Python** (`base.py`) the products ARE grade projections of the geometric product:
`inner_product = (a*b).r_vector_part(|r−s|)`,
`outer_product = (a*b).r_vector_part(r+s)`, `scalar_product = ⟨a*b⟩₀`. The rank/grade
*is* the definition. In **Lean** we mostly read a raw coordinate field instead:
`scalarProduct := (mul a b).s`, `magnitudeSquared := (mul a (reverse a)).s`,
`signedArea := (mul … ).c12`, `signedVolume := (wedge … ).c123` — even though the
grade-projection operator **`rVectorPart` already exists**
(`G1.lean`/`G2.lean`/`G3.lean`; and `eq_sum_rVectorPart`; with `evenPart`/`oddPart` and
`rVectorPart_idem` in `GradeProjection.lean`) and is already how `Contractions.lean`
defines `leftContraction`/`rightContraction`, each a sum of grade parts of products of
grade parts.

Only **1-dimensional grades** are a single coordinate, so only these reads are a
whole-grade projection: grade 0 (`.s`, everywhere) and the **top** grade (G2 grade 2 =
`.c12`, G3 grade 3 = `.c123`). A G3 `.c12` (grade 2 is 3-dimensional there) is NOT a
whole-grade read and is out of scope. Sites of the in-scope reads:
`scalarProduct`/`magnitudeSquared` (`.s`, G1/G2/G3); `Measures.signedArea` (`.c12`),
`Cross.signedVolume` (`.c123`), `MathlibBridge` det (`.c12`),
`Rotation2D.uvec_wedge`/`TrigEquiv` sine (`.c12`). Exempt: operation definitions, grade
predicates, the `eq_…_of_is…` object-reconstruction bridges,
`magnitudeSquared_eq_sum_sq`, and every G3 grade-1/grade-2 single-coordinate use.

**Decision (2026-10-28): keep the definitions as-is and add bridging lemmas** (option
(a) below) — the definitions are correct, fast to `simp`, and
`scalarProduct`/`magnitudeSquared` rightly return `ℝ`; a small set of lemmas ties them
to the grade projection to record "the grade IS the definition" and mirror Python,
disturbing no existing proof. **Added 2026-10-28:**

- `GradeProjection.G2`/`G3`
  `scalarProduct_eq_rVectorPart_zero : scalar (scalarProduct a b) = rVectorPart 0 (mul a b)`
  (object form, all multivectors — the grade-0/`scalar` bridge, so it also ties Part A's
  `scalar` constructor to the projection).
- `GradeProjection.G2`/`G3`
  `wedge_eq_rVectorPart_two {a b} (IsVector a) (IsVector b) : wedge a b = rVectorPart 2 (mul a b)`
  (vectors → the grade-2 part).

The two top-grade reads, `Measures.signedArea` and `Cross.signedVolume`, had bridges of
their own until 2026-12-17. They were removed because each only unfolded a definition,
nothing used them, and no page could teach from them; `wedge_eq_rVectorPart_two` says
the same about the wedge (record:
`tasks/archive/2026/12/17/lean-proofs-that-teach-the-book.md`).

The coordinate definitions themselves are unchanged (they stay the primary, fast forms);
these lemmas are the machine-checked record that they equal the Python-style grade
projections. `magnitudeSquared`'s own grade-0 read was left without a separate bridge
(it is `scalarProduct a a` up to `reverse`; add one only if a consumer wants it).

**Alternatives, kept here in case the decision is revisited:**

- **(a) bridging lemmas only** — chosen; near-zero risk; definitions unchanged.
- **(b) redefine the products via `rVectorPart`**
  (`scalarProduct a b := (rVectorPart 0 (mul a b)).s`, `wedge` via `rVectorPart`,
  measures likewise) so Lean structurally matches Python. Higher fidelity but every
  `simp only [scalarProduct]`/`simp only [wedge]` proof in the corpus would need its
  unfold set updated and re-verified; if taken, spell the grade-0 result with the
  `scalar` constructor at the same time.
- **(c) leave entirely as-is** — rejected: `Contractions.lean` already uses
  `rVectorPart`, so dot/wedge are the inconsistent holdouts, and the Python parity point
  stands.

## Hestenes projection / rejection (uniform, all grades)

gacalc's `project`/`reject` (base.py; Hestenes & Sobczyk p.18 eqs 2.9) are two formulas,
uniform for a vector or bivector blade `B`:

- `project_B A = (A · B) B⁻¹` — the component of `A` in `B`.
- `reject_B A = (A ∧ B) B⁻¹` — the component of `A` orthogonal to `B`.

Lean status: `project`/`reject`/`project` cover vector- and bivector-blades in 3D
(`Projection3D.lean`) and 2D (`Projection2D.lean`); `project_add_reject`
(`(A·B)B⁻¹ + (A∧B)B⁻¹ = A`) is the validating decomposition; `project_plane_eq_project`
shows the normal-based plane projection equals the Hestenes form. The blade inverse
`B⁻¹` is `Sandwich.inverse` (`B̃/(B B̃)`, works for a simple bivector:
`B · inverse B = 1`).

**Terminology (maintainer, 2026-09-29):** the `·` here is **Hestenes' inner product**
`A·B = ⟨AB⟩_{|r−s|}` (defined for all grades in *Clifford Algebra to Geometric
Calculus*, 1984) — for a vector·bivector it is the grade-1 part
(`inner_eq_rVectorPart_one`, a vector), NOT the scalar `scalarProduct` (grade 0, which
is 0 here). It is **not** the "left/right contraction," a later, slightly different
notion (Lounesto; Dorst–Fontijne–Mann); the two coincide for vector·bivector, hence are
easy to conflate. gacalc's `<`/`>` *are* genuine contractions (Taylor 2021) — a
separate, intentional part of the library.

## Magnitude (Hestenes)

- `magnitudeSquared A = ⟨A Ã⟩₀` — the **squared magnitude** `|A|²` (H&S p.13 eq 1.49,
  gacalc `magnitude_squared`; `⟨AÃ⟩ = ⟨ÃA⟩` as the scalar part is symmetric). The
  workhorse of the versor layer.
- `magnitude A = √(magnitudeSquared A)` — the magnitude, correct for **all** grades.
  This is the **single** magnitude concept: the older vector-only `mag = √(A·A)` (wrong
  sign for a bivector) was deleted and its uses folded into `magnitude` (2026-09-29).
  `magnitudeSquared`/`magnitude` live in `G2.lean`/`G3.lean` (below the algebra, above
  every consumer).

## Inventory (files in `proofs/GacalcProofs/`)

- `Lagrange.lean` — Lagrange identity 2D/3D
  (<https://en.wikipedia.org/wiki/Lagrange%27s_identity>)
  (`|a|² * |b|² = (a·b)² + |a∧b|²`).

- `G2.lean` / `G3.lean` — the algebras: the product, `wedge`, `inner` (and `dot`, the
  same operation) and `reverse`, those three each written out over the grades with a
  `_table` theorem, `scalarProduct`, basis elements, multiplication table (2D also
  `e₁ * e₁₂ = e₂`, `e₂ * e₁₂ = −e₁`), `I² = −1` (3D `I_mul_comm`: `I` commutes with
  everything), dual (2D `isVector_dual`, `magnitudeSquared_dual_of_isVector`), `I⁻¹`;
  `magnitudeSquared`/`magnitude` (+ `magnitudeSquared_vec`, and
  `magnitudeSquared_wedge_vec` in `G3`); `dot_self_vec_eq_magnitudeSquared` in both;
  `G3` also the fundamental identity `a*b = a·b + a∧b` (`mul_eq_dot_add_wedge`),
  `mul_eq_wedge_of_perp`, and the object-form `dot_is_sym_part`/`wedge_is_antisym_part`
  (dot and wedge as the two parts of the product); both have `I_sq_eq_sign` (the
  pseudoscalar sign for r = 2, 3) and `vec_anticomm_perp` (the same short proof in both:
  each product is its wedge, and the wedge is antisymmetric).

- `G1.lean` — the 1D teaching twin (`I² = +1`, commutative, every vector pair parallel).
  Its vector theorems (`vec_mul`, `wedge_vec`, `vec_mul_eq_dot_add_wedge`, `dual_vec`,
  `mul_vec_inverse_self`) are stated over `IsVector` objects, with `sub`/`neg` and the
  addition laws before the product laws, as in 𝒢₂/𝒢₃.

- Algebra laws — associativity, distributivity, identity, scalar compatibility,
  `smul_smul`, `one_smul`, ⊥-anticommutation — are stated **with each algebra** (an
  `### The algebra laws` section in `G2.lean`/`G3.lean`, and inline in `G1.lean`), not a
  separate `AlgebraLaws.lean` file.

- `Sandwich.lean` — `inverse`/`sandwich` (`magnitudeSquared`/`magnitude` moved down to
  `G2`/`G3`); the sandwich is an isometry (`sandwich_preserves_scalarProduct`, length);
  fixes its own plane bivector and normal; the versor is invertible (`R R̃ = |R|²`,
  `R * R⁻¹ = 1`); rotations compose (`sandwich_comp`); the even-versor bridge. Also the
  **reverse anti-automorphism** `reverse_mul` (`(ab)~ = b~ a~`, general) and its vector
  corollaries `reverse_of_isVector`, `reverse_mul_vec` (`(ab)~ = ba`),
  `reverse_mul3_vec` (`(abc)~ = cba`); the G2 twins
  (`reverse_mul`/`reverse_vec`/`reverse_of_isVector`/`reverse_mul_vec`) live in
  `G2.lean`. An element that commutes with `R` is fixed by the sandwich
  (`sandwich_of_commute`), which is why the fixed bivector and normal need only
  `evenVersor_mul_bivector_comm`/`evenVersor_mul_normal_comm`;
  `G2.mul_vec_inverse_self`.

- `Rotation2D.lean` (2D angle-parameterized; `rot_add`/`rot_comm` — rotations compose by
  angle addition, hence commute; `fullAngleRotor`, `vec_mul_fullAngleRotor`; the
  half-angle `rotor θ` and `sandwich_rotor`; `magnitudeSquared_uvec`/`magnitude_uvec`;
  and the bridges to the natural-basis development, `rot_eq_rotPlane` and the blend
  `rot_eq_blend`), `Rotation3D.lean` / `Versor2D.lean` (angle-free versor-from-vectors:
  bisector, `R * a = |a| * h`, `b * R = |b| * h`, proved from `(b a) a = |a|² b`
  (`vec_mul_mul_self`, `vec_mul_self_mul`), not coordinates; the carries-a→b capstone
  `R * a * R⁻¹ = (|a|/|b|) * b`).

- `Rotor.lean` — the versor chain re-done with the reverse sandwich:
  `rotorFromVectors = normalize ∘ versorFromVectors` is a rotor, the bridge
  `(R/|R|) v (R/|R|)~ = R v R⁻¹` (`rotorSandwich_normalize`) turns each versor theorem
  into a rotor theorem by one `rw`, `magnitudeSquared_versorFromVectors` is
  `Trig.lagrange_property` plus the sum-of-two-squares form
  `magnitudeSquared_versorFromVectors_eq` (the 𝒢₂ versions here; the 𝒢₃ versions live in
  `ProjectionRotation3D.lean` since 2026-12-01, where `projRotation_eq_sandwich` derives
  `|R|² ≠ 0` from the nondegenerate plane through
  `magnitude_mul_add_dot_ne_zero_of_wedge`), and a 2D coda ties the from-vectors rotor
  of two unit directions to the half-angle `rotor θ`.

- `PlaneRotation3D.lean` — gacalc's `plane_rotation`/`bivector_rotation` in a general 3D
  plane: `planeRotor θ i = cos(θ/2) − sin(θ/2) * i` is a rotor for a unit bivector `i`,
  and `rotorSandwich_planeRotor` says
  `R * v * R̃ = v⊥ + cos(θ) * v∥ + sin(θ) * (v ⌋ i)`; corollaries
  `cosine_rotorSandwich_planeRotor` and `rotorSandwich_planeRotor_fixes_normal`.
  `unitPlane a b` (`normalize (a ∧ b)`) is a unit bivector and
  `isRotor_planeRotor_unitPlane` makes `plane_rotation(a, b)` a rotor.

- `GeometryObjects2D.lean` — the high-school objects of
  `book/docs/geometry-from-vectors.rst` in 𝒢₂: the midpoint is the segment at `t = ½`
  and cuts it in halves, a triangle's sides sum to zero, the midsegment is `½*(c − b)`,
  a quadrilateral is a parallelogram iff its diagonals share a midpoint, the surveyor's
  area formula, and the perpendicular bisector as the set of points equally far from
  both ends (`equidistant_iff_perp_bisector`).

- `VolumeChange2D.lean` — the volume change of a step of the plane, shown with numbers
  by the preview `notebooks/preview-moving-a-triangle.py`: a slide keeps every side
  vector (`slide_keeps_side`), a stretch of the axes multiplies a wedge by `m₁ * m₂`
  (`wedge_scaleNonUniform`, with its own `scaleNonUniform`), an even stretch by `m * m`
  (`wedge_smul_smul`). Python twins: `tests/test_volume_change.py`.

- `Projection3D.lean` / `Projection2D.lean` — Hestenes `project`/`reject`/`project`,
  `project_add_reject`, `project_plane = project`, `project_eq_dot_mul_inverse`
  (`proj_a b = (b·a)*a⁻¹`, 3D here, 2D in `Bootstrap2D`), and the 2D cases.

- `NaturalBasis.lean` — elementary coordinate-plane rotations `rotXY`/`rotXZ` (NOT
  versors), their `preserves_scalarProduct` and inverses (`rotXY_inv`/`rotXZ_inv`),
  projection/rejection equivariance under them, the explicit `b ↦ |b| * e₁` alignment
  (`rotate_b_to_e1` + magnitude form), the product-from-projection payoff
  (`mul_eq_project_dot_add_reject_wedge`), and `projectNB`/`rejectNB` (align, keep the
  aligned `a`'s x-component — `project_onto_x_axis`, no product — rotate back) with
  `projectNB_eq_project`/`rejectNB_eq_reject` (Python `naturalbasis` proven equal to
  Hestenes), and the book's rotate / keep the rest / rotate back rejection
  `rejectNBByRotation`, proved equal to Python's `a − project_nb a b`
  (`rejectNB_eq_rotate_keep_rest`, `rejectNBByRotation_eq_keep_yz`). This is the base of
  the **bootstrap arc** (3 elementary plane rotations → project/reject/product/cross via
  reduce-to-2-D → a general rotation from project/reject; see
  `tasks/reference/reduction-to-natural-basis.md`). The uniform 3-rotation tool is in
  `CrossNaturalBasis.lean` (below).

- `CrossNaturalBasis.lean` — the uniform reduce-both-to-2-D tool: `rotYZ` (the 3rd plane
  rotation, e₂ * e₃ about `e₁`) + toolkit; `reduceToPlane` (`reduceToPlane_a_on_e1` /
  `reduceToPlane_b_in_plane` — both vectors into the e₁ * e₂ plane); equivariance of the
  cross product under all three rotations (`cross_rotXY/XZ/YZ_equivariant`,
  `cross_reduceToPlane_equivariant`); the in-frame value `cross_reduced`; and the
  **cross capstone** `cross_via_reduction` / `cross_eq_unreduce_cross_reduce` (reduce
  both → in-frame `cross_reduced` → rotate back = the canonical `cross`), with
  `cross_via_reduction_of_vectors` stating it over two vectors through `alignNB` (book
  `proof-cross.rst`). Projection and rejection equivariance under the plane rotations is
  in `NaturalBasis.lean`.

- `NaturalBasis2D.lean` — the **2D** single-rotation case (𝒢₂): one elementary plane
  rotation `rotPlane` (no versor), its linearity/`rotPlane_preserves_dot`/inverse,
  projection/rejection equivariance, the `b ↦ |b| * e₁` alignment,
  `projectNB`/`rejectNB` with `projectNB_eq_project`/`rejectNB_eq_reject`, and
  `rejectNBByRotation` (`rejectNB_eq_rotate_keep_rest`). The book's 2D projection proof
  (`proof-projection.rst`).

- `RotateFromTo2D.lean` — rotate `a`'s direction onto `b`'s by the natural basis (𝒢₂):
  `rotPlane_comp` (rotPlane composition = angle addition), its corollary `rotPlane_comm`
  (plane rotations commute — the book's "The collapse" cites it by name; angle form
  `Rotation2D.rot_comm`), `rotPlane_conj_collapse` (proved from `rotPlane_comm` and
  `rotPlane_comp`), `bprime_coords` (`alignNB a b = ((a·b)/|a|, (a∧b)/|a|)`),
  `rotateFromTo_collapse` (`unalignNB a ∘ rotPlane c s ∘ alignNB a` is `rotPlane c s`,
  for vectors, no free magnitudes), and `rotateFromTo_carries` (`a ↦ (|a|/|b|) * b`).
  The book's `proof-rotate-from-a-to-b.rst`; see
  `tasks/reference/reduction-to-natural-basis.md`.

- `ProjectionRotation3D.lean` — the arc's **step 3**, a general rotation from
  project/reject: `projRotation f t v = (project_{f∧t} v)·f̂·t̂ + reject_{f∧t} v`
  (mirrors Python `transforms.projection_rotation`; non-circular — project/reject + the
  product, no versor), with `projRotation_carries_from_to` (carries from→to) and
  `projRotation_perp` (⊥ part fixed). Its two deep properties, stated over
  `IsVector f/t/v` with only the plane hypothesis `magnitudeSquared (f∧t) ≠ 0` (the
  nonzero `f`, `t` follow: `magnitudeSquared_ne_zero_of_wedge_left/_right`):
  **isometry** `projRotation_isometry`, with scaffold
  `magnitudeSquared_add`/`magnitudeSquared_add_of_orthogonal`/`magnitudeSquared_mul_vec`/`inplane_perp_reject`/`project_perp_reject_of_isBivector`/
  `plane_pythagorean` (the last two for any plane `B`; `magnitude² = magnitudeSquared`
  squares the √'s away, the cross term dies by orthogonality); and **route-equivalence**
  `projRotation_eq_sandwich` (`projRotation f t v = sandwich (versorFromVectors f t) v`,
  route P = route V; it still takes `|R|² ≠ 0`), with `versor_mul_project_eq` (in-plane
  `R P = P R̃`), `versor_mul_reject_comm` (⊥ `R Rⱼ = Rⱼ R`),
  `normalize_mul_versor_eq_reverse`/`vec_mul_halfwayVector_eq`/`normalize_to_mul_versor_eq_halfwayVector`
  and `fhat_that_eq_reverse_mul_inverse` (`f̂ t̂ = R̃ * R⁻¹`). No `_coord` theorem is
  left; the heavy leaves substitute `f = vec a₁ a₂ a₃` in their bodies. √-free: `R`'s
  scalar `|f| * |t| * 1` is handled abstractly via `R * R⁻¹ = 1`.

- `ProjectionRotation2D.lean` — the **𝒢₂ specialization** of step 3: the same
  `projRotation` triple (`projRotation_carries_from_to` / `projRotation_isometry` /
  `projRotation_eq_sandwich`) in 2D, the degenerate base case where the `f∧t` plane is
  all of 𝒢₂, so `reject_plane_eq_zero` (`reject = 0`) collapses it to the rotor action
  `v·f̂·t̂` (`projRotation_eq_vec_mul`). Reuses `Versor2D`/`Sandwich`/`Projection2D`
  lemmas and the `G2` algebra laws; the one √ stays confined to `key_reverse_sq`. The 2D
  theorems take the plane hypothesis `magnitudeSquared (f∧t) ≠ 0`, as the 3D ones do
  (`project_onto_plane_eq_self` needs it, and Python raises for parallel vectors); the
  isometry comes from `magnitudeSquared_mul_three_vec` + unit `f̂`/`t̂`, independent of
  route-equivalence. Registered via `import` in the root `GacalcProofs.lean`.

- `Bootstrap2D.lean` — the steps of the book's Part III (`book/docs/bootstrap-*.rst`,
  the 2D bootstrap) that had no theorem:

  - `project_eq_dot_mul_inverse` (`project a b = (b·a)*a⁻¹`, projection of `b` onto `a`
    through the product, with `b·a` the number `scalarProduct b a`, for vectors `a` and
    `b`; it is the definition of `project` with `inner_vec` applied).
  - Step 3's rotation from `a` to `b` of every vector, `rotateFromToProj a b v`: `v`'s
    coordinates with `a` rotated onto `e₁` (`alignNB a v`) rebuilt along `b̂` and
    `rot90 b̂`. Its theorems:
    - `_eq_unalign_align` (it is `unalignNB b ∘ alignNB a`);
    - `_eq_vec_mul` (it is `v*(â*b̂)`, a pure `ring` identity with no magnitude
      hypotheses);
    - `_preserves_scalarProduct` (via `rotPlane_preserves_dot` twice);
    - `_smul_smul` (positive rescaling of `a`, `b` changes nothing, through
      `normalize_smul_of_pos`);
    - `_normalize` (`â ↦ b̂`).
  - The supporting lemmas `cs_unit_unalign`, `isVector_smul_of_isVector` and
    `magnitude_smul_of_nonneg`.
  - `rotPlane_fromTo_eq_vec_mul`: the `rotPlane` whose cosine and sine are
    `(a·b)/(|a|*|b|)` and `(a∧b)/(|a|*|b|)` equals `v*(â*b̂)`. This `rotPlane` is the
    book's Step 3 definition (Step 1's blend with the cosine and sine from projection).
    `rotPlane_fromTo_eq_rotateFromToProj` ties it to `rotateFromToProj`, whose theorems
    then cover it.

  All are object-in, coordinates only in the body
  (`simp only [defs, grade zeros]; ext; ring`, with `field_simp` where a magnitude
  divides). The page-by-page list is in `tasks/reference/reduction-to-natural-basis.md`
  ("The 2D bootstrap in the book").

- `Cross.lean` — the 𝒢₃ `cross a b = (a∧b) I₃⁻¹`: `cross_vec` (coordinate formula),
  `isVector_cross`, `cross_anticomm`, `cross_perp_left_dot`/`_right_scalarProduct`,
  `dual_vec` (3D vector dual = ⊥ bivector), and `dot_cross_eq_signedVolume` (scalar
  triple = signed volume = `det[a,b,c]`). The two perpendicularity facts cite
  `Projection3D`'s `dual_wedge_perp_left_dot`/`_right_scalarProduct`. The sandwich of a
  vector by an even versor stays a vector: `Sandwich.sandwich_evenVersor_vec_isVector`.

- `Contractions.lean` (𝒢₂, 𝒢₃) — Taylor's `leftContraction`/`rightContraction` of any
  two multivectors: the sum over the grades of `⟨⟨a⟩_r*⟨b⟩_s⟩_(s−r)` (`r ≤ s`) and of
  `⟨⟨a⟩_r*⟨b⟩_s⟩_(r−s)` (`s ≤ r`), written out, grade 0 included; the same sums as
  `Gn.leftContraction`/`Gn.rightContraction` (`GnOperationTies.lean`). In 𝒢₃, for a
  grade-`k` `a` and a grade-`m` `b` one term is left, `rVectorPart (m−k)`/`(k−m)` of the
  product (`leftContraction_of_grades`, `rightContraction_of_grades`), **zero when the
  subtraction would go negative** as in Python (`leftContraction_eq_zero_of_lt`,
  `rightContraction_eq_zero_of_lt`; `_same_grade` is the grade-0 part); for two vectors
  each is `dot`, and a scalar contracted with a vector shows where Taylor and Hestenes
  differ.

- `Exp.lean` — the closed-form bivector exponential (`expBivector` 2D,
  `expBivector12`/`expBivectorGeneral` 3D) is an even versor of `magnitudeSquared = 1`,
  and **the half-angle rotor is an exponential**: `rotor_eq_expBivector`
  (`rotor θ = exp(−(θ/2)*e₁₂)`), `planeRotor_eq_expBivector12`,
  `planeRotor_eq_expBivectorGeneral` (any unit bivector). The series definition and the
  scalar/pseudoscalar cases are NOT here.

- `GradeProjection.lean` — `rVectorPart`/`evenPart`/`oddPart` (𝒢₂ as a basis-blade
  combination, 𝒢₃ by components), idempotent + complete, `even_add_odd`.

- `Measures.lean` (𝒢₂ and 𝒢₃) — `area`/`volume` as magnitudes of wedges,
  `|a∧b∧c|² = signedVolume²`; 𝒢₂ has `signedArea` (over two vectors, `(a∧b).c12`),
  `signedArea_eq`, `magnitudeSquared_wedge_eq_signedArea_sq` and `area_sq_vec`.

- `Predicates2D.lean` / `Predicates3D.lean` — `dual_perp_dot` (2D);
  `perp_iff_mul_eq_wedge` (`a·b = 0 ⟺ ab = a∧b`), `wedge_parallel_smul` and its
  converse, combined as `wedge_eq_zero_iff_parallel` (3D and 2D).

- `Reflect.lean` — reflection across a vector, 𝒢₃ and 𝒢₂:
  `reflect d v = project − reject = 2 * project − v` (`reflect_eq`), the product form
  `d * v * d⁻¹` (`reflect_eq_sandwich`: the part along `d` commutes, the part across
  anticommutes), an isometry (`magnitudeSquared_reflect`: Pythagoras, one leg flipped),
  and an involution (`reflect_twice`); in 𝒢₂ also rotate, flip, rotate back
  (`reflect_eq_align_flip`); in 𝒢₃ also the plane mirror `reflect`, minus the reflection
  across the plane's normal (`reflect_eq_neg_reflect_dual`), an isometry
  (`magnitudeSquared_reflect_of_isBivector`), and `B * x * B⁻¹ = n * x * n⁻¹` for the
  normal `n = dual B` (`biv_sandwich_eq_normal_sandwich`, from `B = n * I`).

- `RightTriangle.lean` — the numbers `Trig.lean` defines as cosine and sine are the
  right triangle's (𝒢₂ and 𝒢₃): `project_eq_magnitude_mul_cos`, `absSin_eq_reject_div`,
  `area_eq_base_mul_height`, `cosine_halfwayVector`; in 𝒢₃ `volume_eq_base_mul_height`;
  in 𝒢₂ `eq_add_project_of_perp` (orthogonal coordinates). Python twins:
  `tests/test_right_triangle.py` and `notebooks/orthogonal.py`.

- `Trig.lean` — `cosine`/`absSin`, `lagrange_property` (proved from `Lagrange.lean`'s
  `lagrange_2d`/`lagrange_3d`), `cos_sq_add_sin_sq`, both preserved by the sandwich (for
  ANY `u`, `v`). `TrigEquiv.lean` — the angle-form equivalences (`cosine_uvec`,
  `signed_absSin`, `absSin_eq_abs_signed_vec`). `StudentTrigForms.lean` — the cosine-0 /
  sine-0 / `area = |a| * |b| * sin(θ)` corollaries with `_`-prefixed meaning gates (for
  a cross product or a plane normal the gate is the nondegenerate plane
  `magnitudeSquared (wedge a b) ≠ 0`, so `a ∥ b` is excluded).

- `GeneralInverse.lean` — the **general multivector inverse** of 𝒢₂ and 𝒢₃ (Hitzer &
  Sangwine 2017). The sign flips are `involute` and `cliffordConjugate`. In 𝒢₂, `A * Ā`
  is a scalar (`mul_cliffordConjugate`), so `A⁻¹ = Ā / (A * Ā)`. In 𝒢₃, `N = A * Ā` has
  only scalar and pseudoscalar parts (`conjProduct_grades`) and is central
  (`involute_conjProduct_comm`), and `N * N̂` is a scalar, so `A⁻¹ = Ā * N̂ / (N * N̂)`.
  Two-sided: `mul_generalInverse`, `generalInverse_mul`. In 𝒢₂ it agrees with `inverse`
  on vectors (`generalInverse_eq_inverse_of_isVector`). Structural proofs:
  `mul_assoc`/`smul` rewrites over four `ring` facts.

- `ReciprocalFrame2D.lean` / `ReciprocalFrame3D.lean` — the reciprocal frame (H&S p. 28
  eq 3.7: `recip1`/`recip2`(/`recip3`)) and `Frame.to_invertible_function`'s two
  inverses, n = 2 and 3, frame hypothesis `magnitudeSquared (a₁ ∧ … ∧ aₙ) ≠ 0`:
  `isVector_recip*`, `dot_recip_kronecker` (eq 3.5), `reconstruct` (eq 3.4; 3D also
  `reconstruct_dual`), the similar-triangles `coord*_of_perp` and `recip*_eq_normal_div`
  (`aⁱ = m/(m·aᵢ)`), rejection orthogonality (`dot_reject_self`, `dot_reject_second`;
  `reject_plane_perp` for a plane with no volume hypothesis,
  `reject_plane_facts`/`reject_line_facts`), the last reciprocal as the last rejection
  (`recip2_eq_reject_div` / `recip3_eq_reject_div`), and the round trips
  `invReciprocal_frameMap`, `frameMap_invReciprocal`, `invPeel_frameMap`,
  `frameMap_invPeel`, `invReciprocal_eq_invPeel`. The peel divides by `|w|²`;
  `peelLast_eq_coordinate` (and `peelMid_`, `peelFirst_`) show that is `frame.py`'s
  `(w·y)/(w·v)`, and 3D `reject_plane_eq_iterated` that the plane rejection is the
  iterated vector rejection Python computes. `Frame`'s orthogonal set (2026-12-10):
  `w₃·w₂ = 0` (`scalarProduct_reject_plane_reject_line`), the triangular coefficient
  table (`frame_coefficients_triangular`), the rebuild (`rebuild_second`,
  `rebuild_third`), the squared lengths as ratios of span volumes
  (`magnitudeSquared_reject_mul`, `magnitudeSquared_reject_line_mul`,
  `magnitudeSquared_reject_plane_mul`, `prod_magnitudeSquared_orthogonal`), the Hestenes
  closed form `c_k = Ã_{k−1}*A_k = |A_{k−1}|²*w_k` and its inverse form
  (`hestenes_second`, `hestenes_third`, `hestenes_inverse_*`), and three-vector
  independence (`vol3_eq_zero_iff_inPlane`, the first existential over two
  coefficients). 2D is coordinate throughout; 3D proves the peel structurally
  (`invPeel_comb`), with coordinates only in the `_vec` leaves and the atoms `det3` and
  `crossSq`.

- `MathlibBridge.lean` — the "equivalence to the general case" bridges:
  `G2.toE`/`G3.toE` into `EuclideanSpace`, `scalarProduct_eq_inner`, `norm_toE`,
  `scalarProduct_comm_of_inner`, `abs_dot_le_magnitude_mul` (Cauchy–Schwarz by citing
  `abs_real_inner_le_norm`); `wedge_eq_det`, `wedge_c12/c13/c23_eq_det`, `toF_cross` (=
  Mathlib `crossProduct`), `signedVolume_eq_det` (via `triple_product_eq_det`);
  `toC_rot`, `rotor_sandwich_eq_rotation` (`rot θ` and the 2D rotor sandwich =
  `Complex.orientation.rotation θ`).

- `Gn.lean` — 𝒢ₙ for every `n`: `Gn.Blade`, `Gn`, the product through `sign` (built from
  `swapSign`), the ring and algebra instances (`mul_assoc`, `one_mul`, `mul_one`),
  `e_mul_e`, the pseudoscalar `I` with `I_sq` (`I² = (−1)^(n choose 2)`), `reverse`
  (`reverse_mul`) and `involute` (`involute_mul`), `magnitudeSquared`/`magnitude`,
  `rVectorPart` (`eq_sum_rVectorPart`), `IsVector`, Hestenes' `inner` and `outer`, and
  for vectors `scalarProduct` and `wedge`: `mul_eq_dot_add_wedge`, `scalarProduct_comm`,
  `wedge_antisymm`, `dot_is_sym_part`, `wedge_is_antisym_part`, bilinearity,
  `magnitudeSquared_mul_vec`/`magnitude_mul_vec` (multiplying by a vector multiplies
  lengths), `lagrange`, `abs_scalarProduct_le` (Cauchy–Schwarz); vectors from
  coordinates (`vec`, `scalarProduct_vec`, `magnitudeSquared_vec`).

- `GnAngle.lean` — the angle from the right triangle: `Perp`,
  `perp_iff_scalarProduct_eq_zero`, `IsAngleBetween`,
  `scalarProduct_eq_magnitude_mul_cos` (`a·b = |a|*|b|*cos(θ)`),
  `magnitude_wedge_eq_magnitude_mul_sin` (`|a∧b| = |a|*|b|*sin(θ)`),
  `existsUnique_angle` (two nonzero vectors have exactly one such angle). Book page
  `book/docs/angle-in-any-dimension.rst`; twins in `tests/test_angle_any_dimension.py`
  and `notebooks/angle-in-any-dimension.py`.

- `GnWedgeList.lean` — the wedge of `k` vectors, `wedgeList`, built one vector at a time
  with `wedgeVec` (`wedgeVec_eq_outer`, `wedgeVec_swap`, `wedgeVec_twice`); base times
  height, `magnitude_wedgeList_cons`; and that the height always exists, by taking away
  the part along each vector in turn (`exists_span_add_perp`,
  `exists_height_magnitude_wedgeList`).

- `GnG2G3.lean` — 𝒢ₙ at `n = 1, 2, 3` is the hand-written algebra: `toG1`/`toG2`/`toG3`
  carry the product (`toG2_mul`), the sum, `toG2_reverse`, `toG2_magnitudeSquared`,
  `toG2_scalarProduct`, `toG2_rVectorPart`, `toG2_outer` and `toG2_inner` for all
  multivectors, and `toG2_wedge`, which is `toG2_outer` under the other name (the same
  names for `G1`, which has no `toG1_wedge`, and `G3`); `ofG1`/`ofG2`/`ofG3` are the
  inverses (`toG2_ofG2`, `ofG2_toG2`); and `Trig.lean`'s numbers are the triangle
  angle's: `cosine_toG2`, `absSin_toG2`, `cosine_toG3`, `absSin_toG3`.

- `GnOperations.lean` — the inverse, projection, rejection, reflection, sandwich and
  dual of 𝒢ₙ, each defined by the book's formula. For vectors in any dimension:
  `mul_inverse_vec`, `project_vec` (`(b·a / |a|²)*a`), `project_add_reject`,
  `reflect_vec`, and `sandwich_vec` (the sandwich by a vector is the reflection across
  it). Then the bridges (`toG2_inverse`, `toG2_project`, …) and, at `n = 2` and `n = 3`,
  the coordinate formulas: `project_coords`, `reject_coords`, `reflect_coords`,
  `dual_coords`, and `dual_outer_coords`, the cross product.

- `GnOperationTies.lean` — the ties of the operations whose coordinate forms are in
  files that `GnG2G3.lean` and `GnOperations.lean` do not import: `toG2_scalarPart`,
  `toG2_evenPart`, `toG2_oddPart`, `toG2_normalize` and their `toG1_` and `toG3_` twins,
  each for every multivector. The table of every operation and its tie:
  `tasks/reference/lean-python-operation-map.md`.

- `GnMathlibBridge.lean` — `isAngleBetween_iff_angle` (the triangle angle is Mathlib's
  `InnerProductGeometry.angle`), and `ofClifford` with `ofClifford_bijective` (`Gn n` is
  Mathlib's `CliffordAlgebra` of the quadratic form `Q`, the sum of squares).

Remaining (the umbrella is archived,
`tasks/archive/2026/10/04/investigate-lean-proofs-for-ga.md`): whether Python adopts the
general multivector inverse (`tasks/general-inverse-in-python-decision.md`). The
Lean→notebook pipeline was investigated and its method written down
(`tasks/archive/2026/11/18/investigate-lean-to-python-proof-notebooks.md`,
`tasks/reference/lean-python-notebook-workflow.md`). Landed: the general-n algebra with
the general pseudoscalar sign and the two angle formulas (2026-12-19, the `Gn*.lean`
files), the 3D rotor angle theorem (2026-10-05, `PlaneRotation3D.lean`) and the
reciprocal frame (2026-11-07, `ReciprocalFrame2D/3D.lean`), and the rest of `frame.py`
(2026-12-10, the same files).

## Coverage map (public method → Lean coverage)

Every public math method in `src/gacalc/{base,vectorcalc,measure}.py` against the
theorems in `proofs/GacalcProofs/*.lean`, read from the actual theorem statements. HAS =
a theorem states the operation's defining property; PARTIAL = only a special case or an
adjacent fact; NONE = no theorem. Counts: **31 HAS, 1 PARTIAL, 0 NONE** of 32 rows — for
vector operands in n ∈ {2, 3} unless a row says every `n`; the general-grade forms are
the PARTIAL rows. (The audit that produced this table and the seven gap tasks it filed
are archived under `tasks/archive/2026/10/01/` and `10/02/`.) The modules outside this
table are in the subsection that follows it.

| Method (`base.py` unless noted) | Coverage | Theorem(s) / file — or task |
| -- | -- | -- |
| `magnitude` / `magnitude_squared` | HAS | `magnitude`, `magnitudeSquared`, `magnitudeSquared_vec`, `magnitude_sq_vec`, `magnitudeSquared_wedge_vec`, `magnitudeSquared_mul`, `magnitude_sandwich` (G2/G3, Sandwich); = Mathlib's norm: `norm_toE` (MathlibBridge) |
| `normalize` | HAS | `normalize` (the definition, in `ProjectionRotation2D`/`ProjectionRotation3D`); unit length for any multivector: `Rotor.normalize`, `magnitudeSquared_normalize`, `isRotor_normalize` |
| `inner_product` (general graded) | HAS | `inner`, the general `⟨AB⟩_{\|r−s\|}` with the grades written out, and its coordinates `inner_table` (G1/G2/G3); two vectors: `inner_vec`; a vector and a bivector: `inner_eq_rVectorPart_one` (Projection3D.lean); every `n`: `Gn.inner` (Gn.lean), with a theorem for vectors only (`Gn.inner_vec`) and no bridge to `G2`/`G3` yet |
| `dot` | HAS | `dot`, by definition `inner` (G1/G2/G3/Gn), as Python's `dot` returns `inner_product`; the theorems are the `inner_product` row's |
| `outer_product` / `wedge` | HAS | `wedge`, `wedge_vec_eq_biv`, `wedge_antisymm`, full bilinearity, `wedge_is_antisym_part` (G2/G3); = determinant / minors: `wedge_eq_det`, `wedge_c12/c13/c23_eq_det` (MathlibBridge) |
| `scalar_product` | HAS | `scalarProduct`, the scalar part `⟨AB⟩₀`; for vectors `scalarProduct_vec`/`scalarProduct_comm` + bilinearity, `dot_is_sym_part` (object form in both G2 and G3); = Mathlib's `inner`: `scalarProduct_eq_inner`, with `scalarProduct_comm_of_inner` and Cauchy–Schwarz `abs_dot_le_magnitude_mul` by citation (MathlibBridge) |
| `left_contraction` | HAS | `leftContraction_of_grades` (one grade part of the product, for a grade-`k` and a grade-`m` operand), `leftContraction_vec_vec` (= dot), `leftContraction_scalar_vec` (grade-0 inclusion), `leftContraction_eq_zero_of_lt` (zero when `m < k`, as Python), `leftContraction_same_grade` (Contractions.lean); `Gn.toG2_leftContraction`, `Gn.toG3_leftContraction` |
| `right_contraction` | HAS | `rightContraction_of_grades`, `rightContraction_vec_vec`, `rightContraction_eq_zero_of_lt`, `rightContraction_same_grade` (Contractions.lean); `Gn.toG2_rightContraction`, `Gn.toG3_rightContraction` |
| `r_vector_part` | HAS | `rVectorPart`, `rVectorPart_idem` (GradeProjection.lean), `eq_sum_rVectorPart` (G1/G2/G3.lean) |
| `is_orthogonal_to` | HAS | `perp_iff_mul_eq_wedge` (`a·b=0 ⟺ ab=a∧b`) (Predicates3D.lean) |
| `is_parallel_to` | HAS | `wedge_eq_zero_iff_parallel` (for vectors with `a ≠ 0`: `a ∧ b = 0 ⟺ ∃ k, b = k*a`), from `wedge_parallel_smul` and its converse `parallel_of_wedge_eq_zero`, in Predicates3D.lean and Predicates2D.lean (2026-11-08); Python `is_parallel_to` uses the wedge-zero form |
| `reverse` | HAS | `reverse` (the signed sum of grade parts) and its coordinates `reverse_table` (G1/G2/G3), `reverse_reverse`, `reverse_mul` (anti-automorphism), `reverse_vec`, `reverse_of_isVector`, `reverse_mul_vec` |
| `inverse` | PARTIAL | blade/versor cases: `mul_vec_inverse_self` (G2, G3), `mul_biv_inverse_self`, `mul_triv_inverse_self`, `mul_inverse_self_of_isEvenVersor` (the from-vectors versor is even: `isEvenVersor_versorFromVectors`), `inverse_mul`; general mixed-grade 𝒢₂/𝒢₃ in `GeneralInverse.lean` (`mul_generalInverse`, `generalInverse_mul`; Python does not implement it) |
| `dual` | HAS | G2 `dual_vec`, `isVector_dual`, `magnitudeSquared_dual_of_isVector`, `dual_perp_dot` (Predicates2D); G3 `dual`, `dual_vec` (Cross.lean), `dual_wedge_perp_left`/`_right` (cosine forms in StudentTrigForms), `dual_wedge_perp_left_dot`/`_right_scalarProduct` (Projection3D) |
| `even_part` | HAS | `evenPart`, `even_add_odd` (GradeProjection.lean) |
| `odd_part` | HAS | `oddPart`, `even_add_odd` (GradeProjection.lean) |
| `cosine` | HAS | `cosine`, `project_eq_magnitude_mul_cos` (the adjacent leg), `cosine_halfwayVector` (RightTriangle.lean), `cos_sq_add_sin_sq`, `sandwich_preserves_cos`, `cosine_uvec` (TrigEquiv); every `n`: the cosine of the right-triangle angle, `scalarProduct_eq_magnitude_mul_cos` (GnAngle), equal to `cosine` at n = 2, 3 (`cosine_toG2`, `cosine_toG3`, GnG2G3) |
| `abs_sin` | HAS | `absSin`, `absSin_eq_reject_div` (opposite over hypotenuse, RightTriangle.lean), `absSin_eq_abs_signed_vec`, `signed_absSin`(`_uvec`) (TrigEquiv), `sandwich_preserves_sin`; every `n`: `magnitude_wedge_eq_magnitude_mul_sin` (GnAngle), equal to `absSin` at n = 2, 3 (`absSin_toG2`, `absSin_toG3`, GnG2G3) |
| `project` / `projected_onto` | HAS | `project`, `project_add_reject`, `project_plane_eq_project` (Projection2D/Projection3D) |
| `reject` / `rejected_away_from` | HAS | `reject`, `reject_perp`, `reject_vec_eq`, `project_add_reject`, `project_perp_reject`, `magnitudeSquared_eq_project_add_reject` (Pythagoras; G2 in NaturalBasis2D, G3 in Projection3D) |
| `reflect` / `reflected_across` | HAS | `reflect` (= proj − reject), `reflect_eq`, `reflect_eq_sandwich` (`d * v * d⁻¹`), `magnitudeSquared_reflect` (isometry), `reflect_twice`, in 𝒢₂ and 𝒢₃; 𝒢₂ `reflect_eq_align_flip` (rotate, flip, rotate back); the plane: `biv_sandwich_eq_normal_sandwich`, `reflect`, `reflect_eq_neg_reflect_dual`, `magnitudeSquared_reflect_of_isBivector` (Reflect.lean) |
| `versor_from_vectors` | HAS | `versorFromVectors`, `isEvenVersor_versorFromVectors` (then the general even-versor lemmas `mul_reverse_self_of_isEvenVersor`/`mul_inverse_self_of_isEvenVersor`), `sandwich_carries_from_to`, `halfwayVector` (Rotation3D/Sandwich); `magnitudeSquared_versorFromVectors` (Lagrange closed form), `rotorFromVectors` = its normalization, `isRotor_rotorFromVectors`, `rotorSandwich_rotorFromVectors(_eq_projRotation/_carries_from_to)`, 2D `rotorFromVectors_uvec = rotor (β−α)` (Rotor.lean) |
| `halfway_vector`, `halfway_vector_normalized` (`halfway_to`, `halfway_to_normalized`) | HAS | `halfwayVector` (Versor2D/Rotation3D), `cosine_halfwayVector` (RightTriangle); at length 1 `halfwayVectorNormalized`, `magnitude_halfwayVectorNormalized`, `cosine_halfwayVectorNormalized`, `halfwayVectorNormalized_eq_normalize_add` (HalfwayVector.lean, 𝒢₂ and 𝒢₃) |
| `bivector_from_vectors` | HAS | the raw wedge `a∧b`: `wedge`, `wedge_vec_eq_biv` |
| `sandwich` | HAS | `sandwich`, `sandwich_preserves_scalarProduct`/`_magnitudeSquared`/`_wedge`/`_cos`/`_sin` (any `u`, `v`), `sandwich_comp`, `sandwich_inverse_sandwich` (Sandwich); the 2D rotor sandwich = `Orientation.rotation`: `rotor_sandwich_eq_rotation` (MathlibBridge); `IsRotor` (unit versor): `inverse_eq_reverse_of_isRotor`, `sandwich_eq_reverse_sandwich_of_isRotor` (`R * v * R⁻¹ = R * v * R̃`), `Rotation2D.sandwich_rotor_eq_rot`; the reverse sandwich as an operation: `Rotor.rotorSandwich`, bridge `rotorSandwich_normalize` (`(R/\|R\|) v (R/\|R\|)~ = R * v * R⁻¹`), `rotorSandwich_preserves_scalarProduct/magnitudeSquared/magnitude` |
| `exp` | HAS | `expBivector`/`expBivectorGeneral` (= `cos\|B\|+sin\|B\| * B̂`), `magnitudeSquared_expBivectorGeneral` = 1, `isRotor_expBivector*` (`IsRotor`), and the half-angle rotor as an exponential: `rotor_eq_expBivector`, `planeRotor_eq_expBivectorGeneral` (Exp.lean) |
| `vectorcalc.cross` | HAS | `cross`, `cross_vec`, `isVector_cross`, `cross_anticomm`, `cross_perp_left_dot`/`_right_scalarProduct` (Cross), `cross_perp_left`/`_right` (StudentTrigForms); = Mathlib's `crossProduct`: `toF_cross` (MathlibBridge) |
| `measure.area` | HAS | `G3.area` (= `magnitude (a∧b)`), `area_eq_base_mul_height` (G2 + G3, RightTriangle.lean), `magnitudeSquared_wedge_vec`, `lagrange_property`; 2D `G2.area`, `area_sq_vec` (= `signedArea²`) (Measures.lean, Trig.lean) |
| `measure.volume` | HAS | `volume_sq_vec` (= `signedVolume²`) (Measures.lean), `volume_eq_base_mul_height` (RightTriangle.lean) |
| `measure.signed_area` | HAS | `G2.signedArea` (= `(a∧b).c12`), `signedArea_eq` (= a₁ * b₂−a₂ * b₁), `magnitudeSquared_wedge_eq_signedArea_sq` (Measures.lean) |
| `measure.signed_volume` | HAS | `dot_cross_eq_signedVolume` (Cross); = `Matrix.det`: `signedVolume_eq_det` (MathlibBridge) |
| `measure.content` (general `n`) | HAS | `wedgeList`, base times height `magnitude_wedgeList_cons`, and the height always exists, `exists_height_magnitude_wedgeList` (GnWedgeList), which is `content_by_rejection`'s recursion; k=2,3 are also the proven `area`/`volume` |

No open task owns the two PARTIAL rows: the general graded `inner_product` is defined
for every `n` (`Gn.inner`) and has theorems for vectors only. The general mixed-grade
`inverse` is proven for 𝒢₂/𝒢₃ in Lean only (`GeneralInverse.lean`, 2026-11-18).
Everything else in the table is proven; the from-rotation derivations and the Mathlib
bridges are recorded in the archived step tasks under `tasks/archive/2026/10/04/`.

### The modules outside the original audit — `naturalbasis`, `functions`, `transforms`, `g1`

The table above covers `base`/`vectorcalc`/`measure`. Six further modules were brought
into scope on 2026-10-04
(`tasks/archive/2026/10/04/lean-coverage-extend-transforms-frame-gn.md`); the 3D rotor
angle theorem landed 2026-10-05 (`PlaneRotation3D.lean`), the frames on 2026-11-07 and
2026-12-10 (`ReciprocalFrame2D/3D.lean`), and the general-n algebra behind `gn` on
2026-12-19 (the `Gn*.lean` files).

| Python | Status | Lean |
| -- | -- | -- |
| `naturalbasis.project_nb` | HAS | `projectNB` (= Python's align → keep the x-component → rotate back, same `(cos, sin)` formulas), **`projectNB_eq_project`** (`= project b a` for any nonzero vector `b`, the `e₃` axis included), via `project_onto_x_axis` + `alignNB_self` + `rotXY_inv`/`rotXZ_inv` + equivariance (NaturalBasis.lean) |
| `naturalbasis.reject_nb` | HAS | `rejectNB`, `rejectNB_eq_vecReject`, `rejectNB_eq_reject` (= Hestenes `reject b a` for vectors), and the book's definition `rejectNBByRotation` with `rejectNB_eq_rotate_keep_rest` (NaturalBasis, NaturalBasis2D) |
| `naturalbasis.in_plane` (the elementary plane rotations of the 3D construction) | HAS | `rotXY`/`rotXZ`/`rotYZ` and `rotPlane` (2D) — identical formulas; `*_preserves_scalarProduct`, `*_inv` |
| `functions.compose` / `inverse` / `identity` | plumbing — no theorem | the one GA fact they carry for versors: `sandwich_inverse_sandwich` (`sandwich R⁻¹ ∘ sandwich R = id`, both grades), on `inverse_inverse` and `inverse_mul_self_of_isEvenVersor` (Sandwich.lean) |
| `transforms.projection_rotation` | HAS | `projRotation_*`, `projRotation_eq_sandwich` (ProjectionRotation2D/3D) |
| `transforms.versor_rotation` (forward / `backward`) | HAS | `sandwich_*`; backward = `sandwich_inverse_sandwich` |
| `transforms.bivector_rotation` / `plane_rotation` (half-angle rotor by θ in a general 3D plane) | HAS | `PlaneRotation3D.planeRotor θ i`, `isRotor_planeRotor`, **`rotorSandwich_planeRotor`** (`R * v * R̃ = v⊥ + cos(θ) * v∥ + sin(θ) * (v ⌋ i)` for a unit bivector `i`, any vector `v`), `cosine_rotorSandwich_planeRotor` (in-plane `v`: angle θ), `rotorSandwich_planeRotor_fixes_normal`; 2D case `Rotation2D.sandwich_rotor`; the plane of two vectors `unitPlane a b` and `isRotor_planeRotor_unitPlane`; `planeRotor_eq_expBivectorGeneral` (the rotor is `exp(−(θ/2)*i)`); unit-ness also `Exp.magnitudeSquared_expBivectorGeneral` |
| `transforms.bivector_rotation(θ).at(t)`, `functions.at` | plumbing — no theorem | the rotor factory's interpolation law rebuilds the rotor with `t·θ`; composites interpolate component-wise |
| `transforms.translate`, `uniform_scale`, `scale_non_uniform`, `to_matrix`, `MatrixTemplate`, `to_matrix_template` | plumbing — no theorem | affine/matrix bookkeeping; `scale_non_uniform` rests on `project` onto `e_i` (covered) |
| `g1.py` (𝒢₁) | HAS | `G1.lean`: `mul`/`wedge` (oracle-transcribed), `I_sq` (= **+1**), `I_sq_eq_sign`, `mul_comm`, `mul_assoc`, the addition laws, `vec_mul` (pure scalar), `wedge_vec` (= 0: all 1D vectors parallel), `scalarProduct_vec`, `magnitudeSquared_vec`, `magnitude_vec` (the absolute value of the coordinate), `dual_vec` (a scalar), `mul_vec_inverse_self` |
| `frame.reciprocal_frame`, `all_wedged_except_the_kth`, `kronecker_delta`, `Frame.reciprocal_vectors` | HAS | `recip*` (eq 3.7), `isVector_recip*`, `dot_recip_kronecker` (eq 3.5), `reconstruct` (ReciprocalFrame2D/3D) |
| `Frame.to_invertible_function` (both `inverse_method`s) | HAS | `invReciprocal_frameMap`, `frameMap_invReciprocal`, `invPeel_frameMap`, `frameMap_invPeel`, `invReciprocal_eq_invPeel`; the peel's step: `recip*_eq_reject_div`, `invPeel_comb` (ReciprocalFrame2D/3D) |
| `make_orthogonal_frame`, `Frame.orthogonal_vectors` | HAS | n = 2, 3: pairwise orthogonality (`G2.dot_reject_self`; `G3.reject_line_facts`, `reject_plane_facts`, `scalarProduct_reject_plane_reject_line`), the iterated rejection equal to the plane rejection (`reject_plane_eq_iterated`) (ReciprocalFrame2D/3D) |
| `make_orthogonal_frame_hestenes`, `make_orthogonal_frame_hestenes_inverse` | HAS | n = 2, 3: `hestenes_second`, `hestenes_third` (`c_k` is `w_k` times the squared size of `A_{k-1}`), `hestenes_inverse_second`, `hestenes_inverse_third` (with `inverse` for `reverse` it is `w_k` exactly) (ReciprocalFrame2D/3D) |
| `Frame.coefficients`, `iter(frame)` | HAS | n = 2, 3: `frame_coefficients_triangular`, `rebuild_second`, `rebuild_third`; the squared lengths `magnitudeSquared_reject_mul`, `magnitudeSquared_reject_line_mul`, `magnitudeSquared_reject_plane_mul`, `prod_magnitudeSquared_orthogonal`; the peel's `(w·y)/(w·v)` coordinates `peel*_eq_coordinate` (ReciprocalFrame2D/3D) |
| `are_linearly_independent`, `is_frame` | HAS | two vectors: `wedge_eq_zero_iff_parallel` (Predicates2D/3D); three in 𝒢₃, for a nondegenerate plane: `vol3_eq_zero_iff_inPlane` (ReciprocalFrame3D) |
| `prefix_blades` | plumbing — no theorem | the prefix wedges `a₁`, `a₁ ∧ a₂`, `vol3` appear inside the theorems above |
| `gn.py` | PARTIAL | the algebra itself, for every `n`: the product, `e` (`basis_vector` and every blade), `I` with `I_sq` (`unit_pseudoscalar(n)` and its square), `reverse`, `rVectorPart` (Gn.lean), equal to `G1`/`G2`/`G3` at n = 1, 2, 3 (GnG2G3). `dual(n)` is `Gn.dual`. No theorem: `bases(n)`; `symbolic_multivector` is plumbing |

### Which rotation development backs which book page and Python function

The proofs hold six developments of rotation, written at different times; each one backs
a different part of the book and a different Python function. Read this before changing
any of them (checked against the book's citations and the Lean files on 2026-11-22).

| Development (Lean) | Main theorems | Book pages that cite it | Python it backs |
| -- | -- | -- | -- |
| **Angle rotation** `rot θ`, the one-sided full-angle rotor `fullAngleRotor`, the half-angle `rotor θ` (`Rotation2D.lean`) | `rot_add`, `rot_comm`, `rot_eq_blend`, `vec_mul_fullAngleRotor`, `sandwich_rotor`, `sandwich_rotor_eq_rot`, `rotor_mul`; `rotor_eq_expBivector` (`Exp.lean`) | `proof-rotate.rst` (the blend `eq-rotate-formula`), `geometric-product.rst` (the full-angle rotor), `bootstrap-rotation.rst` (`rot_add`) | `g2.Vector.rotate(θ)`, `g2.rotate_90_degrees()`, `plane_rotation(e_1, e_2)(θ)`, `exp` |
| **Plane rotation from `(cos, sin)`** `rotPlane c s` (`NaturalBasis2D.lean`; 𝒢₃ `rotXY`/`rotXZ`/`rotYZ` in `NaturalBasis.lean`, `CrossNaturalBasis.lean`) | `rotPlane_vec_eq_blend`, `rotPlane_preserves_dot`, `rotPlane_comp`/`_comm`/`_conj_collapse` and `rotateFromTo_collapse`/`_carries` (`RotateFromTo2D.lean`); `projectNB_eq_project`, `rejectNB_eq_rotate_keep_rest` | `proof-rotate-from-a-to-b.rst`, `bootstrap-rotation-from-projection.rst`, `proof-projection.rst`, `proof-cross.rst` | `naturalbasis.rotation_from_to`, `in_plane`, `project_nb`, `reject_nb` |
| **Rotation from projection, step by step** `rotateFromToProj` (`Bootstrap2D.lean`) | `rotateFromToProj_eq_vec_mul`, `_eq_unalign_align`, `_preserves_scalarProduct`, `_normalize`, `rotPlane_fromTo_eq_vec_mul` | `bootstrap-rotation-from-projection.rst`, `bootstrap-rotation-from-product.rst`, `rotation-from-vectors.rst` | `naturalbasis.rotation_from_to` |
| **Projection rotation** `projRotation f t v` (`ProjectionRotation2D.lean`, `ProjectionRotation3D.lean`) | `projRotation_carries_from_to`, `projRotation_isometry`, `projRotation_eq_sandwich`; 2D `projRotation_eq_vec_mul` | `rotation-from-vectors.rst`, `bootstrap-rotation-from-product.rst` | `transforms.projection_rotation` |
| **Versor and rotor from vectors** `versorFromVectors`, `rotorFromVectors`, `sandwich` (`Versor2D.lean`, `Rotation3D.lean`, `Sandwich.lean`, `Rotor.lean`) | `versor_mul_from_eq_halfwayVector`, `sandwich_carries_from_to`, `magnitudeSquared_versorFromVectors`, `isRotor_rotorFromVectors`, `rotorSandwich_rotorFromVectors_carries_from_to`; 2D `rotorFromVectors_uvec` | `rotation-from-vectors.rst`, `bootstrap-rotation-from-product.rst`; `rotate.rst` names only `versor_rotation` | `MultiVectorBase.versor_from_vectors`, `rotor_from_vectors`, `transforms.versor_rotation` |
| **The halfway vector** `halfwayVector` (`Versor2D.lean`, `Rotation3D.lean`), at length 1 `halfwayVectorNormalized` (`HalfwayVector.lean`) | `cosine_halfwayVector`, `magnitude_halfwayVectorNormalized`, `cosine_halfwayVectorNormalized`, `halfwayVectorNormalized_eq_normalize_add` (the shader's `normalize(L + V)`) | `rotation-from-vectors.rst`, `bootstrap-rotation-from-product.rst` (the unnormalized `h` only) | `MultiVectorBase.halfway_vector`, `halfway_vector_normalized`, `halfway_to`, `halfway_to_normalized` |
| **Half-angle plane rotor** `planeRotor θ i` (`PlaneRotation3D.lean`) | `isRotor_planeRotor`, `rotorSandwich_planeRotor` (`R * v * R̃ = v⊥ + cos(θ) * v∥ + sin(θ) * (v ⌋ i)`), `unitPlane`, `isRotor_planeRotor_unitPlane`; `planeRotor_eq_expBivectorGeneral` | no page cites it by name (`geometric-product.rst` mentions `plane_rotation`) | `transforms.plane_rotation`, `transforms.bivector_rotation` |

The bridges that make them one rotation, each stated and proved:

- angle ↔ `(cos, sin)`: `Rotation2D.rot_eq_rotPlane`
  (`rot θ v = rotPlane (cos θ) (sin θ) v`);
- `rotPlane` from coordinates ↔ from projection:
  `Bootstrap2D.rotPlane_fromTo_eq_rotateFromToProj`, and `RotateFromTo2D.bprime_coords`
  (the aligned `b` has coordinates `(a·b)/|a|`, `(a∧b)/|a|`);
- projection route ↔ versor route: `ProjectionRotation3D.projRotation_eq_sandwich` (2D:
  `ProjectionRotation2D.projRotation_eq_sandwich`), and
  `Rotor.rotorSandwich_rotorFromVectors_eq_projRotation`;
- one-sided ↔ sandwich in 2D: `Rotation2D.sandwich_rotor_eq_vec_mul_fullAngleRotor`;
- half-angle rotor ↔ exponential: `Exp.rotor_eq_expBivector`,
  `planeRotor_eq_expBivector12`, `planeRotor_eq_expBivectorGeneral`; the from-vectors
  rotor of two unit directions ↔ `rotor (β − α)`: `Rotor.rotorFromVectors_uvec`;
- the plane rotor's plane: `PlaneRotation3D.unitPlane a b = normalize (a ∧ b)`.

Not bridged: the general 3D plane rotor `planeRotor θ (unitPlane a b)` and
`projRotation a b` are different rotations (the first turns by the angle `θ` given, the
second by the angle from `a` to `b`); they coincide when `θ` is that angle, which no
theorem states.

## Hypotheses: what each kind is for, and how to decide

A theorem's hypotheses are the preconditions its conclusion is claimed under. Three
kinds appear here:

| Kind | Example | Says | If dropped |
| -- | -- | -- | -- |
| grade predicate | `(ha : IsVector a)` | the other getters of `a` are `0` | the claim is for every multivector — true for some identities (the reverse-sandwich scalings), false for others (`a ∧ a = 0`) |
| nonzero guard | `(hr : magnitudeSquared R ≠ 0)` | "we may divide by this" | Lean's `x / 0 = 0` turns the statement into a junk-value claim; `field_simp` needs the guard to cancel |
| meaning gate | `(_ha0 : magnitude a ≠ 0)` (`StudentTrigForms`) | the cosine is meaningful | nothing breaks; the theorem would then assert a vacuous `cos(θ) = 0` about the zero vector. The `_` prefix marks it deliberately unused |

**"Needed" means two things.** (1) Needed for the *statement* to be true — a
mathematical question; without it the hypothesis only weakens the theorem (fewer callers
can use it). (2) Needed for *this proof script* to close — a tactic question: the
getter-style proofs feed the zero components to `ring` to shrink the polynomial, so a
proof can fail without a hypothesis the theorem does not need. **A failed
delete-and-rebuild proves only (2).** Read the failure: a `ring`/heartbeat timeout says
"restructure the proof" (prove the small algebraic reason and chain it, see the next
section); a residual goal with a counterexample shape says "the theorem needs it". The
worked example of mistaking (2) for (1), 2026-10-04: the 𝒢₃
`scalarProduct_reverse_sandwich`/ `magnitudeSquared_reverse_sandwich` were recorded as
"genuinely using the vector components — a real grade asymmetry". They do not: the
identity is `R u (R̃ * R) v R̃ = |R|² * R(uv)R̃` plus the cyclic scalar part,
grade-free; the minimizer's own log showed those drops were never built
(`skip … could not edit cleanly`), and a direct rebuild without them was green. Both
grades now take only `IsEvenVersor R`, proved structurally (next section). Lesson:
classify the failure, and never trust a recollection of a failed build over the log.

**Lean does tell you about kind (1), partly.** The `unusedVariables` linter warns
`Variable name `hu` is not explicitly referenced` on a signature hypothesis the proof
never names — read the build warnings. Two quirks: a hypothesis used only through
`simp`/`field_simp`'s context search is *not* flagged (it is used, silently), and a
hypothesis rewritten in place (`rw [...] at hn`) and then used IS flagged, because the
rewrite shadows the original binder (the four `hn` warnings in
`ProjectionRotation3D.lean` are this — real hypotheses, not vacuous). `simp only [...]`
ignores a listed fact that never fires, so a long `simp` list says nothing about what
the proof relies on (see "Vacuous `simp` arguments" above).

Decision procedure, in order: (a) does the identity hold without it (think, or check the
leaf it rests on — if the leaf is general, the composite is); (b) drop it and rebuild;
(c) on failure, classify the failure before concluding; (d) when dropping, follow the
cascade — a leaf going general makes every composite's grade hypothesis vacuous (here:
`sandwich_preserves_scalarProduct/_magnitudeSquared/_wedge/_magnitudeSquared_of_wedge`,
`magnitude_sandwich`, `sandwich_preserves_cos/_sin`), and names like `_of_vec` that
encoded the dropped hypothesis must change with it.

## Structural proofs over brute `ring`

The polynomial tier proves a leaf by unfolding everything and calling `ring`. That is
fine for a genuine coordinate fact (`magnitudeSquared_vec`, the multiplication table),
but for an identity that *has a reason* it hides the reason and can hit the heartbeat
budget on 8-component inputs. The reverse-sandwich leaves now show the alternative; the
pattern reuses four small lemmas per algebra (in `Sandwich.lean`):

- `magnitudeSquared_eq_scalarProduct_reverse (a) : magnitudeSquared a = scalarProduct a (reverse a) := rfl`
  — a **definitional bridge** stated as a `rfl` lemma, so `rw` can move between the two
  spellings of the same thing. Prefer this to re-unfolding.
- `mul_reverse_self_of_isEvenVersor` / `reverse_mul_self_of_isEvenVersor` :
  `R R̃ = R̃ * R = |R|² * 1` — the one coordinate fact (`ext <;> ring` on an even `R`; a
  3D bivector squares to a scalar).
- `scalarProduct_reverse_conj (hR) (X) : scalarProduct (mul R X) (reverse R) = magnitudeSquared R * X.s`
  — **the scalar part is cyclic** (`scalarProduct_comm` is `⟨AB⟩₀ = ⟨BA⟩₀` for arbitrary
  `A`, `B`), then `R̃ * R` collapses.
- `scalarProduct_reverse_sandwich` then is: `simp only [mul_assoc]` to right-associate,
  one `rw [← mul_assoc (reverse R) R]` to group `R̃ * R`, collapse it, pull the scalar
  out with `smul_mul`/`one_mul`/`mul_smul`, and finish with `scalarProduct_reverse_conj`
  on `X = u v`. `magnitudeSquared_reverse_sandwich` is the same leaf at `u = v, v = ṽ`
  after `reverse_mul` (anti-automorphism) and `reverse_reverse`.

Mechanics worth knowing: `simp only [scalarProduct]` unfolds a `def` so a later `rw [h]`
can see the product underneath; `simp only [smul]` reduces `(smul k X).s` to `k * X.s`
by projection; `rw` closes a goal that becomes syntactically `a = a`. Ordering matters —
a lemma must be defined above its first use in the file (the 𝒢₃ `reverse_mul` had to
move up). Mathlib's `ring` prints an info-level "Try this: ring_nf" when `ring1` fails
but `ring_nf` closes the goal (`CrossNaturalBasis.cross_reduced`): not an error.

## Build discipline for the corpus

- `make lean` depends on `image`. On the host that is a no-op when the image is current;
  **inside a nested sandbox it re-runs the whole `podman build` of the full image** (the
  host image is reused only as a base, not as build cache). Run the gate's own line
  against the existing image instead:
  `podman run --cgroups=disabled --rm -v $PWD:/gacalc:Z --entrypoint /bin/bash localhost/gacalc /gacalc/proofs/check.sh`
  (full incremental gate ≈ 2–5 min; `Sandwich` alone ≈ 70 s).
- `lake` reads each source when it reaches that module, so editing a file while a build
  runs is racy. Always finish with one full gate on the final tree; the oleans make it
  cheap.
- `proofs/lakefile.toml` sets `autoImplicit = false`: with the default `true`, a typo'd
  identifier in a *statement* becomes a silently bound variable and the theorem may
  still prove — a proof corpus wants the error.
- The completeness gate in `check.sh` has two parts.
  - A quick `sorry`/`admit` grep over the sources.
  - The axioms gate, `proofs/scripts/CheckAxioms.lean`. It runs `collectAxioms` on every
    `GacalcProofs.*` declaration and allows only
    `propext`/`Classical.choice`/`Quot.sound`, so `sorryAx`, a user `axiom` and
    `native_decide` all fail it. A probe module with an `axiom` and a `sorry` was
    confirmed to fail it, on 2026-11-08.
- Reviewing the corpus: three parallel read-only passes (commit-by-commit statement
  audit, Python→Lean coverage with `tools/derive_lean_algebra.py` parity re-derivation,
  goals/status from the docs) plus a build experiment for any "needed" claim worked
  well; record: `tasks/review/2026/10/04/lean-proof-corpus-review.md`.
- The latest read of the whole corpus against the book and the Python is
  `tasks/review/2026/11/22/lean-proofs-fit-review.md` (three readers, one per third of
  the files; nothing compiled). Its findings were worked through
  `tasks/archive/2026/11/23/lean-proofs-fit-cleanup.md`, whose last phase rewrote the
  Inventory and Coverage map below from the files (2026-11-22; the name check
  `python tools/check_lean_arch_doc_names.py`, a report, found no stale declaration name
  in them; re-run it after any rename or deletion in `proofs/`).
- `python tools/lean_usage.py`, a report, counts where each theorem is mentioned (other
  Lean text, the book, notebooks, tests) and lists those mentioned nowhere else.

## Program decisions

The Lean effort's standing decisions, so a reader does not need the archived umbrella
(`tasks/archive/2026/10/04/investigate-lean-proofs-for-ga.md`):

0. **The test for keeping a theorem** (William Emerison Six <billsix@gmail.com>,
   2026-12-17; `tasks/archive/2026/12/17/lean-proofs-that-teach-the-book.md`). A theorem
   stays if any one of these holds: it teaches something a page, notebook or docstring
   says or could say; it covers the behavior of a gacalc method (the coverage map
   above); it checks that the mathematics is right; a theorem that stays uses it. Only a
   theorem that fails all four is dropped. A trivial proof is not a reason to drop one:
   `GacalcProofs.G2.expBivector_eq_fullAngleRotor` is `rfl`, and it states a fact the
   exponential notebook teaches.
1. **Purpose:** a private, machine-checked oracle for the *mathematics* behind the
   derivations — not student material, and not a verification of the Python (that is a
   separate, unstarted undertaking).
2. **Lagrange identity** in the squared form `‖a‖²‖b‖² = (a·b)² + ‖a∧b‖²`.
3. **Location and gate:** `proofs/`, `make lean` = `proofs/check.sh`
   (`lake build --wfail` + a `sorry`/`admit` completeness gate); CI runs it on `v*` tags
   only.
4. **From scratch, with an equivalence bridge.** Every result is proved on the
   coordinate structs `G1`/`G2`/`G3` (basis blades as genuine elements), never by citing
   Mathlib's general theorem as the proof; Mathlib is the ambient library and is mapped
   in only in `MathlibBridge.lean` (and `GnMathlibBridge.lean` for the general algebra),
   which shows the from-scratch objects ARE the standard ones — dot ↦ `inner` on
   `EuclideanSpace` (so symmetry and Cauchy–Schwarz apply), wedge ↦ determinant / minors
   / `crossProduct` / `det` for the signed volume, rotation ↦ `Orientation.rotation` on
   ℂ. "Derived from rotation" for dot/wedge is discharged by `Rotation2D.uvec_mul_uvec`
   \+ `uvec_scalarProduct`/`uvec_wedge`.
5. **Pseudoscalar statement** `Iᵣ² = (−1)^(r(r−1)/2)` only, proved for n = 1, 2, 3
   against each algebra's own `I²`, and for every `n` as `Gn.I_sq`.
6. **Rotor vs versor:** gacalc rotates with the scale-invariant inverse sandwich
   `R * v * R⁻¹` of an un-normalized even *versor*; "rotor" is reserved for the unit
   case (`rename-rotor-to-versor`, 2026-09-28).
