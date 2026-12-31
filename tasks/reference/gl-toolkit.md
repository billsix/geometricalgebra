# `gacalc.gl` — the OpenGL toolkit, its packaging, and its traps

**Reference document.** It states what is true of `src/gacalc/gl/` and how to work on
it. Read it before writing or debugging GL, GLFW or imgui code in gacalc. Update it in
place.

`gacalc.gl` came from github.com/billsix/modelviewprojection (mvp) on 2026-11-13
(`tasks/archive/2026/11/13/move-mvp-gl-toolkit-to-gacalc.md`). mvp's
`tasks/reference/gl-and-imgui-gotchas.md` is where most of these traps were found; its
entries cite the debugging sessions. This doc keeps the ones that apply to the moved
code.

## In one paragraph

`gacalc.gl` holds four modules:

- `matrix_stack` — model / view / projection matrix stacks;
- `_pipeline` — GLFW + imgui setup, shader compilation, VAO builders;
- `cayley_gl` — the toolkit that draws `gacalc.cayley` scenes;
- `labels` — TeX billboard labels.

Thirteen GLSL shaders ship next to them as package data. The modules need the optional
`gl` extra (glfw, PyOpenGL, imgui-bundle, Pillow), and nothing outside `gacalc.gl`
imports them, so `import gacalc` stays numpy + sympy only.
`tests/test_gl_import_boundary.py` enforces that.

## Packaging and the import boundary

- **The `gl` extra** (`pyproject.toml`) is glfw, PyOpenGL, imgui-bundle[glfw] and
  Pillow. PyOpenGL-accelerate is left out: it has no Python 3.15 wheel, and the lean
  image has no compiler to build one. Without it PyOpenGL logs one INFO line at import
  and marshals arrays a little slower.
- **Only `gacalc.gl` imports GL code.** `gacalc/gl/__init__.py` itself imports no GL
  module, so `gacalc.gl.SHADER_DIR` is readable without the extra; the submodules need
  it. `tests/test_gl_import_boundary.py` imports `gacalc`, `gacalc.g3`,
  `gacalc.cayley.cayleyscene` and `gacalc.gl` in a fresh interpreter each and fails if
  glfw, OpenGL, imgui_bundle or PIL appears in `sys.modules`.
- **Shaders are package data.**
  `[tool.setuptools.package-data] "gacalc.gl" = ["*.vert", "*.frag", "*.geom", "*.glsl"]`
  puts them in the wheel; check with a built wheel, not the source tree. Programs load
  them with `shader_dir=gacalc.gl.SHADER_DIR`.
- **The image always installs the GL stack** (no feature flag). That is the `gl` extra
  in the Python dependency layer, plus `entrypoint/07-install-gl.sh` in its own late
  layer: GLFW, Mesa GL/EGL and drivers, and the X11/Wayland libraries GLFW 3.4 loads
  with `dlopen`. `make test` collects doctests from all of `src/`, so it imports
  `gacalc.gl`, and the lean CI image (`MINIMAL_IMAGE=1`) must pass that gate.

## Running a window

- **On the maintainer's host,** `make shell` passes X11 and Wayland through
  (`X_FLAGS_FOR_CONTAINER`, `WAYLAND_FLAGS_FOR_CONTAINER`).
- **Wayland needs `PYGLFW_LIBRARY=/usr/lib64/libglfw.so.3`**, which the Makefile sets.
  Fedora's libglfw is one build for both X11 and Wayland. Pointed at it, the glfw
  package loads it first, imgui_bundle binds the same library (it needs an X11 symbol),
  and GLFW picks Wayland at run time.
  - Do not use `PYGLFW_LIBRARY_VARIANT=wayland`. It loads a Wayland-only library and
    imgui_bundle dies on the missing `glfwGetX11Window`.
- **`import glfw` before `import imgui_bundle`, always.** The first GLFW loaded into the
  process wins. imgui_bundle bundles an X11-only `libglfw.so.3`; if that one loads
  first, PyOpenGL cannot see the context under Wayland, and every GL 4.2+ ARB-aliased
  call (`glBindImageTexture`, …) raises `NullFunctionError` while `glGetString` still
  reports 4.6. `cayley_gl` imports glfw and OpenGL.GL before imgui_bundle and re-exports
  `imgui`; programs take imgui from there.
