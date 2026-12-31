# Double-integral grapher: discrete prisms, ImGui approximations, SymPy exact

**Status:** open — first pass built, architecture does not match maintainer's
intent; handed to next model

**Priority:** 4

**Difficulty:** 7

**Started:** 2026-12-30

## BLUF

A new GL program shows a double integral over a rectangle in the `e_1, e_2`
plane two ways: discretely, as a grid of prisms whose volumes sum to the
rectangle approximation, and symbolically, with SymPy integrating in one
direction then the other. The maintainer's intent is a **composition of the
two existing graphers** — `grapher2d` on the left augmented with the reduced
function's rectangles, `grapher3d` on the right augmented with prisms — both
scrollable, with the parts and summations shown in ImGui windows. What was
built instead is a bespoke split-viewport window that reuses only the
low-level plumbing and shows values as TeX billboards. The pure core and the
prism geometry are sound and keepable; the window architecture should be
rebuilt around the existing graphers. Details below, for a model picking
this up cold.

## Context

Read first: `tasks/reference/gl-toolkit.md` (import boundaries, GLFW setup,
`PYGLFW_LIBRARY`), `src/gacalc/gl/grapher3d.py` (`Surface` pattern,
`build_wireframe`/`build_solid`, `surface_gradient`'s SymPy handling,
`run()`/menubar/`frame()`), `src/gacalc/gl/grapher2d.py` (ortho 2D plotting,
`View2D`, pan/zoom/scroll), `src/gacalc/gl/cayley_gl.py` (frame steps,
`setup_orbit_view`, `setup_ortho_2d_view`), `src/gacalc/gl/_pipeline.py`
(window, shaders, `make_vbo`/`make_vao`), and
`tools/grapher3d_render_probe.py` (headless Xvfb probe pattern).

- Both existing graphers are monolithic `run()` functions: every helper
  (view setup, draw, menubar, input, `frame`) is a nested closure over one
  window, one camera/view, one full viewport, and one depth/label pass. That
  monolith shape is the central obstacle to reusing them side by side.
- `build_solid` draws a surface, not constant-height boxes. Prisms need a
  new geometry builder, though `make_vbo`/`make_vao` and the shaders carry
  it.
- `grapher3d.Surface.fn` takes gacalc `Real`, so SymPy can differentiate it;
  `float()` casts break that. Follow the same pattern.
- ImGui text has no precedent in `src/gacalc/gl/`: `imgui_md` is initialized
  in `_pipeline.py` but unused. The first pass therefore used TeX billboards
  via `LabelRenderer`; the maintainer now wants ImGui windows instead (see
  Decisions).
- No double-integral, Riemann-sum, or midpoint precedent exists in the repo.
  The math is new but elementary; the split-screen frame is the hard part.
- World mapping matches `grapher3d`: domain `x` to world `x`, domain `y` to
  world `z`, height `f` to world `y`.

## Goal

- A module under `src/gacalc/gl/` plus a thin runner in `examples/` (the
  `grapher2d.py`/`grapher3d.py` pattern), importing no GL code from
  `import gacalc` itself.
- Pure numeric and SymPy core, doctest-tested headlessly: partition,
  rectangle sum, inner-then-outer SymPy integration with caching.
- Right pane: the existing `grapher3d` view of the surface, augmented with
  prisms for an `nx` by `ny` partition.
- Left pane, always split: the existing `grapher2d` view of the reduced
  integral (`g(x) = integral of f(x, y) dy` when the inner pass is in `y`,
  `g(y)` when it is in `x`), augmented with its own rectangles.
- Both panes independently scrollable/navigable: pan and zoom on the left,
  orbit and scroll on the right, each input routed only to its own pane.
- ImGui controls for `nx`/`ny`, limits, and function choice, plus ImGui
  windows showing the parts and their summations: the inner sums, the
  reduced function, the discrete rectangle approximation, and the SymPy
  exact value, so the two sides can be compared at a glance.

## First-pass scope (decisions recorded)

Rectangle `[a, b] x [c, d]` with constant intervals for each variable;
functions authored in source as gacalc-`Real` callables, not typed in at
runtime. Always split: left 2D reduced view, right 3D surface and prisms.
The inner variable is configurable in the GUI (`dy` then `dx`, or `dx` then
`dy`). Sampling is configurable in the GUI as a fraction along each cell;
the default is the left/beginning endpoint in both directions, the calc 1
left Riemann sum analogue (sample at `(x_i, y_j)`, the smaller edge of each
cell), with `1/2` giving the midpoint. Negative `f` draws prisms downward
from the ground. No variable limits, Jacobian, or region clipping in the
first pass.

## What was built (2026-12-30/31, first pass)

Committed on branch `double-integral-grapher`: `23808c85` (this task doc),
`790c6328` (first implementation, marked `E` by git), `75531b7e` (left-pane
fix, unsigned `N`). Tree clean at handoff; format gate and the full suite
(2,737 passed, 2 skipped) green.

