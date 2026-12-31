# Integral approximation in the 2D grapher: rectangles and an ImGui table of the terms

**Status:** built 2026-12-31, all seven milestones committed; waits for the maintainer's
review before the done-record rewrite and the archive move

**Priority:** 3

**Difficulty:** 4

**Started:** 2026-12-31

**Next:** `tasks/double-integral-grapher.md` (this task's last step reconciles its plan)

## BLUF

The 2D grapher gains an integral approximation: rectangles drawn under a plotted
function over `[a, b]`, and an ImGui window listing each rectangle's width, height and
area, with one entry for the sum over the whole interval. It is built as a **layer added
to the real `grapher2d`**, not as a new window that imitates it, so pan, zoom, backdrop
and labels are the grapher's own. Done means the runner works, the gates pass, and
`tasks/double-integral-grapher.md` has been reconciled with what this task showed.

## Context

Read first:

- `src/gacalc/gl/grapher2d.py`: module-level types and numpy builders, then one `run()`
  whose helpers are nested closures (`build_dynamic_lines`, `update_dynamic_lines`,
  `draw_lines`, `apply_ortho_view`, `mouse_pan`, `install_scroll_zoom`, `imgui_menubar`,
  `on_key`, `draw_labels`, `frame`).
- `examples/grapher2d.py`: the runner shape (a function list and one `run` call).
- `src/gacalc/gl/cayley_gl.py`, "Frame steps": `begin_frame` (starts the ImGui frame),
  `clear_viewport`, `end_frame` (renders ImGui over the scene).
- `tests/test_gl_widget_ids.py`: how a frame is drawn with no window and no GL context.
- `tasks/reference/gl-toolkit.md`, sections "Conventions the code relies on" and "The
  graphing calculators".
- `tasks/double-integral-grapher.md`, sections "What the maintainer actually wanted" and
  "Where the disconnect was".
- The Python standard: github.com/billsix/runClaudeInContainer
  `tasks/reference/python-coding-standard.md`, and this repository's
  `tasks/reference/python-coding-standard-gacalc.md`. Every binding is typed, every
  wrapped call ends in a trailing comma, a `match` has a `case _`.

Why this task exists (William Emerison Six <billsix@gmail.com>, 2026-12-31): the first
pass at the double-integral grapher, on branch `double-integral-grapher` (commits
`23808c85`, `790c6328`, `75531b7e`, `655225b7`), built a 1,600-line window of its own
that imports neither grapher. Its left pane has no pan or zoom, and its values are TeX
billboards. The maintainer wanted the two existing graphers themselves, each with
something drawn on top, and the values in ImGui windows. The one-variable case is the
same idea at a size where it is easy to get right: one grapher, one layer, one window of
values. The double integral is then this layer used twice.

Facts about the code as it stands (read 2026-12-31):

- `grapher2d.run(functions, title)` has no way for a caller to draw anything extra or to
  add an ImGui window. That missing extension point is why the first pass copied the
  grapher instead of using it.
- No program in `src/gacalc/gl/` opens a floating ImGui window with `imgui.begin` in its
  own frame loop; the graphers use the main menu bar only (`cayley_gl.render_tree` is a
  widget a demo places in its own window). This task adds the graphers' first one.
- `PlottedFunction.fn` is `float -> float`. `grapher2d.value_or_nan` turns a pole, a
  domain error or an overflow into NaN.
- `src/gacalc/gl/double_integral.py` already holds a doctested `partition(lo, hi, n)`
  and the two-variable `rectangle_sum`. They exist only on this branch.
- `grapher2d.frame` draws the backdrop, clears the depth buffer, then draws the curves:
  depth testing is on (`GL_LESS`) and everything is at `z = 0`, so a later pixel at
  equal depth is rejected. A layer drawn at `z = 0` meets the same problem twice (its
  outline over its fill, the curves over both).
- The line pipeline is `uniform_color.vert` + `passthrough.frag`. The vertex shader
  writes `vec4(color, 1.0)`: there is no alpha uniform, and the shader is shared with
  `cayley_gl`, so do not add one.
- `run` enables `GL_BLEND` with `glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)` for
  smooth lines; the label pass relies on that state being restored.
- `cayley_gl.begin_frame` calls `imgui.new_frame()`, so ImGui windows are drawn between
  it and `cayley_gl.end_frame`, where `imgui_menubar()` is called today.
- A widget whose label comes from data needs a pushed ID (gl-toolkit.md, "A widget whose
  label comes from data is drawn under a pushed ID").

Work on branch `double-integral-grapher`: the last step edits that branch's task and
code.

## Goal

A runner, `examples/integral_approximation.py`, opens the 2D grapher on a list of
functions. On top of what `grapher2d` already draws:

- **Rectangles** for a partition of `[a, b]` into `n` equal parts, under the selected
  function: filled, translucent, outlined, in the function's color. Where the function
  is negative the rectangle hangs below the `e_1` axis and its area is negative.
- **An ImGui window, "Integral approximation"**, holding:
  - controls: which function, `a`, `b`, `n`, and the sample fraction along each part
    (`0` is the left endpoint, the default; `1/2` the midpoint; `1` the right endpoint);
  - the partition's one width, `dx = (b - a) / n`;
  - a table, one row per rectangle: `i`, the sample point `x_i`, the width `dx`, the
    height `f(x_i)`, the area `f(x_i) * dx`;
  - one entry below the table: the sum of the areas over `[a, b]`.
- **A selected row.** Clicking a row selects that rectangle, which is then drawn
  brighter. (The double integral needs the selection: its inner-sum window shows the
  terms of the selected outer rectangle.)
- Everything `grapher2d` does today still works in the same window, unchanged: arrows,
  drag, wheel, `G`, `L`, `0`, the Controls menu. `examples/grapher2d.py` behaves as
  before, and so does any caller that passes no layers.

The acceptance test is "this is `grapher2d` with a layer", checked by reading the
imports and by using the window, not "a new window draws rectangles". Concretely:
`integral_approximation.py` contains no `glfw.create_window`, no `cayley_gl.setup`, no
event loop, no ortho projection and no pan or zoom code.

## Design

### 1. Pure core, no GL

A new module, `src/gacalc/gl/integral_approximation.py` (license header copied from
`tests/test_rotate_90_degrees.py`). Its numeric part is module-level and doctested, and
needs numpy only, like the graphers' builders:

```python
def partition(lo: float, hi: float, n: int) -> tuple[float, ...]: ...


@dataclasses.dataclass(frozen=True)
class RectangleTerm:
    """One rectangle of the approximation."""

    left: float  # the part's left edge
    sample_x: float  # left + fraction * width: where the height is read
    width: float  # dx, the same for every term
    height: float  # f(sample_x), NaN where f has no value
    area: float  # height * width


def rectangle_terms(
    fn: typing.Callable[[float], float],
    a: float,
    b: float,
    n: int,
    fraction: float,
) -> tuple[RectangleTerm, ...]: ...


def rectangle_sum(terms: typing.Sequence[RectangleTerm]) -> float: ...


def build_rectangle_fill(terms: typing.Sequence[RectangleTerm]) -> np.ndarray: ...


def build_rectangle_outline(terms: typing.Sequence[RectangleTerm]) -> np.ndarray: ...
```

- `partition`: move it here from `double_integral.py`, which then imports it. One
  definition, one doctest.
- `rectangle_terms` reads heights through `grapher2d.value_or_nan`.
- `rectangle_sum` is `math.fsum` of the areas. A NaN height makes the sum NaN, and the
  window prints that as "undefined" rather than leaving the term out without saying so.
- `b < a` is allowed and gives negative widths, so the sum changes sign, as the integral
  does. `a == b` gives `n` terms of width 0 and a sum of 0. `n >= 1` is enforced by the
  slider; `rectangle_terms` raises `ValueError` on `n < 1`.
- The two builders return vertex arrays in plot coordinates, `z = 0`: the fill as
  `GL_TRIANGLES` (two per rectangle, counter-clockwise: 6 vertices), the outline as
  `GL_LINES` (4 edges: 8 vertices). A term whose height is NaN contributes no vertices.
- Doctests to write: `f(x) = x` on `[0, 1]`, `n = 4`: left endpoint `0.375`, midpoint
  `0.5` (exact), right endpoint `0.625`; `f(x) = 1 / x` on `[0, 1]` at the left endpoint
  has a NaN first height and a NaN sum; the vertex counts of both builders, and that a
  NaN term is skipped; `b < a` flips the sign.

The table and the rectangles are both made from the same `terms` tuple, so what the
window lists is what the plot draws.

### 2. A layer hook on `grapher2d`

The smallest change that lets a caller add to the grapher:

```python
def run(
    functions: typing.Sequence[PlottedFunction],
    title: str = "2D Graphing Calculator",
    layers: typing.Sequence[Layer] = (),
) -> None: ...
```

with two new module-level types in `grapher2d.py`:

```python
@dataclasses.dataclass(frozen=True)
class LayerTools:
    """What ``run`` lends a layer: the plotted functions, the view, and the
    grapher's own mesh helpers."""

    functions: typing.Sequence[PlottedFunction]
    view: View2D
    build_mesh: typing.Callable[[np.ndarray], DynamicLines]
    update_mesh: typing.Callable[[DynamicLines, np.ndarray], None]
    draw_mesh: typing.Callable[[DynamicLines, Color, _p.GLenum], None]
    draw_mesh_translucent: typing.Callable[[DynamicLines, Color, float], None]


@dataclasses.dataclass(frozen=True)
class Layer:
    """Something a caller draws on top of the grapher."""

    setup: typing.Callable[[LayerTools], None]  # once, with the GL context open
    draw: typing.Callable[[int, int], None]  # each frame, in plot coordinates
    windows: typing.Callable[[], None]  # each frame: the layer's ImGui windows
```

A dataclass of callables, not a class to subclass: a layer is made by a function whose
closures hold its state, the style `run` itself is written in.

Changes inside `run`:

- After the pipelines and the dynamic-mesh helpers exist, build one `LayerTools` and
  call each layer's `setup`.
- `draw_mesh` is today's `draw_lines` with its arguments reordered to take a
  `DynamicLines`. `draw_mesh_translucent(mesh, color, alpha)` draws `GL_TRIANGLES` with
  a constant blend factor and then restores the smooth-line blend state:
  `glBlendColor(0, 0, 0, alpha)`,
  `glBlendFunc(GL_CONSTANT_ALPHA, GL_ONE_MINUS_CONSTANT_ALPHA)`, draw,
  `glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)`. This needs no shader change. It
  has not been tried under Mesa in this repository: if the probe shows it does not
  blend, fall back to an opaque fill in a dimmed color (`0.35 * color`) and say so in
  gl-toolkit.md.
- `frame` becomes: backdrop; depth clear (as today); `glDisable(GL_DEPTH_TEST)`; each
  layer's `draw(w, h)`; `glEnable(GL_DEPTH_TEST)`; curves; labels. With the depth test
  off, a layer's draw order alone decides what is on top, and the depth buffer is still
  clear when the curves draw. No second `glClear` is added (a clear ignores the
  viewport, which matters to the double integral).
- In the loop, call each layer's `windows()` right after `imgui_menubar()`.
- With `layers=()` every frame issues the GL calls it issues today plus one
  disable/enable pair.

Do not go further than this here. In particular do not turn `run` into a class or give
it a rectangle of the window to draw in: this task has one pane and nothing to test a
split against. Step 6 records what a split needs.

### 3. The integral layer

In `integral_approximation.py`:

```python
@dataclasses.dataclass
class IntegralState:
    """What the layer shows.  The window's controls change it; so may a caller
    that holds the same object."""

    a: float = 0.0
    b: float = 2.0
    n: int = 4
    fraction: float = 0.0  # 0 left endpoint, 1/2 midpoint, 1 right endpoint
    function_index: int = 0
    selected_term: int | None = None
    revision: int = 0  # a caller bumps it when a plotted function's meaning changes


def layer(
    state: IntegralState | None = None,
    window_title: str = "Integral approximation",
    show_controls: bool = True,
) -> grapher2d.Layer: ...
```

`state`, `window_title` and `show_controls` are there for the double integral, which
owns the limits itself and titles the window for the outer sum. The runner passes none
of them.

Inside `layer`, nested:

- `current_terms()`: returns the `terms` tuple for the state, recomputed only when the
  key `(a, b, n, fraction, function_index, revision)` differs from the key it was last
  computed at. It touches no GL, so `windows` can call it in a frame that has no GL
  context (the widget-ID test does).
- `setup(tools)`: keeps `tools`; builds two placeholder meshes (fill, outline) and one
  for the selected rectangle's fill.
- `draw(w, h)`: when the terms changed since the last upload, re-uploads the meshes with
  `tools.update_mesh`; then draws the fill translucent (alpha about `0.35`), the
  selected rectangle's fill again at a higher alpha, and the outline with
  `tools.draw_mesh(..., GL.GL_LINES)`, all in `tools.functions[function_index].color`.
- `windows()`: the window below. It only reads and changes `state`.

Never recompute per frame, and keep sympy out of this path entirely (gl-toolkit.md,
"Keep sympy out of the frame loop").

The window, top to bottom (the `imgui_bundle` names below are from memory: check each
against the installed version before relying on it):

- `imgui.set_next_window_pos` and `set_next_window_size` with
  `imgui.Cond_.first_use_ever`, at the right edge, so the window does not cover the
  plot's center and the user's later move sticks. Then `imgui.begin(window_title)`;
  always pair with `imgui.end()`, also when `begin` reports the window collapsed.
- If `show_controls`: a combo box over the functions' labels (`imgui.begin_combo` /
  `imgui.selectable` / `imgui.end_combo`, each item under `imgui.push_id(index)` because
  two functions may share a label); `imgui.input_float` for `a` and `b`;
  `imgui.slider_int` for `n`, 1 to 200; `imgui.slider_float` for the fraction, 0 to 1,
  and three small buttons "left", "midpoint", "right" that set it to `0`, `0.5`, `1`.
- A line of text: `dx = (b - a) / n = <value>`.
- The table: `imgui.begin_table` with five columns (`i`, `x_i`, `dx`, `f(x_i)`,
  `f(x_i) * dx`), flags for borders, row backgrounds and vertical scrolling, a fixed
  outer height of about 12 rows, `imgui.table_setup_scroll_freeze(0, 1)` and
  `imgui.table_headers_row()` so the header stays put. Rows go through
  `imgui.ListClipper` so 200 rows cost what the visible ones cost. The first cell of a
  row is an `imgui.selectable` spanning all columns, under `imgui.push_id(i)`; clicking
  it sets `state.selected_term` (clicking the selected row again clears it).
- `imgui.separator()`, then the entry for the whole interval:
  `sum of f(x_i) * dx, i = 0 .. n - 1  =  <value>`, or `undefined` when it is NaN.

Numbers print with `%.6g`. Text follows the notation rules in `CLAUDE.md` ("Math
notation for readers"): every multiplication has a `*`, a function is applied with
parentheses.

When `state.n` or the function changes so that `selected_term` is out of range, clear
it.

### 4. Runner

`examples/integral_approximation.py`, the shape of `examples/grapher2d.py` (same header,
same docstring style, functions built on gacalc with typed bindings and explicit unit
coefficients):

- `magnitude_of_x_e_1_plus_e_2` (always positive, curved);
- the `e_2` coefficient of `e_1` rotated by `x`, which is `sin(x)` (goes negative, so
  rectangles hang below the axis and the sum over `[0, 2 * π]` is near 0);
- `x * x` written through gacalc (the midpoint rule's error is easy to see by hand).

```python
if __name__ == "__main__":
    grapher2d.run(
        FUNCTIONS,
        title="gacalc: integral approximation",
        layers=[integral_approximation.layer()],
    )
```

### 5. Checks and documents

Run everything in the project's container (`make shell-exec CMD='...'`; the image is
built).

- `make test`: the core's doctests, and `tests/test_gl_widget_ids.py` extended with a
  test that builds the layer, skips `setup`, calls `windows()` inside the existing
  `frame` fixture for two functions with the same label, and asserts the combo's items
  get different IDs. It also proves `windows()` needs no GL context.
- The runner under Xvfb with `timeout -s KILL 12`, with `XDG_RUNTIME_DIR` pointing at an
  empty directory so the window cannot open on a real desktop: exit 137 and no
  traceback. Run `examples/grapher2d.py` the same way, to show the no-layer path still
  draws.
- A render probe, `tools/integral_approximation_render_probe.py`, modeled on
  `tools/grapher3d_render_probe.py` (import-safe, work in `main()`): capture one frame
  with the layer and one without, and report the pixel count that differs. That is what
  shows the translucent fill really blends (a pixel inside a rectangle and on a grid
  line is neither the fill color nor the grid color).
- `python tools/check_annotations.py`: no new rows.
- `make format`. Stage new files first: the gate lists files with `git ls-files`.
- Documents, in the same staging as the code:
  - `tasks/reference/gl-toolkit.md`: the layer hook and its three calls, the depth-test
    rule for layers, the constant-alpha blend and its restore, the first floating ImGui
    window and where in the frame it is drawn, the probe's command line;
  - `CHANGELOG.md` `[Unreleased]`, Added: `grapher2d.run` takes `layers`;
    `gacalc.gl.integral_approximation`;
  - the `gacalc.gl` entry in `CLAUDE.md`'s module layout: one clause.
- Owed by the maintainer afterward: one look on a real display (the window's first
  position, the fill's alpha, a click on a row).

### 6. Last: reconcile `tasks/double-integral-grapher.md` with what happened

That task's "Approach" and "Plan" were written on 2026-12-31 from this design, before
any of it was built. With the layer working, go through them and correct every claim
this task proved wrong or made simpler. In particular:

- **The hook's real shape.** If `LayerTools`, `Layer` or `IntegralState` ended up with
  different fields, update that task's code sketches to match the code.
- **What `grapher2d.run` still assumes about the window.** Re-derive the list in that
  task's "What a pane needs" from the code as it is after this task. Known today:
  `glViewport(0, 0, w, h)` in `apply_ortho_view`; the mid-frame
  `glClear(GL_DEPTH_BUFFER_BIT)`; `mouse_pan` and the scroll callback, which act
  wherever the cursor is; the held arrow keys; `cayley_gl.clear_viewport`; the GL state
  `run` sets once (`GL_LINE_SMOOTH`, `GL_BLEND`); and that `run` owns the window and the
  loop.
- **Whether the translucent fill worked**, and whether the prism layer should use the
  same call for the surface over the prisms.
- **Numbers.** How long a 200-row table and a 1,000-sample curve take per frame, if
  measured, because the reduced function is far costlier per sample than `sin`.
- **Difficulty.** Lower that task's `7` if the remaining work is smaller than it says,
  and record the change with its reason.

Then archive this task (done-record rewrite first), and leave the double-integral task
`open`.

## Milestones

Each is a state of the tree in which the program runs and shows one more thing, with a
check, and ends in one unsigned commit (the maintainer's go-ahead and his request for
commits along the way, William Emerison Six <billsix@gmail.com>, 2026-12-31). The commit
is filled in when the milestone is reached.

1. **A layer can draw on the 2D grapher.** `grapher2d.run(..., layers=())`, `Layer`,
   `LayerTools`. Check: `examples/grapher2d.py` under Xvfb for 12 s, exit 137 and no
   traceback; `make test`. Commit: `f434bbed`.
2. **The numbers, with no window.** `integral_approximation.py`'s pure core:
   `partition`, `RectangleTerm`, `rectangle_terms`, `rectangle_sum`, the two builders.
   Check: its doctests. Commit: `8b005e90`.
3. **Rectangles under the curve.** The layer and the runner
   `examples/integral_approximation.py`, no window of values yet. Check: the render
   probe's picture with the layer differs from the one without, inside `[a, b]` only.
   Commit: `f1a83c1a`.
4. **The window of values.** Controls, the table, the sum. Check: the widget-ID test;
   the probe's picture shows the window. Commit: `301663f2`.
5. **A selected row.** Click a row, its rectangle is brighter. Check: the probe with a
   term selected. Commit: `863bff22`.
6. **Documents.** gl-toolkit.md, `CHANGELOG.md`, `CLAUDE.md`. Check: `make format`,
   `make test`. Commit: `e16c5da8`.
7. **`tasks/double-integral-grapher.md` reconciled** (Design, step 6). Commit: the one
   that added this line, "tasks: double-integral task brought up to date".

## What was built differently from the design

- `RectangleTerm.start`, not `left`: with `b < a` that edge is on the right.
- `draw_mesh`'s primitive is typed `int`: `ty` rejects `_pipeline.GLenum` where
  PyOpenGL's stub wants `int`, and `draw_lines` already used `int`.
- The translucent fill needed no fallback: the constant-alpha blend works under Mesa
  llvmpipe.
- The render probe has two more things than planned: a `diff` subcommand that prints the
  box of changed pixels, and the choice of a picture with or without Dear ImGui
  (`scene`, `imgui`).
- Found on the way: `imgui.ini` in the working directory moves windows between runs, and
  the widget-ID test's frame wrote one into the repository once it drew a real window.
  Both are fixed and recorded in `tasks/reference/gl-toolkit.md`.
- Not done: the last line of Design step 6 (archive). The maintainer reviews first. Not
  seen on a real display: every check ran under Xvfb with software GL, and no check
  clicked or typed in the window (the probe's `select=I` sets the state a click sets).

## Not in this task

- A SymPy exact value beside the sum (the double-integral task has one; add it here only
  if the maintainer asks).
- Unequal partitions, the trapezoid rule, Simpson's rule.
- Any split viewport, and any change to `grapher3d`.
- Typing a function in at run time.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

1. The window's values are three columns per rectangle: the width `dx`, the height
   `f(x_i)`, and the area `f(x_i) * dx`; and one entry for the sum over the whole
   interval. (The request's "the dx, the dx, and the dx\*dy" read this way; confirmed.)
2. The approximation is a layer in its own module with its own runner;
   `examples/grapher2d.py` and `grapher2d`'s behavior without layers stay as they are.
   (Left to the agent's recommendation; chosen because the double integral needs the
   hook either way.)
3. Do not start the implementation until the maintainer says so.

Agent's choices within the design, open to correction: the layer is a dataclass of three
callables; the depth test is off while layers draw; the fill is translucent by a
constant blend factor; rows are selectable; `n` runs 1 to 200.
