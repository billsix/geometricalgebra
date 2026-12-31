# Double-integral grapher: discrete prisms, ImGui approximations, SymPy exact

**Status:** in progress: milestones 1 to 7 are built and committed; the maintainer
reviewed it 2026-12-31 and asked for more ("Follow-up asked for at review", at the end):
milestones 8 to 11, approved, not started

**Priority:** 4

**Difficulty:** 7

**Started:** 2026-12-30

**Depends on:** `tasks/archive/2026/12/31/integral-approximation-grapher.md` (the
one-variable case, a layer on the real `grapher2d`). It is built, commits `f434bbed` to
`e16c5da8` on this branch, and this document was brought up to date with it on
2026-12-31: read "What the one-variable work established" below before the plan.

## BLUF

A new GL program shows a double integral over a rectangle in the `e_1, e_2` plane two
ways: discretely, as a grid of prisms whose volumes sum to the rectangle approximation,
and symbolically, with SymPy integrating in one direction then the other. The
maintainer's intent is a **composition of the two existing graphers** — `grapher2d` on
the left augmented with the reduced function's rectangles, `grapher3d` on the right
augmented with prisms — both scrollable, with the parts and summations shown in ImGui
windows. What was built instead is a bespoke split-viewport window that reuses only the
low-level plumbing and shows values as TeX billboards. The pure core and the prism
geometry are sound and keepable; the window architecture should be rebuilt around the
existing graphers. Details below, for a model picking this up cold: the history first,
then "Approach" and "Plan", which are what to do.

## Context

Read first: `tasks/reference/gl-toolkit.md` (import boundaries, GLFW setup,
`PYGLFW_LIBRARY`), `src/gacalc/gl/grapher3d.py` (`Surface` pattern,
`build_wireframe`/`build_solid`, `surface_gradient`'s SymPy handling,
`run()`/menubar/`frame()`), `src/gacalc/gl/grapher2d.py` (ortho 2D plotting, `View2D`,
pan/zoom/scroll), `src/gacalc/gl/cayley_gl.py` (frame steps, `setup_orbit_view`,
`setup_ortho_2d_view`), `src/gacalc/gl/_pipeline.py` (window, shaders,
`make_vbo`/`make_vao`), and `tools/grapher3d_render_probe.py` (headless Xvfb probe
pattern).

- Both existing graphers are monolithic `run()` functions: every helper (view setup,
  draw, menubar, input, `frame`) is a nested closure over one window, one camera/view,
  one full viewport, and one depth/label pass. That monolith shape is the central
  obstacle to reusing them side by side.
- `build_solid` draws a surface, not constant-height boxes. Prisms need a new geometry
  builder, though `make_vbo`/`make_vao` and the shaders carry it.
- `grapher3d.Surface.fn` takes gacalc `Real`, so SymPy can differentiate it; `float()`
  casts break that. Follow the same pattern.
- ImGui text has no precedent in `src/gacalc/gl/`: `imgui_md` is initialized in
  `_pipeline.py` but unused. The first pass therefore used TeX billboards via
  `LabelRenderer`; the maintainer now wants ImGui windows instead (see Decisions).
- No double-integral, Riemann-sum, or midpoint precedent exists in the repo. The math is
  new but elementary; the split-screen frame is the hard part.
- World mapping matches `grapher3d`: domain `x` to world `x`, domain `y` to world minus
  `z` (right-handed since 2026-12-31, `grapher3d.world_point`), height `f` to world `y`.

## Goal

- A module under `src/gacalc/gl/` plus a thin runner in `examples/` (the
  `grapher2d.py`/`grapher3d.py` pattern), importing no GL code from `import gacalc`
  itself.
- Pure numeric and SymPy core, doctest-tested headlessly: partition, rectangle sum,
  inner-then-outer SymPy integration with caching.
- Right pane: the existing `grapher3d` view of the surface, augmented with prisms for an
  `nx` by `ny` partition.
- Left pane, always split: the existing `grapher2d` view of the reduced integral
  (`g(x) = integral of f(x, y) dy` when the inner pass is in `y`, `g(y)` when it is in
  `x`), augmented with its own rectangles.
- Both panes independently scrollable/navigable: pan and zoom on the left, orbit and
  scroll on the right, each input routed only to its own pane.
- ImGui controls for `nx`/`ny`, limits, and function choice, plus ImGui windows showing
  the parts and their summations: the inner sums, the reduced function, the discrete
  rectangle approximation, and the SymPy exact value, so the two sides can be compared
  at a glance.

## First-pass scope (decisions recorded)

Rectangle `[a, b] x [c, d]` with constant intervals for each variable; functions
authored in source as gacalc-`Real` callables, not typed in at runtime. Always split:
left 2D reduced view, right 3D surface and prisms. The inner variable is configurable in
the GUI (`dy` then `dx`, or `dx` then `dy`). Sampling is configurable in the GUI as a
fraction along each cell; the default is the left/beginning endpoint in both directions,
the calc 1 left Riemann sum analogue (sample at `(x_i, y_j)`, the smaller edge of each
cell), with `1/2` giving the midpoint. Negative `f` draws prisms downward from the
ground. No variable limits, Jacobian, or region clipping in the first pass.

## What was built (2026-12-30/31, first pass)

Committed on branch `double-integral-grapher`: `23808c85` (this task doc), `790c6328`
(first implementation, marked `E` by git), `75531b7e` (left-pane fix, unsigned `N`).
Tree clean at handoff; format gate and the full suite (2,737 passed, 2 skipped) green.

