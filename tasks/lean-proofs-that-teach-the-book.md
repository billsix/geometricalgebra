# Lean proofs that teach the book: better proofs first, a very short drop list

**Status:** in progress — go-ahead given 2026-12-17 (William Emerison Six
<billsix@gmail.com>)

**Priority:** 3

**Difficulty:** 5

**Created:** 2026-12-17 (William Emerison Six <billsix@gmail.com>)

## BLUF

Some Lean theorems are true and checked but help nobody understand the book: they
restate a definition, or they prove a good statement by expanding coordinates when the
book's page gives a reason. Fix that in three parts: **add** the theorems the book's
claims lack (nine, all already checked in a trial file), **re-prove** 28 good statements
by the argument their page makes, and **drop** only the two that restate a definition
and serve no other purpose. Done = those changes are in `proofs/GacalcProofs/`, the
pages cite them, and `make lean`, `make test` and `make docs` pass.

## The request (2026-12-17, the maintainer's words)

> I have looked, and seen some proofs that are basically tautolgies, they are not
> actually, but they prove something trivial, like the dot product is calculated as part
> of a calculation - they further no understanding. […] make a task to make better
> proofs to support the book, and drop proofs that don't server the students'
> understanding.

> it is a private oracle, but frame it as find the proofs that don't help me teach
> something in the book, like the borderline tautology ones

> those other things still count!!! the api coverage still matters! […] don't prune too
> much!!

## The test for keeping a theorem

A theorem stays if **any one** of these holds:

1. It teaches something a page, notebook or docstring says, or could say.
2. It covers the behaviour of a gacalc method (the "Coverage map" in
   `tasks/reference/lean-ga-proof-architecture.md`).
3. It checks that the mathematics is right (the private oracle).
4. A theorem that stays uses it.

Drop only what fails all four. When unsure, keep it and improve its proof. A trivial
*proof* is not a reason to drop a theorem:
`GacalcProofs.G2.expBivector_eq_fullAngleRotor` is `rfl`, and it states a fact the
exponential notebook teaches.

## Context

