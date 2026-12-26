# Figure helpers: division by zero on degenerate values, label colour, one script off the helpers

**Completed:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2 F15

## What was done

The figure helpers in `src/gacalc/epixscene/` no longer divide by zero on plot values a
reader may type, the label color no longer leaks from one helper into the next, and
`book/figures/epix/rotate_goal.py` draws with the shared scene helpers. The maintainer
approved the task on 2026-12-26 with the decision that `rotate_goal.py` was not exempt
from the shared helpers.

## The label color question

The review left it as a lead whether `epix.dot` takes the label color or the pen's. A
render settled it: with a red pen and a blue label color the dot's eepic line carries
the blue (`\color{rgb_0000ff}`). So `tasks/reference/book-and-docs-pipeline.md` was
right, and the reference doc now records the render and the rule that follows from it.

- Nine helpers set the label color and never set it back: `line_scene.graph_line`,
  `tip`, `relative_number_line`, `slanted_number_line`, `plot_row`, `turn_picture`,
  `paper_scene.carried_paper`, `labelled_triangle`, and `venn_scene`'s nested `_text`.
  Each now ends by setting it to black. `line_scene.multivector_lines` was left alone:
  it returns the finished figure, so nothing can be drawn after it.
- Three helpers drew a dot before setting the color: `plot_row` (its dot was black, or
  whatever an earlier call left; it is purple now, as its docstring said),
  `count_across` (its two dots now take the dashed line's color) and `carried_paper`
  (its origin dot is black whatever the last basis vector's color was).

## Degenerate values

- `frame_scene.right_angle` and `angle_mark` return without drawing when a direction has
  no length, and `angle_mark` also when the two directions lie on one line.
- `frame_scene.product_triangle_corners` (which `product_triangle` calls first) and
  `line_scene.slanted_number_line` raise `ValueError` ending "change the plot values": a
  triangle with a side of no length, or a number line with no direction, has no smaller
  picture to fall back to.
- The threshold is one constant, `scene2d.NO_LENGTH`.

## Hardcoded values

- `figures.one_dimension.habit` takes `values` and writes the line's equation from them;
  `notebooks/one-dimension.py` passes them.
- `figures.one_dimension.relative` computes each line's first and last whole number from
  `m` and `b`, and raises on `m = 0`. At the notebook's values the translated line now
  shows its `4` as well, which lies inside the scene.
- `figures.everything_in_2d.stretched` reads the steps along `a` from `point` and
  `image` where it had `2` and `4`, and raises when `a` and `b` are parallel.
- The coordinate-label helper in `figures/everything_in_2d.py` ends by restoring the
  scene's font size, `large`; it had set a smaller one, so the basis vectors' labels in
  those two figures are now the size they are everywhere else.

## `rotate_goal.py`

The script now calls `unit_circle_scene`, `wedge` and `vector` through
`_rotation_scene`, as `rotate1.py` to `rotate9.py` do, and takes `BACKGROUND` from
there. The picture changed in three ways: the angle's sector has the standard radius and
an arrowhead, the two vectors lost the dots at their heads, and the vector lengths and
angles come from `_rotation_scene`'s constants. It draws no relative sheet, like
`rotate1.py` to `rotate4.py`, which also show the point before any frame is chosen. The
background color is still written in `scene2d.BACKGROUND` and
`tools/render_epix_figures.py`'s `DEFAULT_BACKGROUND`: the tool must not import gacalc
to read a constant, and its comment names the other.

## Checks

- Every book figure's eepic text (50 scripts) and every figure of the eleven notebooks
  that use these helpers were captured before and after and compared by pixels. Only
  `rotate_goal` changed among the book figures. In the notebooks, 42 figures changed,
  each read side by side: dot colors (`plotting-a-table`, `one-dimension`,
  `relative-graph-paper`, `displaytransforms`, `displayg2transforms` and seven figures
  of `everything-in-2d`), the translated line's extra number, and the two figures with
  the larger basis labels.
- `tests/test_epixscene_degenerate_values.py`: 21 tests for the skipped marks, the
  errors, the values read from `values`, and the label color after five of the helpers.
- `pytest -m "not slow"`, `basedpyright notebooks` and the format gate passed.
  `make docs` was not run for this task; it is owed once before the branch is merged.

## Left

`product_triangle`'s label notation belongs to
`tasks/archive/2026/12/26/notation-sweep-notebooks-and-figure-labels.md`.
