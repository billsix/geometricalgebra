# Reference page on the reverse: draw the reverse in the plane

**Done:** 2026-11-30, asked for the same day by William Emerison Six <billsix@gmail.com>

## What was asked

`notebooks/reference-reverse.py` had no figure and said so ("The reverse changes signs
and draws nothing"). The maintainer wanted the plane section to show the reverse: the
same picture twice, the two vectors and their parallelogram, with the arrow on the angle
going from the first vector to the second in one and from the second to the first in the
other. Done meant that the plane section drew that pair, the sentence saying the page
had no figure was replaced, and `make format`, `make check-notebooks` and `make docs`
passed.

## Background

- The page: `notebooks/reference-reverse.py`. Its plane section builds `a` and `b` with
  `g2.G.symbolic_vector(prefix=...)`, then `B = a ^ b` and `R = a * b`, and shows
  `B.reverse()`, `R.reverse()` and that `R.reverse()` equals `b * a`. The intro
  paragraph ends with the "no figure" sentence, which has to change.
- The arrow on the angle already exists:
  `frame_scene.angle_mark(first=, second=, text=, turn=True)` draws the purple sector
  with an arrowhead at `second`. Swapping `first` and `second` is the whole difference
  between the two pictures. The rule that a wedge or geometric-product figure shows this
  turn is in `tasks/reference/book-and-docs-pipeline.md`, "Figure conventions".
- A figure to copy: the plane figure of `notebooks/reference-wedge-product.py` (two
  vectors, the filled parallelogram, the turn mark), drawn with
  `bootstrap_live.scene_around`. Plot values come from `nbdisplay.values_for(a, [...])`
  and are substituted with `at_values`.
- Live figures are one per cell, so "the same picture forwards and backwards" is two
  figures in two consecutive cells, each under one sentence. Reference-page rules:
  `tasks/reference/demo-and-book-notebooks.md`; the scenes now rule the coordinate grid
  by default.
- The reverse leaves the scalar part of `a * b` (the dot product) alone and negates the
  bivector part. In the picture that is: same vectors, same angle, same area, opposite
  sense of turn. The prose under the second figure should say that in one sentence.

## What was done

- `notebooks/reference-reverse.py`, under "A versor": a plot-values cell and two figures
  at the same values. The first shows `a * b` with the turn mark from `a` to `b`; the
  second shows `b * a`, identical except that `angle_mark` is called with the two
  vectors swapped. The sentence under the second says what stays (vectors, angle, area,
  so the plain number) and what changes (the sense of the turn, so the sign of the
  bivector part).
- The intro no longer says the page has no figure.
- Checked: the notebook formats, lints, type-checks and executes; both figures were
  looked at. The gates and the book build were run once for the whole batch of four
  tasks.

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-30; each item lists every
option that was on the table.

1. **Where do the two figures go?**
   - (a) Under "A versor", next to where the page shows that `R.reverse()` equals
     `b * a`. **Chosen**: the order of a product is what the page's formula is about.
   - (b) Under "A bivector", next to `B.reverse() = -B`. Rejected.
2. **A figure for the space section too?**
   - (a) Plane only, as asked. **Chosen.**
   - (b) The same pair in space as well, for `p ^ q` and `p * q`. Rejected for this
     task.
3. **The pages that teach the reverse** (`bootstrap-rotation-from-product`,
   `blade-square-sign`):
   - (a) Leave them for now. **Chosen.**
   - (b) Add the pair there too. Rejected for this task.