- `src/gacalc/gl/double_integral.py` (1,601 lines) — a self-contained `run()` modeled on
  the graphers' `run()` but importing neither `grapher2d` nor `grapher3d`. Pure core,
  doctest-verified: `partition`, `rectangle_sum`,
  `discrete_reduced_values`/`discrete_reduced_sum`, `reduced_at`, cached
  `_reduced_expression` (SymPy, bounds via `sympy.Rational(str(value))`, unevaluated
  `Integral` fallback), `exact_value`, `build_reduced_curve`. Geometry builders (NumPy
  only): `build_prisms` (10 triangles/cell: top + 4 sides, sides shaded 0.65, negative
  heights downward, bottom omitted), `build_prism_wireframe`, `build_ground_rect`,
  `build_surface_rect` (rectangle-domain variant, since `build_solid` hardcodes
  `DOMAIN_HALF = 6.0`), `build_reduced_rectangles`, `build_left_axes`. `View` dataclass:
  `a=0, b=2, c=0, d=2`, `nx=ny=4`, `inner=Y`, fractions `0.0`. Left pane: custom ortho,
  auto-fit to outer range and reduced range with 10% padding, `view z=-100`, axes +
  rectangles + reduced curve. Right pane: `cayley_gl.setup_orbit_view`, ground, optional
  surface, prisms + wireframe. Controls are a menubar only (File/Function/Controls/
  View, sliders for limits, `nx`/`ny`, fractions; inner-variable menu items;
  `P`/`S`/`R`/`L` keys). Values appear as TeX billboards via `LabelRenderer`, one pass
  per pane. Right-pane orbit is drag/arrow/scroll, drag gated to right-pane pixels by
  `orbit_input_right`; the left pane has no pan/zoom/scroll and re-fits on every
  rebuild.
- `examples/double_integral.py` — `INTEGRANDS`: `product` (`x * y`), `cone`
  (`|x * e_1 + y * e_2|` via `Vector.magnitude()`), `bowl` (`x * x + y * y`); thin
  `run()` call.
- `tools/double_integral_render_probe.py` — Xvfb headless probe modeled on
  `tools/grapher3d_render_probe.py`: patches `View` and `cayley_gl.end_frame`, captures
  frame 6, counts non-dark pixels. Verified: left lit 164,667, right lit 27,756 for the
  default integrand.
- Docs: `tasks/reference/gl-toolkit.md` (heading + three bullets) and `CHANGELOG.md`
  `[Unreleased]` entry added.

## Bug found and fixed

The left pane rendered blank in the probe: all three left draws issued with correct
matrices, viewport, and counts and no GL errors, yet the capture showed only the clear
color. `glClear` ignores the viewport and clears the whole framebuffer, so the right
pane's clear wiped the left pane's pixels. Fixed in `frame()`
(`double_integral.py:1525`) with a scissor-test `clear_pane()` helper used for both
panes; `build_left_axes` also insets each axis 2% of its span so the line does not fall
on the window edge where rasterization clips it. Mid-frame `glReadPixels` after each
left draw confirmed axes (1,847 lit) then rectangles (163,767) then curve (164,667)
rasterize, and the post-clear readback confirmed the left pixels survive. The temporary
debug probe was deleted; do not reintroduce it.

## What the maintainer actually wanted

In the maintainer's words (2026-12-31): something that would have a 2D grapher on the
left and a 3D grapher on the right, but augment both with the rectangles or prisms, that
both would be scrollable, because they would actually use the 2D grapher and the 3D
grapher, and the values would be in ImGui windows, showing the parts and their
summations.

Unpacked:

- **Reuse, not imitation.** The left pane should be `grapher2d` itself and the right
  pane `grapher3d` itself, each with extra layers (reduced rectangles; prisms) drawn on
  top of what they already draw. The first pass copied the *pattern* of their `run()`
  functions and rebuilt simplified versions of both views from scratch, which is why the
  panes lack the graphers' navigation and polish.
- **Both scrollable.** Left: `grapher2d`'s pan/zoom/scroll-zoom. Right: `grapher3d`'s
  orbit/scroll. Input must be routed by which pane the cursor is over; the first pass
  left the left pane with no navigation at all.
- **ImGui windows for the values.** The parts (inner sum, reduced function, per-cell
  terms) and their summations (rectangle approximation, exact value) belong in floating
  ImGui windows the student can read while looking at both panes, not as billboards
  floating in the 3D scene and not buried in a menubar. This supersedes decision 4 (TeX
  billboards) for readouts; billboards for axis labels may stay if useful.

## Where the disconnect was

The original task doc (this file, as first written) framed the work as "split-viewport
`run()` reusing `cayley_gl` frame steps and the graphers' menubar/`frame()` pattern" and
recorded "readouts use TeX billboards" as a decided question. The agent implemented
exactly that framing and reported it as done. The maintainer's actual mental model —
composition of two working graphers — was never written down in the task doc, so the
agent never saw it, and the "reuse" wording was read as reuse of helpers rather than
reuse of the graphers themselves. The difficulty estimate (6) also reflected the
split-viewport reading; the grapher-composition reading is harder, because the graphers
are monolithic closures over a single viewport, so they cannot be dropped side by side
without first extracting them into reusable, viewport-parameterized units. The next
model should not repeat the mistake: the acceptance test is "does the left pane behave
like `grapher2d` and the right like `grapher3d`", not "does a new split window draw
something".

## Approach (rewritten 2026-12-31, after `tasks/archive/2026/12/31/integral-approximation-grapher.md` was designed)

This replaces the first handoff's "Suggested approach". It was written from the
one-variable task's design and corrected once that task was built (2026-12-31); the next
section lists what the build showed.

### What the one-variable work established (2026-12-31)

Read `src/gacalc/gl/integral_approximation.py` (about 450 lines) and the `Layer` and
`LayerTools` classes in `src/gacalc/gl/grapher2d.py` first; they are the model for steps
02 and 03.

