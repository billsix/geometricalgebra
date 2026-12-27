# Book, Part I: four small additions the 2D notebook showed were missing

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 3

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/archive/2026/12/26/everything-in-2d-and-the-book.md`, "Unit 2",
proposals 2, 4, 7 and 8; `tasks/review/2026/12/26/repo-review.md` §3.2 F20

## BLUF

Four additions to existing Part I pages, each an equation or a few short sections, taken
from comparing `notebooks/everything-in-2d.py` with the book. Done means the four pages
say what is listed below, the dependency graph has the one new node, and `make docs`
passes.

## Context

- The comparison and the full wording of each proposal: the source task, "Unit 2". The
  maintainer accepted these four as one task (2026-12-26).
- The graph: `book/docs/proof-dependencies.dot`, checked by
  `python tools/check_proof_graph.py`. Teaching order:
  `tasks/reference/teaching-order-and-dependencies.md`. Voice and notation:
  `tasks/reference/book-notebook-teaching-style.md` and `CLAUDE.md`.
- Each page has a companion notebook of the same name in `notebooks/`; a claim added to
  a page gets its check there, as a chain (`show_equal`).

## Plan

1. **Rotations add their angles** (proposal 2, corrected). The source task said Part I
   never states this. It does: `book/docs/proof-rotate-from-a-to-b.rst`, section "The
   collapse", derives it, without a label and without a node. So: give that equation a
   label, add the node `rotation_adds_angles` to the graph with Lean name `rot_add`
   (`proofs/GacalcProofs/Rotation2D.lean`), and decide where the node sits (question 1).
2. **The plane's angle is signed, and there is exactly one** (proposal 4). In
   `book/docs/product-from-projection.rst`, after `eq-angle-measure`: two sentences and
   one equation reading the angle from the dot and the wedge's number, between `-π` and
   `π`. No new node (`angle_area` covers it). The unsigned statement in
   `angle-in-any-dimension.rst` stays.
3. **Operations on a general element** (proposal 7). In `book/docs/defining-g2.rst`,
   four short sections: the grade `r` part, the reverse, the size of any element, the
   inverse as reverse over size squared. Each ends with a link to its reference
   notebook. No node: these are definitions. The versor definition finding in §3.3 of
   the review touched the same page and is corrected (2026-12-27,
   `tasks/archive/2026/12/27/fix-false-statements-on-reader-pages.md`): the page's
   parenthesis now says its versors are the products of an even number of vectors.
4. **Name the exponential** (proposal 8). In `book/docs/geometric-product.rst`, where
   the full-angle rotor is introduced: one sentence and one equation naming it
   `e^{θ * I}`, so `blade-square-sign.rst`'s "the exponential map that builds rotors"
   refers to something the reader has met.
5. Companion notebooks: add the matching cells. Gates: the format gate, `make test`,
   `make check-notebooks`, and `make docs` where a book page or figure changed;
   `make ci-local` before the merge request.

## Open questions

1. Where does `rotation_adds_angles` sit in the graph: between `rotation_by_angle` and
   `commute`, with the page `proof-rotate` stating it first (the source task's
   proposal), or on `proof-rotate-from-a-to-b`, where it is derived today (the agent's
   recommendation, since no page then moves)?