- `src/gacalc/gl/double_integral.py` (1,601 lines) — a self-contained
  `run()` modeled on the graphers' `run()` but importing neither
  `grapher2d` nor `grapher3d`. Pure core, doctest-verified: `partition`,
  `rectangle_sum`, `discrete_reduced_values`/`discrete_reduced_sum`,
  `reduced_at`, cached `_reduced_expression` (SymPy, bounds via
  `sympy.Rational(str(value))`, unevaluated `Integral` fallback),
  `exact_value`, `build_reduced_curve`. Geometry builders (NumPy only):
  `build_prisms` (10 triangles/cell: top + 4 sides, sides shaded 0.65,
  negative heights downward, bottom omitted), `build_prism_wireframe`,
  `build_ground_rect`, `build_surface_rect` (rectangle-domain variant,
  since `build_solid` hardcodes `DOMAIN_HALF = 6.0`),
  `build_reduced_rectangles`, `build_left_axes`. `View` dataclass:
  `a=0, b=2, c=0, d=2`, `nx=ny=4`, `inner=Y`, fractions `0.0`.
  Left pane: custom ortho, auto-fit to outer range and reduced range with
  10% padding, `view z=-100`, axes + rectangles + reduced curve.
  Right pane: `cayley_gl.setup_orbit_view`, ground, optional surface,
  prisms + wireframe. Controls are a menubar only (File/Function/Controls/
  View, sliders for limits, `nx`/`ny`, fractions; inner-variable menu
  items; `P`/`S`/`R`/`L` keys). Values appear as TeX billboards via
  `LabelRenderer`, one pass per pane. Right-pane orbit is drag/arrow/scroll,
  drag gated to right-pane pixels by `orbit_input_right`; the left pane has
  no pan/zoom/scroll and re-fits on every rebuild.
- `examples/double_integral.py` — `INTEGRANDS`: `product` (`x * y`), `cone`
  (`|x * e_1 + y * e_2|` via `Vector.magnitude()`), `bowl` (`x * x + y *
  y`); thin `run()` call.
- `tools/double_integral_render_probe.py` — Xvfb headless probe modeled on
  `tools/grapher3d_render_probe.py`: patches `View` and `cayley_gl.end_frame`,
  captures frame 6, counts non-dark pixels. Verified: left lit 164,667,
  right lit 27,756 for the default integrand.
- Docs: `tasks/reference/gl-toolkit.md` (heading + three bullets) and
  `CHANGELOG.md` `[Unreleased]` entry added.

## Bug found and fixed

The left pane rendered blank in the probe: all three left draws issued with
correct matrices, viewport, and counts and no GL errors, yet the capture
showed only the clear color. `glClear` ignores the viewport and clears the
whole framebuffer, so the right pane's clear wiped the left pane's pixels.
Fixed in `frame()` (`double_integral.py:1525`) with a scissor-test
`clear_pane()` helper used for both panes; `build_left_axes` also insets
each axis 2% of its span so the line does not fall on the window edge where
rasterization clips it. Mid-frame `glReadPixels` after each left draw
confirmed axes (1,847 lit) then rectangles (163,767) then curve (164,667)
rasterize, and the post-clear readback confirmed the left pixels survive.
The temporary debug probe was deleted; do not reintroduce it.

## What the maintainer actually wanted

In the maintainer's words (2026-12-31): something that would have a 2D
grapher on the left and a 3D grapher on the right, but augment both with
the rectangles or prisms, that both would be scrollable, because they
would actually use the 2D grapher and the 3D grapher, and the values
would be in ImGui windows, showing the parts and their summations.

Unpacked:

- **Reuse, not imitation.** The left pane should be `grapher2d` itself and
  the right pane `grapher3d` itself, each with extra layers (reduced
  rectangles; prisms) drawn on top of what they already draw. The first
  pass copied the *pattern* of their `run()` functions and rebuilt
  simplified versions of both views from scratch, which is why the panes
  lack the graphers' navigation and polish.
- **Both scrollable.** Left: `grapher2d`'s pan/zoom/scroll-zoom. Right:
  `grapher3d`'s orbit/scroll. Input must be routed by which pane the
  cursor is over; the first pass left the left pane with no navigation at
  all.
- **ImGui windows for the values.** The parts (inner sum, reduced function,
  per-cell terms) and their summations (rectangle approximation, exact
  value) belong in floating ImGui windows the student can read while
  looking at both panes, not as billboards floating in the 3D scene and
  not buried in a menubar. This supersedes decision 4 (TeX billboards)
  for readouts; billboards for axis labels may stay if useful.

## Where the disconnect was

The original task doc (this file, as first written) framed the work as
"split-viewport `run()` reusing `cayley_gl` frame steps and the graphers'
menubar/`frame()` pattern" and recorded "readouts use TeX billboards" as a
decided question. The agent implemented exactly that framing and reported
it as done. The maintainer's actual mental model — composition of two
working graphers — was never written down in the task doc, so the agent
never saw it, and the "reuse" wording was read as reuse of helpers rather
than reuse of the graphers themselves. The difficulty estimate (6) also
reflected the split-viewport reading; the grapher-composition reading is
harder, because the graphers are monolithic closures over a single
viewport, so they cannot be dropped side by side without first extracting
them into reusable, viewport-parameterized units. The next model should
not repeat the mistake: the acceptance test is "does the left pane behave
like `grapher2d` and the right like `grapher3d`", not "does a new split
window draw something".

