# Cayley graph, scene and GL: five quiet failures made loud or handled

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26, who decided that `CayleyGraph` rejects any
second route between two spaces, matching its docstring's "unique morphism".

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2 F15

## What changed

- **`CayleyGraph` allows one route between two spaces.** Construction rejected only a
  directed cycle; it now also rejects a diamond, a shortcut beside a longer route, the
  same edge twice and an edge from a space to itself, with `ValueError` ("has two routes
  between …"). `_assert_one_route` joins the two ends of each edge into one group and
  raises when they are already in one.
- **`cayleyscene.Timeline`:** a `CoordinateFrame` whose parent is more than one edge
  away raises a `ValueError` that names the two spaces; it was a tuple-unpacking error.
- **`Animation.ndc_tree`** lists the steps of every edge of an `InverseOperations` path
  (it listed the first edge's), the last edge walked first, and marks a step `^{-1}`
  only when its edge is walked against its arrow.
- **`gacalc.gl.matrix_stack`:** `rotate_x`, `rotate_y`, `rotate_z`, `translate`,
  `scale`, `multiply` and `planar_shadow` raise for `MatrixStack.modelview` and
  `modelviewprojection` (`_stored_top`). They used to change a temporary product and
  return.
- **`grapher2d`:** `value_or_nan` gives NaN where the plotted function has no value
  (`ArithmeticError`, `ValueError`, or a value too large for a 32-bit float);
  `sample_curve` uses it, so the curve has a gap there, and the caption is skipped when
  its anchor has no value. Another exception is a bug in the function and still stops
  the grapher.
- **`grapher3d.surface_gradient`** falls back to the central difference for
  `AttributeError` and `SympifyError` from a function that does not accept symbols, and
  for any `ArithmeticError` at a point.
- **Zero framebuffer height:** `cayley_gl.setup_orbit_view` uses aspect 1, and `labels`
  draws nothing, when the height or width is 0. Not reproduced (it needs a minimized
  window).

The first two matrix-stack and graph changes are breaking and are in `CHANGELOG.md`
`[Unreleased]` as such; the rest are under "Fixed". `tasks/reference/gl-toolkit.md` and
`CLAUDE.md`'s module layout say the same.

## A change from the plan

The plan was to show the error text in the grapher in place of the curve. A gap is what
a graphing calculator shows at a pole, needs no new interface, and could be checked
here; an error line in the window was not built.

## Checked

- Sixteen new tests: the four rejected graphs and one accepted tree
  (`tests/test_cayley_graph.py`), the two scene cases (`tests/test_cayley_scene.py`),
  the seven mutators on both derived stacks (`tests/test_matrix_stack.py`), and doctests
  on `value_or_nan`, `sample_curve` and `_stored_top`.
- The 2D grapher ran under Xvfb for 12 seconds plotting `1 / x`, `sqrt(x)` and
  `exp(100 x)` (exit 137 from the timeout, no traceback, no warning). That run found the
  caption's own call to the function, which the review had not listed.
- `pytest -m "not slow"`: 2160 passed, 2 skipped. `ruff check` and `ty check` clean; the
  format gate passed.

## Owed by the maintainer

Look at the two graphers on a real display: a curve with a gap (llvmpipe under Xvfb
captures black, so how a NaN vertex draws was not seen), and a minimized window.
