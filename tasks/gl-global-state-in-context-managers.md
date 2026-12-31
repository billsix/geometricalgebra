# OpenGL calls that change global state go in context managers

**Done:** 2026-12-31 (the gacalc half; the book's half is its own task, below)

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31: "make a task to
study programming 3D computer graphics. I want it so that use program, for any call like
that in OpenGL that changes a global variable, is wrapped in a context manager, like
might be done for glPushMatrix with glPopMatrix at the end, but it should set the global
state back to some default, likely 0 for the handler. Make sure that's done both for
geometric algebra and for programming 3D computer graphics. And then as a last part of
the task, make sure that pattern is described in runClaude and in runCrush."

**Related:** github.com/billsix/Programming3DComputerGraphics
`tasks/gl-global-state-in-context-managers.md` (the demos' half, which imports what was
built here); github.com/billsix/runClaudeInContainer and its mirror
github.com/billsix/runCrushInContainer,
`tasks/opengl-pipeline-objects-and-state-context-managers.md` (the document);
`tasks/archive/2026/12/31/gl-one-pipeline-object-per-shader-program.md` (done first).

## What was built

- **`src/gacalc/gl/gl_state.py`:** `use_program`, `bound_vertex_array`, `bound_buffer`,
  `bound_texture`, `bound_framebuffer`, `enabled`, `disabled`, each a
  `contextlib.contextmanager` function, and `make_default_vertex_array` /
  `set_default_vertex_array`.
- **Every caller converted:** `_pipeline` (`make_vbo`, `make_vao`, `setup_window`),
  `cayley_gl` (the draw routines of `StandardObjects`, the frustum re-upload, the pane
  loop's clear), `grapher2d`, `grapher3d`, `labels`, `double_integral`.
- **`tools/check_gl_state_calls.py`,** a `make format` step that fails on a direct call
  in `src/gacalc/gl`, `examples` or `tools`. One line is exempt by a `# gl-state:`
  comment: `setup_window`'s depth test.
- **`tests/test_gl_state.py`:** nine tests against a recorder that stands in for
  `OpenGL.GL`; no window.
- The convention is in `tasks/reference/gl-toolkit.md` ("GL state is set in context
  managers"); `CLAUDE.md` and `CHANGELOG.md` name the module, and the changelog lists
  the behavior change as breaking for code that counted on a program staying current.

## Decisions

The maintainer's (William Emerison Six <billsix@gmail.com>, 2026-12-31), each the
agent's recommendation, taken:

1. Bindings first, then `glEnable` / `glDisable`; calls that set a value (`glViewport`,
   `glScissor`, `glBlendFunc`, `glPolygonOffset`) are not wrapped.
2. The book's early demos keep the bare `glUseProgram` calls, and a later chapter
   introduces the managers.
3. The managers are written once, in gacalc, and the book's demos import them.
4. The `glBindVertexArray(0)` calls in the book's `demo22a`, `demo23` and `demo24` were
   fixed first (that repository's
   `tasks/archive/2026/12/31/demos-22a-23-24-unbind-the-vertex-array.md`).
5. They are `contextlib.contextmanager` functions, the form the book's
   `mathutils.push_transformation` has. "Blocks of one kind do not nest" is stated in
   the docstrings and not checked at run time.

The agent's, made during the work while the maintainer was away, for him to overrule:

1. **A capability goes back to what it was, not to off.** "Back to the default" was
   decided for bindings. A capability has no one default here: `grapher2d` draws with
   blending on and `grapher3d` with it off, and the label renderer serves both. So
   `enabled` and `disabled` read `glIsEnabled` once on entry.
2. **A pane's frame state is one block** (`pane_gl_state`), replacing a `set_gl_state()`
   call at the top of each frame.
3. **`bound_texture` takes the texture unit** and ends with `GL_TEXTURE0` active, so
   `glActiveTexture` has no manager of its own.
4. **The label pass keeps its managers in a `contextlib.ExitStack`** that `end()`
   closes, since its callers draw between `begin()` and `end()`. It no longer reads the
   caller's vertex array and array buffer with `glGetIntegerv`.
5. **The vertex array's default is recorded by `make_default_vertex_array`** in a module
   variable, one per process. A program with two GL contexts would need one per context;
   none here has two.
6. **The check is a Python tool, not `git grep`,** because no gate inside the image runs
   `git`.

## What the study found

- **Dear ImGui's renderer is unaffected.** In the image (`imgui_bundle` 1.93),
  `python_backends/opengl_backend_programmable.py` saves the program, active texture
  unit, array and element buffers and vertex array before it draws and restores them,
  and does the same for the capabilities it sets.
- **Cost, timed with a stand-in for the GL call** (200,000 runs): two bare calls 91 ns,
  a `contextlib.contextmanager` block 735 ns, a class with `__enter__` / `__exit__` 212
  ns. At 100 blocks a frame the generator form adds 0.065 ms to a 16.7 ms frame. A real
  frame was not timed.
- **The book's demos keep a default vertex array bound, as gacalc does,** for the same
  reason (a macOS Core Profile context has no usable vertex array 0), and do not reset
  state after each draw: most of their `glUseProgram(0)` calls are one line at shutdown.
- **Only demos 1 to 20 carry `doc-region` markers,** and chapter 21 includes `demo21.py`
  whole, so the managers can appear from demo 22 on without changing code an early
  chapter quotes.

## Checks

- Nine pictures of the graphers and the double integral (`tools/*_render_probe.py`,
  private Xvfb, llvmpipe) byte-identical before and after, at each code commit.
- Frame 0 of eight visualization programs of
  github.com/billsix/Programming3DComputerGraphics (`model`, `modelview`, `modelview2d`,
  `modelvieworthoprojection`, `modelviewperspectiveprojection`, `pushmatrix`,
  `coordinatesystems`, `rasterize`), run in that project's image against this tree
  through its `tools/render_probe.py`: byte-identical before and after the `cayley_gl`
  conversion. Only frame 0 was compared; later frames animate.
- `ruff` and `ty` clean; `entrypoint/format.sh` exits 0; `pytest -m "not slow"`: 2,805
  passed, 2 skipped, 15 deselected.
- Not checked: a real display, a Mac, a hardware driver, `make test-full`.

## Owed

- **A gacalc release** carrying `gacalc.gl.gl_state`, made by the maintainer, before
  github.com/billsix/Programming3DComputerGraphics can import it from its pinned gacalc.
  That project's task waits on it.
- The sandbox document task can now describe what was built here.

## Commits

`157e2e70` (the module, the graphers, the labels), `effe7a84` (the `cayley_gl` conversion
and the check), then this record with the documents.
