# Double integral over a region bounded by curves

**Status:** in progress — started 2026-12-31 under the maintainer's overnight go-ahead
(it is item 5 of that night's list); the build notes are at the end

**Priority:** 5

**Difficulty:** 7

**Started:** 2026-12-31

**Depends on:** `tasks/archive/2026/12/31/double-integral-grapher.md`, done 2026-12-31
(the shared selection, and the formula code that takes the inner limits as expressions).

## BLUF

The double-integral grapher integrates over a rectangle. This task lets the inner limits
depend on the outer variable, `\int_{a}^{b} \int_{c(x)}^{d(x)} f(x, y) \, dy \, dx`, so
a student sees a region bounded by curves: its outline, the prisms that fill it, the
formulas with their limits written out, and sums that still agree. Done means the
example program has at least two such regions (under a line, between two parabolas), the
three sums agree in a test for each, and SymPy's exact value is shown beside them.

## Context

- **Asked for by** the maintainer (William Emerison Six <billsix@gmail.com>, 2026-12-31)
  while reviewing the rectangle version: "the function could be an integral with an
  interval based off of formula, for when we make the regions more complicated, like
  from a curve in 2d space."
- **Read first:** `tasks/reference/gl-toolkit.md` ("A window is a list of panes",
  "Double integral"); `src/gacalc/gl/double_integral.py` (`DoubleIntegralState`,
  `prism_terms`, `reduced_at`, `inner_sum_terms`, `_reduced_expression`, `prism_layer`,
  `run` and its `sync`, `continuous_formulas`, `iterated_integral_latex`); "What the
  rectangle version left ready" below.
- **The rule that shaped the rectangle version holds here:** the real graphers with
  layers and panes added, never a new renderer; numbers in ImGui windows; every sum
  checked against another way of computing it.

## What the rectangle version left ready

- **`iterated_integral_latex(integrand, outer, inner)` takes each limit as a SymPy
  expression,** and its doctest typesets `y` from `x^2` to `2 * x`.
  `continuous_formulas` and `_reduced_expression` still take the rectangle's four floats
  and make constant limits from them; they are what this task changes.
- **The numbers are floats:** `DoubleIntegralState` keeps `a, b, c, d`.
- **The selection** (`Selection`, `draw_terms_table`, `selected_parts`) works per outer
  part and per prism, and does not assume the inner parts are the same width from one
  outer part to the next.
- **The plot is right-handed:** a layer's vertices go through `in_world`
  (`grapher3d.world_point`: the plot's `y` is world minus `z`). A new builder (the
  region's outline on the ground) must use it.
- **Not ready:** `dy` then differs from one outer part to the next. The "Prisms" table
  has a `dy` column per row; the "Double integral" window's single `dy` line does not.
  `prism_terms`, `reduced_at` and `inner_sum_terms` take one `c` and `d`; they must take
  the limits at each outer sample point. Swapping the order of integration needs the
  region described the other way round, which SymPy cannot always do.

## What changes from the rectangle

- **The region is authored like an integrand.** A `Region` beside each surface: the
  outer interval `[a, b]` as numbers and the inner limits as ordinary Python functions
  of the outer variable (`lower=lambda x: x * x`, `upper=lambda x: x`), with no `float`
  casts, so SymPy can read them and the numeric code can call them. A rectangle is the
  region whose limits ignore their argument.
- **`dy` differs from one outer part to the next:** `(d(x_i) - c(x_i)) / ny`, read at
  the outer part's sample point. `prism_terms`, `reduced_at` and `inner_sum_terms` take
  the limits at each outer sample. The "Prisms" table already has a `dy` column per row;
  the "Double integral" window's single `dy` line becomes a range, or the selected
  part's.
- **A part where `d(x_i) < c(x_i)`** contributes with a negative `dy`, as the integral
  does; say so in the window, and decide whether the example regions avoid it.
- **The controls.** `a` and `b` stay editable. `c` and `d` are formulas: shown, not
  typed, in the first version (a region is picked from the runner's list, as a surface
  is).
- **Seeing the region.** Its outline on the ground of the 3D pane (the two limit curves
  and the two end segments), under the prisms. The limit curves themselves, `c(x)` and
  `d(x)` against `x`, need a top-down view: the left pane's vertical axis is `g`, not
  `y`. A third pane (a second `grapher2d.open_pane`, plotting the two limits with the
  region between them filled and the selected outer part's inner interval marked) is the
  natural place; `cayley_gl.run_panes` takes any number of panes and a layout.
- **The formulas** come from the code milestone 10 of the rectangle task builds, which
  already takes limits as expressions; here they stop being constants.
- **The other order of integration** needs the region described the other way round (`x`
  between two functions of `y`). SymPy cannot always invert a limit curve. First
  version: a region is authored for one order, and may carry a second description for
  the other; the radio button is disabled when it has none.
- **The exact value:** `_reduced_expression` with the limit expressions. Cache on the
  region, not on four floats.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

Both were the agent's recommendations, which he took.

1. **The limit curves get a third, top-down 2D pane,** beside the outline on the ground
   of the 3D pane. Why: the left pane's vertical axis is `g`, not `y`, so nothing else
   shows `c(x)` and `d(x)` as curves.
2. **A region is picked from the runner's list,** as a surface is. Typing limits as
   formulas and parsing them is not part of this task.

## Milestones

1. `Region`, and the numbers: `prism_terms`, `reduced_at`, `inner_sum_terms` over
   varying inner limits; the three-sums test for two curved regions.
2. Prisms over the region in the 3D pane, and its outline on the ground.
3. The windows: per-part `dy`, the region picker.
4. The formulas with curved limits; SymPy's exact value.
5. The top-down pane.
6. Documents and the whole gate.

## Build notes (2026-12-31)

### The design, as built in milestone 1

- **A limit is a number or a function of the other variable** (`Bound`). Every function
  that took `a, b, c, d` as floats takes them as `Bound`s; `bound_at(bound, other)`
  reads one as a number and `bound_expression(bound, symbol)` as a SymPy expression.
  Only one pair may be functions (`prism_terms` raises otherwise), and the outer pair
  must be numbers.
- **`Region`** (label, `lower`, `upper`, the outer interval, `inner`, and an optional
  `other_order`) is what a runner lists. `DoubleIntegralState.region` holds the one in
  use, None for the rectangle, and `bounds_of(state)` gives the four limits: the state's
  numbers, with the region's two curves in place of the inner pair.
- **`prism_terms` is the one place that cuts the region into cells.** A `PrismTerm` now
  carries its cell (`x0, x1, y0, y1`), and `rectangle_sum`, `discrete_reduced_values`,
  `build_prisms` and `build_prism_wireframe` are written on it. The inner limits are
  read at each outer part's sample point, so a part's prisms have that part's `dy`.
- **Checked:** the rectangle's nine pictures are byte-identical; for three regions
  (under a line, between two parabolas, and the triangle described with `x` as the inner
  variable) the prisms' sum, the outer sum of inner sums and the sum of the discrete
  reduced values agree with a double loop written in the test, and SymPy's exact value
  is the one computed in the test.
