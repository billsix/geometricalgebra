# Figures: show the angle wherever a dot product is drawn, and the turn direction wherever a wedge is drawn

**Done:** 2026-11-29 (requested and decided by William Emerison Six <billsix@gmail.com>)

## What was asked

> anything that shows a dot product, it should also show the angle, like how
> reference-angle-area-volume.html shows an angle with a different color, and same thing
> for the wedge, and for the wedge one, make sure to show a direction that indicates
> going from the first vector to the second one.

Decisions by the maintainer: the turn is one angle sector with an arrowhead on its arc,
not a second mark; a figure of the geometric product of two vectors gets the angle and
the turn.

## What was done

- **Helper.**
  `gacalc.epixscene.frame_scene.angle_mark(first=, second=, text=, radius=, turn=, corner=, label_at=)`,
  re-exported by `bootstrap_live`: a purple sector in the plane of the two vectors, 2D
  or 3D, at the origin or at `corner`. The radius defaults to three tenths of the
  shorter vector. With `turn=True` the arc ends in an arrowhead at the second vector.
  `scene2d.wedge`, the older 2D sector given by two angles in radians, is unchanged and
  still used by the unit-circle figures.
- **Rule** for new figures: `tasks/reference/book-and-docs-pipeline.md`, "Figure
  conventions".
- **Angle only (a dot product):** `notebooks/reference-dot-product.py` (the two-vector
  figure) and `book/figures/epix/boot_project_product.py`.
- **Angle with the turn (a wedge or a geometric product), first factor to second:**
  `reference-wedge-product` (plane and space), `reference-geometric-product`,
  `reference-angle-area-volume` (plane, where it replaces the plain sector, and space),
  `reference-cross-product`, `reference-magnitude`, `reference-rotation` (plane: from
  the vector to its image), `projection`, `bootstrap-product`,
  `bootstrap-projection-from-product`, `levels-of-abstraction`,
  `product-from-projection` (from `b` to `a` in the landed figure, since that page
  multiplies `b * a`; at the triangle's corner in the angle figure), `three-dimensions`,
  `dual-3d`, and the prebuilt `boot_product` and `geom_angle`.
- **No label on the sector**, with a comment in the source:
  `bootstrap-projection-from-product` (the label of the inverse of `a` is there),
  `three-dimensions` (the label of `e_2` is there), `reference-magnitude` (the figure is
  about lengths and area).

## Left out, and why

- `reference-dot-product`, the vector-with-bivector figures: in the plane the result is
  a quarter turn, already marked with the right-angle square; in space the angle between
  `w` and the plane came out too small to read among the grid, the axes and five arrows,
  so it was removed after rendering.
- `reference-scalar-product-contractions` has no figure.
- The matplotlib and OpenGL demo notebooks (`displayg2areas` and the like) are not ePiX
  figures and were not touched.

## Finding

In space figures the `e_2` label often falls inside or beside the sector of two vectors
near the floor (`reference-wedge-product`, `reference-angle-area-volume`). Both stay
readable; moving the basis labels is a change to `scene3d.basis_vectors3` that would
affect every space figure.

## Verification

Every changed figure was rendered and looked at. `entrypoint/format.sh`,
`pyright notebooks/` and `pytest -m "not slow"` passed.
