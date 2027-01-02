# Book: a Part I page, "Frames in the plane"

**Status:** proposed — needs go-ahead

**Priority:** 7

**Difficulty:** 7

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/archive/2026/12/26/everything-in-2d-and-the-book.md`, "Unit 2",
proposal 5

## BLUF

The book teaches frames, QR and the reciprocal frame only in Part II, in space; the 2D
notebook does the whole story in the plane first. The proposal is a new Part I page
after `dual` carrying the 2D frame, the reciprocal pair and the frame's inverse. **Not
yet accepted:** the maintainer set it aside to decide on its own (2026-12-26). Done
means his decision, and if yes the page, its notebook, the nodes and `make docs`.

## Context

- The proposal in full: the source task, "Unit 2", item 5. It is the largest of the
  eight.
- Material that exists: `notebooks/everything-in-2d.py` (a frame and its map, the
  perpendicular pair, QR, the reciprocal frame from the dual `a^1 = n / (n · a)`, the
  inverse four ways) and `notebooks/frame-qr-2d.py`. The 2D notebook's functions and
  checks are in `src/gacalc/everything/` (`operations_2d`, `checks_2d`), so the page's
  notebook can call them or copy from them.
- The graph draws `dual_of_plane -> reciprocal_frame` today. Proposed node:
  `frame_in_plane`, built from `orthogonal`, `dual_perp` and `dot_and_wedge`; `frames`
  and `reciprocal_frame` in Part II then generalize it.
- Lean names that exist: `GacalcProofs.G2.recip1_eq_normal_div`,
  `invReciprocal_frameMap`, `peelLast_eq_coordinate`.
- It follows the outline's "2D first, 3D second" (`tasks/reference/book-outline.md`).
- `notebooks/frame-qr-2d.py` states when its `Q` is a rotation and when it also flips
  (`tasks/archive/2027/01/02/frame-qr-2d-q-flips-for-a-clockwise-frame.md`); the page
  needs the same condition.

## Plan (if accepted)

1. Write the page and its companion notebook from the existing cells.
2. Add the nodes and edges; reword Part II's `frames-qr` to build on it.
3. Update the outline and the teaching-order doc. Gates: the format gate, `make test`,
   `make check-notebooks`, and `make docs` where a book page or figure changed;
   `make ci-local` before the merge request.

## Open questions

1. Should the book get this page? (The agent's view: yes, after the three smaller book
   tasks, because Part II's frame pages then start from something the reader has seen.)
