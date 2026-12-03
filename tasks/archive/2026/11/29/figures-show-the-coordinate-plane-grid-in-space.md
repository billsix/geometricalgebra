# Space figures: draw the grid of a coordinate plane, with its basis vectors, where it helps

**Done:** 2026-11-29 (requested and decided by William Emerison Six <billsix@gmail.com>)

## What was asked

> show the rest of a coordinate plane whenever reasonable. For instance, on
> reference-angle-area-volume.html, on the last plot, it could show the grid for the e_1
> e_2 plane, with e_1 and e_2 itself, and I think it'll help demonstrate what I'm trying
> to teach.

Decision by the maintainer: a figure that already rules its own tilted plane does not
also get the floor grid.

## What was done

- **Helper.** `gacalc.epixscene.frame_scene.coordinate_grid(a=, b=, low=-1, high=3)`:
  the graph paper of the plane of two basis vectors, the floor (`e_1`, `e_2`) by
  default, a line at every whole step, heavier through the origin. It has no fill, so it
  is drawn first and hides nothing; `scene_3d` still draws the labelled basis vectors
  last, on top of it.
- **Rule** for new figures: `tasks/reference/book-and-docs-pipeline.md`, "Figure
  conventions".
- **Floor grid added** (25 figures in 11 notebooks): `reference-angle-area-volume` (the
  pilot, the last figure), `reference-wedge-product`, `reference-cross-product`,
  `reference-reciprocal-frame`, `reference-projection-rejection` (the onto-a-line
  figure), `three-dimensions`, `dual-3d`, `proof-cross` (4), `proof-projection-3d` (4),
  `proof-reciprocal-frame`, `frame-qr-3d` (9).
- **Prebuilt figures.** `scene3d.plane3` rules its coordinate-plane patch, so
  `proj3d_e12`, `proj3d_e23` and `proj3d_e31` show the grid of the plane they project
  onto. The faint three-plane overview (`proj3d_overview`) stays unruled: three
  overlapping grids were unreadable.

## Left without a floor grid, and why

- Already rule their own plane (the maintainer's decision): `projection-rejection-3d`,
  and the plane figures of `reference-projection-rejection`, `reference-reflection`,
  `reference-dual`, `reference-dot-product`.
- `reference-rotation` (space) already draws the floor as a ruled patch, since the
  rotation is in that plane.
- `reflection-3d`: each figure shades the mirror plane (or the plane through the line),
  which covers the floor around the origin; a grid under it would be mostly hidden.

## Verification

Every changed figure was rendered and looked at. `entrypoint/format.sh`,
`pyright notebooks/` and `pytest -m "not slow"` passed.