- **Headless (CI, a sandbox)** works with software GL. Run Xvfb outside the container
  and share its socket: `Xvfb :97 &`, then
  `podman run -e DISPLAY=:97 -v /tmp/.X11-unix:/tmp/.X11-unix …`. glfw reports
  `4.6 (Compatibility Profile) Mesa`. Check the result with `glReadPixels` rather than a
  screenshot, because llvmpipe windows capture black. Wrap every launch in
  `timeout -s KILL`.

## Conventions the code relies on

- **A math demo draws a right-handed math coordinate system, not a graphics one**
  (William Emerison Six <billsix@gmail.com>, 2026-12-31). In a 3D plot `e_3` is up and
  `e_1 × e_2 = e_3`. OpenGL's world is right-handed with `y` up, so `grapher3d` puts
  `e_1` on world `x`, `e_3` on world `y` and `e_2` on world **minus** `z`; putting `e_2`
  on world `+z` mirrors the plot (`x × z = -y`), which is the fault the labels showed
  until 2026-12-31. One function states the mapping,
  `grapher3d.world_point(x, y, height)`, with a doctest that `e_1 × e_2 = e_3`; every
  builder of plot geometry goes through it (a layer's flat vertex arrays through
  `double_integral.in_world`), and the light's angles are measured in the plot's axes.
  The starting camera (`rot_y = 135°`) looks from the quadrant where `e_1` and `e_2` are
  positive: `e_1` to the lower left, `e_2` to the lower right, `e_3` up. `cayley_gl`'s
  scenes draw `g3` vectors with `e_1, e_2, e_3` on world `x, y, z`, which is
  right-handed already, and the 2D grapher has `x` right and `y` up. Clip space after
  the projection is left-handed; nothing a demo labels is in it.

- **Matrices are row-major, `M @ column_vector`.** The transpose happens exactly at the
  `glUniformMatrix4fv` boundary (`GL_TRUE`). Do not "fix" that flag.

- **A derived matrix stack cannot be changed.** `MatrixStack.modelview` and
  `modelviewprojection` are products computed on demand; `rotate_*`, `translate`,
  `scale`, `multiply`, `planar_shadow`, `set_current_matrix` and `push_matrix` raise
  `ValueError` for them (`matrix_stack._stored_top`, `_not_a_stack`).

- **Winding is counter-clockwise everywhere.** Outward normals depend on it, so a new
  geometry builder documents its winding.

- **`-1` means "uniform/attribute not present".** Justify each check on its own: gating
  one uniform's use on another's presence caused a real bug (`cayley_gl` documents it).

- **One pipeline object per shader program** (`gacalc.gl.shader_pipelines`, and
  `labels.BillboardPipeline`). A pipeline object is a frozen dataclass named for its
  program that holds the program and the locations of that program's own uniforms
  (`u_…`) and attributes (`attr_…`), and nothing else:

  - **No vertex arrays.** One program draws many meshes (`LayerTools.build_mesh`), so a
    mesh is passed to the draw routine, not kept with the program.
  - **No field that another program has.** A draw routine that reaches for a uniform its
    program lacks is then an attribute error to `ty`; in a shared class with optional
    fields the value is `-1` and OpenGL ignores the call without a word.
  - **A builder function per program** (`build_lit_surface_pipeline(shader_dir)`) that
    compiles it with `_pipeline.compile_program` and looks up every location once.
  - **No base class.** `_pipeline.set_uniforms(u_m, u_v, u_p)` takes the three locations
    as integers, so nothing needs "any pipeline" as a type.

  The pattern is github.com/billsix/Programming3DComputerGraphics's, from its demo 21 on
  (`TrianglePipeline`, `GroundPipeline`); its book uses "pipeline" in prose only for the
  fixed-function and the transformation pipeline, and explains this pattern in a comment
  above `TrianglePipeline`. Still in the older shape: `cayley_gl`'s five programs, which
  share `_pipeline.Pipeline` (one class, fields that are `-1` where a program lacks
  them), because that repository's `mvpvisualization` programs import it
  (`tasks/gl-pipeline-objects-in-cayley-gl.md`).

- **GL constants are not `int`.** PyOpenGL constants subclass `int` at run time, but the
  type checker sees `OpenGL.constant.Constant`, so enum/bitfield parameters use
  `_pipeline.GLenum` (`int | Constant`), never a `# ty: ignore`.

