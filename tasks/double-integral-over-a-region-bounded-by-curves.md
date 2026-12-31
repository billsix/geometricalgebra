# Double integral over a region bounded by curves

**Status:** proposed — needs go-ahead; start after `tasks/double-integral-grapher.md`
closes

**Priority:** 5

**Difficulty:** 7

**Started:** 2026-12-31

**Depends on:** `tasks/double-integral-grapher.md`, milestones 8 to 11 (the shared
selection, and the formula code that takes the inner limits as expressions).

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
  `run` and its `sync`); `tasks/double-integral-grapher.md`, "The region described by
  formulas".
- **The rule that shaped the rectangle version holds here:** the real graphers with
  layers and panes added, never a new renderer; numbers in ImGui windows; every sum
  checked against another way of computing it.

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

## Open questions

1. Should the region's limit curves be shown in (a) a third, top-down 2D pane, or (b)
   only as the outline on the ground of the 3D pane? Recommended: (a).
2. Should a region be picked from the runner's list (a), or should the limits be typed
   as formulas into the window and parsed (b)? Recommended: (a); parsing typed text is
   its own task.

## Milestones (to be fixed at go-ahead)

1. `Region`, and the numbers: `prism_terms`, `reduced_at`, `inner_sum_terms` over
   varying inner limits; the three-sums test for two curved regions.
2. Prisms over the region in the 3D pane, and its outline on the ground.
3. The windows: per-part `dy`, the region picker.
4. The formulas with curved limits; SymPy's exact value.
5. The top-down pane (if question 1 is (a)).
6. Documents and the whole gate.
