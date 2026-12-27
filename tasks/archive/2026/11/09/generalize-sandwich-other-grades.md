# Generalize the derived sandwich to other grades (Versor·Bivector → Bivector, …)

**Created:** 2026-06-07 · **Completed:** 2026-10-22 (archived 2026-11-09, William
Emerison Six <billsix@gmail.com>, per `tasks/review/2026/11/08/repo-review.md` §9.1)

The reflections and the 𝒢₂/𝒢₃ bivector/trivector/versor operand tests were done on
2026-10-22, and the 𝒢₄/𝒢₅ half needs no specialized code: since 2026-10-23, 𝒢₄/𝒢₅
`Versor.sandwich` is the inherited, generically tested `MultiVectorBase.sandwich`. The
two optional leftovers (𝒢₄/𝒢₅ operand tests, and a reflection docstring for
`Vector.sandwich`) moved to
`tasks/archive/2026/11/14/sandwich-followups-g4-g5-and-reflection-doc.md`. The record
below is as it stood on 2026-10-22, plus the 2026-10-23 unblocking.

## Work record (2026-10-22)

Done this session (commit staged separately):

- **Reflections (vector as versor) confirmed + tested.** The generated
  `Vector.sandwich(x)` already computes `v x v⁻¹` as the **reflection across the LINE of
  `v`** — keeps the along-`v` component, flips the perpendicular — exactly the decided
  sign, and equal to `x.reflected_across(across=v)` and `projection − rejection`. So the
  reflection was already implemented; nothing to wire in code.
- **The 𝒢₂/𝒢₃ bivector/trivector/versor operand tests** are new in
  `tests/test_sandwich_grades.py` (9 tests, part of the green 707-test suite):
  `Versor.sandwich` fixes its own plane bivector, rotates other planes (`e_13 → e_23`,
  `e_23 → −e_13`), fixes the pseudoscalar (𝒢₂ and 𝒢₃), and a versor conjugated by itself
  is itself; `Vector.sandwich` reflections across the line match `reflected_across` /
  proj − rej and preserve grade (the pseudoscalar fixed, since a line reflection is a
  proper 180° rotation).

**Not done by this task:**

- **𝒢₄/𝒢₅ verification — UNBLOCKED 2026-10-23.** g4/g5 now generate; the generation bug
  is fixed and archived at
  `tasks/archive/2026/10/23/gacalc-g4-g5-generation-sandwich-inverse.md`. By that fix
  (option 1), 𝒢₄/𝒢₅ `Versor.sandwich` is the inherited `MultiVectorBase.sandwich`
  (runtime `type(x)` projection, no specialized closed form) — so there are **no
  specialized 𝒢₄/𝒢₅ sandwich arms to verify**; the base sandwich is already tested
  generically. Optional remaining: a few 𝒢₄/𝒢₅ tests confirming the inherited sandwich
  on bivector/trivector operands (needs g4/g5 generated locally, slow).
- **Reflection-specific docstring** (polish): `Vector.sandwich` still shows the
  even-versor "conjugation / rotation" docstring (it falls back to the base doc), which
  calls `v` a versor and says "every invertible even element is a versor" — misleading
  for the reflection case. A fix needs a small generator change to route a role-specific
  sandwich docstring through `dispatch_method` (the role-keyed `CUSTOM_METHOD_DOCS`
  lookup does not reach the dispatch-built sandwich method). Low priority follow-up.

**DECISION 2026-10-22 (William Emerison Six <billsix@gmail.com>):** the vector-as-versor
**reflection uses the plain sandwich `v X v⁻¹` = reflect ACROSS THE LINE of `v`** (keeps
the component along `v`, flips the perpendicular) — the sign/orientation that agrees
with the existing `MultiVectorBase.reflect(across=v)` (projection − rejection). NOT
`-v X v⁻¹` (reflection across the hyperplane ⟂ v). This unblocks the reflections half;
remaining work is then the bivector/trivector operand tests + the 𝒢₄/𝒢₅ higher-dim
verification.

