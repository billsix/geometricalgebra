# Integral approximation in the 2D grapher: rectangles and an ImGui table of the terms

**Done:** 2026-12-31, on branch `double-integral-grapher`. The maintainer saw it and
accepted it the same day ("that's exactly what I wanted"; William Emerison Six
<billsix@gmail.com>, 2026-12-31).

## What was asked

A 2D grapher that also shows an integral approximation by rectangles, with an ImGui
window listing each rectangle's values and an entry for the sum over the whole interval;
and, as its last step, to use what it showed to correct the half-built double-integral
task (`tasks/double-integral-grapher.md`).

It was asked for because the first pass at the double integral had been built as a new
1,574-line program that imported neither grapher. `grapher2d.run(functions, title)` gave
a caller no way to draw anything extra or add a window, so "reuse the grapher" could
only be done by copying it. This task made the one-variable case on the real grapher
first.

## What was built

- **A layer hook on the 2D grapher.** `grapher2d.run(functions, title, layers=())`. A
  `Layer` is three functions: `setup(tools)`, `draw(w, h)`, `windows()`. `LayerTools`
  lends the grapher's functions, view and mesh helpers. With no layers the grapher
  behaves as before.
- **`src/gacalc/gl/integral_approximation.py`.** The numbers are pure, doctested
  functions (`partition`, `RectangleTerm`, `rectangle_terms`, `rectangle_sum`, the fill
  and outline builders). `layer(state, window_title, show_controls)` draws the
  rectangles under the chosen function and the "Integral approximation" window: the
  controls (function, `a`, `b`, `n`, sample point), `dx`, a table with one row per
  rectangle (`i`, `x_i`, `dx`, `f(x_i)`, `f(x_i) * dx`), and the sum. Clicking a row
  picks out its rectangle.
- **`examples/integral_approximation.py`**, the runner.
- **`tools/integral_approximation_render_probe.py`**: a headless picture of one frame,
  with or without Dear ImGui, and a `diff` that prints the box of changed pixels.
- **A widget-ID test** for the window in `tests/test_gl_widget_ids.py`, drawn with no GL
  context.
- **Documents:** `tasks/reference/gl-toolkit.md` (the hook, the constant-alpha fill, the
  layer's design, the probe, `imgui.ini`), `CHANGELOG.md` `[Unreleased]`, the
  `gacalc.gl` entry in `CLAUDE.md`.

How it works and why is in `tasks/reference/gl-toolkit.md`, "The graphing calculators".

## How it was done: seven working states

Each was a state of the tree in which the program ran and showed one more thing, with a
check, and ended in one unsigned commit. The list was committed first (`d1b4cf34`),
before any code.

1. **A layer can draw on the 2D grapher** (`f434bbed`). Check: `examples/grapher2d.py`
   ran 12 s under Xvfb (exit 137, no traceback); the suite passed.
2. **The numbers, with no window** (`8b005e90`). Check: the doctests. For `f(x) = x` on
   `[0, 1]` in 4 parts the sum is 0.375 at the left endpoints, 0.5 at the midpoints and
   0.625 at the right endpoints.
3. **Rectangles under the curve** (`f1a83c1a`). Check: the probe's picture with the
   layer differed from the one without it in columns 959..1095 and rows 417..540 of
   1920x1080, which is `[0, 2]` wide and the tallest rectangle high, and nowhere else.
4. **The window of values** (`301663f2`). Check: the widget-ID test; the with-ImGui
   picture showed the rows 0.5, 0.559017, 0.707107, 0.901388 and the sum 2.66751.
5. **A selected row** (`863bff22`). Check: with term 2 selected, 3,395 pixels changed,
   all inside that rectangle.
6. **Documents** (`e16c5da8`). Check: the format gate's steps exited 0; 2743 passed, 2
   skipped (`pytest -m "not slow"`).
7. **The double-integral task brought up to date** (`f77c1205`).

## Decisions

By the maintainer (William Emerison Six <billsix@gmail.com>, 2026-12-31):

1. The window's values are three columns per rectangle, the width `dx`, the height
   `f(x_i)` and the area `f(x_i) * dx`, and one entry for the sum over the whole
   interval.
2. The approximation is a layer in its own module with its own runner;
   `examples/grapher2d.py` and the grapher's behavior without layers stayed as they
   were. This was left to the agent's recommendation, chosen because the double integral
   needs the hook either way.

By the agent, within the design: the layer is a dataclass of three callables; the depth
test is off while layers draw; the fill is translucent by a constant blend factor; rows
are selectable; `n` runs 1 to 200.

## What differed from the design, and what was found

- `RectangleTerm.start`, not `left`: with `b < a` that edge is on the right.
- `draw_mesh`'s primitive is typed `int`: `ty` rejects `_pipeline.GLenum` where
  PyOpenGL's stub wants `int`.
- The translucent fill needed no fallback: the constant-alpha blend works under Mesa
  llvmpipe.
- The probe gained the `diff` subcommand and the choice of a picture with or without
  Dear ImGui.
- `imgui.ini` in the working directory moves windows between runs; the first with-ImGui
  picture showed the window where an earlier run had left it. The probe now runs in an
  empty directory. The widget-ID test's frame wrote an `imgui.ini` into the repository
  once it drew a real window; its context now has no settings file.

## What no check covered

Every check ran under Xvfb with software GL, and none clicked or typed in the window
(the probe's `select=I` sets the state a click sets). The maintainer ran it on his own
display afterwards.

## Left out on purpose

A SymPy exact value beside the sum; unequal partitions, the trapezoid rule and Simpson's
rule; any split viewport or change to `grapher3d`; typing a function in at run time.
