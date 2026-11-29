# Space figures: draw the grid of a coordinate plane, with its basis vectors, where it helps

**Status:** proposed — needs go-ahead
**Priority:** 4
**Difficulty:** 3
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)

## BLUF

A figure in space that today shows only three thin axes should, where it is reasonable, also show the rest of a
coordinate plane: the grid of the `e_1`, `e_2` plane (or whichever coordinate plane the figure is about) with
the basis vectors drawn on it. The first case is the last figure of `notebooks/reference-angle-area-volume.py`.
Done = every space figure has been looked at and either has the grid or a one-line reason in this task for
leaving it out, and `make format`, `make check-notebooks`, `make test` and `make docs` pass.

## The request (2026-11-29, the maintainer's words)

> show the rest of a coordinate plane whenever reasonable. For instance, on reference-angle-area-volume.html, on
> the last plot, it could show the grid for the e_1 e_2 plane, with e_1 and e_2 itself, and I think it'll help
> demonstrate what I'm trying to teach.

## Context

- `gacalc.epixscene.frame_scene.plane_grid(a=, b=, extent=)` already draws a filled, ruled patch of the plane of
  two vectors, and `hidden_axes()` redraws the axes dashed over it. With `a` and `b` the basis vectors it is the
  coordinate-plane grid; what is missing is a version that draws lines only, or a fainter fill, so the floor does
  not compete with the plane the figure is about. Both were added by
  `tasks/archive/2026/11/29/improve-3d-projection-rejection-figures.md`.
- `scene_3d` draws the labelled basis vectors last (`basis_vectors3`), so they stay on top of a floor grid.
- ePiX has no opacity; what looks see-through is done by drawing order.
- Space figures on 2026-11-29: live ones in the 17 notebooks found by
  `bash -c "grep -ln \"scene_3d\\|scene3d\" notebooks/*.py"`, and the prebuilt 3D sources in
  `book/figures/epix/` (the `proj3d_*` family and others using `gacalc.epixscene.scene3d`).

## Plan

1. Pilot on the last figure of `notebooks/reference-angle-area-volume.py`: the `e_1`, `e_2` grid as the floor,
   the parallelogram of `p` and `q` above it. Show the maintainer before going on.
2. Decide the floor style from the pilot (lines only against a light fill; extent; whether the figure box must
   grow).
3. Go through the remaining space figures. "Reasonable" means the grid makes a coordinate or a height readable
   and does not hide the subject; a figure that already rules its own tilted plane may be better without a second
   grid. Record each skip here with its reason.
4. Add the rule to `tasks/reference/book-and-docs-pipeline.md`, section "Figure conventions".

## Open questions

1. When a figure already has a ruled, tilted plane (the projection figures), should it also get the floor grid?
   Recommendation: no, two grids at once are hard to read; decide per figure after the pilot.
