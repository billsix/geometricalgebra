# Generalize reject / reflect to higher-grade blades (grade 3+)

**Status:** proposed — not started; needs the maintainer's go-ahead on the three design
decisions + the mixed-grade-value scope (Open questions 1–4). No book re-read is needed
for the homogeneous case (research 2026-08-22, below).

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-06-04 **Updated:** 2026-10-04 (William Emerison Six
<billsix@gmail.com>)

## BLUF

`MultiVectorBase.reject` and `.reflect` (in `base.py`) currently only implement the case
where the blade argument is a **vector or a bivector**. Any higher-grade blade falls
through their `match` to `case _: raise ValueError(...)` ("reject rejects away from a
vector or a bivector; got …"). This surfaced while fixing the sequence-arity bug (see
`tasks/archive/2026/06/05/correctness-bugs.md`): a 3-element span
(`reject(away_from=[e_1, e_2, e_3])`) reduces via `outer_product_of_vectors` to the
trivector `e_123`, which then hits the unimplemented branch. Goal: support
rejection/reflection across a blade of **any grade** (at least up to the pseudoscalar of
`Gn`/`G3`).

## Context

Read first: "Reference" (the Hestenes & Sobczyk formulas) and "Current behavior,
exercised in G3" below, then `tasks/reference/generated-product-typing.md`
(project/reject grade-narrowing). The code is `MultiVectorBase.reject` and `.reflect` in
`src/gacalc/base.py`. Open questions 1–4 are design decisions that must be answered
before any code changes; question 6 overlaps two other open tasks (see there).

## Reference (Hestenes & Sobczyk, *Clifford Algebra to Geometric Calculus*)

- **Page 18, equations 2.9a / 2.9b / 2.9c** — projection of a vector onto a blade
  (already cited in `base.py` for `project`; rejection is the complementary part, also
  cited "page 18").
- **Key observation:** the formulas are already grade-general:
  - projection `P_B(a) = (a · B) B⁻¹`
  - rejection `P_B^⊥(a) = (a ∧ B) B⁻¹` These don't depend on `grade(B)`. `project`
    already works for any homogeneous blade (its `is_r_vector()` branch handles grade
    r), so it likely needs no change. The restriction lives only in `reject`/`reflect`'s
    `match` arms.
- **Restated 2026-08-22 (William Emerison Six <billsix@gmail.com>):** *"project and
  reject in G3 and above should be able to project onto a bivector, or any r-vector type
  — look at base."* Two axes, both to be covered here: (a) the blade argument
  (`onto`/`away_from`) may be any r-vector, not just vector/bivector — this is the
  `match`-arm restriction above; and (b) the **value** being projected/rejected may
  itself be any r-vector, not only a grade-1 vector. Today `reject`'s inner `r()` and
  `reflect`'s inner `r()` both call `MultiVectorBase.require_vector(value)` and narrow
  via `r_vector_part(1)` — that grade-1 hardcoding is the (b) restriction (the inner
  `r()` of `reject` and of `reflect` in `base.py`). `project`'s `fn` already handles a
  general r-vector value (it computes `r = max(grades)` and narrows to that grade), so
  (b) is mostly a `reject`/`reflect` gap.
- **To confirm while reading p. 18:** that the `(a∧B)B⁻¹` rejection is valid for an
  r-blade B of any grade, and whether the value being projected/rejected must itself be
  a vector (current code `MultiVectorBase.require_vector(value)`) or can be generalized.

## Current behavior, exercised in G3 (2026-08-22, after `make generate`)

Concrete evidence of exactly what works and what fails today (`value` = the thing being
transformed; `blade` = the `onto`/`away_from`/`across` argument):

| call | result |
| -- | -- |
| `project(onto=vector/bivector/trivector)(vector)` | ✓ correct |
| `project(onto=vector)(bivector)`, `project(onto=bivector)(bivector)` | ✓ correct (cross-checked vs `Gn`: `project(e_12)(e_12+e_23) → e_12`) |
| `reject(away=vector)(vector)`, `reject(away=bivector)(vector)` | ✓ correct |
| **`reject(away=trivector)(vector)`** | ✗ `ValueError` ("rejects away from a vector or a bivector") — no trivector `match` arm |
| **`reject(away=vector)(bivector)`** | ✗ `ValueError` — inner `r()` calls `require_vector(value)` |
| `reflect(...)` | mirrors `reject` (built as `project − reject`): trivector `across` raises, bivector `value` raises |

**Conclusion — `project` is already done; the gaps are entirely in `reject`/`reflect`:**

- **Axis (a), blade grade** — `reject`/`reflect`'s `match` on `away_from`/`across`
  (`base.py`) has arms only for `is_vector()` / `is_bivector()`; a trivector (or any
  grade ≥3) `away_from`/`across` falls to `case _: raise`. `project` has no such
  restriction (its `fn` uses `onto.inverse()` for any blade).
