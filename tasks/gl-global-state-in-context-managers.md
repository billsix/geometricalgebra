# OpenGL calls that change global state go in context managers

**Status:** in progress — started 2026-12-31 under the maintainer's overnight go-ahead;
milestones at the end

**Priority:** 5

**Difficulty:** 6

**Started:** 2026-12-31

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31: "make a task to
study programming 3D computer graphics. I want it so that use program, for any call like
that in OpenGL that changes a global variable, is wrapped in a context manager, like
might be done for glPushMatrix with glPopMatrix at the end, but it should set the global
state back to some default, likely 0 for the handler. Make sure that's done both for
geometric algebra and for programming 3D computer graphics. And then as a last part of
the task, make sure that pattern is described in runClaude and in runCrush."

**Related:** the same task in github.com/billsix/Programming3DComputerGraphics,
`tasks/gl-global-state-in-context-managers.md` (one design, two repositories; the design
is decided once, in whichever is done first, and copied); in
github.com/billsix/runClaudeInContainer and its mirror
github.com/billsix/runCrushInContainer,
`tasks/opengl-pipeline-objects-and-state-context-managers.md` (the document, the last
part of this work).

**Depends on:** `tasks/archive/2026/12/31/gl-one-pipeline-object-per-shader-program.md`,
done 2026-12-31: a program's context manager reads beside its pipeline object.

## BLUF

OpenGL keeps a current program, a current vertex array, current buffers, textures and a
framebuffer, and a draw call uses whichever are current. Code that sets one and forgets
to put it back leaves it set for everything drawn later. This task wraps each such call
in a context manager, so the state is set for a block and put back to its default when
the block ends, however it ends:

```python
with use_program(triangle.program):
    GL.glUniformMatrix4fv(triangle.u_mvp, 1, GL.GL_TRUE, mvp)
    with bound_vertex_array(triangle_vao):
        GL.glDrawArrays(GL.GL_TRIANGLES, 0, 3)
# here no program is current
```

Done means no direct call to a wrapped GL function is left outside the module that
defines the context managers, a check enforces that, and every picture and every demo is
unchanged.

## Context

### What was found by reading (2026-12-31; nothing was run)

- **github.com/billsix/Programming3DComputerGraphics already has the model:**
  `mathutils.push_transformation`, a `contextlib.contextmanager` whose docstring calls
  itself "the Python analogue of OpenGL's `glPushMatrix` / `glPopMatrix` pair" and says
  why the `finally` matters: the pop happens whether the block finishes or raises, so a
  failed draw cannot unbalance the stack for every later frame.
- **github.com/billsix/Programming3DComputerGraphics's demos put state back by hand
  today:** 31 calls of `glUseProgram(0)` or `glBindVertexArray(0)` across twelve files
  that call `glUseProgram`. Each is a pair the reader must match by eye, and one an
  exception skips.
- **gacalc mostly does not put it back:** two such resets in `src/gacalc/gl/`. Its panes
  instead set what they need at the start of each frame (`set_gl_state` in each
  `open_pane`), which the two-pane double-integral window made necessary on 2026-12-31:
  the 2D grapher turned line smoothing on and the 3D grapher inherited it.
- **Calls in gacalc that change global state, by file** (`glUseProgram`,
  `glBindVertexArray`, `glBindBuffer`, `glBindTexture`, `glEnable`, `glDisable`,
  `glBlendFunc`, `glPolygonOffset`, `glScissor`, `glViewport`): `cayley_gl` 21, `labels`
  19, `grapher2d` 16, `grapher3d` 12, `_pipeline` 7, `double_integral` 3.

### Read first

- github.com/billsix/Programming3DComputerGraphics:
  `src/programming3dcomputergraphics/mathutils.py` (`push_transformation`), the demos
  from 20 on, `mvpvisualization/`, and the book chapters that include their code
  (`book/docs/ch20.rst` on).
