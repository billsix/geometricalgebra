# Lean: Hestenes' inner product in `G2` and `G3`, as the sum over grades written out

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 4

**Created:** 2026-12-31

**Source:** `tasks/lean-g1-g2-g3-products-defined-as-gn-is.md`, "Findings (2026-12-31)"
and its open questions 6 and 7

**Depends on:** `tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`
(it puts `rVectorPart` inside `G2.lean` and `G3.lean`)

**Its prerequisite is met:** done 2026-12-31 on branch `lean-wedge-as-the-unrolled-sum`:
`rVectorPart` is above `wedge` in `G2.lean` and `G3.lean`.

## BLUF

`G2` and `G3` have no inner product: `dot` is the scalar product `⟨A*B⟩₀`, and the one
general-grade case in use is `Projection3D.lean`'s `inner_vb`. Add `inner` (H&S eq.
1.21) to both as the unrolled sum, in the form the wedge takes after its task, with the
theorems that tie it to `dot` and to `inner_vb`. Done when `make lean` passes and the
coverage map's `inner_product` row no longer says PARTIAL for `n = 2, 3`.

## Context

Read first: `proofs/GacalcProofs/Gn.lean` (`inner`, `inner_vec`);
`tasks/reference/lean-ga-proof-architecture.md`, "How each definition is written,
against `Gn`" and "Hestenes projection / rejection"; `CLAUDE.md`, "Dot product for
vectors, scalar product only where it is meant";
`tasks/reference/contraction-and-dot-definitions.md`.

`Gn.inner` sums `⟨⟨A⟩_r * ⟨B⟩_s⟩_|r−s|` over the grades and gives 0 when either grade is
0\. In `G2` that leaves four terms (`r, s ∈ {1, 2}`), in `G3` nine. The four-term form
was built in a scratch file on 2026-12-31 as `innerUnrolled`, with the bridge
`toG2 (Gn.inner A B) = innerUnrolled (toG2 A) (toG2 B)`; the file was deleted.

**Waits on the maintainer's answer** to question 6 of the source task (keep the name
`dot`, or rename it). The plan is for the recommended answer: `dot` keeps its name.

## Plan

1. `G2.inner`, `G3.inner`: nested `add` of
   `rVectorPart |r − s| (mul (rVectorPart r a) (rVectorPart s b))` for `r` and `s` from
   1 to the top grade, each term with its `r = …, s = …` comment. `G1`: one term; add it
   only if the bridge task wants it.
2. `inner_vec {a b} (ha : IsVector a) (hb : IsVector b) : inner a b = scalar (dot a b)`,
   as `Gn.inner_vec` has.
3. `G3`: `inner_vb a B = inner a B` for a vector `a` and a bivector `B`; `inner_vb` and
   `project_onto` keep their definitions.
4. Correct the doc comments of `dot` in `G1`/`G2`/`G3`: "the scalar product `⟨A*B⟩₀`;
   the dot product on two vectors", and name `inner`.
5. `make lean`; the coverage map and the inventory table in
   `tasks/reference/lean-ga-proof-architecture.md`.

## Not in this task

Renaming `dot`; restating the contractions, `signedArea` or `proj`; the bridge
`toG2_inner` (it is in `tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`).
