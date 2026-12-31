# Lean: should `proj` and its companions in `G2`/`G3` be the general formulas?

**Status:** proposed — needs go-ahead (one question, left for a later session with a
more capable model, Fable; William Emerison Six <billsix@gmail.com>, 2026-12-31)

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

## Open questions

1. Should `G2.proj`, `G3.proj` and `G3.project_onto` be defined as
   `mul (inner b a) (inverse a)`, with the present formulas as theorems about vectors?
   Recommended: yes, since the rule asks for it and the page defines projection that
   way, but after the release, since it touches 33 proofs and changes nothing a reader
   of the chains sees.