- **The hook as built.** `grapher2d.run(functions, title, layers=())`. A `Layer` is a
  frozen dataclass of three functions: `setup(tools)`, `draw(w, h)`, `windows()`.
  `LayerTools` has `functions`, `view`, `build_mesh`, `update_mesh`, `draw_mesh` and
  `draw_mesh_translucent`. Layers draw after the backdrop and **under** the curves, with
  the depth test off. `windows()` is called right after the menu bar and calls no GL.
  Adding it took 75 lines and changed nothing for a caller with no layers.
- **The layer as built.**
  `integral_approximation.layer(state=None, window_title="Integral approximation", show_controls=True)`.
  `IntegralState` has `a`, `b`, `n`, `fraction`, `function_index`, `revision` and
  `selected_term`. A `RectangleTerm` has `start`, `sample_x`, `width`, `height` and
  `area` (`start`, not `left`: with `b < a` it is the right edge).
- **The translucent fill works** under Mesa llvmpipe with `glBlendColor` and
  `GL_CONSTANT_ALPHA`; the grid shows through. The prisms could use the same call if
  they should not hide the surface.
- **A GL primitive is typed `int`** in a signature (`mode: int`), as `draw_lines` has
  it: `ty` rejects `_pipeline.GLenum` where PyOpenGL's stub wants `int`.
- **The layer's window opens at a fixed place** (the top right, 460 pixels wide,
  `first_use_ever`). This task has four windows: `layer` needs a way to be told where
  its window opens (a position parameter), or the owner places all four. Not built;
  decide it in step 08.
- **`imgui.ini`** in the working directory moves windows between runs. A probe runs in
  an empty directory; a test context calls `io.set_ini_filename("")`
  (`tasks/reference/gl-toolkit.md`).
- **The probe to copy is `tools/integral_approximation_render_probe.py`,** not the 3D
  one: it takes the picture before or after Dear ImGui is drawn (`scene`, `imgui`), and
  its `diff` reports the box of changed pixels. That turns "the left pane draws" into a
  number: with and without the outer layer, the changed pixels must lie inside the left
  rectangle. Step 09 should be built this way, and be written at step 02, not last, so
  every step after it has a picture to check.
- **A window is tested without GL** by setting the layer up with mesh helpers that do
  nothing (`integral_layer_for` in `tests/test_gl_widget_ids.py`) and calling
  `windows()` inside the test's ImGui frame.
- **How the work went:** seven commits, each a state that ran, each checked by a picture
  or a doctest. The first pass's blank left pane would have been caught at the first of
  them.

The program is three things, in this order of work:

1. the one-variable integral layer on `grapher2d` (the other task);
2. the same kind of hook on `grapher3d`, and a prism layer;
3. both graphers in one window, each in its own rectangle.

Steps 1 and 2 are each checkable in a full window by themselves
(`examples/integral_approximation.py`, and a temporary `grapher3d` runner with the prism
layer). Only step 3 is about the split. The first pass did step 3 first and never had
steps 1 and 2.

### What is kept, replaced and deleted in `src/gacalc/gl/double_integral.py`

- **Kept** (doctested, sound): the two-variable `rectangle_sum`,
  `discrete_reduced_values`, `discrete_reduced_sum`, `reduced_at`,
  `_reduced_expression`, `exact_value`, `InnerVariable`, `build_prisms`,
  `build_prism_wireframe`.
- **Imported instead of defined** (done, `8b005e90`): `partition`, from
  `gacalc.gl.integral_approximation`.
- **Replaced by an existing type:** `Integrand` has the same four fields as
  `grapher3d.Surface` (`fn`, `label`, `color`, `latex`). Use `Surface`; the runner's
  `INTEGRANDS` becomes a list of `Surface`.
- **Renamed:** `View` holds the problem, not a view. It becomes `DoubleIntegralState`:
  `current`, `a`, `b`, `c`, `d`, `nx`, `ny`, `inner`, `fraction_x`, `fraction_y`,
  `show_prisms`. The draw toggles that duplicate a grapher's own (`show_surface`,
  `show_labels`, `show_ground`, `show_reduced_rectangles`) go.
- **Deleted, because a grapher or the one-variable layer already does it:**
  `build_reduced_curve` (the 2D grapher samples curves), `build_reduced_rectangles` (the
  integral layer), `build_left_axes` (the 2D backdrop), `build_surface_rect` and
  `build_ground_rect` (the 3D grapher draws the surface and axes), `_Meshes`, and the
  whole of `run` with its `clear_pane`, `orbit_input_right`, custom ortho fit, menubar
  and billboard readouts.

Expect the module to shrink from about 1,600 lines to well under half.

### The left pane is the one-variable layer, with two plotted functions

With the inner pass in `y` (swap the roles for `x`), the left pane is `grapher2d` over
two `PlottedFunction`s whose `fn` closures read the `DoubleIntegralState`:

- **The exact reduced function,** `g(x) = integral of f(x, y) dy` from `c` to `d`: the
  SymPy expression from `_reduced_expression`, turned into a plain numeric function
  **once per change of integrand, limits or inner variable** with `sympy.lambdify`, as
  `grapher3d.surface_gradient` does. The grapher samples a curve once per pixel column
  on every pan and zoom, so a `subs` or an `integrate` per sample would freeze the
  window (gl-toolkit.md, "Keep sympy out of the frame loop"). When SymPy returns an
  unevaluated `Integral`, plot no exact curve (a function returning NaN) and say so in
  the summations window.
- **The discrete reduced function,** `G(x) = sum over j of f(x, y_j) * dy`: plain
  arithmetic, `ny` evaluations per sample (`reduced_at`).

