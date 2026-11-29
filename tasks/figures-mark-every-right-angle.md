# Figures: mark every right angle with the right-angle square

**Status:** proposed — needs go-ahead (the rule for new figures is already written; the sweep is not started)
**Priority:** 4
**Difficulty:** 4
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)

## BLUF

Any diagram in this project that contains a 90 degree angle the reader is meant to see should draw the
right-angle square at it. The rule for new figures was written on 2026-11-29 in
`tasks/reference/book-and-docs-pipeline.md` ("Figure conventions"), with a pointer from `CLAUDE.md`. This task is
the sweep over the figures that exist. Done = every figure has been checked, each right angle is marked or has
a recorded reason, and `make format`, `make check-notebooks`, `make test` and `make docs` pass.

## The request (2026-11-29, the maintainer's words)

> make sure that for diagrams drawn in this project, that anything that has a 90 degrees angle, has that symbol
> drawn to make it clear, and update CLAUDE.md or a reference doc to make sure that happens in the future

## Context

- Four helpers draw the square today: `frame_scene.right_angle(corner=, toward_a=, toward_b=)` (2D and 3D),
  `scene3d.right_angle_3d`, `scene2d.right_angle_marker` (at the origin) and `scene2d.right_angle_at`, all under
  `src/gacalc/epixscene/`. `bootstrap_live` re-exports `right_angle`.
- On 2026-11-29, 19 of the notebooks and 18 of the 61 prebuilt sources in `book/figures/epix/` call one of them.
  The rest have not been checked; many have no right angle to mark.
- Where right angles occur: a rejection against its projection; a normal against its plane; a dual vector
  against its bivector; the cross product against both factors; the columns of an orthogonal frame (`w_i`,
  `u_i` in the QR notebooks); a reflection's mirror against its normal; the dropped perpendiculars of the
  trigonometry and Pythagoras figures; the reciprocal frame (`a^1` perpendicular to `a_2`).
- Not every figure is ePiX: check the matplotlib and OpenGL demo notebooks and any remaining hand-drawn SVG
  under `book/docs/` too.

## Plan

1. List every figure source: `book/figures/epix/*.py`, each figure cell in `notebooks/*.py`, static images
   under `book/docs/`.
2. For each, render it and look. Mark each right angle; where the basis vectors `e_1`, `e_2`, `e_3` meet at the
   origin, follow the answer to question 1.
3. Consider merging the four helpers into the one in `frame_scene`, keeping the old names as thin callers.
4. Record the per-figure result (marked / none present / skipped, why) in this task.

## Open questions

1. Should the right angle between the standard basis vectors at the origin be marked in every figure, or only
   where the figure is about perpendicularity? Recommendation: only where it is the subject; a square at the
   origin of every figure adds clutter, and the *One Dimension* chapter is trying to make the reader stop
   assuming perpendicular axes.
