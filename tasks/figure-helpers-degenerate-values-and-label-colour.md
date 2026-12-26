# Figure helpers: division by zero on degenerate values, label colour, one script off the helpers

**Status:** approved 2026-12-26; not started

**Priority:** 6

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2 F15

## BLUF

Notebooks invite the reader to change the plot values, and four figure helpers divide by
zero when a value is degenerate; seven leave the label colour set; one book script
re-implements the scene by hand. Done means a degenerate value draws a sensible figure
or raises a clear message, and the figures are unchanged otherwise.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- Division by zero: `frame_scene.right_angle` (84 calls), `angle_mark`,
  `product_triangle`, and `line_scene.slanted_number_line`, all in
  `src/gacalc/epixscene/`.
- LEAD, needs a render: seven `line_scene` / `paper_scene` helpers never reset the label
  colour; `plot_row` and nine book scripts draw a dot before setting it.
  `tasks/move-generic-figure-helpers-to-epix.md` and
  `tasks/reference/book-and-docs-pipeline.md` disagree on whether a dot takes the label
  colour: settle it by rendering one figure both ways.
- `book/figures/epix/rotate_goal.py` builds its scene inline and missed three helper
  sweeps (wedge radius, arrowhead, relative sheet). The background colour is spelled in
  four places.
- Hardcoded values where `values` should rule: `one_dimension.habit`, `relative`;
  `everything_in_2d.stretched`; `everything_in_2d.py` ends with a font size smaller than
  the scene's.
- `product_triangle`'s labels break the notation rules; that is in
  `tasks/notation-sweep-notebooks-and-figure-labels.md`.

## Plan

1. Render the label-colour case; record the answer in the pipeline doc.
2. Guard the four helpers (skip the mark when the angle or length is zero).
3. Port `rotate_goal.py` to `scene2d` (question 1); one constant for the background.
4. Read the hardcoded values from `values`.
5. `make docs`, then compare every figure with its previous render.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
- `book/figures/epix/rotate_goal.py` is not exempt: it is ported to the shared scene
  helpers. (The agent's call: the question was put without a recommendation.)