- **Shaders compose by string concatenation.** GLSL 330 has no `#include`, so
  `compile_program` appends a `project_*.glsl` snippet to the vertex shader. Each shader
  carries gacalc's license header as `//` comments above `#version`, which GLSL allows.
  All 17 vertex × snippet × geometry-shader combinations the toolkit uses were compiled
  and linked under Mesa on 2026-11-13.

- **GL resources are freed through a registry.** Create handles with `_pipeline`'s
  builders so `cleanup()` releases them.

- **A non-zero VAO stays bound.** macOS Core Profile requires one; `setup_window` makes
  a default VAO with `gl_state.make_default_vertex_array()` and nothing binds 0.

- **GL state is set in context managers.** A call that makes a program, vertex array,
  buffer, texture or framebuffer current, or turns a capability on or off, goes through
  `gacalc.gl.gl_state`, so it is put back when its block ends, however the block ends:

  ```python
  with gl_state.use_program(pipeline.program), gl_state.bound_vertex_array(vao):
      GL.glUniform3f(pipeline.u_color, *color)
      GL.glDrawArrays(GL.GL_LINES, 0, count)
  ```

  - **A binding goes back to its default, not to what it was:** program 0, buffer 0,
    texture 0 with `GL_TEXTURE0` the active unit, framebuffer 0, and the window's
    default VAO. So blocks of one kind do not nest; a helper called inside a
    `use_program` block does not open its own (`StandardObjects._draw_volume`, whose two
    callers make the program current).
  - **A capability goes back to what it was** (`gl_state.enabled`, `gl_state.disabled`),
    because the panes differ: `grapher2d` draws with blending on, `grapher3d` with it
    off, and the label renderer serves both.
  - **A pane's frame is one block** (`pane_gl_state` in each `open_pane`), so a pane
    leaves no capability on for the next pane in the window.
  - **Calls that set a value are direct:** `glViewport`, `glScissor`, `glBlendFunc`,
    `glPolygonOffset`, `glHint`. Set one inside the block of the capability it belongs
    to.
  - **A `begin()` / `end()` pair holds its managers in a `contextlib.ExitStack`**
    (`LabelRenderer`), since its caller draws between the two.
  - **`make format` fails on a direct call** (`tools/check_gl_state_calls.py`, which
    reads `src/gacalc/gl`, `examples` and `tools`). A line that must stay direct says
    why in a `# gl-state: <reason>` comment; the one such line is `setup_window`'s depth
    test, the window's default.
  - **Dear ImGui's renderer is unaffected:** it saves the program, active texture unit,
    array and element buffers, vertex array and the capabilities it sets before it
    draws, and restores them (`imgui_bundle` 1.93, read 2026-12-31).
  - Checked without a window: `tests/test_gl_state.py` replaces the module's `GL` with a
    recorder.

- **imgui's `GlfwRenderer(window)` replaces the key callback without chaining.** Set
  your `glfw.set_key_callback` *after* creating it. It also swallows the mouse-button
  callback, so poll `glfw.get_mouse_button` and gate on
  `imgui.get_io().want_capture_mouse`.

- **Keep sympy out of the frame loop.** gacalc's general transform layer can return
  symbolic coefficients. If a visualization's frame time collapses, check coefficient
  types first. `cayleyscene.to_matrix` casts to float64 for exactly this reason
  (`tests/test_focus_to_matrix.py`).

- **A widget whose label comes from data is drawn under a pushed ID.** Dear ImGui makes
  a widget's ID from its label and its scope, and of two widgets with one ID only the
  first reacts. `cayley_gl.render_tree` pushes each child group's place among its
  siblings, and `grapher3d`'s Surface menu each surface's place in the list; a program
  that calls `render_tree` for several top-level groups pushes an ID around each call.
  `tests/test_gl_widget_ids.py` reads the IDs from a frame drawn with no window. The
  rule in full: github.com/billsix/runClaudeInContainer
  `tasks/reference/imgui-native-and-webassembly.md`, "Widget IDs: when to push one".

## The graphing calculators (`gacalc.gl.grapher2d`, `grapher3d`, `integral_approximation`, `double_integral`)