## Suggested approach

The next model should take its own approach; this is the starting point
the previous agent would have taken with the clarified intent.

1. **Keep the pure core and geometry builders.** `partition`,
   `rectangle_sum`, the reduced-value functions, `_reduced_expression`,
   `exact_value`, `build_prisms`, `build_reduced_rectangles`, and the
   `Integrand`/`InnerVariable`/`View` types in `double_integral.py` are
   verified and should survive. The split-viewport `frame()`/`run()` shell
   is the part to replace.
2. **Extract the graphers into reusable units first.** Lift
   `grapher2d`'s view state (`View2D`), `apply_ortho_view`, pan/zoom, and
   `draw_lines` into a module-level class or a factory taking
   `(window, pipeline, viewport_rect)` so one instance can own the left
   rect; do the same for `grapher3d`'s camera, `setup_orbit_view`,
   dynamic-mesh helpers, and draw functions for the right rect. Keep the
   standalone `grapher2d.run()`/`grapher3d.run()` working by building one
   instance over the full window. This refactor is the bulk of the work;
   do it before any double-integral UI, and keep `make test` green
   throughout.
3. **Route input by pane.** Scroll, drag, and arrow keys apply only to the
   pane under the cursor (left: pan/zoom; right: orbit/scroll). A shared
   `frame()` sets each pane's viewport, clears it with the scissor-test
   `clear_pane()` pattern (the `glClear`-ignores-viewport lesson above),
   resets the matrix stack, draws that grapher, then draws the
   double-integral augmentation (rectangles on the left, prisms on the
   right) in the same pass.
4. **ImGui windows for the math.** One window for the parts: the inner
   sum for the current outer sample, the reduced function `g`, and the
   per-cell contributions; one for the summations: discrete rectangle
   approximation (with `nx`, `ny`, sampling fractions) beside the SymPy
   exact value, and the difference. Controls (limits, partition, inner
   variable, fractions) can move into a window too, or stay in the
   menubar. `imgui_md` is already initialized; plain `imgui.text` is fine
   for numbers, LaTeX-looking text can be written with Unicode where
   needed.
5. **Probe both panes.** Extend `tools/double_integral_render_probe.py`
   to assert non-dark pixels in both halves (the current probe does this
   implicitly by total count; make the split explicit) and to exercise a
   second integrand. Verify with the host-Xvfb invocation recorded in the
   archive of the previous work if present, otherwise rediscover it from
   `tools/grapher3d_render_probe.py` plus `pgrep -fa Xvfb`.

## Plan

1. Extract `grapher2d` into a viewport-parameterized unit; standalone
   `grapher2d.run()` still works; tests green.
2. Extract `grapher3d` the same way; standalone `grapher3d.run()` still
   works; tests green.
3. Rewrite `double_integral.run()` as a split frame over the two units,
   with the augmentation layers and pane-routed input.
4. Add the ImGui windows showing parts and summations.
5. Extend the render probe to assert both panes; run format gate and full
   test suite; update `tasks/reference/gl-toolkit.md` and `CHANGELOG.md`.

## Notes

- SymPy `integrate` can be slow or return unevaluated forms: cache per
  function/region/order and show the unevaluated expression as fallback.
- Host has no display or `imgui_bundle`; verify inside `make shell` or
  with the Xvfb probe. The container has no network, so `dnf install`
  inside it fails; use the host's Xvfb with the X socket bind-mounted.
- Depth and label artifacts across two viewports are the expected first
  bugs; fix per-pane clearing before blaming geometry. Remember:
  `glClear` ignores the viewport; scissor-test every per-pane clear.
- `make shell-exec` regenerates `g1.py`/`g2.py`/`g3.py` (gitignored);
  check `git status` after runs for stray modifications.

## Decisions (2026-12-30)

1. Inner variable first: configurable in the GUI (`dy` then `dx`, or `dx`
   then `dy`).
2. Left pane: always split, not staged.
3. Sampling: configurable in the GUI as a fraction along each cell.
   Default is the left/beginning endpoint in both directions (calc 1
   style, sample at `(x_i, y_j)`); `1/2` is the midpoint.
4. Symbolic readout: TeX billboards via `LabelRenderer`. **Superseded
   2026-12-31** by the ImGui-windows requirement (see "What the maintainer
   actually wanted").
5. Negative `f`: draw prisms downward from the ground.

## Decisions (2026-12-31)

1. The double-integral program composes the existing `grapher2d` and
   `grapher3d`, augmented with rectangles (left) and prisms (right); both
   panes scrollable, input routed by pane.
2. Readouts live in ImGui windows showing the parts and their summations,
   not TeX billboards and not only in the menubar.