Read first: `tasks/reference/book-outline.md` (the parts of the book),
`tasks/reference/teaching-order-and-dependencies.md` (what may be used before what),
`tasks/reference/lean-ga-proof-architecture.md` (house style, the inventory, "Structural
proofs over brute `ring`", which is the method part 2 applies).

Every module of `proofs/GacalcProofs/` was read for this task, with the main pages of
the book. `tasks/adhoc/lean-proofs-that-teach-the-book/Trial.lean` holds fourteen trial
proofs. They check against the library as of `bcce88f7`, with only the three standard
axioms; the command is in the file's header. Start from them.

The model to copy is `GacalcProofs.G2.dual_perp_dot` (`Predicates2D.lean`): its three
steps are the three steps of `book/docs/dual.rst`.

## Part 1 — new theorems the book needs

Each row is a claim the book makes, or relies on, with no theorem of its own.

| Claim | Where | Trial theorem |
| -- | -- | -- |
| The projection of `b` on `a` is `\|b\| * cos(θ)` along `a`'s unit vector | `product-from-projection.rst`, `eq-angle-measure` | `t_cos` |
| `sin(θ)` is the rejection's length over `\|b\|` | the same | `t_sin` |
| Area is base times height, `\|a ∧ b\| = \|a\| * \|rej_a(b)\|` | the same | `t_area` |
| Pythagoras for the two parts of a vector | `orthogonal.rst`, `eq-pythagoras` | `t_pythagoras` |
| In an orthogonal frame, coordinates are projections | `orthogonal.rst`, `eq-orthogonal-coordinates` | `n_orthogonal_coords` |
| Align, flip the second coordinate, rotate back = `proj − rej` | `reflection.rst`, `eq-reflect-vector` | `n_reflect_sp` |
| `B * x * B⁻¹ = n * x * n⁻¹` for the plane's normal `n` | `reflection-3d.rst` | `n_plane_sandwich` |
| `h = \|b\| * a + \|a\| * b` makes equal angles with `a` and `b` | `bootstrap-rotation-from-product.rst` | `n_bisector` |
| Equally far from both ends ⟺ on the perpendicular bisector | `product-from-projection.rst` and its notebook | `n_perp_bisector` |

- **The first three matter most.** In Lean, `cos_between` and `sin_between` are
  *defined* as `a·b / (|a| * |b|)` and `|a ∧ b| / (|a| * |b|)`, so `area_eq_mag_mul_sin`
  only cancels a fraction. `t_cos` and `t_sin` show that the defined numbers are the
  ratios of the right triangle the page draws, which is what a student means by cosine
  and sine.
- **They do not start the parked task.**
  `tasks/lean-prove-dot-and-wedge-angle-formulas-any-dimension.md` ("do not start")
  gives the angle its own meaning, in any dimension. These need neither.
- **Both algebras.** The trials cover one each. The plane rows also need 𝒢₂ where the
  trial is 𝒢₃ (`t_cos`, `t_sin`, `t_area`, `t_pythagoras`, `n_bisector`), because those
  pages are about the plane.
- **Three trials still use coordinates** and should follow the page instead:
  `n_plane_sandwich` (the page: `B = n * I`, and `I` commutes with every vector),
  `n_perp_bisector` (the difference of the two squares factors) and
  `n_orthogonal_coords` (what is left after removing the first projection is across
  `w₁`, so along `w₂`).
- **Volume is base area times height** is worth adding the same way; its squared form
  exists as `normSq_reject_plane_mul`. Not tried.

## Part 2 — same statement, proved by the page's argument

The statements stay. Today each proof expands coordinates and calls `ring`.

| Theorem (file) | The reason to show | Trial |
| -- | -- | -- |
| `reflectVec_eq_sandwich`, 𝒢₂ and 𝒢₃ (`Reflect.lean`) | `reflection.rst`: the part along commutes, the part across anticommutes, then `a * a⁻¹ = 1` | `t_sandwich` |
| `normSq_reflectVec`, both (`Reflect.lean`) | Pythagoras, with one leg flipped | — |
| `dual_wedge_perp_left_dot`, `_right_dot` (`Projection3D.lean`) | `dual-3d.rst`: `a ∧ b = a * rej_a(b)`, regroup | `t_dual_left` |
| `cross_perp_left_dot`, `_right_dot` (`Cross.lean`) | the cross product is that dual, so cite the pair above | — |
| `dot_is_sym_part`, `wedge_is_antisym_part` (`G2.lean`, `G3.lean`) | `a * b = a·b + a∧b`, where one part is symmetric and the other is not | `t_antisym` |
| `wedge_sides_eq_surveyor` (`GeometryObjects2D.lean`) | the wedge distributes, `a ∧ a = 0`, swapping flips the sign | `t_surveyor` |
| `wedge_parallel_smul` (`Predicates2D.lean`, `Predicates3D.lean`) | `a ∧ (k * a) = k * (a ∧ a) = 0` | `t_parallel` |
| `cross_anticomm` (`Cross.lean`) | the wedge's own sign flip | — |
| `mul_proj_eq_dot`, `mul_reject_eq_wedge`, `proj_eq_dot_mul_inverse` (`Bootstrap2D.lean`) | `projection.rst`; the 𝒢₃ proofs already do it | — |
| `rot_add_vec`, `rot_smul`, `rot_basis_decomp` (`Rotation2D.lean`) | `geometric-product.rst`: rotating is multiplying by `R`, and the product distributes | — |
| `I_sq`, `I_sq_eq_sign` (`G2.lean`, `G3.lean`) | `blade-square-sign.rst`: swap neighbours, count the flips | — |
| `project_add_reject` (`Projection3D.lean`) | `a = (a * B) * B⁻¹`, split `a * B` into its two parts | — |
| `dot_cross_eq_signedVolume` (`Cross.lean`) | move `I⁻¹` outside the product | — |

- **A dash means nobody has tried it.** If the argument runs longer or needs lemmas no
  reader would follow, keep the coordinate proof and put the reason in the doc comment.
- **Declaration order:** in `G2.lean` and `G3.lean` the two `_part` theorems come before
  the split they would use, so they move down.
- **Leave as computation:** the multiplication table, the algebra laws,
  `mul_eq_dot_add_wedge`, the `*_vec` leaves, the `rotPlane`/`rotXY` leaves and the
  reciprocal-frame leaves. Coordinates are the honest reason there.
- **Leave to `tasks/push-delicate-coordinate-core-tier.md`** (in progress): the
  square-root proofs in `ProjectionRotation3D.lean` and `Sandwich.lean`.

## Part 3 — the drop list

No Lean proof, page, notebook, test or docstring uses these. Only
`tasks/reference/lean-ga-proof-architecture.md` names them.

| Theorem | Why it says nothing | What still covers the method |
| -- | -- | -- |
| `GacalcProofs.G3.signedVolume_eq_rVectorPart_three` (`Cross.lean`) | the coefficient read off is the coefficient read off | `dot_cross_eq_signedVolume`, `signedVolume_eq_det` |
| `GacalcProofs.G2.signedArea_eq_rVectorPart_two` (`Measures.lean`) | the same | `signedArea_eq`, `normSq_wedge_eq_signedArea_sq` |

Both were added on purpose on 2026-10-28
(`tasks/archive/2026/10/28/lean-dot-wedge-grade-projection-faithfulness.md`), to tie
every measure to a grade projection as the Python does. The two bridges that carry
content, `dot_eq_rVectorPart_zero` and `wedge_eq_rVectorPart_two`, stay: notebooks cite
them.

The 2026-11-22 proof review reached the same verdict on both: extraneous by content, low
stakes (`tasks/review/2026/11/22/lean-proofs-fit-review.md` §2.4).

**Considered and kept**, so nobody prunes them later on this task's authority:

- `Contractions.lean`, `GradeProjection.lean`, `GeneralInverse.lean`, `Exp.lean`,
  `G1.lean`, the rest of `MathlibBridge.lean`, `area_sq_vec` and `volume_sq_vec`: API
  coverage or the oracle.
- `StudentTrigForms.lean`: the maintainer decided on 2026-11-22 that it is kept and
  cited (`tasks/archive/2026/11/23/lean-proofs-fit-cleanup.md`). Several of its theorems
  are uncited, and the fix is to cite them. `cos_perp_iff_mul_eq_wedge` (a right angle ⟺
  the product is all wedge) belongs on `orthogonal.rst`.
- `dot_comm_of_inner` (`MathlibBridge.lean`): it repeats `dot_comm`, on purpose, to show
  that a Mathlib theorem carries over. Its doc comment should say so and name
  `dot_comm`.
- `cross_perp_left` and `cross_perp_right` beside `dual_wedge_perp_left` and `_right`:
  the same fact under the two names the book and the API use.

## Order of work

1. Part 1, starting with the three angle-and-area rows. `t_pythagoras` comes before
   `normSq_reflectVec` in part 2, which uses it.
2. Part 2, one file at a time, `make lean` after each.
3. Part 3 last. Confirm each by deleting it and rebuilding; if anything needs it, keep
   it.

With every change:

- **Names and hypotheses stay** in part 2, so citations and `twin:` comments keep
  working. For a dropped or new name, `git grep` it across `book`, `notebooks`, `src`,
  `tests`, `tools` and `proofs`.
- **A new theorem comes in three forms** (project `CLAUDE.md`): Lean, the symbolic check
  with its `twin:` comment, and the page's citation. The `orthogonal`, `reflection` and
  `product-from-projection` notebooks already compute several of these, so look first.
- **Update** the inventory and coverage map in
  `tasks/reference/lean-ga-proof-architecture.md`, then run
  `python tools/check_lean_arch_doc_names.py`.
- **Gate:** `make lean` (needs the full image; the lean image has no Lean toolchain),
  `make test`, `make docs`, `make format`.

When done, `git rm` the trial file: its proofs will be in the library.

## Decisions

William Emerison Six <billsix@gmail.com>, 2026-12-17, each on the agent's
recommendation:

1. **The two `rVectorPart` bridges of part 3 are dropped.** The reference doc already
   explains the link to Hestenes' grade projections.
2. **Part 1 may add a one-line Lean citation to a book page**, and no other change to
   the prose.
3. **Start now**, with the sine, cosine and area theorems.
