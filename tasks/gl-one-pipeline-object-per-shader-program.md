# OpenGL programs: one pipeline object per shader program

**Status:** open — study first, then the conversion; the question is answered
(Decisions); not started

**Priority:** 5

**Difficulty:** 5

**Started:** 2026-12-31

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31: "study if
programming 3D computer graphics has some notion of a pipeline object. If so, take a
look at all of the OpenGL programs we have in geometric algebra, and make a task to
update them to use that pattern. And then, make a task in RunClaude and RunCrush to
document that as a pattern that we want to do for OpenGL or 3d graphics programs."

**Related:** `tasks/gl-global-state-in-context-managers.md` (the same code, the calls
that use these objects); in github.com/billsix/runClaudeInContainer and its mirror
github.com/billsix/runCrushInContainer,
`tasks/opengl-pipeline-objects-and-state-context-managers.md` (the document).

## BLUF

github.com/billsix/Programming3DComputerGraphics groups each shader program with the
locations of its own uniforms and attributes in one small frozen dataclass, named for
the program (`TrianglePipeline`, `GroundPipeline`). gacalc has one `Pipeline` class for
every program, with fields that are `-1` when a program lacks them, and several programs
keep some of their locations in loose variables. This task finishes the study of the
pattern, then converts gacalc's GL code to it. Done means every shader program in
`src/gacalc/gl/` has one object that holds all of its locations and no others, and every
picture the render probes take is unchanged.

## Context

### What the study found so far (2026-12-31, by reading; nothing was run)

- **The pattern exists in github.com/billsix/Programming3DComputerGraphics**, from demo
  21 on. In `src/programming3dcomputergraphics/demos/demo21/demo21.py`:

  ```python
  @dataclasses.dataclass(frozen=True)
  class TrianglePipeline:
      program: int
      u_mvp: int
      attr_position: int
      attr_color: int


  def _build_triangle_pipeline() -> TrianglePipeline:
      prog: int = compile_program("triangle.vert", "triangle.frag")
      return TrianglePipeline(
          program=prog,
          u_mvp=GL.glGetUniformLocation(prog, "mvpMatrix"),
          attr_position=GL.glGetAttribLocation(prog, "position"),
          attr_color=GL.glGetAttribLocation(prog, "color_in"),
      )
  ```

  The comment above it gives the reason: there is one instance of each, but the grouping
  makes "this `u_mvp` belongs to the triangle program, not the ground program" plain
  where it is used. Uniform fields start `u_`, attribute fields `attr_`.

- **Where it is used there:** `demo21`, `demo21a`, `demo22` and `demo22b`
  (`MainPipeline`, `ShadowDepthPipeline`, `BlockShadowPipeline`, `ShadowViewPipeline`).
  Twelve files call `glUseProgram`; what the other eight do (`demo20`, `demo22a`,
  `demo23`, `demo24`, `mvpvisualization/modelviewperspectiveprojection.py`,
  `mvpvisualization/rasterize.py`, `wxapp.py`, `tools/probe_fragment_tests.py`) is the
  first thing to read.

