# Push the delicate coordinate-core tier to object/getter form (optional)

**Status:** in progress — 2026-11-25: the 𝒢₃ Sandwich and Projection3D bridges converted
(see "Work record (2026-11-25)"); the degree-blowup tier remains. Earlier: 2D tier +
carries-from-to capstones getter-native (2026-10-05); the clean Cross equivariance
leaves + `Projection3D.reject_vec_eq` converted (2026-10-22, see "Work record
(2026-10-22)"); the ProjectionRotation3D degree-blowup scaffold + the delicate
Sandwich/Projection3D `_coord` remain on their bridges. Updated 2026-10-22, William
Emerison Six <billsix@gmail.com>.

**Priority:** 8 (optional; the valuable polynomial tier is already done)

**Difficulty:** 8 (sqrt/`magnitude` algebra + delicate `calc`/`set` capstones)

**DECISION 2026-10-22 (William Emerison Six <billsix@gmail.com>): GO — implement.**
Convert the remaining 3D coordinate leaves (ProjectionRotation3D / Sandwich /
Projection3D / Cross — the `magnitudeSquared(f∧t)` degree-blowup tier) to getter-native
and verify `make lean` green. Needs nothing further from the maintainer.

## Work record (2026-10-22) — clean leaves converted; the degree-blowup tier left on its bridges

Proportionate progress on this optional P8/D8 task: the self-contained **polynomial**
leaves were converted object-native (and their `_coord` deleted), `[lean] OK` green. The
genuinely degree-blowup / delicate-`calc` tier is left on its `_coord` bridges — the
fallback this task sanctions ("keeping an `eq_vec`-reconstruction fallback for any that
still resist").

**Converted (object-native, `_coord` deleted):**

- `CrossNaturalBasis.lean` — `cross_rotXY_equivariant` / `cross_rotXZ_equivariant` /
  `cross_rotYZ_equivariant` now take `{a b : G3}` + `IsVector` and prove by
  `rw [eq_vec_of_isVector …]`
  - the same `ext`/`linear_combination` body; the three `_coord` leaves **and** their
    three object-wrapper duplicates are gone. (These are the engine behind the task-4
    cross capstone.)
- `Projection3D.lean` — `reject_vec_eq` folds its structural `_coord` body in via
  `rw [eq_vec_of_isVector]`; `reject_vec_eq_coord` (the G3 one) deleted. (The 2D
  `reject_vec_eq_coord` in `NaturalBasis2D.lean` is a different lemma, untouched.)

**Left on `_coord` bridges (the degree-blowup / delicate tier — resume here):**

- `ProjectionRotation3D.lean` — all 18 `_coord`: the divide-by-`magnitudeSquared(f∧t)`
  plane-projection scaffold (`maxHeartbeats`-cranked `field_simp`), the √/bisector
  lemmas, and the `calc`/`set` capstones (`projRotation_eq_sandwich_coord`,
  `projRotation_isometry_coord`). This is the blow-up tier the `_coord` form exists to
  dodge; converting it needs the atomic-`magnitudeSquared`-leaf recipe throughout, not a
  mechanical `rw [eq_vec]`.
- `Sandwich.lean` — the 5 G3 `_coord` (`versorFromVectors_mul_reverse/inverse_coord`,
  `sandwich_fixes_own_bivector/normal_coord`, `sandwich_comp_coord`); delicate
  `calc`/`set`.
- `Projection3D.lean` — `project_add_reject_coord`, `reject_eq_proj_normal_coord`,
  `project_eq_sub_reject_coord`. Their OBJECT forms are already native; these `_coord`
  survive only to feed `proj_plane_eq_project_onto` and ProjectionRotation3D's `_coord`.
  Removing them needs an `IsBivector (wedge a b)` helper (none exists yet) and
  converting those two consumers first.

**Checked 2026-12-01** (while re-reading every open task against the tree; the first
count, nine, was wrong, because its pattern also matched names such as
`peelLast_eq_coordinate`): two `_coord` declarations remain in `proofs/GacalcProofs/`:
`reject_vec_eq_coord` (`NaturalBasis2D.lean`) and `absSin_eq_abs_signed_vec_coord`
(`TrigEquiv.lean`). The `ProjectionRotation3D` ones that the work records below list as
remaining no longer exist; what that file still computes in coordinates is in
`tasks/archive/2026/12/01/lean-proofs-fit-cleanup-leftovers.md`, item 1.

## BLUF

The object-in-getters sweep converted every **polynomial**-proof theorem to "objects in,
getters in the body" and deliberately **retained the coordinate core** for the
non-polynomial tier. This task is the optional push to make that remaining tier
getter-native too. It is **not required** — those theorems' **public statements are
already object-in**; only their *private* coordinate scaffold stays coordinate. Expect
higher risk and lower marginal value. "Done" = the targets below are getter-native (no
scalar `_coord` scaffold feeding them), `make lean` green.

## Context

Read first: `tasks/reference/lean-ga-proof-architecture.md` ("Coordinates only when
needed", the recipes) and `CLAUDE.md` › "Coordinates only when needed". The work records
below say what was converted and what is left; "Left on `_coord` bridges" in the
2026-10-22 record is where to resume. Gate: `make lean`.

## Why it was deferred (the obstruction)

These proofs are **not polynomial**, so `obtain`-getters + `ring` doesn't close them:

- **sqrt / `magnitude` / `normalize`.** `magnitude a = √(magnitudeSquared a)`,
  `normalize a = (1/|a|)·a`, and G2 `versorFromVectors` is built from them. `ring` can't
  reason about `√`; these need `Real.sq_sqrt` and nonnegativity side-conditions. There
  is currently **no object `magnitudeSquared_nonneg` and no object `magnitude_sq`**
  (only the coordinate `magnitude_sq_vec`); `Normalize.lean` already has the object
  `magnitudeSquared_normalize`/`magnitude_normalize` as the model — that's the
  prerequisite (see below).
- **divide-by-`magnitudeSquared(a∧b)` (degree blowup).** The plane-projection family
  (`reject`/`project_onto` onto `wedge a b`) divides by `magnitudeSquared(a∧b)`, which
  is **quadratic** in `a,b`; `field_simp` on it cross-multiplies to degree-8 and times
  out. The `_coord` form exists precisely to prove these on a **literal bivector**
  (`bivector p q r`, degree 1) and instantiate — the deliberate blowup-avoidance.
- **delicate `calc`/`set` capstones.** `projRotation_eq_sandwich`/`_isometry`,
  `key_reverse_sq`, the bisector lemmas, `sandwich_carries_from_to`, `sandwich_fixes_*`,
  `sandwich_comp` — assembled from the sqrt/magnitude scaffold via `calc`/`set`/`rw`
  chains.

## Work record (2026-10-05)

**Prerequisite cleared** by the rotor work: `magnitudeSquared_eq_sum_sq`,
`magnitudeSquared_nonneg`, `magnitude_sq_eq_magnitudeSquared`,
`magnitude_ne_zero_of_magnitudeSquared_ne_zero` (object, any multivector) — first in
`Rotor.lean`, then moved down into `G2.lean`/`G3.lean` (right after `magnitude`) so
every module can use them; `R⁻¹ = R̃` for rotors is
`Sandwich.inverse_eq_reverse_of_isRotor`.

**Converted to getter-native (no `_coord` scaffold left), gate `[lean] OK`:**

- `ProjectionRotation2D.lean`, the whole file: `mul_vec_self`, `reject_plane_eq_zero`,
  `projRotation_eq_vec_mul`, `projRotation_carries_from_to`,
  `magnitudeSquared_mul_three_vec`, `projRotation_isometry`,
  `versorFromVectors_mul_vec_eq`, `key_reverse_sq` (the `√` identity: object `hK2` from
  `magnitude_sq_eq_magnitudeSquared` + `magnitudeSquared_eq_sum_sq`, then the same
  `set`/`linear_combination` leaf), `fhat_that_eq_reverse_mul_inverse`,
  `projRotation_eq_sandwich`. Eight `_coord` lemmas and the two local magnitude helpers
  deleted.
- `Sandwich.lean`: `versorFromVectors_mul_reverse` (𝒢₂, direct) and
  `sandwich_carries_from_to` (𝒢₂ and 𝒢₃) — the same structural script (`R a = |a|·h`,
  `b R = |b|·h`, `R R̃ = |R|²·1`, `field_simp`) on object hypotheses; three `_coord`
  lemmas deleted (the 𝒢₃ `versorFromVectors_mul_reverse_coord` / `_mul_inverse_coord`
  stay: `ProjectionRotation3D` still consumes them).
- `Trig.lean`: `cos_sq_add_sin_sq` (both grades) from `lagrange_property` +
  `magnitudeSquared_nonneg` directly; `lagrange_property_coord` deleted (both grades).
  `Measures.magnitudeSquared_wedge_eq_lagrange` likewise.
- `RotateComponents.sandwich_ahat` direct from the object carries; `sandwich_ahat_coord`
  deleted. Lesson: the sqrt tier was never hard once the four object `√` lemmas existed
  — each conversion was the coordinate script with `isVector_vec` replaced by the object
  hypothesis and `magnitude_sq_of_magnitudeSquared_coord` by
  `magnitude_sq_eq_magnitudeSquared`. The "degree blow-up" tier (division by
  `magnitudeSquared (f ∧ t)`) was not touched.

**Remaining (the open part of this task):** the `ProjectionRotation3D` scaffold
(`projRotation_*_coord`, `key_reverse_sq_coord`,
`fhat_that_eq_reverse_mul_inverse_coord`, `normalize_*_coord`,
`vec_mul_halfwayVector_eq_coord`, the plane-projection `_coord`s — these divide by
`magnitudeSquared (f ∧ t)`, the blow-up tier); `Sandwich`
`sandwich_fixes_own_bivector/normal_coord`, `sandwich_comp_coord`, the 𝒢₃
`versorFromVectors_mul_reverse/inverse_coord`; `Projection3D` `reject_vec_eq_coord`,
`project_add_reject_coord`, `reject_eq_proj_normal_coord`,
`project_eq_sub_reject_coord`; `CrossNaturalBasis` `cross_rot*_equivariant_coord`;
`RotateComponents` `rotation_fixes_normal_coord`; `TrigEquiv`
`absSin_eq_abs_signed_vec_coord`; `Versor2D`/`Rotation3D` bisector `_coord`s; the `G3`
`vec`-literal leaves kept by Decision 1. Regenerate the live list with the command
below.

## Prerequisite (done — see the work record)

Add an **object `magnitude`/`normalize` lemma layer** so the sqrt tier has getter-native
tools: `magnitudeSquared_nonneg {a} : 0 ≤ magnitudeSquared a` (or per-grade),
`magnitude_sq {a} (ha : IsVector a) : magnitude a ^ 2 = magnitudeSquared a` as an object
lemma (shaped like the existing `Normalize.magnitude_normalize`), `R⁻¹ = R̃` for unit
versors (a one-liner on `mul_reverse_self_of_isEvenVersor`; see
`tasks/archive/2026/10/05/lean-unit-versors-rotors-sandwich-with-reverse.md` Q3), etc.
Without these the conversions below just re-derive sqrt facts inline each time.

## Targets (apply the recipes from the reference doc once the prereq exists)

`cos_sq_add_sin_sq` (Trig), `absSin_eq_abs_signed_vec` (TrigEquiv), `reject_vec_eq`
(Projection3D — structural Hestenes split), CrossNaturalBasis's cos/sin-parameterized
equivariance (if desired), and the two `ProjectionRotation2D/3D` files' scaffold +
capstones (`key_reverse_sq`, `fhat_that_eq_reverse_mul_inverse`,
`magnitude_sq_of_magnitudeSquared`, `normalize_*`, the bisector lemmas,
`projRotation_eq_sandwich`/`_isometry`). Plus the Sandwich delicate capstones still on
their bridge (`sandwich_carries_from_to` G2+G3, `sandwich_fixes_own_bivector`/`_normal`,
`sandwich_comp`).

The retained coordinate `_coord` leaves feeding these can only be deleted once their
capstones are converted — do it bottom-up, `make lean`-green each step, keeping an
`eq_vec`-reconstruction fallback for any that still resist.

## Current retained `_coord` scaffold (as of the 2026-10-04 sweep)

The sweep confirmed **no `_coord` is orphaned** — each still feeds a retained
coordinate-core proof. Regenerate the live list (and spot any that a future conversion
orphans) from the repo root with:

```sh
cd proofs && for n in $(grep -rhoE '^(theorem|lemma|def) [A-Za-z0-9_]*_coord' --include='*.lean' GacalcProofs/ \
  | sed -E 's/^(theorem|lemma|def) //' | sort -u); do
  echo "=== $n ==="; grep -rnE "\b$n\b" --include='*.lean' GacalcProofs/ | grep -vE ":[0-9]+:(theorem|lemma|def) $n"
done
```

The retained set at archive time, by cluster: **Sandwich**
`versorFromVectors_mul_reverse_coord` (G2+G3), `sandwich_carries_from_to_coord` (G2+G3),
`versorFromVectors_mul_inverse_coord`, `sandwich_fixes_own_bivector_coord`,
`sandwich_fixes_own_normal_coord`, `sandwich_comp_coord`; **G3** `wedge_self_vec_coord`,
`dot_self_vec_eq_magnitudeSquared_coord`, `mul_vec_self_coord` (feed Projection\*,
NaturalBasis, ProjectionRotation\*); **Projection3D** `reject_vec_eq_coord`,
`project_add_reject_coord`, `reject_eq_proj_normal_coord`,
`project_eq_sub_reject_coord`; **Trig** `lagrange_property_coord` (G2+G3, feeds
`cos_sq_add_sin_sq`); **CrossNaturalBasis** `cross_rot{XY,XZ,YZ}_equivariant_coord`;
**Rotation3D/Versor2D** `versor_mul_from_eq_halfwayVector_coord`,
`from_mul_versor_eq_halfwayVector_coord`; **RotateComponents** `sandwich_ahat_coord`,
`rotation_fixes_normal_coord`; **TrigEquiv** `absSin_eq_abs_signed_vec_coord`; and the
whole **ProjectionRotation2D/3D** scaffold (`key_reverse_sq_coord`,
`fhat_that_eq_reverse_mul_inverse_coord`, `magnitude_sq_of_magnitudeSquared_coord`,
`projRotation_*_coord`, `normalize_*_coord`, `vec_mul_halfwayVector_eq_coord`, the
plane-projection `_coord`, etc.) plus the form-D `vec`-literal bridges kept by Decision
1\.

## See also

- `tasks/archive/2026/10/04/lean-object-in-getters-out-proof-style.md` — the completed
  sweep, per-file record, and the decision to retain this tier.
- `tasks/reference/lean-ga-proof-architecture.md` — the getter-native norm, the
  atomic-`magnitudeSquared`-leaf recipe, the clean-`^2`-denominator derivation, and the
  "paths that don't work" dead-ends.
- `tasks/archive/2026/10/05/lean-unit-versors-rotors-sandwich-with-reverse.md` — the
  unit-versor `R⁻¹ = R̃` layer (overlaps the prerequisite).

## Also in this sweep's scope (added 2026-11-09)

`tasks/archive/2026/11/09/lean-teaching-order-and-scalars-in.md` restated five "scalars
in" theorems over `IsVector`. One remains, needing a judgment about its object form
(`Sandwich.sandwich_fixes_orthogonal` and `Sandwich.sandwich_plane_invariant`, unused,
were removed on 2026-12-26; `sandwich_fixes_own_normal` states the first for any plane).
The other scalar-argument theorems the 2026-12-26 review listed (§7.1: the rest of
`Sandwich.lean`, `Exp.lean`'s `expBivectorGeneral` family, `Rotation2D.lean`,
`PlaneRotation3D.lean`) were not restated and belong here too:

- `Sandwich.magnitudeSquared_mul (s1 p1 q1 t1 s2 p2 q2 t2 : ℝ)`. It takes two versors'
  components. The architecture doc says these lift to `IsEvenVersor`.

## Work record (2026-11-25) — the Sandwich and Projection3D bridges converted

Decision (William Emerison Six <billsix@gmail.com>, 2026-11-25): start now, restating
the 2026-10-22 GO.

**Converted (object form is now the only form; `lake build --wfail` and the axioms gate
green):**

- `Sandwich.lean` (𝒢₃): `magnitudeSquared_mul`, `inverse_mul` and `sandwich_comp` take
  `IsEvenVersor` objects; `sandwich_comp_coord` and the scalar-argument forms are
  deleted. `inverse_mul` and `sandwich_comp` also lost their `≠ 0` guards (see
  `tasks/archive/2026/11/25/lean-proofs-remove-extras.md`).
- `Projection3D.lean`: `project_add_reject_coord`, `reject_eq_proj_normal_coord` and
  `project_eq_sub_reject_coord` are deleted. `proj_plane_eq_project_onto` now assembles
  the object lemmas (`reject_eq_proj_normal`, `project_eq_sub_reject`) with
  `isBivector_wedge`, and `ProjectionRotation3D.projRotation_eq_sandwich`'s `hsplit` is
  `project_add_reject` directly.
- `exists_vec` and `isBivector_wedge` moved from `ProjectionRotation3D.lean` to
  `G3.lean` (next to `eq_vec_of_isVector` and `eq_bivector_of_isBivector`), so the
  earlier files can use them.

**What remains (checked against the tree, 2026-12-26).** Two `_coord` declarations:
`reject_vec_eq_coord` (`proofs/GacalcProofs/NaturalBasis2D.lean`) and
`absSin_eq_abs_signed_vec_coord` (`TrigEquiv.lean`). The other bridges this record once
listed here (the `ProjectionRotation3D` scaffold, the 𝒢₃ versor `_coord`s, the
`CrossNaturalBasis` equivariance `_coord`s, the bisector `_coord`s) no longer exist;
what `ProjectionRotation3D.lean` still computes in coordinates is in
`tasks/archive/2026/12/01/lean-proofs-fit-cleanup-leftovers.md`, item 1. Its slow proofs
were dealt with in
`tasks/archive/2026/12/01/lean-speed-up-projection-rotation-3d-proofs.md`. To list the
leaves again: `git grep -n -E "^(theorem|lemma) [A-Za-z0-9_'.]*_coord\b" -- proofs`.
