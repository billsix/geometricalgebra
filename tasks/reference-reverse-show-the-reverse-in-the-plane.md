# Reference page on the reverse: draw the reverse in the plane

**Status:** decided, ready to implement — needs go-ahead to start
**Priority:** 4
**Difficulty:** 2
**Created:** 2026-11-30 (William Emerison Six <billsix@gmail.com>)

## BLUF

`notebooks/reference-reverse.py` has no figure and says so ("The reverse changes signs and draws nothing").
The maintainer wants the plane section to show the reverse: the same picture twice, the two vectors and
their parallelogram, with the arrow on the angle going from the first vector to the second in one and from
the second to the first in the other. Done = the plane section draws that pair, the sentence saying the
page has no figure is replaced, and `make format`, `make check-notebooks`, `make docs` pass.

## Context

- The page: `notebooks/reference-reverse.py`. Its plane section builds `a` and `b` with
  `g2.G.symbolic_vector(prefix=...)`, then `B = a ^ b` and `R = a * b`, and shows `B.reverse()`,
  `R.reverse()` and that `R.reverse()` equals `b * a`. The intro paragraph ends with the "no figure"
  sentence, which has to change.
- The arrow on the angle already exists: `frame_scene.angle_mark(first=, second=, text=, turn=True)` draws
  the purple sector with an arrowhead at `second`. Swapping `first` and `second` is the whole difference
  between the two pictures. The rule that a wedge or geometric-product figure shows this turn is in
  `tasks/reference/book-and-docs-pipeline.md`, "Figure conventions".
- A figure to copy: the plane figure of `notebooks/reference-wedge-product.py` (two vectors, the filled
  parallelogram, the turn mark), drawn with `bootstrap_live.scene_around`. Plot values come from
  `nbdisplay.values_for(a, [...])` and are substituted with `at_values`.
- Live figures are one per cell, so "the same picture forwards and backwards" is two figures in two
  consecutive cells, each under one sentence. Reference-page rules:
  `tasks/reference/demo-and-book-notebooks.md`; the scenes now rule the coordinate grid by default.
- The reverse leaves the scalar part of `a * b` (the dot product) alone and negates the bivector part.
  In the picture that is: same vectors, same angle, same area, opposite sense of turn. The prose under
  the second figure should say that in one sentence.

## Plan

1. Add a plot-values cell and two figure cells to the plane section: the first with
   `angle_mark(first=P_A, second=P_B, turn=True)` and the parallelogram labelled for `a * b`, the second
   identical except `angle_mark(first=P_B, second=P_A, turn=True)` and the label for `b * a`.
2. Replace the "no figure" sentence in the intro.
3. Execute the notebook, look at both figures, run the gates and the book build.

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-30; each item lists every option that was on the table.

1. **Where do the two figures go?**
   - (a) Under "A versor", next to where the page shows that `R.reverse()` equals `b * a`. **Chosen**: the
     order of a product is what the page's formula is about.
   - (b) Under "A bivector", next to `B.reverse() = -B`. Rejected.
2. **A figure for the space section too?**
   - (a) Plane only, as asked. **Chosen.**
   - (b) The same pair in space as well, for `p ^ q` and `p * q`. Rejected for this task.
3. **The pages that teach the reverse** (`bootstrap-rotation-from-product`, `blade-square-sign`):
   - (a) Leave them for now. **Chosen.**
   - (b) Add the pair there too. Rejected for this task.
