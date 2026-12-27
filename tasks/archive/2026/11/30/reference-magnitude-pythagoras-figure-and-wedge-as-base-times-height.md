# Reference page on magnitude: a Pythagoras figure for a vector, and the wedge as base times height

**Done:** 2026-11-30, asked for the same day by William Emerison Six <billsix@gmail.com>

## What was asked

Two changes to the figures of `notebooks/reference-magnitude.py`, asked for by the
maintainer on 2026-11-30. (1) A new figure for the magnitude of a vector, drawn the way
a high-school student knows the Pythagorean theorem: the vector as the hypotenuse of a
right triangle whose legs are its two coordinates. (2) The existing figure for the
magnitude of the wedge gained the rejection of `b` from `a`, drawn as the height of the
parallelogram, and stated the area as base times height. Done meant that both figures
were on the page, the formula of decision 1 was the one shown, and `make format`,
`make check-notebooks` and `make docs` passed.

## Background

- The page: `notebooks/reference-magnitude.py`. Plane section: "A vector" (code only, no
  figure), "A bivector", "A versor", then one figure (`scene_around`, two vectors, the
  turn mark, the filled parallelogram, and three `note` labels: `|a|`, `|b|`, `|a ^ b|`
  with their values).
- Figure helpers: `src/gacalc/epixscene/frame_scene.py` (`arrow`, `dashed_arrow`,
  `line`, `note`, `patch`, `right_angle`, `angle_mark`), re-exported by
  `bootstrap_live`. The scenes rule the coordinate grid by default, so the legs of the
  Pythagoras triangle lie on grid lines the reader can count.
- Figure rules (`tasks/reference/book-and-docs-pipeline.md`, "Figure conventions"):
  every right angle gets its square, so the triangle's corner and the foot of the
  rejection are both marked; a magnitude figure passes `unit_circle=True`.
- Colours used across the book: projections green, rejections blue, results purple.
- A figure that already draws a rejection as a height with its right angle:
  `notebooks/reference-geometric-product.py`, plane figure.
- The mathematics. For the vector: `|a|^2 = a_1^2 + a_2^2`. For the wedge:
  `a * rej_a(b) = a ^ b` (`a * proj_a(b)` is the dot product, a plain number), so
  `|a ^ b| = |a| * |rej_a(b)|`, base times height. Lean:
  `mul_eq_proj_dot_add_reject_wedge` in `proofs/GacalcProofs/NaturalBasis.lean`.

## What was done

- `notebooks/reference-magnitude.py`, under "A vector": the plot values and a Pythagoras
  figure. `a_1` along `e_1` in green, `a_2` up from its end in blue, the right angle
  marked, `a` as the hypotenuse, each side labelled with its length, on the grid with
  the unit circle. The prose gives `|a|^2 = a_1^2 + a_2^2`.
- Under "A bivector": `a * rej_a(b)` is shown equal to `a ^ b` with `show_difference`,
  followed by the displayed formula `|a ^ b| = |a * rej_a(b)| = |a| * |rej_a(b)|`.
- The wedge figure draws the rejection in blue from its foot on `a` to the tip of `b`,
  with the right angle and its length. At the plot values the reader can check base
  `sqrt(5)` times height `sqrt(5)/2` equals the area `5/2`.
- **Plot value changed:** `a` is `(2, 1)` instead of `(2, 0.5)`, so the triangle's legs
  are whole numbers and it is not a sliver.
- **Label placement:** the rejection's label first ran across the arrowhead of `a`; it
  sits above the tip of `b`, and the area label moved inside the parallelogram to the
  right of the height.
- Checked: the notebook formats, lints, type-checks and executes; both figures were
  looked at. The gates and the book build were run once for the whole batch of four
  tasks.

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-30; each item lists every
option that was on the table.

1. **Which formula goes with the wedge figure?**
   - (a) `|a ^ b| = |a * rej_a(b)| = |a| * |rej_a(b)|`, what the rejection drawn as the
     height shows. **Chosen.**
   - (b) `|a ^ b| = |a * proj_a(b)|`, as the request first read. Rejected:
     `a * proj_a(b)` is the dot product, so the equation is false in general; the
     maintainer confirmed `proj` was a typing slip.
2. **How much of the classic Pythagoras picture?**
   - (a) The right triangle with labelled legs and hypotenuse. **Chosen**: it stays
     small, and the grid already shows the lengths.
   - (b) Also the three squares built on the sides, the textbook picture of the theorem.
     Rejected: it needs a much larger box.
3. **A Pythagoras figure for the space vector too?**
   - (a) Plane only. **Chosen.**
   - (b) Also in space, where the theorem is applied twice. Rejected for this task.

This task was written as a task, not done on the spot, although the request said "make a
picture": the formula of item 1 needed confirming first, and the maintainer then said to
update the tasks and not do them yet.