**Update:** the implementation
(`tasks/archive/2026/06/08/derived-sandwich-operation.md`) generated the **whole
`Versor` conjugation family** via `dispatch_method`, not just `Versor·Vector` — so
`Versor3.sandwich(Bivector3) → Bivector3`, `Versor3.sandwich(Trivector3) → Trivector3`
(pseudoscalar invariance), `Versor3.sandwich(Versor3) → Versor3`, etc. are **generated**
(the per-operand `match` arms of the generated `Versor.sandwich`); **only the vector
operand is tested** (`tests/test_transforms.py`'s `test_sandwich_*`). The Lean layer
covers the general operand: `proofs/GacalcProofs/Sandwich.lean` `sandwich_preserves_dot`
(any operands `u`, `v`), `sandwich_fixes_own_bivector`, `sandwich_preserves_wedge`. What
remains really is future work:

- **Vector-as-versor reflections** (`v X v⁻¹`, an improper versor) — orientation / sign
  conventions to settle. Not generated (only the even `Versor` class gets a `sandwich`).
- **Higher dimensions** — 𝒢₄/𝒢₅ are generated release-only; verify the generated
  `Versor` sandwich arms there via `make test-all-dims` (plus Python tests for the
  bivector/trivector operands).

The original notes below are superseded for the Versor-grade cases.

______________________________________________________________________

## Background

`tasks/archive/2026/06/08/derived-sandwich-operation.md` adds a generated, type-correct
sandwich for **`Versor·Vector → Vector`** only (what rotations need). But the versor
conjugation `R X R⁻¹` is **grade-preserving for any `X`** (when `R` is a versor): a
bivector rotates to a bivector, a trivector to a trivector, and a general multivector
rotates grade-by-grade. So the same derive-the-closed-form trick applies to every
operand grade, and each comes out type-correct.

## Not built (ideas recorded at the time)

- **`Versor3.sandwich(Bivector3) → Bivector3`** — rotating a plane/area element (e.g.
  rotating a rotation plane, or an oriented area). `Versor3 * Bivector3` is
  `{0,2}·{2} = {0,2}` then `·Versor3` = `{0,2}` — but the *grade-0 part of the full
  sandwich* is zero (a versor conjugation preserves grade 2), so the derived result is a
  pure `Bivector3`. Worth confirming symbolically as we did for the vector case.
  (Machine-checked since: `Sandwich.lean` `sandwich_fixes_own_bivector` and the
  dot/wedge preservation for any operand; no Python test yet.)
- **`Versor3.sandwich(Trivector3) → Trivector3`** — the pseudoscalar is invariant under
  rotation, so this should derive to the identity on `Trivector3` (a nice sanity check /
  teaching point).
- **`Versor3.sandwich(Versor3) → Versor3`** — conjugating one versor by another
  (composition of rotations in a rotated frame); stays even.
- **`Versor3.sandwich(G3) → G3`** — the general multivector, grade-by-grade.
- **Vector as the versor (reflections):** `v X v⁻¹` is a *reflection* (an improper
  versor). Could generate `Vector.sandwich(...)` for reflections too — but mind the
  sign/orientation conventions (reflections flip orientation).
- **Higher dimensions:** 𝒢₄/𝒢₅ exist (release-only, `make test-all-dims`); the same
  family applies (with more grades).

## Why they were not built

`Versor·Vector → Vector` covered the immediate need (rotations in mvp). The other grades
had no consumer, and each adds generated code + tests. They were left for when a use
appears (e.g. rotating bivectors/planes in a demo, or a reflection teaching example), so
the generator surface grows only where it's exercised.

## Pointers

- Main task: `tasks/archive/2026/06/08/derived-sandwich-operation.md`
- Complementary type work: `tasks/archive/2026/09/05/model-odd-graded-type.md`
- The generic fallback already covers all grades: `MultiVectorBase.sandwich` in
  `base.py` (runtime `type(x)` projection). This future work is about *type-correct
  closed forms* for the specialized classes, not new capability.
