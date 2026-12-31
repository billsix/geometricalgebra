# OpenGL calls that change global state go in context managers

**Status:** open — study first; both questions answered (Decisions); not started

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

**Depends on:** `tasks/gl-one-pipeline-object-per-shader-program.md` is better done
first: a program's context manager reads naturally beside its pipeline object.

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
