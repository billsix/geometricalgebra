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

- **A non-zero VAO stays bound.** macOS Core Profile requires one; `_pipeline` binds a
  default VAO on purpose and never binds 0.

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
  numpy geometry builders are module-level and doctested. `run(functions)` /
  `run(surfaces)` opens the window and owns everything GL: pipelines, meshes, input
  handlers and the loop, as nested functions that close over the run's state (`nonlocal`
  for the few values they rebind). A runner (`examples/`, or modelviewprojection's) is a
  function list plus one `run` call.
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
- **2D: a caller adds to the grapher with layers, never by copying it.**
  `grapher2d.run(functions, title, layers=())` takes `Layer`s: three functions each.
  `setup(tools)` runs once the GL context exists and receives `LayerTools` (the plotted
  functions, the view, and the grapher's `build_mesh`, `update_mesh`, `draw_mesh` and
  `draw_mesh_translucent`). `draw(w, h)` runs each frame after the backdrop and before
  the curves, in plot coordinates, with the depth test off, so a layer's own draw order
  decides what is on top. `windows()` runs each frame beside the menu bar and draws the
  layer's ImGui windows; it calls no GL, so a test can run it without a window
  (`tests/test_gl_widget_ids.py`). A layer is usually a function that returns the three
  as closures over its state (`integral_approximation.layer`).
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
- **Double integral: split viewport.** `gacalc.gl.double_integral.run(integrands)` draws
  two panes side by side: the left pane (40% of the width) is an ortho view, auto-fit to
  the outer variable's range and the reduced function's range, showing rectangles for
  the inner sums; the right pane is the usual orbit perspective over the rectangle
  `[a, b] × [c, d]`, domain `x` to world `x`, domain `y` to world `z`, height `f` to
  world `y`. Each pane sets its own `glViewport` and clears color and depth before
  drawing, with the matrix stack reset between panes, because
  `cayley_gl.setup_ortho_2d_view` is a centered letterboxed viewport, not a split. Orbit
  dragging is gated to right-pane pixels; arrow keys still steer both. Label passes run
  per pane, each with that pane's own viewport size.
- **Double integral: prisms and sampling.** Prisms are 10 triangles per cell (top face
  plus four sides, bottom omitted, sides shaded darker); negative heights extend
  downward from the ground. The sample fraction along each cell defaults to 0, the
  left/beginning endpoint, in both directions; `1/2` gives the midpoint. The inner
  variable is selectable (`dy` then `dx`, or `dx` then `dy`). The exact value comes from
  cached sympy inner-then-outer integration with bounds converted through
  `sympy.Rational(str(value))` so decimal limits stay exact, falling back to the
  unevaluated `Integral` when `integrate` fails.
- **Rendering the double integral headless:**
  `python tools/double_integral_render_probe.py OUT.png [INTEGRAND_INDEX]` runs the real
  `run` under Xvfb with prisms on and labels off, reads the framebuffer with
  `glReadPixels` and writes a PNG, reporting the count of non-dark pixels.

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