The integral layer's selected function is `G`. Its rectangles then have heights
`G(x_i)`, and its sum, `sum of G(x_i) * dx`, **is** the double rectangle sum, term for
term. Its table is the outer sum, with no code written for it. The exact curve `g`
beside `G` shows the inner approximation's error as the gap between two curves.

Wiring, using what the one-variable task provides:

- `integral_approximation.layer(state=outer_state, window_title="Outer sum", show_controls=False)`.
- `double_integral` owns `outer_state` (an `IntegralState`) and, whenever the
  `DoubleIntegralState` changes, copies in the outer limits, the outer count and the
  outer fraction and **adds 1 to `outer_state.revision`**, which makes the layer
  recompute its terms. It also tells the 2D pane to resample its curves, because the
  pane's curve cache is keyed on the visible range only (`curve_build_key`); the pane
  needs one new call for that, `invalidate_curves()`.
- `outer_state.selected_term` (a clicked row) picks the outer rectangle whose inner sum
  the "Inner sum" window lists, and whose row of prisms the prism layer brightens.

### The right pane is `grapher3d` with a prism layer

`grapher3d.run(surfaces, title, layers=())`, the hook the one-variable task added to
`grapher2d`, with `grapher3d`'s own tools: the surfaces, the `View3D`, and mesh helpers
made from `dynamic_lines`, `dynamic_solid`, `reupload` and the draw calls. Layers draw
after the axes, solid and wireframe, with the depth test **on** (this is 3D).

The prism layer (`double_integral.prism_layer(state, outer_state)`):

- meshes from `build_prisms` and `build_prism_wireframe`, re-uploaded only when the
  state changes;
- drawn opaque with the per-vertex-color pipeline; the surface's wireframe (already on
  by default in `grapher3d`) shows through between and above them, which is the picture
  wanted: flat tops against the curved surface;
- the selected outer rectangle's prisms brighter.

Two facts about `grapher3d` to respect:

- It draws surfaces over `[-6, 6] x [-6, 6]` (`DOMAIN_HALF`). Clamp `a`, `b`, `c`, `d`
  to that range in the controls, so every prism stands under the drawn surface.
- `View3D.dx` and `View3D.dy` are the wireframe's sampling steps, not the partition. Do
  not reuse the names for the partition widths inside the layer: `width_x`, `width_y`.

