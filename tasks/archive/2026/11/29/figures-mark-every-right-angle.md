# Figures: mark every right angle with the right-angle square

**Done:** 2026-11-29 (requested and decided by William Emerison Six <billsix@gmail.com>)

## What was asked

> make sure that for diagrams drawn in this project, that anything that has a 90 degrees
> angle, has that symbol drawn to make it clear, and update CLAUDE.md or a reference doc
> to make sure that happens in the future

The maintainer also decided that the right angle between the basis vectors at the origin
is marked in **every** figure, with the note that this may be revisited after seeing it.

## What was done

- **The rule** is in `tasks/reference/book-and-docs-pipeline.md`, "Figure conventions",
  with a pointer from `CLAUDE.md`.
- **Basis vectors.** `scene2d.basis_vectors` draws one small gray square at the origin
  between `e_1` and `e_2`; `scene3d.basis_vectors3` draws three, one per pair. Every
  scene helper draws its basis through one of the two, so all figures with basis vectors
  gained the mark with no change to the figure. A figure that passes `basis=False` has
  no basis vectors and so no basis square, unless it draws its own (below).
- **Prebuilt figures** (`book/figures/epix/`), squares added: `proj1`, `proj3`, `sp1`
  (the foot of the dropped perpendicular); `rotate1`, `rotate2` (the foot of the sine
  leg); `rotate6`, `rotate7`, `rotate8`, `rotate9` (the foot where the sine leg meets
  the cosine leg; both triangles in `rotate9`); `boot_rotate` (that foot, and `v`
  against its quarter turn at the origin).
- **Notebooks**, squares added: `dual-3d` (the dual against both spanning vectors; the
  rejection against `a`), `orthogonal` (rejection against `b`; `w_1` against `w_2`),
  `reflection` and `reflection-3d` (rejection against projection; the normal against the
  plane), `proof-cross` (the cross product against both factors, in the reduced and the
  final figure), `proof-projection-3d` (two feet), `proof-reciprocal-frame` (`a^1`
  against `a_2`, `a^2` against `a_1`), `defining-g2` (the two steps of a coordinate, and
  its own `e_1`, `e_2`), `reference-geometric-product` (the dropped perpendicular),
  `reference-rotation` (the two drops to the floor), `vectors-as-number-lines` (the two
  perpendicular number lines).
- **Checked, nothing to add:** the other 44 prebuilt figures and the remaining
  notebooks. Grid lines of graph paper (`graphpaper*`, `trans*`, the lattice in
  `vector-addition`, `plane_grid`) are not marked cell by cell; the basis square at the
  origin stands for them. `levels-of-abstraction` draws a projection without the
  perpendicular segment, so there is no corner to mark. The one static image under
  `book/docs/_static/cc0/` is a third-party unit-circle SVG and was left alone.
- **Not done:** merging the four right-angle helpers into one (plan step 3). They work,
  and merging them touches 18 prebuilt figures for no visible change.

## Findings

- In space figures whose subject is also perpendicular at the origin (`dual-3d`, the
  last figures of `reflection-3d` and `proof-cross`), the three basis squares and the
  figure's own squares crowd the origin. That is the cost of marking the basis in every
  figure; removing the basis squares is a one-place change in `scene3d.basis_vectors3`.
- `notebooks/orthogonal.py`, first figure: the projection label prints over the `b`
  label. It predates this work and was left.

## Verification

All 54 rendered prebuilt figures and the figures of the 11 edited notebooks were looked
at. `entrypoint/format.sh`, `pyright notebooks/` and `pytest -m "not slow"` passed.
