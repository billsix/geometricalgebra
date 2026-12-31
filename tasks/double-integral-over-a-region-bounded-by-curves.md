# Double integral over a region bounded by curves

**Done:** 2026-12-31

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31, while reviewing
the rectangle version: "the function could be an integral with an interval based off of
formula, for when we make the regions more complicated, like from a curve in 2d space."
It was item 5 of the list he authorized for that night.

**Built on:** `tasks/archive/2026/12/31/double-integral-grapher.md` (the rectangle).

## What was built

`python examples/double_integral.py` now offers, beside the rectangle, a triangle
(described for both orders of integration) and the region between two parabolas. For a
region bounded by curves, `\int_{a}^{b} \int_{c(x)}^{d(x)} f(x, y) \, dy \, dx`:

- the prisms fill the region, stepping along its boundary, and the boundary is drawn on
  the ground of the 3D pane;
- a third pane between the other two shows the region from above: the cells the prisms
  stand on, the boundary, and the selection;
- the "Double integral" window lists the regions, shows the curved limits as formulas
  and the widths as a range, and offers the other order only where the region has a
  second description;
- the formulas on the left pane carry the curved limits, and SymPy's exact value is
  shown beside the sums.

How it is put together is in `tasks/reference/gl-toolkit.md` ("Double integral over a
region bounded by curves").

## Decisions

The maintainer's (William Emerison Six <billsix@gmail.com>, 2026-12-31), each the
agent's recommendation, taken:

1. The limit curves get a third, top-down 2D pane, beside the outline on the ground of
   the 3D pane.
2. A region is picked from the runner's list, as a surface is; limits are not typed.

The agent's, made during the work while the maintainer was away, for him to overrule:

1. **A limit is a number or a function** (`Bound`), in the same four parameters the
   rectangle version had, in place of a second family of functions for regions.
2. **The inner limits are read at each outer part's sample point,** so an outer part's
   prisms share one inner width and the "Inner sum" window's rows stay equal parts. The
   prisms therefore step along the boundary and do not follow it.
3. **The top-down pane draws the prisms' cells, not the two limit curves as plotted
   functions.** A region whose inner variable is `x` has curves that are not functions
   of `x`; cells and an outline are in the `x, y` plane for either order.
4. **The third pane appears only when the runner passes regions,** so a rectangle-only
   program keeps its two panes; and the three panes are side by side (30%, 18%, the
   rest), because the tables cover the bottom third of the window.
5. **The other order is a second `Region` the author writes** (`other_order`); nothing
   inverts a curve.
6. **A part where the upper curve is below the lower one** is not treated: it would
   contribute with a negative width, as the integral does. Neither example region has
   one.

## Checks

- `tests/test_gl_double_integral.py`: for three regions (under a line, between two
  parabolas, the triangle with `x` innermost) and three sample points, the prisms' sum,
  the outer sum of inner sums and the sum of the discrete reduced values agree with a
  double loop written in the test, and every prism stands between the two curves at its
  part's sample point; `x * y` over the triangle integrates to 2 in both descriptions;
  the exact value between the parabolas is the one SymPy gives the integral written out
  in the test; the window draws with each region and no GL context.
- Pictures taken headless (`tools/double_integral_render_probe.py ... region=K`, private
  Xvfb, llvmpipe) of each region, with and without a selection and with the TeX labels,
  and looked at.
- The nine pictures of the graphers and the two-pane rectangle run are byte-identical to
  the ones from before the task.
- `entrypoint/format.sh` exits 0; `pytest -m "not slow"`: 2,835 passed, 2 skipped, 15
  deselected.
- Not checked: a click on the region list or a radio button, dragging and zooming the
  third pane, a real display, `make test-full`.

## Known flaws

- In the three-pane layout the left pane's vertical axis label sits on the first formula
  line.
- That axis is labeled `y` though it measures `g`; so it was in the rectangle version.
- With the sample point at an end where the two curves meet (the left endpoint of the
  region between the parabolas), that outer part's prisms have no width.
- A typed `a` or `b` outside the interval a region was written for is accepted.

## Commits

`413ad4ed` (the numbers), `72a0f2ea` (the region picker and the outline), `5b62d936`
(the top-down pane and the formula doctest), then the documents with this record.