The surface shown must be the current integrand: the state's `current` and
`View3D.current` are one value. Let the Surface menu of `grapher3d` choose it and have
`double_integral` read `View3D.current` (the layer's tools hold the view), rather than
keeping a second selector that can disagree.

### What a pane needs: the two graphers in one window

Each `run` today does three jobs: it opens the window, it is the grapher, and it runs
the loop. Split the middle job out, keeping the nested-closure style:

```python
# grapher2d.py
def open_pane(
    window: "GLFWWindow",
    imguiio: "cayley_gl.imgui.IO",
    functions: typing.Sequence[PlottedFunction],
    layers: typing.Sequence[Layer] = (),
) -> Pane: ...


def run(functions, title="2D Graphing Calculator", layers=()) -> None:
    # cayley_gl.setup, one pane over the whole framebuffer, the loop, cleanup
    ...
```

and the same in `grapher3d.py`. `Pane` is a frozen dataclass of callables, one type
shared by both graphers (in `cayley_gl.py`, next to the frame steps):

```python
#: A rectangle of the framebuffer, in pixels, origin at the bottom left (GL's).
Rect: typing.TypeAlias = tuple[int, int, int, int]  # x, y, width, height


@dataclasses.dataclass(frozen=True)
class Pane:
    frame: typing.Callable[[Rect, bool], None]  # draw into rect; bool: has the cursor
    menus: typing.Callable[[], None]  # this grapher's own menus, inside the menu bar
    windows: typing.Callable[[], None]  # its layers' ImGui windows
    on_key: typing.Callable[[int, int], None]  # key, action
    on_scroll: typing.Callable[[float], None]  # wheel steps
    cleanup: typing.Callable[[], None]
```

`run` in each grapher becomes about 25 lines, and `examples/grapher2d.py`,
`examples/grapher3d.py` and `examples/integral_approximation.py` do not change. Prove
that with the Xvfb runs and the `grapher3d` render probe before and after: same PNG.

Everything in the two `run` bodies that assumes the whole window, and what replaces it
(re-derive this list from the code after the one-variable task; it is from a reading on
2026-12-31):

| Today | In a pane |
| -- | -- |
| `GL.glViewport(0, 0, w, h)` (`grapher2d.apply_ortho_view`); `grapher3d` relies on `cayley_gl.clear_viewport`'s | `glViewport(*rect)` at the top of `frame` |
| aspect ratio from the framebuffer's `w`, `h` | from the rect's width and height |
| `cayley_gl.clear_viewport` clears color and depth for the window | the owner clears each rect with the scissor test on (the first pass's `clear_pane`); `glClear` ignores the viewport |
| `grapher2d.frame`'s mid-frame `glClear(GL_DEPTH_BUFFER_BIT)` | scissored to the rect, or dropped by drawing the whole 2D pane with the depth test off; unscissored it wipes the 3D pane's depth when the 2D pane draws second |
| GL state set once in `run`: 2D enables `GL_LINE_SMOOTH` and `GL_BLEND`; 3D enables `GL_DEPTH_TEST` | each pane sets the state it needs at the top of its `frame`, since the other pane ran before it |
| `grapher2d.mouse_pan`, `cayley_gl.orbit_input`: any left drag anywhere | a drag belongs to the pane it **started** in and keeps going when the cursor leaves that pane; `frame`'s bool says whether the pane has the cursor |
| held arrow keys read with `glfw.get_key` in both | only in the pane that has the cursor (otherwise one press pans the plot and orbits the camera) |
| each grapher installs its own scroll callback (`install_scroll_zoom`, `cayley_gl.install_scroll`) | the owner installs one callback, chains ImGui's, checks `want_capture_mouse`, and calls the `on_scroll` of the pane under the cursor |
| each grapher sets the key callback | the owner sets one and calls `cayley_gl.common_key`, then both panes' `on_key` |
| each menubar has File, Controls and View | the owner draws File and View once; a pane's `menus()` draws only its own. Both graphers have a "Controls" menu: two menus with one label in one bar share an ID, so rename them ("Plot", "Surface view") or push an ID |
| `L` toggles labels in both, `S` and `W` are 3D only, `G` and `0` 2D only | no clash except `L`, which may toggle both |
| `LabelRenderer.begin(view, projection, (w, h))` with the framebuffer size | with the rect's size (the first pass did this per pane, and it drew correctly) |
| cursor position from `glfw.get_cursor_pos` (window coordinates, origin top left) compared with framebuffer sizes | convert once in the owner: scale by framebuffer size / window size, flip `y`, then test against each rect |

`cayley_gl.orbit_input` and `_pipeline.install_camera_scroll` are shared with
`cayley_gl`'s other callers. Do not change what they do for those callers: add
parameters with defaults, or do the gating in the pane before calling them.

The owner, `double_integral.run(surfaces, title)`:

```text
window, impl, imguiio = cayley_gl.setup(title)
left  = grapher2d.open_pane(window, imguiio, [g, G], layers=[outer_layer])
right = grapher3d.open_pane(window, imguiio, surfaces, layers=[prism_layer])
install one key callback and one scroll callback
loop:
    begin_frame
    menu bar: File, left.menus(), right.menus(), View
    left.windows(); right.windows(); the double integral's own windows
    w, h = framebuffer size; split at 40% (a constant; a draggable divider is not needed)
    for each pane: scissored clear of its rect, then pane.frame(rect, has_cursor)
    end_frame
left.cleanup(); right.cleanup(); cayley_gl.shutdown()
```

### The ImGui windows: the parts and their summations

Four windows, each with a first-use position so that none covers another or the center
of a pane. Every multiplication is written with `*`, numbers print with `%.6g`, and a
NaN prints as `undefined`.

1. **"Double integral"** (controls and summations), owned by `double_integral`:
   - limits `a`, `b`, `c`, `d`; `nx`, `ny` (1 to 50 each); the two sample fractions with
     left, midpoint and right buttons; the inner variable as two radio buttons (`dy`
     then `dx`; `dx` then `dy`);
   - `dx = (b - a) / nx`, `dy = (d - c) / ny`, `dx * dy`;
   - the rectangle approximation, `sum of f(x_i, y_j) * dx * dy`;
   - the exact value from SymPy, with the iterated integral it came from as text, or
     "SymPy could not integrate this" with the unevaluated form;
   - their difference.
2. **"Outer sum"**: the one-variable layer's window, unchanged, on `G`. Rows: `i`,
   `x_i`, `dx`, `G(x_i)`, `G(x_i) * dx`; then the sum, which equals the approximation in
   window 1. Click a row to select an outer rectangle.
3. **"Inner sum"**, owned by `double_integral`: for the selected outer rectangle (or the
   first, when none is selected), rows `j`, `y_j`, `dy`, `f(x_i, y_j)`,
   `f(x_i, y_j) * dy`; then the sum, which equals `G(x_i)` in the selected row of window
   2\. This is the window that shows a double sum is a sum of sums.
4. **"Prisms"**, owned by the prism layer: one row per prism, `i`, `j`, `x_i`, `y_j`,
   `dx`, `dy`, `f(x_i, y_j)`, `f(x_i, y_j) * dx * dy`; then the sum. Up to 2,500 rows,
   so it must go through `imgui.ListClipper`.

The three sums (windows 1, 2 and 4) are computed three ways and must print the same
number; a test asserts they agree to rounding for each sample fraction and each inner
variable.

SymPy runs only when the integrand, a limit or the inner variable changes, never per
frame, and its result is cached (as `_reduced_expression` already does). Dragging a
limit slider changes the limit every frame: integrate when the slider is released
(`imgui.is_item_deactivated_after_edit()`), not while it moves.

## Plan

Each step ends with `make test` and `make format` green and is its own commit.

01. Done 2026-12-31: `tasks/archive/2026/12/31/integral-approximation-grapher.md`,
    whole.
02. `grapher3d.run(..., layers=())`: `Layer` and `LayerTools` for 3D, mirroring 2D's.
    Check: the `grapher3d` render probe gives the same PNG with no layers.
03. The prism layer and its "Prisms" window, tried in a full-window `grapher3d` through
    a temporary runner. Rename `View` to `DoubleIntegralState`, use `Surface` for
    `Integrand`. Write the new render probe here (see step 09). Check: an Xvfb run, and
    the probe's `diff` with and without the prism layer.
04. `open_pane` in `grapher2d`, with `run` rebuilt on it. Check: both 2D runners under
    Xvfb, and the one-variable probe's frame unchanged.
05. `open_pane` in `grapher3d`, with `run` rebuilt on it. Check: the `grapher3d` probe's
    PNG unchanged.
06. `double_integral.run` as the owner of two panes: split, scissored clears, cursor and
    scroll routing, one menu bar. Delete the first pass's `run` and the builders listed
    above. Check by hand under Xvfb with injected input if possible, otherwise leave the
    routing to the maintainer's display check and say so.
07. The exact and discrete reduced functions as the left pane's two curves, the outer
    layer wired to the state, `invalidate_curves()`.
08. The "Double integral" and "Inner sum" windows; the three-sums test; widget-ID tests
    for every window whose labels or rows come from data.
09. `tools/double_integral_render_probe.py`: assert non-dark pixels in the left rect and
    in the right rect separately, for two integrands; drop its patching of `View`.
10. Documents: rewrite gl-toolkit.md's two "Double integral" bullets and its probe
    bullet (they describe the first pass), add `open_pane` and `Pane` to "Shape";
    rewrite the `CHANGELOG.md` `[Unreleased]` entry; the `gacalc.gl` entry in
    `CLAUDE.md`. Then `make ci-local` before the merge request.

Acceptance, by hand on a display (the maintainer's): in the left pane, drag pans, the
wheel zooms, `G` cycles the backdrop, and none of it moves the right pane; in the right
pane, drag orbits and the wheel zooms, and none of it moves the left; a click on a row
of "Outer sum" changes "Inner sum" and brightens a row of prisms; the three sums agree.

## Milestones

The plan's steps as working states (go-ahead: William Emerison Six <billsix@gmail.com>,
2026-12-31). Each is a tree in which every program that ran before still runs and one
more thing can be seen, with its check, and ends in one unsigned commit; the commit is
filled in when the milestone is reached. The first pass's `double_integral.run` stays
runnable until milestone 5 replaces it.

1. **A layer can draw on the 3D grapher** (plan step 02).
   `grapher3d.run(..., layers=())`, `Layer`, `LayerTools`. Check: the `grapher3d` render
   probe's picture is byte-identical before and after, lit and unlit. Commit:
   `34e7ea37`.
2. **Prisms under the surface, in the full-window 3D grapher** (step 03). A prism layer
   and its "Prisms" window; a new render probe with `diff`. Check: with and without the
   layer, the pictures differ; the widget-ID test. Commit: `ae38848f`.
3. **The 2D grapher as a pane** (step 04). `Pane` and `Rect`; `grapher2d.open_pane`,
   with `run` rebuilt on it. Check: both 2D runners run under Xvfb and the one-variable
   probe's three pictures are byte-identical before and after. Commit: `a42256f6`.
4. **The 3D grapher as a pane** (step 05). Check: the `grapher3d` probe's pictures are
   byte-identical before and after. Commit: `779b746e`.
5. **Both graphers in one window** (steps 06 and 07). `double_integral.run` owns two
   panes: on the left the exact and the discrete reduced functions with the outer-sum
   layer, on the right the surface with the prism layer. The first pass's `run` and its
   builders are deleted. Check: the probe's picture has drawing in each pane, and
   turning one layer off changes pixels only inside its own pane. Commit: `65af2716`.
6. **The parts and their sums** (step 08). The "Double integral" and "Inner sum"
   windows; a selected outer row lists its inner sum and brightens its prisms. Check: a
   test that the three sums agree; widget-ID tests; the with-ImGui picture. Commit:
   `12508114`.
7. **Documents and the whole gate** (steps 09 and 10). Check: `make format`, the suite,
   `make ci-local`. Commit:

## Notes

- SymPy `integrate` can be slow or return unevaluated forms: cache per
  function/region/order and show the unevaluated expression as fallback.
- Host has no display or `imgui_bundle`; verify inside `make shell` or with the Xvfb
  probe. The container has no network, so `dnf install` inside it fails; use the host's
  Xvfb with the X socket bind-mounted.
- Depth and label artifacts across two viewports are the expected first bugs; fix
  per-pane clearing before blaming geometry. Remember: `glClear` ignores the viewport;
  scissor-test every per-pane clear.
- `make shell-exec` regenerates `g1.py`/`g2.py`/`g3.py` (gitignored); check `git status`
  after runs for stray modifications.

## Decisions (2026-12-30)

1. Inner variable first: configurable in the GUI (`dy` then `dx`, or `dx` then `dy`).
2. Left pane: always split, not staged.
3. Sampling: configurable in the GUI as a fraction along each cell. Default is the
   left/beginning endpoint in both directions (calc 1 style, sample at `(x_i, y_j)`);
   `1/2` is the midpoint.
4. Symbolic readout: TeX billboards via `LabelRenderer`. **Superseded 2026-12-31** by
   the ImGui-windows requirement (see "What the maintainer actually wanted").
5. Negative `f`: draw prisms downward from the ground.

## Decisions (2026-12-31)

1. The double-integral program composes the existing `grapher2d` and `grapher3d`,
   augmented with rectangles (left) and prisms (right); both panes scrollable, input
   routed by pane.
2. Readouts live in ImGui windows showing the parts and their summations, not TeX
   billboards and not only in the menubar.
3. (William Emerison Six <billsix@gmail.com>, 2026-12-31) The one-variable case comes
   first, as its own task, `tasks/archive/2026/12/31/integral-approximation-grapher.md`:
   a 2D grapher that shows the rectangles and an ImGui window of each rectangle's width,
   height and area and the sum over the interval. This task takes its design from that
   one.
4. (Same day.) Both task documents are to hold plenty of detail, and no implementation
   starts until the maintainer says so.

Agent's choices in "Approach", open to correction: the split stays at 40%; the left pane
plots both the exact and the discrete reduced function; `Integrand` is replaced by
`grapher3d.Surface`; the surface is chosen in `grapher3d`'s own Surface menu; `nx` and
`ny` run 1 to 50; SymPy integrates when a slider is released.

## What was built (2026-12-31)

`python examples/double_integral.py` opens one window: the 2D grapher on the left, the
3D grapher on the right, and four ImGui windows ("Double integral", "Outer sum", "Inner
sum", "Prisms"). How it is put together is in `tasks/reference/gl-toolkit.md` ("A window
is a list of panes", "Double integral"); each milestone's commit message says what
worked at that point and how to see it.

Built differently from the Approach above:

- **The shared loop is `cayley_gl.run_panes`,** not a loop in `double_integral.run`.
  Both graphers' own `run` use it with one pane, so the single-grapher programs and the
  two-pane program run the same code.
- **`sync` runs once a frame, after the controls and before the panes draw,** in place
  of a callback from each control.
- **The selection is read, not pushed:** `prism_layer` takes a `selected_outer` function
  and the owner hands it `lambda: outer.selected_term`.
- **A typed limit is taken on Enter** (`enter_returns_true`), where the plan said "when
  the field is left".
- **Windows are placed by `cayley_gl.place_next_window(anchor, width)`,** which closed
  the gap the one-variable work left (its window opened at a fixed place).
- **Not built:** a `g`/`G` legend beyond the 2D grapher's own function list, and any
  save of the layout.

Checked headless (Xvfb, software GL): the five pictures of the graphers by themselves
are byte-identical to the ones taken before milestone 1; each layer changes pixels only
in its own pane; the selection changes both; the sums in the windows agree (2.25 for
`x * y`, 7 for the bowl, at the defaults); `tests/test_gl_double_integral.py`.

**Not checked, and owed to a person at a display:** which pane a drag, the wheel and the
arrow keys move; a drag that starts in one pane and crosses the split; typing a limit
and pressing Enter; clicking a row of "Outer sum"; the sliders; `dx, then dy`; the TeX
labels in each pane (the probe turns them off); fullscreen and a resized window.

## Follow-up asked for at review (2026-12-31): every window highlights, and the formulas

The maintainer (William Emerison Six <billsix@gmail.com>, 2026-12-31) looked at the
program and asked for two more things before the task closes. Both are approved, with
the two decisions at the end; **neither is started.**

### What he asked for

1. "I like that one of the imgui windows highlights stuff, but I'd like the others to
   also." Today only a click on a row of "Outer sum" selects anything.
2. "I'd like for the symbolic formulas to be on the left hand 2d grid, done for the
   continuous case, so that the student can see what is being integrated … the function
   could be an integral with an interval based off of formula, for when we make the
   regions more complicated, like from a curve in 2d space."

### Read first

- `tasks/reference/gl-toolkit.md`: "A window is a list of panes", "A caller adds to a
  grapher with layers", "Double integral", and the TeX billboard section.
- `src/gacalc/gl/double_integral.py`: `prism_layer` (its `selected_outer` parameter and
  `lighten_outer_part`), `draw_inner_sum_window`, `run` (its `sync` and `windows`).
- `src/gacalc/gl/integral_approximation.py`: the table in `layer` (the one
  `imgui.selectable` call that sets `IntegralState.selected_term`).
- `src/gacalc/gl/grapher2d.py`: `draw_labels` inside `open_pane`, which draws each
  `PlottedFunction.latex` with `label_renderer.draw(latex, position)`.
- `src/gacalc/gl/labels.py`: `LabelRenderer` (shells out to `texExpToPng`, one texture
  per distinct string, `available` False when the tool is missing).
- `CLAUDE.md`, "Math notation for readers": `*` for every product, `f(x)` for
  application, vectors as `\vec{\mathbf{a}}`.

### Part A: one selection, shown by every window and both panes

**The selection is one prism at most:** an outer part and, inside it, an inner part.
Selecting only an outer part (as today) is the case with no inner part.

- **State.** A `Selection` dataclass in `double_integral.py`, `outer: int | None` and
  `inner: int | None`, owned by `run` and handed to each window and layer.
  `IntegralState.selected_term` stays the outer sum's own field; `sync` copies between
  the two so that `integral_approximation.layer` needs no knowledge of prisms. A
  selection that a changed `nx`, `ny` or inner variable puts out of range is cleared
  (the 2D layer does this for its own term already).
- **Clicks that select.**
  - "Outer sum" row `i`: outer `i`, inner cleared (as today).
  - "Inner sum" row `j`: inner `j`, in the outer part the window is showing.
  - "Prisms" row `(i, j)`: both. With `dy, then dx` the outer part is `i`; with
    `dx, then dy` it is `j`.
  - A click on the selected row again clears it, as the 2D layer's table does.
- **What shows it.**
  - "Outer sum": the selected row (today).
  - "Inner sum": the row of the selected inner part.
  - "Prisms": every row of the selected outer part in the table's row-highlight color,
    the one selected prism's row selected.
  - Left pane: the outer part's rectangle (today).
  - Right pane: the outer part's prisms lightened (today), and the one selected prism
    drawn in a contrasting color with its edges in white.
  - "Double integral": one line under the sums, naming the selection in the table's
    terms (`x_2 = 1, y_1 = 0.5: f = 0.5, f * dx * dy = 0.125`).
- **A table scrolls to a selection made elsewhere.** A click in "Outer sum" may select
  rows of "Prisms" that are out of view: the frame after the selection changes, each
  table that did not take the click calls `imgui.set_scroll_here_y` on its first
  selected row. Both tables use `ListClipper`, so the row must be submitted that frame
  (`clipper.include_item_by_index`).
- **Rows are `imgui.selectable` spanning all columns**, each under `push_id(row)`: the
  row labels repeat (`0`, `0.5`), and the same label twice in one scope loses clicks.
- **The slice the inner sum is taken along, in the 3D scene.** With an outer part
  selected, `prism_layer` also draws the plane section at that part's sample point: the
  curve `f(x_i, y)` across the region as a line, standing on the ground line under it.
  That curve is what the "Inner sum" window approximates, and its area is the height of
  the selected rectangle on the left. A translucent fill is not drawn: the 3D grapher's
  layer tools have no blended draw, and the prisms already fill the part.

### Part B: the formulas of the continuous case, on the 2D grid

What the student should read off the left pane, as typeset math (TeX billboards, the
graphers' existing label mechanism), is the thing being approximated:

- the iterated integral, with its limits:
  `\int_{a}^{b} \int_{c}^{d} f(x, y) \, dy \, dx`, with the integrand written out
  (`x * y`), and its value;
- the reduced function the left pane plots:
  `g(x) = \int_{c}^{d} f(x, y) \, dy = <closed form>`;
- the outer integral of it: `\int_{a}^{b} g(x) \, dx = <value>`.

With `dx, then dy` the roles swap (`g(y)`, the inner limits `a`, `b`).

- **Where.** `g`'s caption on its curve becomes the full `g(x) = …` line (today it is
  the letter `g`), and the other two lines are a block pinned to the pane's top left
  corner in screen space, so panning and zooming do not move it. `G`, the inner sum,
  keeps a caption that says it is the sum (`G(x) = \sum_j f(x, y_j) * dy`), so the two
  curves are told apart by what they are.
- **How.** A second 2D layer in `double_integral.py`, `formula_layer`, not a change to
  the grapher's own label pass. `grapher2d.LayerTools` gains the pane's `LabelRenderer`
  (or a `draw_label(latex, anchor)` helper), and `PlottedFunction.latex` for `g` is
  replaced when the problem changes. `PlottedFunction` is frozen, and `draw_labels`
  reads each caption from the `functions` sequence every frame, so the owner passes a
  list and puts a `dataclasses.replace(...)` copy in place; say in `open_pane`'s
  docstring that the sequence is read each frame.
- **The LaTeX comes from SymPy, once per change of the problem**, at the same point
  `sync` already calls `_reduced_expression`. `sympy.latex(expr, mul_symbol=" * ")`
  gives the explicit star the notation rule wants; check what it does to powers, `\sqrt`
  and a gacalc magnitude (the cone), and to a rational limit such as `1/2`
  (`sympy.Rational(str(value))` is exact, so `0.5` prints as `\frac{1}{2}`).
- **Cost.** Each distinct string is one `texExpToPng` run (a LaTeX process). Dragging a
  limit would start one per frame: build the strings only when the value is committed
  (Enter, or the slider released, `imgui.is_item_deactivated_after_edit`), and keep
  showing the last picture until then.
- **Where `texExpToPng` is missing** (`MINIMAL_IMAGE=1`, `USE_TEX_LABELS=0`): the same
  three lines as plain text in the "Double integral" window (`sympy.pretty` or the LaTeX
  source), so the lean image still shows what is integrated. With the tool present the
  window does not repeat them.
- **When SymPy has no closed form:** the integral is still shown, unevaluated, with "no
  closed form" in place of the right-hand side. That is the honest picture, and it is
  the case where the approximation is all the student has.

### The region described by formulas (the shape to build toward)

His second point looks ahead: a region bounded by curves, where the inner limits depend
on the outer variable, `\int_{a}^{b} \int_{c(x)}^{d(x)} f(x, y) \, dy \, dx`. The
rectangle is the case where `c` and `d` are constants. So that Part B does not have to
be redone:

- **`_reduced_expression` and the formula builder take the inner limits as SymPy
  expressions in the outer symbol**, not floats. The rectangle passes constants. The
  printed limits are then whatever the expressions are.
- **The numbers stay floats in this task.** `DoubleIntegralState` keeps `a, b, c, d`.
  Nothing in the prisms, the tables or the sums changes for Part B.
- **What a curved region will need later** (recorded so the next task starts from it,
  and none of it built here): the inner limits authored as ordinary Python functions of
  the outer variable, as the integrands are (`lambda x: x * x`), so SymPy can read them;
  `dy` then differs from one outer part to the next (the "Prisms" table already has a
  `dy` column per row, the "Double integral" window's single `dy` line does not);
  `prism_terms`, `reduced_at` and `inner_sum_terms` take the limits at each outer sample
  point; the region's outline drawn on the ground in the 3D pane, and the two limit
  curves `c(x)`, `d(x)` drawn somewhere a student can see them (a third, top-down 2D
  pane is the natural place, since the left pane's vertical axis is `g`, not `y`);
  swapping the order of integration needs the region described the other way round,
  which SymPy cannot always do.

### Milestones 8 to 11

Same rules as milestones 1 to 7: one unsigned commit each, the format gate and the
milestone's own check before it, the non-slow suite at the last.

08. **One selection for all four windows.** `Selection`; clicks in "Inner sum" and
    "Prisms"; the highlighted rows; the line in "Double integral"; scrolling to a
    selection made elsewhere. Check: no-GL tests that draw the windows with a selection
    set and read which rows are selected (the widget-ID tests' way); the probe's
    `select=I` grows a `select=I,J`, and the with-ImGui picture shows the rows.
09. **The selected prism and the slice in the 3D scene.** Check: the probe's `diff`
    between `select=2` and `select=2,1` changes pixels in the right pane only; a doctest
    for the slice's vertices.
10. **The continuous case's formulas on the 2D grid.** `formula_layer`, the LaTeX
    builder with limits as expressions, the plain-text fallback. Check: doctests of the
    LaTeX strings for the three example integrands in both orders (this is where a wrong
    limit or a missing `*` shows); a probe picture with labels on, in the full image;
    the lean image's window text in a no-GL test.
11. **Documents and the whole gate.** `tasks/reference/gl-toolkit.md`, `CHANGELOG.md`,
    the "owed to a person at a display" list above, `make ci-local`.

### Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

Both were the agent's recommendations, which he took.

1. **Regions bounded by curves are a follow-on task,**
   `tasks/double-integral-over-a-region-bounded-by-curves.md`. This task only shapes the
   formula code for them (limits as expressions). Why: a curved region changes the
   prisms, every table and the sums, and wants a third pane.
2. **The formula block is pinned to the left pane's top left corner,** in screen space,
   not in an ImGui window: he asked for it on the grid. The cost is that it can cover
   the curve until the student pans.