- **Shape.** The authored data types (`PlottedFunction`, `Surface`), view state and
  numpy geometry builders are module-level and doctested. Each grapher's
  `open_pane(window, imguiio, functions_or_surfaces, layers, view_state, controls_menu)`
  owns everything GL (pipelines, meshes, input handlers) as nested functions that close
  over the pane's state (`nonlocal` for the few values they rebind), and returns a
  `cayley_gl.Pane`. `run(functions)` / `run(surfaces)` is `cayley_gl.setup`, one pane
  over the whole framebuffer, and `cayley_gl.run_panes`. A runner (`examples/`, or
  modelviewprojection's) is a function list plus one `run` call.
- **A window is a list of panes (`cayley_gl.run_panes`).** A `Pane` is seven functions:
  `frame(rect, has_cursor)`, `menus()`, `windows()`, `on_key(key, action)`,
  `on_scroll(y_off)`, `invalidate()`, `cleanup()`. A `Rect` is `(x, y, w, h)` in
  framebuffer pixels from the bottom left. Each frame `run_panes` draws one menu bar
  (File, each pane's menus, View), the panes' ImGui windows and the owner's, then for
  each pane sets `glViewport` to its rectangle and clears it. Rules a pane follows:
  - **It sets the GL state it draws with, every frame** (`set_gl_state`): the 2D grapher
    turns line smoothing and blending on, the 3D grapher turns smoothing off, and each
    would otherwise inherit the other's.
  - **A clear is scissored to the rectangle.** `glClear` ignores the viewport, so an
    unscissored clear in one pane erases the others (the 2D grapher's depth clear after
    its backdrop is one).
  - **It sizes everything from `rect`**, never from the window: the ortho view, the
    aspect ratio, the label pass.
  - **It reads the mouse only when `has_cursor`.** The active pane is the one under the
    cursor, and it does not change while the left button is held, so a drag that leaves
    its pane keeps going. Keys go to every pane; the wheel goes to the active pane,
    unless Dear ImGui wants the mouse.
  - **Two panes' menus need different names**, or Dear ImGui merges them: `open_pane`
    takes `controls_menu`.
- **`cayley_gl.place_next_window(anchor, width)`** says where an ImGui window first
  opens: `(0, 0)` the top left under the menu bar, `(1, 1)` the bottom right. A layer
  that draws a window takes a `window_anchor`, so a program with several windows places
  each. A window the user has moved stays where it was put.
- **2D: resample per pixel column.** Curves are resampled across the visible x range,
  one sample per pixel column, whenever the view pans or zooms. A fixed sample set over
  a fixed range cannot stay smooth when zoomed in and also avoid dropped sub-pixel
  segments (a dashed look at the peaks) when zoomed out.
- **2D: clear depth after the backdrop.** The shared GL setup leaves depth testing on
  (`GL_LESS`) and the whole plot sits at z = 0. A curve pixel over an already-drawn grid
  pixel then has equal depth and is rejected, punching holes in the curve where it runs
  along a grid line. `frame` clears the depth buffer after the backdrop.
- **2D: line smoothing needs blending on.** Thousands of tiny `GL_LINE_STRIP` segments
  drop pixels under GL's diamond-exit rule, so `run` enables `GL_LINE_SMOOTH` with
  blending. That is also why the label pass must restore `GL_BLEND` (below).
- **3D: the solid mesh is lit per fragment (Blinn-Phong, half-vector model)** by one
  directional light (`lit_surface.vert` / `lit_surface.frag`; the Light menu sets its
  azimuth, elevation and the shininess; `T` switches lighting off, which leaves the
  height-colored solid). The lighting is in view space, so the shader needs no eye
  position: `L` is the light's world direction rotated by the view matrix, `V` is
  `-position`, `H = normalize(L + V)`, and a fragment seen from behind has its normal
  flipped toward the eye. The normals are `(-df/dx, 1, -df/dy)` normalized, built as the
  cross product of the two tangents with gacalc (`surface_normal`, `build_normals`); the
  partial derivatives come from sympy, which differentiates the `Surface.fn` once on
  symbols (so an authored `fn` must not cast to `float`), and central differences stand
  in for a `fn` that cannot take symbols and for a point where the derivative is
  undefined (a cone's tip).
- **A plotted function without a value at a sample** (a pole, a square root of a
  negative number, an overflow: `ArithmeticError` or `ValueError`) gives a NaN vertex in
  `grapher2d.sample_curve`, a gap in the curve. Any other exception is a bug in the
  function and still stops the grapher with its traceback.
- **Rendering the 3D solid headless:**
  `python tools/grapher3d_render_probe.py OUT.png [lit|unlit] [SURFACE_INDEX]` runs the
  real `run` under Xvfb with the solid on, reads the framebuffer with `glReadPixels` and
  writes a PNG. At the default camera the plane surface (index 1) is seen exactly
  edge-on and draws nothing, lit or not.
- **Checking them headless:** run each runner under Xvfb with `timeout -s KILL 12`. Exit
  137 with no traceback means it opened the window and drew frames for the whole run
  (2026-11-13, both runners).
- **A caller adds to a grapher with layers, never by copying it.**
  `grapher2d.run(functions, title, layers=())` and
  `grapher3d.run(surfaces, title, layers=())` (and both `open_pane`s) take `Layer`s:
  three functions each. `setup(tools)` runs once the GL context exists and receives that
  grapher's `LayerTools`. `draw(w, h)` runs each frame. `windows()` runs each frame
  beside the menu bar and draws the layer's ImGui windows; it calls no GL, so a test can
  run it without a window (`tests/test_gl_widget_ids.py`,
  `tests/test_gl_double_integral.py`). A layer is usually a function that returns the
  three as closures over its state (`integral_approximation.layer`,
  `double_integral.prism_layer`).
  - **2D:** the tools are the plotted functions, the view, and `build_mesh`,
    `update_mesh`, `draw_mesh`, `draw_mesh_translucent`. `draw` runs after the backdrop
    and before the curves, in plot coordinates, with the depth test off, so a layer's
    own draw order decides what is on top.
  - **3D:** the tools are the surfaces, the view, and `build_lines` / `update_lines` /
    `draw_lines` (unlit line segments) and `build_colored` / `update_colored` /
    `draw_colored` (triangles with a color per vertex). `draw` runs after the surface
    and its wireframe and before the labels, in world coordinates, with the depth test
    on. Faces with their own edges drawn over them need `glPolygonOffset(1, 1)` under
    `GL_POLYGON_OFFSET_FILL` on the faces, or the edges tie with them in depth and break
    up.
- **2D: a translucent fill uses a constant blend factor.** The shared line shader writes
  `vec4(color, 1.0)`, so `draw_mesh_translucent` sets `glBlendColor` and
  `GL_CONSTANT_ALPHA` for its one draw and puts `GL_SRC_ALPHA` back (the smooth lines
  and the label pass need it). Works under Mesa llvmpipe.
- **Integral approximation (`gacalc.gl.integral_approximation`).** The numbers are pure
  functions: `rectangle_terms(fn, a, b, n, fraction)` gives one `RectangleTerm` per
  part, `rectangle_sum` adds the areas, and the two builders make the fill and the edges
  from the same terms, so the table and the picture cannot disagree. `fraction` is where
  in each part the height is read (0 the edge nearer `a`, 1/2 the midpoint, 1 the far
  edge). A value the function does not have is NaN: no rectangle, `undefined` in the
  table and in the sum. `b < a` gives negative widths. `layer(state)` draws them and the
  "Integral approximation" window (controls, a row per rectangle, the sum; a clicked
  row's rectangle is drawn again on top). The terms are computed again only when
  `(a, b, n, fraction, function_index, revision)` changes; a caller whose `fn` reads
  other state adds 1 to `revision`. Runner: `examples/integral_approximation.py`.
- **Rendering the integral approximation headless, with or without Dear ImGui:**
  `python tools/integral_approximation_render_probe.py shot OUT.png [layer|plain] [scene|imgui] [select=I]`
  runs the real `grapher2d.run` under Xvfb and reads the framebuffer on frame 6. `scene`
  reads before `imgui.render()`, so the picture has no menu bar and no windows; `imgui`
  reads after the ImGui draw and before the buffers swap, so it has them. Its
  `diff A.png B.png` prints how many pixels differ and the box that holds them, which
  checks a change by where it is: the layer changed columns 959..1095 and rows 417..540
  of a 1920x1080 picture, exactly `[0, 2]` wide and the tallest rectangle high.
- **`imgui.ini` moves windows between runs.** Dear ImGui saves window positions in
  `imgui.ini` in the working directory (gitignored here) and reads it at the next start,
  where it overrides a `first_use_ever` position. A picture taken for a check must not
  depend on it: the probe runs in an empty directory, and a test's context calls
  `io.set_ini_filename("")`.
- **Double integral (`gacalc.gl.double_integral`): the two graphers in one window.**
  `run(surfaces)` opens a `grapher3d` pane on the right (60% of the width) and a
  `grapher2d` pane on the left, and adds a layer to each; it draws nothing itself.
  - **Right:** `prism_layer` draws one prism per cell of the partition of
    `[a, b] × [c, d]` (in the 3D grapher's right-handed plot, through `in_world`; a
    negative height goes down from the ground) and the "Prisms" window, a row per prism.
  - **Left:** two curves of the outer variable: `g`, the inner integral, exact, from
    SymPy (`exact_reduced_function`), and `G`, the inner sum (`reduced_at`).
    `integral_approximation.layer` stands the outer sum's rectangles under `G` and lists
    them in "Outer sum". The gap between `g` and `G` is the inner sums' error.
  - **The owner's windows:** "Double integral" (the controls; `dx`, `dy`, `dx * dy`; the
    sum, the exact value, their difference) and "Inner sum" (the inner terms of one
    outer part). Both are module-level functions that call no GL.
  - **One selection, shown and taken by every window:** `Selection` holds an outer part
    and, inside it, at most one inner part (one prism), and which window changed it. A
    click on a row of "Outer sum", "Inner sum" or "Prisms" sets it; each table draws its
    selected row, "Prisms" tints the other rows of the outer part, and a table scrolls
    once to a row selected elsewhere (`Selection.wants_scroll`). The inner-sum and prism
    tables are one function, `draw_terms_table`. The outer sum's table belongs to the
    one-variable layer: the owner copies the outer part to and from
    `IntegralState.selected_term` each frame.
  - **The selection in the 3D scene:** the outer part's prisms are lightened, the one
    selected prism is orange with white edges, and the plane section of the surface that
    the inner sum runs along is drawn (`build_section`). The section and the selected
    prism's edges are drawn with the depth test off: a prism behind taller ones changed
    no pixel otherwise.
  - **The continuous case, typeset on the left pane:** `continuous_formulas` builds four
    lines from SymPy (the iterated integral and its value, `g` and its closed form, the
    outer integral of `g`, the inner sum `G`), every product a literal `*`, with "(no
    closed form)" where SymPy has none. `formula_layer` pins them to the pane's top left
    corner through `grapher2d.LayerTools.draw_pinned_labels` (screen space, one glyph
    size: `LabelRenderer.size` and the `anchor` of `LabelRenderer.draw`). They are
    typeset again only when the surface, the region or the order changes and no ImGui
    item is active, since each new line is one LaTeX run. With no `texExpToPng` the
    first three are plain text in the "Double integral" window. The limits are
    expressions (`iterated_integral_latex`), ready for an inner limit that depends on
    the outer variable.
  - **`sync`, once a frame after the controls and before the panes draw,** compares the
    problem (surface, limits, counts, sample points, inner variable) with the one last
    seen. On a change it sets the outer sum's limits, bumps `IntegralState.revision`,
    recomputes the exact function and value, and calls the left pane's `invalidate`.
  - **Three sums must agree:** the prisms' (`prism_sum`), the cells' (`rectangle_sum`),
    and the outer sum of inner sums; `tests/test_gl_double_integral.py` checks them for
    both inner variables.
- **Double integral over a region bounded by curves.** `run(surfaces, regions=[...])`
  offers each `Region` beside the rectangle, in the "Double integral" window's region
  list.
  - **A limit is a number or a function of the other variable** (`Bound`): every
    function that takes `a, b, c, d` takes either, read with `bound_at(bound, other)` as
    a number and `bound_expression(bound, symbol)` as SymPy. Only one pair may be
    functions, and the outer pair is numbers. The functions are ordinary Python with no
    `float` casts, so one definition serves the sums and SymPy.
  - **A `Region`** is a label, the outer interval, the two curves (`lower`, `upper`),
    the variable they bound (`inner`), and optionally the same region described for the
    other order (`other_order`). `DoubleIntegralState.region` is the one in use, None
    for the rectangle; `bounds_of(state)` gives the four limits, and
    `choose_region(state, region)` switches (it sets the order and the outer interval).
  - **`prism_terms` is the one place that cuts a region into cells.** It reads the inner
    limits at each outer part's sample point, so an outer part's prisms share one inner
    width and the prisms step along the boundary. A `PrismTerm` carries its cell
    (`x0, x1, y0, y1`); the sums and every mesh are built from the terms.
  - **The window:** the curved limits are shown as formulas, not typed
    (`region_limits_text`, cached per region); the widths are a range
    (`region_width_lines`); the order of integration is the region's, and the other
    radio button is enabled only where `other_description` finds a second description.
  - **In the 3D pane** the region's boundary is drawn on the ground
    (`build_region_outline`).
  - **A third pane, between the two, shows the region from above** (`region_layer` on a
    `grapher2d` pane with no functions): the cells the prisms stand on
    (`build_footprints`), the boundary over them, the selected outer part brighter, the
    selected prism's cell orange. It is in the `x, y` plane for either order. The layout
    is `three_pane_layout` (30%, 18%, the rest); a run with no regions keeps the two
    panes.
  - **Checked without a window:** for three regions the prisms' sum, the outer sum of
    inner sums and the sum of the discrete reduced values agree with a double loop
    written in the test, and the exact value is the one SymPy gives the integral written
    out there.
  - **Known flaws:** in the three-pane layout the left pane is narrow enough that its
    vertical axis label sits on the first formula line; and with the sample point at an
    end where the two curves meet, that part's prisms have no width.
- **Double integral: SymPy integrates only when the problem changes.**
  `_reduced_expression` caches inner-then-outer integration, with bounds converted
  through `sympy.Rational(str(value))` so decimal limits stay exact, and falls back to
  the unevaluated `Integral` when `integrate` fails (the window then says so, and `g` is
  not drawn). `exact_reduced_function` compiles the reduced expression once with
  `sympy.lambdify`, so the grapher's per-pixel-column sampling does arithmetic only. A
  typed limit is taken on Enter, not per keystroke: the cone example takes 1.2 s to
  integrate.
- **Rendering the double integral headless:**
  `python tools/double_integral_render_probe.py shot OUT.png [scene|imgui] [surface=K] [select=I[,J]] [no-prisms] [no-rectangles] [labels] [region=K[x]] [regions]`
  runs the real `double_integral.run`, and `diff A.png B.png` works as the one-variable
  probe's does. A change that belongs to one pane must stay in it: at 1920 wide the
  split is column 768; leaving out the prisms changed columns 1256..1431 only, leaving
  out the rectangles columns 384..519 only, and selecting an outer part changed pixels
  in both. The probes share `tools/render_probe_common.py`.
- **What a headless picture does not check:** which pane a drag, the wheel or the arrow
  keys move, and anything typed or clicked in a window. Those need a person at a
  display.

## TeX billboard labels (`gacalc.gl.labels`)

- `LabelRenderer` shells out to `texExpToPng` (github.com/billsix/tex-expression-to-png)
  to render a LaTeX string to a transparent PNG. It uploads that as an RGBA texture and
  draws it as a camera-facing billboard (`billboard.vert` / `billboard.frag`) at a
  constant screen size, in both ortho and perspective views
  (`clip.xy += offset * clip.w`).
- **The image builds `texExpToPng` when `USE_TEX_LABELS=1`** (the Makefile's default;
  off with `MINIMAL_IMAGE=1`), pinned by the Dockerfile's `TEXEXP_COMMIT` ARG to the
  commit mvp builds. `entrypoint/08-install-tex-labels.sh` installs the build tools and
  the TeX set the tool's preamble loads (`standalone` with `varwidth`, `amsmath`,
  `xcolor`, `dvipng`); `entrypoint/install-texexp.sh` fetches, builds and installs it,
  then renders one label, so a broken TeX set fails the image build.
- **Where `texExpToPng` is not on `PATH`, labels turn off silently.**
  `LabelRenderer.available` is `False` and every method is a no-op, so a missing tool
  shows up only as a grapher with no labels. Check with `which texExpToPng` in the
  container. To check that labels draw headless, open a hidden GLFW window under Xvfb,
  call `begin` / `draw(r"\sin(x)", (0, 0, 0))` / `end` with identity matrices over
  black, and count lit pixels with `glReadPixels` (2,503 of 400 × 200 on the image built
  2026-11-13).
- The shader paints the glyph using the texture's **alpha** as a mask, never its RGB, so
  the label color comes from the shader whatever `--fg` produced.
- texExpToPng writes `formula.tex`/`.dvi` into the current directory, so the renderer
  runs it in its own scratch directory.
- A label pass drawn over another program must save and restore that program's GL state
  (`GL_BLEND`, `GL_DEPTH_TEST`, the VAO). `begin()` / `end()` do this. Forcing a fixed
  state broke grapher2d's line smoothing.
