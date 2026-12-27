# Lean: twin tags, dead declarations, statement shape and doc-comment notation

**Completed:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §7.1, §7.2 F22 F24

## What was done

Every `twin:` comment now has both sides, the dead declarations the review named are
gone, and comments cite names that exist. The maintainer approved the task on 2026-12-26
with "go with your recommendations".

- **Lean tags with no Python twin (12):** eleven got a test, in the new
  `tests/test_lean_twins.py`, each computing its identity with symbolic coordinates. The
  twelfth, `rot_eq_rotPlane`, lost its tag: Python has no `rotPlane` to compare.
- **Python tags with no Lean side (22):** the nine added by
  `tasks/archive/2026/12/26/tests-for-display-and-figure-helpers-and-weak-tests.md` and
  thirteen older ones. Each named theorem now carries the comment. Three Python tags
  named `GacalcProofs.G2.rot_…` for theorems that are `GacalcProofs.rot_…`; the tags in
  `tests/test_plane_rotation.py` were corrected.
- **Dead declarations removed (5):** `Sandwich.sandwich_fixes_orthogonal`,
  `Sandwich.sandwich_plane_invariant`, `Rotation2D.rot_from_to`,
  `Exp.isRotor_expBivectorGeneral` and `NaturalBasis2D.e2_mul_e12` (the same fact as
  `G2.e_2_mul_e_12`, which stays and now has a twin). No page, graph node, test or other
  proof used them. `G2.vec_eq_smul` is used by `rot_basis_decomp` and stays.
- **Comments citing missing names (3)**, and two that cited the removed theorems.
- **Product stars in doc comments:** 52 lines in 11 files now write `a*b`, the rule for
  Lean comments.

## Judgment calls

- **The "unused" hypotheses stay.** All eight are already named with a leading
  underscore (`_hb`, `_hv0`, `_hab`): `Bootstrap2D.mul_proj_eq_dot` and its 𝒢₃ twin keep
  "`b` is a vector" so the statement is about vectors, and the six in
  `StudentTrigForms.lean` are the nonzero guards the angle theorems carry by convention
  (`tasks/reference/lean-ga-proof-architecture.md`, "Coordinates only when needed").
- **The scalar-argument theorems were not restated.** That is proof work of its own; the
  list moved to `tasks/push-delicate-coordinate-core-tier.md`, which already held three
  of them.

## Method and checks

- `tasks/adhoc/lean-cleanups-after-the-2026-12-26-review/add_twin_tags.py` wrote the
  Lean tags from the Python ones (found by namespace), and `close_stars.py` closed the
  stars inside comments only. Each changed nothing on its second run.
- `proofs/check.sh` in the container, twice (after the removals, and after the comment
  sweep): the build passed with warnings as errors, no `sorry`, and the axioms gate
  passed for 1391 declarations.
- `python tools/check_proof_graph.py`: consistent. The new tests and
  `tests/test_plane_rotation.py`: 27 passed. The format gate passed.

## Left

Added to `tasks/low-code-cleanups-and-licence-headers.md`: the rest of §7.1 and §7.2
(doc comments that say more than the statement, about 30 unused declarations that are
only a lead, juxtaposed products, history in comments, stale pointers).
