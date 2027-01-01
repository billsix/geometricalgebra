# Lean: should `proj` and its companions in `G2`/`G3` be the general formulas?

**Status:** in progress (go-ahead and the answer to its one question: William Emerison
Six <billsix@gmail.com>, 2027-01-01)

**Priority:** 7

**Difficulty:** 4

**Created:** 2026-12-31

**Source:** the open question of
`tasks/archive/2026/12/31/lean-gn-definitions-for-dual-inverse-projection.md`

## BLUF

One definition in `G2` and `G3` does not read as Hestenes' formula: `proj a b` is
`(b·a / a·a)*a`, where Hestenes and Python have `(A·B)*B⁻¹`. Decide whether to rewrite
it, with the present form as a theorem. Done when the question is answered and, if the
answer is yes, `make lean` passes with the new definition.

## Context

The rule on record is that a definition in `G1`, `G2` or `G3` is the general formula
with the grades filled in (`CLAUDE.md`, "What the Lean proofs are for"). Measured
against it, on 2026-12-31:

- **Already the general formula:** `inverse`, `sandwich`, `reject`, `dual`, `reflectVec`
  and `reflectPlane`. Each bridge in `GnOperations.lean` is a few rewrites and ends in
  `rfl`. Nothing to do.
- **Not:** `proj` (`Projection2D.lean`, `Projection3D.lean`), and `project_onto` in
  `G3`, which uses `inner_vb`, the grade-1 part of the product, where the formula has
  `inner`. `toG2_project`, `toG3_project` and `toG3_project_plane` prove they agree with
  `Gn.project` on vectors.
- **The cost:** 28 proofs unfold `proj` and 5 unfold `project_onto`
  (`tasks/reference/lean-ga-proof-architecture.md`, "The files built on them"). A
  theorem `proj_eq`, for vectors, would take the definition's place in them, and those
  with no `IsVector` hypothesis would need one.

## Decisions

1. **`G2.proj`, `G3.proj` and `G3.project_onto` become the general formula,**
   `mul (inner b a) (inverse a)`, and the present formulas become theorems about vectors
   (William Emerison Six <billsix@gmail.com>, 2027-01-01, taking the recommendation).
   The rule asks for it ("a definition in `G1`/`G2`/`G3` reads as Hestenes' formula with
   the grades filled in") and the page defines projection that way. The release the
   recommendation waited for, 0.4.0, is out.

## Milestones

Each ends in a commit and passes the format gate. The check of each of the first three
is the Lean gate on the whole tree: `make shell-exec CMD="bash proofs/check.sh"` prints
`[lean] OK` and exits 0.

1. **`G2.proj` is `mul (inner b a) (inverse a)`.** A theorem states the former
   definition, `(b·a / a·a)*a`, for two vectors (`proj_vec_eq`), and the proofs of `G2`
   that unfolded `proj` use it. Commit: `720f8351`.
2. **`G3.proj` is the same formula,** with its theorem, and the proofs of `G3` follow.
   Commit: `351ed058`.
3. **`G3.project_onto` is written with `inner`** where it had `inner_vb`
   (`project_onto_vb_eq` is the former form, for a vector and a bivector). Commit:
   `3d208f2a`.
4. **Documents.** The rows of `tasks/reference/lean-ga-proof-architecture.md` that
   describe `proj` and `project_onto`, and whatever else names the former definitions.
   Check: the format gate, and `python tools/check_lean_arch_doc_names.py` reports no
   stale name.
5. **One voice.** This document as a done-record, and the reference document read
   through in its own voice; nothing else changes. Check: the format gate.
