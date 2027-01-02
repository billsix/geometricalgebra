# Book: explain the preview's "volume change" in Part I

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 4

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/archive/2026/12/26/everything-in-2d-and-the-book.md`, "Unit 2",
proposal 6

## BLUF

`notebooks/preview-moving-a-triangle.py` shows stretches, a shear and a rotation
changing areas and, by rule, explains nothing; no Part I page comes back to it. Add a
section showing that a linear map multiplies every area by one number, the signed area
of the cell it makes of the unit square. Done means the section, its notebook cells, a
node `volume_change` built from `dot_and_wedge`, and `make docs` passing.

## Context

- The proposal in full: the source task, "Unit 2", item 6. The maintainer accepted it as
  its own task (2026-12-26).
- `notebooks/everything-in-2d.py` has the cells: the factor read off for an even stretch
  (`k²`), a stretch per axis (`m_1 * m_2`), a shear and a rotation (`1`). Each is a
  named check in `src/gacalc/everything/checks_2d.py` (`map_scales_every_area`,
  `even_stretch_scales_area`, `stretch_scales_area`, `shear_keeps_area`,
  `rotation_keeps_area`). The book says "volume change", never "determinant"
  (`tasks/reference/book-outline.md`).
- `git grep -n -i "volume change\|shear" -- "book/docs/*.rst"` found nothing on
  2026-12-26.
- Where it goes depends on `tasks/book-frames-in-the-plane-page.md`, which is not yet
  accepted.

## Plan

1. Write the section, with one figure per map (ePiX, through the scene helpers).
2. Add the cells to the page's companion notebook, each check a chain. A check or proof
   that fills its cell with LaTeX becomes a named call
   (`tasks/reference/demo-and-book-notebooks.md`, "Checks and proofs as named calls").
3. Add the node and its edge; run `python tools/check_proof_graph.py`.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Open questions

1. Where does the section go: at the end of `orthogonal` now (the agent's
   recommendation, so this task does not wait), or in the "Frames in the plane" page if
   that task is accepted?
