# Figures: show the angle wherever a dot product is drawn, and the turn direction wherever a wedge is drawn

**Status:** proposed — needs go-ahead
**Priority:** 4
**Difficulty:** 4
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)

## BLUF

Every figure in the book that illustrates a dot product should also draw the angle between the two vectors, the
way the plane figure of `notebooks/reference-angle-area-volume.py` draws its purple wedge labelled θ. Every
figure that illustrates a wedge product should draw the same angle and, in addition, a mark showing the turn
from the first vector to the second, since the order of the factors gives the wedge its sign. Done = each figure
on the list below has the marks (or a written reason it cannot), the helpers that draw them live in
`src/gacalc/epixscene/`, and `make format`, `make check-notebooks`, `make test` and `make docs` pass.

## The request (2026-11-29, the maintainer's words)

> anything that shows a dot product, it should also show the angle, like how reference-angle-area-volume.html
> shows an angle with a different color, and same thing for the wedge, and for the wedge one, make sure to show a
> direction that indicates going from the first vector to the second one.

## Context

- The model: `notebooks/reference-angle-area-volume.py`, the "remove-input" figure cell under "## The plane". It
  calls `gacalc.epixscene.scene2d.wedge(start=, finish=, text=)`, a purple filled sector at the origin with its
  label in purple. That helper is 2D, sits at the origin, and has no arrowhead.
- There is no 3D angle helper. In space the sector lies in the plane of the two vectors: with unit vectors
  `u` along the first and `n` along the rejection of the second from the first, the arc is
  `r * (cos(t) * u + sin(t) * n)` for `t` from 0 to θ, drawn as an `epix.Path` like the 2D one.
- ePiX figures come from two places: live cells in `notebooks/*.py`, and the 61 prebuilt sources in
  `book/figures/epix/*.py` (rendered by `tools/render_epix_figures.py`). Both are in scope.
- Rules for figure code in notebooks (keyword arguments, typed bindings, the "remove-input" tag on reference
  notebooks): `tasks/reference/demo-and-book-notebooks.md`.

## Plan

1. Add two helpers next to `frame_scene.right_angle` (2D and 3D in one, as `right_angle` is):
   an angle sector between two vectors given as points, and a turn mark, the same arc ending in an arrowhead
   at the second vector. Keep `scene2d.wedge` working, or reimplement it on the new helper.
2. Build the list of figures. Starting points, to be read one by one and not trusted as complete:
   - dot product: `bash -c "grep -ln \"\\.dot(\" notebooks/*.py"` (21 files on 2026-11-29), narrowed to the
     ones whose figure shows the two vectors of a dot product; plus the prebuilt figures used by
     `book/docs/` pages that teach the dot product.
   - wedge: notebooks whose figure draws the parallelogram of two vectors (`patch(corners=[origin, a, a + b,
     b])`), among them `reference-wedge-product.py`, `reference-angle-area-volume.py`,
     `reference-cross-product.py`, `product-from-projection.py`, `projection.py`, `displayg2areas.py`.
3. Add the marks figure by figure, checking each rendered image for label collisions (the previous batch found
   many; see `tasks/archive/2026/11/29/reference-notebooks-per-operation-replace-cheat-sheets.md`).
4. Write the rule into `tasks/reference/book-and-docs-pipeline.md`, section "Figure conventions", so new figures
   follow it.

## Open questions

1. For the turn mark on a wedge figure: (a) one sector with an arrowhead on its arc, serving as both the angle
   and the direction, or (b) the plain angle sector plus a separate curved arrow inside the parallelogram?
   Recommendation: (a), one mark, less clutter.
2. Should a figure that shows the geometric product of two vectors (dot plus wedge) get the wedge treatment?
   Recommendation: yes.