- **Axis (b), value grade** — `reject`'s inner `r()` and `reflect`'s inner `r()`
  (`base.py`) both call `require_vector(value)` and narrow via `r_vector_part(1)`, so a
  bivector (or higher) **value** raises. `project`'s `fn` already handles a general
  r-vector value (computes `r = max(grades)` and narrows to that grade — verified
  correct vs `Gn`).

So the work is: generalize `reject`'s `match` to any homogeneous blade **and** replace
its inner `is_vector()`/`r_vector_part(1)` hardcoding with the value's own grade
(mirroring what `project.fn` already does); `reflect` then follows for free. No
`project` code change — only new `project` tests to lock in the higher-grade cases.

**Lean side (2026-10-04):** the proof layer mirrors the same restriction —
`proofs/GacalcProofs/ Projection3D.lean` defines `reject` generally (`(a ∧ B) B⁻¹`) but
its theorems (`reject_vec_eq`, `project_add_reject`, `reject_eq_project_normal`) cover a
**vector** value against a vector/bivector blade only, and `Reflect.lean` (`reflectVec`)
is reflection across a **vector**. Generalizing the Python should spawn the matching
Lean statements.

## Plan (to validate against the book)

- [ ] Re-read p. 18 (eq 2.9) and confirm the projection/rejection split holds for an
  arbitrary blade B.
- [ ] In `reject`: replace the `is_vector()` / `is_bivector()` arms with a single arm
  accepting any homogeneous blade (e.g. `away_from.is_r_vector()`), keeping the
  `(value.wedge(B)) * B.inverse()` body. Drop the `case _:` TODO (or keep it only for
  non-blade inputs).
- [ ] `reflect` is built as `project - reject`, so it should generalize for free once
  `reject` does — verify, don't assume.
- [ ] Decide whether `require_vector(value)` inside the inner functions can be relaxed
  (does the book define projection of a *blade* onto a blade, not just a vector?).
- [ ] Add conformance tests: project/reject/reflect across a trivector (e.g. the `G3`
  pseudoscalar) and across a 3-element vector span; check `project(a) + reject(a) == a`
  (the decomposition identity) for the higher-grade case.
- [ ] `ruff` + `ty check src` + full suite green.

## Reference research (2026-08-22) — galgebra + the literature

The maintainer's memory was right on both counts: **projection is defined for r-vectors
/ blades** (and general multivectors), and the *"go re-read Hestenes"* uncertainty is
specifically about **mixed-grade multivector values**, not the homogeneous-higher-grade
case.

**galgebra** (`github.com/pygae/galgebra`, local checkout
`/mnt/sda1/galgebra/galgebra/mv.py`) is the concrete precedent:

- **`Mv.project_in_blade(self, blade)`** (galgebra `mv.py`) projects a **general
  multivector** `self` onto any **blade** (any grade):
  `return (self < blade) * blade_inv` where `blade_inv = blade.rev() / blade.qform()`.
  It uses the **left contraction `<`**, *not* the Hestenes inner product. Guard:
  `blade.is_blade()` and non-null (`qform != 0`); **no restriction that `self` be a
  vector or homogeneous** — mixed grade is fine, because the contraction is linear over
  grades.
- **`Mv.reflect_in_blade(self, blade)`** (galgebra `mv.py`) reflects a general
  multivector by **grade-decomposing `self`** and applying the graded sandwich per
  grade: for blade grade `s` and value grade `r`,
  `(-1)^{s(r+1)} · blade · ⟨A⟩_r · blade⁻¹`. It is **not** built as `project − reject`.
- **galgebra has no `rejection` method** — only projection and reflection. gacalc's
  `reject` is its own; the rejection `(A ∧ B) B⁻¹` is the complementary part and
  generalizes the same way (contraction/wedge onto an invertible blade).

**Literature:** "Generalized Projection Operators in Geometric Algebra" (arXiv
`math/0104159`) gives a versor-form projection `P_A(X) = ½(X − Ā X A†)` valid for *all*
multivectors; standard references (Dorst/Fontijne/Mann, *GA for Computer Science*)
define projection/rejection of a blade onto a blade via the **contraction**. Consensus:
the general operator is well-defined; the clean building block is the **contraction**,
which gacalc already has (`left_contraction` / `<`, see
`tasks/reference/contraction-and-dot-definitions.md`).

### Design decisions this raises (settle before implementing)

1. **Product choice: Hestenes dot vs left contraction.** gacalc's `project.fn` uses
   `value.dot(onto)` (Hestenes inner product), which has the grade-0 quirk and is
   awkward for scalars/mixed grades. galgebra deliberately uses the **left
   contraction**. For a robust higher/mixed-grade generalization, consider switching
   `project` (and `reject`) to `<` / `wedge` onto an invertible blade — gacalc already
   has both operators. This is the substantive part of the "re-read Hestenes" question.