- **What gacalc has** (`src/gacalc/gl/_pipeline.py`): one frozen `Pipeline` with
  `program`, `u_m`, `u_v`, `u_p`, `attr_position`, and eleven more fields that default
  to `-1` "for programs that don't use them" (`u_color`, `attr_color`, the frustum
  animation's five, `u_squash`, the screen-space pair). `build_pipeline(...)` takes
  flags that say which a program has.

- **Where gacalc departs from the pattern:**

  - `grapher3d.open_pane` builds `lit_pipeline` with `build_pipeline` and then looks up
    `light_direction`, `material_color`, `shininess` and the `normal_in` attribute into
    loose locals beside it.
  - `labels.LabelRenderer` holds its program and locations as private fields
    (`_program`, `_u_v`, `_u_p`, `_u_tex`), with no pipeline object.
  - `cayley_gl` holds five `Pipeline`s in one scene object and reaches the optional
    fields by name.
  - A `-1` field read by mistake is a silent no-op in GL
    (`tasks/reference/gl-toolkit.md`, "`-1` means uniform/attribute not present"), so
    the one-class shape hides a wrong program at a call site. A class per program makes
    it an attribute error under `ty`.

### Read first

- `tasks/reference/gl-toolkit.md` (the GL conventions, the render probes, the headless
  recipe).
- `src/gacalc/gl/_pipeline.py`: `Pipeline`, `build_pipeline`, `set_uniforms`.
- The demo 21 and demo 22 files named above, read from the checkout of
  github.com/billsix/Programming3DComputerGraphics.
- The Python coding standard in github.com/billsix/runClaudeInContainer
  (`tasks/reference/python-coding-standard.md`).

## What to study before converting

1. **The eight files not read yet:** do they use the pattern, an earlier form of it, or
   loose globals? Is there a point in the book where the pattern is introduced, and does
   the prose name it?
2. **Is "pipeline" the book's word for this?** The book also uses "pipeline" for the
   transformation pipeline and the fixed-function pipeline. Record what each means, so
   the sandbox document can say which one the pattern is.
3. **What belongs in the object.** The program and its locations, certainly. The VAO and
   buffers of the geometry drawn with it? In demo 21 they are separate module-level
   names. A program draws many meshes in gacalc (`LayerTools.build_mesh`), so the answer
   there is likely "no"; say why.
4. **One class per program, or a shared base with per-program subclasses?** gacalc's
   programs share `u_m`, `u_v`, `u_p` and `set_uniforms` writes them for any. A
   `typing.Protocol` with those three fields lets `set_uniforms` take any pipeline
   without inheritance.
5. **What a builder function per program costs** against `build_pipeline`'s flags:
   gacalc composes shaders by string concatenation (`project=` snippets), which the book
   does not.

## The conversion (after the study)

Every GL program in gacalc, each behind its picture check:

| Where | Programs | Check |
| -- | -- | -- |
| `grapher2d` | the line program | `tools/integral_approximation_render_probe.py` pictures |
| `grapher3d` | line, surface, lit | `tools/grapher3d_render_probe.py`, lit and unlit |
| `labels` | the billboard program | a probe picture with labels on (full image) |
| `cayley_gl` | triangle, ground, axis, cube, volume | its scenes run 12 s under Xvfb; a probe if none exists |
| `double_integral`, `integral_approximation` | none of their own (they draw through `LayerTools`) | their probes, unchanged |

The method that worked for the grapher refactors (2026-12-31): take the pictures before,
convert one program at a time, and require byte-identical pictures after.

## Milestones

1. The study, written into `tasks/reference/gl-toolkit.md` as a section on pipeline
   objects (what the book does, what gacalc will do, the answers to the five points).
2. The pattern for one program: `grapher2d`'s line program. Pictures unchanged.
3. `grapher3d`'s three programs, the lit one's loose locations folded in.
4. `labels`.
5. `cayley_gl`'s five, and what is left of the shared `Pipeline` removed or kept as the
   protocol.
6. Documents, `CHANGELOG.md` (a public name changes: `gacalc.gl._pipeline.Pipeline`; say
   whether `_pipeline` counts as public), the whole gate.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

The agent's recommendation, which he took.

1. **This task converts gacalc only.** Where the study finds a demo of
   github.com/billsix/Programming3DComputerGraphics that does not use the pattern, that
   becomes a task in that repository, written from the study. Why: its demos are the
   source the book includes, so changing them is a change to the book.

## Not in this task

- Wrapping `glUseProgram` and the other state-changing calls in context managers:
  `tasks/gl-global-state-in-context-managers.md`. Do this task first, since the context
  manager for a program reads naturally as a method or a function of its pipeline
  object.
- The sandbox document: its own task, named under "Related".
