# Book page: projection and rejection, from swapping orthogonal vectors

**Status:** approved, the plane half is written (go-ahead: William Emerison Six
<billsix@gmail.com>, 2027-01-02)

**Priority:** 6

**Difficulty:** 5

**Created:** 2027-01-02

**Source:**
`tasks/archive/2027/01/02/lean-project-and-reject-from-swapping-orthogonal-vectors.md`,
whose decisions ask for this task

## BLUF

Write a book page that shows why `(a·B)*B⁻¹` is the part of a vector inside a plane and
`(a∧B)*B⁻¹` the part perpendicular to it, from one fact: two orthogonal vectors may be
exchanged for a minus sign. Done means the page is in the book with a drawing, its
formulas have twins in Lean, tests and a notebook, and `make docs` builds it.

## Context

Read first: `tasks/reference/dot-wedge-projection-rejection.md` (the statement and the
argument in words); `proofs/GacalcProofs/OrthogonalProducts.lean`, whose chains are the
page's steps (`swap_adjacent`, `project_line_add`, `project_plane_add`,
`reject_plane_add`, `project_reject_wedge_plane`); `CLAUDE.md` for how a page, its
proofs and `book/docs/proof-dependencies.dot` go together;
`tests/test_orthogonal_products.py` for numbers to use.

One wording to keep straight: it is `b*b` that becomes a number. The whole product
`a_∥ * B` is a number only when `B` is one vector; for a plane it is a vector of the
plane.

## Plan

1. Choose the place in the book, after the pages that define the inverse, `project` and
   `reject` (the proof graph shows what the page needs).
2. Write the page for a line, then for a plane in space. Mention any number of vectors
   in a sentence, with the theorem of `GnOrthogonalProducts.lean`.
3. Add the drawing, the notebook and the graph node.

## Decisions

- The page covers the plane `b₁*b₂` of two orthogonal vectors, with `a∧b` in a closing
  paragraph (William Emerison Six <billsix@gmail.com>, 2027-01-02).
- The plane half is written: `book/docs/why-projection-works.rst` (William Emerison Six
  <billsix@gmail.com>, 2027-01-02; its level was approved with the recommendations).
  Left: the plane in space, and the companion notebook.
- The companion notebook's proofs exist as named calls in `src/gacalc/everything/`:
  `proofs_2d` (`swapping_perpendicular_factors`, `dot_keeps_the_part_along`,
  `projection_onto_the_whole_plane`) and `proofs_3d` (`dot_keeps_the_part_in_the_plane`,
  `wedge_keeps_the_height`). A new proof there follows
  `tasks/reference/demo-and-book-notebooks.md`, "Checks and proofs as named calls".