2. **`reflect` = `project − reject`, or the graded sandwich?** gacalc builds `reflect`
   as `project − reject`; galgebra uses the per-grade sandwich
   `(-1)^{s(r+1)} B⟨A⟩_r B⁻¹`. These agree for a vector across a vector — **verify
   (don't assume) they agree for general grades**, and if not, adopt the graded sandwich
   (which is the canonical definition).
3. **Blade vs merely-homogeneous guard.** galgebra guards on `is_blade()` (an actual
   outer product of vectors, so invertible), stronger than gacalc's `is_r_vector()`
   (homogeneous). In 4D+, a homogeneous element need not be a blade (e.g. `e_12 + e_34`)
   and may not be invertible. Decide whether the guard should be `is_r_vector` (matches
   current) or a real blade/invertibility check.

## Related "vectors-only, generalize later" markers (same theme — fold in or spin off)

Beyond `reject`/`reflect`, several methods carry the same vectors-only guard
(`require_vector` / `require_vectors`) + "probably defined more generally later in the
book" TODO. They belong to this generalization effort (working tree is otherwise clean —
nothing uncommitted was added):

- **`base.is_orthogonal_to`** and **`base.is_parallel_to`** — both
  `MultiVectorBase.require_vectors((self, other))` with a
  `# TODO - defined for vectors only …` comment (the former "not sure if I'm doing this
  correctly" flag on `is_parallel_to` is gone — it now uses the wedge-zero test,
  machine-checked in `Predicates3D.lean`; only the vectors-only restriction remains).
  Orthogonality/parallelism generalize to blades (via inner product / wedge being zero).
- **`transforms.projection_rotation`'s inner `r`** (`transforms.py`) is vectors-only
  too. It is downstream of `reject` (it uses `cls.reject(plane)`), so it is unblocked
  once `reject` accepts a general value.

Decision needed: extend this task's scope to cover these (they're the same "vectors-only
→ r-vector/ blade" change), or spin off a sibling task for the predicate methods.
Recommendation: keep `is_orthogonal_to`/`is_parallel_to` here (same fix shape), and
treat `projection_rotation` as a verify-after step once `reject` generalizes.

## Notes

- The 2-element (bivector) and 1-element (vector) cases already work and are covered by
  `test_project_and_reject` / `test_reflect` (1-element regression added 2026-06-05).
- `Gn` works in any dimension, but practical tests can use `G3`'s trivector
  pseudoscalar.

## Open questions

1. **Mixed-grade multivector value — in scope?** (Homogeneous r-vector value: no book
   re-read needed — galgebra + the literature confirm projection/rejection onto any
   blade is standard for a homogeneous value. The genuinely uncertain case the
   maintainer wanted to re-read Hestenes for is the **mixed-grade multivector value** —
   and galgebra shows even that is well-defined via the contraction + grade
   decomposition.) Confirm gacalc wants to support mixed-grade values (recommended: yes,
   matching galgebra), or restrict to homogeneous blades for now.
2. **Product choice** — Hestenes dot vs left contraction (design decision 1 above).
3. **`reflect` definition** — `project − reject` vs the graded sandwich (design decision
   2 above).
4. **Blade vs merely-homogeneous guard** (design decision 3 above).
5. **Upper-grade limit** — is one worth enforcing, or does it just work up to the
   pseudoscalar?
6. **Line/plane projections (folded in 2026-08-27, below)** — confirm "line"/"plane"
   mean **origin-through** subspaces (grade-1/grade-2), distinct from the affine flats
   of `affine-flats-lines-planes-from-points.md`, and whether the symbolic checks +
   graded-notebook demos are tracked here or split into a notebook task. Overlaps
   `tasks/archive/2026/11/14/line-to-line-rejection-invertible-function.md` and
   `tasks/archive/2026/11/14/vector-and-plane-invertible-project-reject.md`; settle it
   with those two.

## Folded-in idea (2026-08-27, William Emerison Six <billsix@gmail.com>) — projections line→line / line→plane / plane→plane

A batch triage mapped this maintainer bullet here (same grade-general project/reject
code): *"In generated types, make projections from line to line, line to plane, plane to
plane. Check symbolically. Make examples in graded notebook."* Here "line"/"plane" mean
**origin-through** blades (grade-1 subspace / grade-2 subspace) — so plane→plane is
exactly the grade-2-onto-grade-2 case this task targets (`MultiVectorBase.project` in
`src/gacalc/base.py` is already grade-general; the restriction is in
`reject`/`reflect`). The symbolic-check + graded-notebook demonstration could live here
or in a new notebook task (`tasks/archive/2026/11/18/displaygraded-geometric-plots.md`,
named here until 2026-12-01 as open, is done).

**Open question 6 (blocks this addition):** confirm "line"/"plane" here mean
**origin-through** subspaces (grade-1/grade-2) — distinct from the *affine/offset* flats
in `affine-flats-lines-planes-from-points.md`, so the two tasks don't collide — and
whether the symbolic checks + graded-notebook demos are tracked here or split into a
notebook task.

*(Because this addition carries an unanswered question, treat the "projections" framing
as blocked on the above before implementing, independent of the base
grade-generalization that was already proposed.)*