- github.com/billsix/geometricalgebra: `tasks/reference/gl-toolkit.md` ("A non-zero VAO
  stays bound", "GL resources are freed through a registry", "A window is a list of
  panes"), `src/gacalc/gl/_pipeline.py`.

## Study findings (2026-12-31, by reading both repositories; one timing was run)

What reading settled, point by point of "What to study", and three corrections to the
Context above, which was written from counts alone.

**Corrections.**

- **The book's demos do not reset state after each draw.** `demo21.py`'s
  `draw_triangles` sets the program and the vertex array, draws, and leaves both set. Of
  the `glUseProgram(0)` calls (10, in seven files), most are one line at shutdown.
- **The book's demos keep a default vertex array bound, as gacalc does,** and for the
  same stated reason: `demo21.py` creates `_default_vao`, binds it, and says "we never
  call `glBindVertexArray(0)`", because a macOS Core Profile context forbids vertex
  array 0. gacalc's `_pipeline.setup_window` has the same lines.
- **Three later demos broke that rule until 2026-12-31.** `demo22a.py`, `demo23.py` and
  `demo24.py` bound vertex array 0 after their draws; each now keeps a `default_vao` and
  binds it instead (github.com/billsix/Programming3DComputerGraphics
  `tasks/archive/2026/12/31/demos-22a-23-24-unbind-the-vertex-array.md`). Not yet run on
  a Mac. A context manager whose default is the default vertex array removes these by
  construction.

**The study points.**

1. **Which calls.** Per the decision, bindings first. Found in the two repositories:
   `glUseProgram`, `glBindVertexArray`, `glBindBuffer`, `glBindTexture`,
   `glActiveTexture`, `glBindFramebuffer` (`demo22`'s shadow pass). No
   `glBindRenderbuffer`.
2. **Default against previous: the default, and blocks of one kind do not nest.**
   Nothing in either repository needs a nested block of one kind: a draw routine binds
   one program and one vertex array. The shadow demos bind a framebuffer, draw, and bind
   0, which is one block.
3. **The vertex array's default is the window's default vertex array in both
   repositories,** not 0 (the Context guessed 0 for the book). The manager therefore
   needs that handle: either `setup_window` records it where the manager can read it, or
   the manager reads it once with `glGetIntegerv(GL_VERTEX_ARRAY_BINDING)` when the
   context is made.
4. **Cost.** Timed in plain Python with a stand-in for the GL call (200,000 runs): two
   bare calls 91 ns; a `contextlib.contextmanager` block 735 ns; a class with
   `__enter__` and `__exit__` 212 ns. At 100 blocks a frame the generator form adds
   0.065 ms to a 16.7 ms frame. Either form is affordable; the class form costs a sixth
   as much and can refuse to nest with one field. Not measured: a real frame of
   `grapher3d` or demo 22.
5. **Dear ImGui's renderer: not checked.** `imgui_bundle` is not installed outside the
   project containers, and the container was in use. To do: read
   `imgui_bundle/python_backends/opengl_backend_programmable.py` in the image for the
   state it saves and restores.
6. **The book's included code is smaller than the Context feared.** Only demos 1 to 20
   carry `doc-region` markers, and of the shader demos that is `demo20.py` alone (three
   regions: the imports, the OpenGL version, compiling the shaders; its one
   `glUseProgram` is outside them). Chapter 21 includes `demo21.py` as a whole file. So
   the decision "early demos keep the bare calls" comes to: `demo20` and `demo21` stay
   as they are, and the managers appear from demo 22 on, or in a new chapter after 21.
7. **Where they live.** gacalc: a new `src/gacalc/gl/gl_state.py`, since
   github.com/billsix/Programming3DComputerGraphics already imports `gacalc.gl` in its
   later demos (`matrix_stack`, `_pipeline.GLenum`) and can import the managers from
   there instead of keeping a second copy. That makes it one implementation, not two
   with the same names.
8. **Enforcement.** A
   `git grep -n -E 'GL\.gl(UseProgram|BindVertexArray|BindBuffer| BindTexture|BindFramebuffer|ActiveTexture)\(' -- '*.py' ':!src/gacalc/gl/gl_state.py'`
   that must print nothing, as a `make format` step, with an allowlist for the demos
   that keep bare calls on purpose.

## What to study, and decide, before changing code

1. **Which calls.** Three kinds, by how they behave:
   - **Bindings with an obvious default of 0:** `glUseProgram`, `glBindBuffer` (per
     target), `glBindTexture` (per target, per active unit), `glBindFramebuffer`,
     `glBindRenderbuffer`, `glActiveTexture` (default `GL_TEXTURE0`).
   - **Capabilities:** `glEnable` / `glDisable` (depth test, blend, scissor, polygon
     offset, line smooth). The default is "off" for most and a program's own choice for
     depth testing.
   - **Parameters:** `glViewport`, `glScissor`, `glBlendFunc`, `glBlendColor`,
     `glPolygonOffset`, `glDepthFunc`, `glClearColor`, `glLineWidth`, `glPolygonMode`.
     Their defaults are values, not 0.
2. **"Back to the default" against "back to what it was".** The maintainer asked for the
   default (0). The two differ when blocks of one kind nest: with restore-to-default,
   leaving an inner `use_program` block leaves no program current for the rest of the
   outer block. Restore-to-previous needs `glGet*` (a round trip to the driver each
   time) or a stack kept in Python. Recommended: the default, plus the rule "blocks of
   one kind do not nest", checked in the context manager with a flag in debug runs.
3. **The vertex array is the exception to 0.** A macOS Core Profile context needs a
   non-zero VAO bound, and gacalc keeps a default one bound for that reason
   (`_pipeline`). The default for `bound_vertex_array` is that VAO where the program has
   one, and 0 in the book's demos, which bind 0 today.
4. **Does a wrapped block cost anything per frame?** A `contextlib.contextmanager`
   generator is created per `with`. Measure a frame of `grapher3d` and of demo 22 before
   and after; a class with `__enter__` / `__exit__` is the cheaper form if it shows.
5. **Dear ImGui's renderer** saves and restores GL state around its own drawing. Confirm
   it is unaffected, and that state it restores matches the defaults a frame ends with.
6. **The book's included code.** github.com/billsix/Programming3DComputerGraphics's
   demos are the source the book shows, through `doc-region` markers. A `with` block
   changes the indentation and the lines of every draw routine the book quotes, and the
   prose around them that explains `glUseProgram(0)`. Decide whether the early chapters
   keep the bare calls (so a reader first sees what OpenGL does) and a later chapter
   introduces the context managers, as the book introduces the matrix stack.
7. **Where the context managers live.** One module in each project (gacalc:
   `src/gacalc/gl/`, a new `gl_state.py` or in `_pipeline.py`; the book:
   `src/programming3dcomputergraphics/`), with the same names and signatures in both, so
   the sandbox document describes one thing.
8. **How it is enforced.** A check that fails on a direct call to a wrapped function
   outside that module (`git grep` with a path exclusion, as a `make format` step), so
   the pattern does not erode.

## Plan (after the study)

1. The study, written up: in github.com/billsix/geometricalgebra as a section of
   `tasks/reference/gl-toolkit.md`, in github.com/billsix/Programming3DComputerGraphics
   in its own reference documents. The decisions on points 1 to 8.
2. The context managers, with doctests where one can run without a GL context (a fake
   that records calls), and one program converted in each repository.
3. The rest, a file at a time, each behind its picture or its 12-second run.
4. The check from point 8.
5. The book's prose, where the code it shows changed.
6. Tell the sandbox task what was built, so its document describes the real thing.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

Both were the agent's recommendations, which he took.

1. **Bindings first, then capabilities; parameters are left alone.** The context
   managers cover the program, the vertex array, buffers, textures and the framebuffer.
   After those, `glEnable` / `glDisable` get one too, since the two-pane window in
   gacalc already showed a capability leaking from one pane to the next. `glViewport`,
   `glScissor`, `glBlendFunc` and the other calls that set a value are not wrapped by
   this task.
2. **The book's early demos keep the bare `glUseProgram` calls,** and a later chapter
   introduces the context managers, so the reader sees the call a manager wraps before
   the manager. Which chapter is for the study to propose (point 6).

## Decisions from the study (William Emerison Six <billsix@gmail.com>, 2026-12-31)

All three were the agent's recommendations, which he took.

1. **The context managers are written once, in gacalc** (`gacalc.gl.gl_state`), and
   github.com/billsix/Programming3DComputerGraphics's demos import them, as its later
   demos already import `gacalc.gl`. Known cost: a reader of a book demo opens a second
   repository to see what `use_program` does; the book's prose should show the manager's
   few lines where it introduces it. The work is done in
   github.com/billsix/geometricalgebra first, released, and then used in
   github.com/billsix/Programming3DComputerGraphics.
2. **The `glBindVertexArray(0)` calls in `demo22a`, `demo23` and `demo24` are fixed
   first,** as a small task of their own in
   github.com/billsix/Programming3DComputerGraphics:
   `tasks/archive/2026/12/31/demos-22a-23-24-unbind-the-vertex-array.md` there.
3. **The managers are `contextlib.contextmanager` functions,** the form
   `mathutils.push_transformation` has. The 0.5 microseconds a block that a class would
   save is not felt, and the book already teaches this form. The rule "blocks of one
   kind do not nest" is stated in the docstrings and not checked at run time.

## Milestones (2026-12-31)

Each ends in a commit whose second paragraph names it. The check for every one that
changes drawing code: lint, types, the GL tests, and nine pictures of the graphers and
the double integral (`tools/*_render_probe.py` under a private Xvfb), byte-identical to
the ones taken before the task.

1. **Dear ImGui's renderer, read** (the study's point 5). In the image,
   `imgui_bundle/python_backends/opengl_backend_programmable.py` saves the current
   program, active texture unit, array buffer, element buffer and vertex array before it
   draws and puts each back after, and saves and restores the capabilities it sets
   (blend, cull face, depth test, scissor test) through `get_common_gl_state` /
   `restore_common_gl_state`. So it is unaffected by what a frame leaves current, and
   leaves a frame's state as it found it.
2. **`gacalc.gl.gl_state` and the graphers.** `use_program`, `bound_vertex_array`,
   `bound_buffer`, `bound_texture`, `bound_framebuffer`, `enabled`, `disabled`,
   `make_default_vertex_array`; tests against a recorder; `_pipeline`'s buffer and
   vertex-array helpers, `grapher2d`, `grapher3d`, `labels`, `double_integral` and the
   pane loop converted.
3. **`cayley_gl`'s draw routines.**
4. **The check** that no wrapped call is left outside `gl_state.py`, as a `make format`
   step.
5. **Documents:** `tasks/reference/gl-toolkit.md`, `CLAUDE.md`, `CHANGELOG.md`, and what
   the sandbox document task and the book's task need to know.

### What milestone 2 decided

- **A capability goes back to what it was, not to off.** The decision "back to the
  default" was made for bindings. A capability has no one default here: `grapher2d`
  draws with blending on and `grapher3d` with it off, and the label renderer, which both
  call, must leave each as it found it. `enabled` and `disabled` therefore read
  `glIsEnabled` once on entry. This is the agent's choice, made while the maintainer was
  away.
- **A pane's frame state is one block.** `set_gl_state()` at the top of each pane's
  frame became `with pane_gl_state():` around the frame, so a pane no longer leaves line
  smoothing or blending on for the next pane.
- **`bound_texture` takes the unit** and ends with `GL_TEXTURE0` active, so
  `glActiveTexture` needs no manager of its own.
- **The label pass is a `begin()` and an `end()`,** not one block, because the callers
  draw labels between them. It keeps its managers in a `contextlib.ExitStack` that
  `end()` closes. It no longer reads the caller's vertex array and array buffer with
  `glGetIntegerv`: both go back to the defaults.
- **Parameter types are `int`,** which is what PyOpenGL's stubs declare for the targets
  and capabilities.
