# Reference page on magnitude: a Pythagoras figure for a vector, and the wedge as base times height

**Status:** decided, ready to implement — needs go-ahead to start
**Priority:** 4
**Difficulty:** 3
**Created:** 2026-11-30 (William Emerison Six <billsix@gmail.com>)

## BLUF

Two changes to the figures of `notebooks/reference-magnitude.py`, asked for by the maintainer on
2026-11-30. (1) A new figure for the magnitude of a vector, drawn the way a high-school student knows the
Pythagorean theorem: the vector as the hypotenuse of a right triangle whose legs are its two coordinates.
(2) The existing figure for the magnitude of the wedge gains the rejection of `b` from `a`, drawn as the
height of the parallelogram, and states the area as base times height. Done = both figures are on the
page, the formula of decision 1 is the one shown, and `make format`, `make check-notebooks`,
`make docs` pass.

## Context

- The page: `notebooks/reference-magnitude.py`. Plane section: "A vector" (code only, no figure),
  "A bivector", "A versor", then one figure (`scene_around`, two vectors, the turn mark, the filled
  parallelogram, and three `note` labels: `|a|`, `|b|`, `|a ^ b|` with their values).
- Figure helpers: `src/gacalc/epixscene/frame_scene.py` (`arrow`, `dashed_arrow`, `line`, `note`, `patch`,
  `right_angle`, `angle_mark`), re-exported by `bootstrap_live`. The scenes rule the coordinate grid by
  default, so the legs of the Pythagoras triangle lie on grid lines the reader can count.
- Figure rules (`tasks/reference/book-and-docs-pipeline.md`, "Figure conventions"): every right angle
  gets its square, so the triangle's corner and the foot of the rejection are both marked; a magnitude
  figure passes `unit_circle=True`.
- Colours used across the book: projections green, rejections blue, results purple.
- A figure that already draws a rejection as a height with its right angle:
  `notebooks/reference-geometric-product.py`, plane figure.
- The mathematics. For the vector: `|a|^2 = a_1^2 + a_2^2`. For the wedge: `a * rej_a(b) = a ^ b`
  (`a * proj_a(b)` is the dot product, a plain number), so `|a ^ b| = |a| * |rej_a(b)|`, base times
  height. Lean: `mul_eq_proj_dot_add_reject_wedge` in `proofs/GacalcProofs/StandardPosition.lean`.

## Plan

1. Under "A vector" in the plane section: a figure with the vector `a` as hypotenuse, a leg `a_1 * e_1`
   along the axis and a leg `a_2 * e_2` up from its end, the right-angle square at the corner, each side
   labelled with its length, and one line of prose giving `|a|^2 = a_1^2 + a_2^2`. No squares on the
   sides (decision 2).
2. In the wedge figure: add `rej_a(b)` in blue from the foot of the projection up to the tip of `b`, the
   right angle at its foot, its length as a label, and the formula of decision 1 in the prose and,
   if it fits, in the figure.
3. Execute, look at both figures for label collisions, run the gates and the book build.

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-30; each item lists every option that was on the table.

1. **Which formula goes with the wedge figure?**
   - (a) `|a ^ b| = |a * rej_a(b)| = |a| * |rej_a(b)|`, what the rejection drawn as the height shows.
     **Chosen.**
   - (b) `|a ^ b| = |a * proj_a(b)|`, as the request first read. Rejected: `a * proj_a(b)` is the dot
     product, so the equation is false in general; the maintainer confirmed `proj` was a typing slip.
2. **How much of the classic Pythagoras picture?**
   - (a) The right triangle with labelled legs and hypotenuse. **Chosen**: it stays small, and the grid
     already shows the lengths.
   - (b) Also the three squares built on the sides, the textbook picture of the theorem. Rejected: it
     needs a much larger box.
3. **A Pythagoras figure for the space vector too?**
   - (a) Plane only. **Chosen.**
   - (b) Also in space, where the theorem is applied twice. Rejected for this task.

This task was written as a task, not done on the spot, although the request said "make a picture": the
formula of item 1 needed confirming first, and the maintainer then said to update the tasks and not do them
yet.
