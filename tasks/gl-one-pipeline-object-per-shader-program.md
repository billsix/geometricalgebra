# OpenGL programs: one pipeline object per shader program

**Status:** open — the study is done (Study findings); three questions from it wait for
the maintainer (Open questions, at the end); the conversion is not started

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

## Study findings (2026-12-31, by reading both repositories; nothing was run)

The five study points, and one thing the task did not expect.

1. **The other eight files.** The pattern is used exactly where a file has two or more
   shader programs. In github.com/billsix/Programming3DComputerGraphics:

   | File | Programs | How the locations are held |
   | -- | -- | -- |
   | `demos/demo20/demo20.py` | 1 | one module-level `shader`, bound once |
   | `demos/demo21`, `demo21a` | 2 | `TrianglePipeline`, `GroundPipeline` |
   | `demos/demo22`, `demo22b` | 4 | `MainPipeline` and three shadow pipelines |
   | `demos/demo22a`, `demo23`, `demo24` | 1 | loose module-level `u_mvp`, `u_model`, … (8 to 10 names) |
   | `mvpvisualization/modelviewperspectiveprojection.py`, `rasterize.py` | gacalc's | `gacalc.gl._pipeline.Pipeline` |
   | `tools/probe_fragment_tests.py` | gacalc's | the same |
   | `wxapp.py` | 1 | a field on the panel; the location looked up at each draw |

   So the book's own code has three forms, and the single-program demos that come after
   demo 21 (22a, 23, 24) do not use the pattern.

2. **The word.** The book's prose never names the pattern: "pipeline" appears in its
   chapters and glossary only as the fixed-function pipeline and the transformation
   (graphics) pipeline. The pattern's only explanation is the comment above
   `TrianglePipeline` in `demo21.py`. Chapter 21 shows `demo21.py` whole, with a
   `literalinclude` of the file; demos 21 to 24 carry no `doc-region` markers.

3. **What belongs in the object:** the program handle and that program's locations, and
   nothing else. In the book's demos the vertex arrays are separate module-level names,
   and `draw_triangles(vao, vertex_count)` takes one as an argument, so one program
   draws several meshes. gacalc is the same (`LayerTools.build_mesh`).

4. **One class per program, with a protocol for what they share.** gacalc's
   `set_uniforms(u_m, u_v, u_p)` already takes the three locations as plain integers, so
   no base class is needed for it; a `typing.Protocol` with `program`, `u_m`, `u_v`,
   `u_p` is enough where a function takes "any pipeline".

5. **Builders.** `build_pipeline` composes shader source from snippets and takes flags
   (`anim=`, `screenspace=`, `project=`). The flags choose both the source and which
   optional fields are looked up, which is why the fields are optional. A builder per
   program keeps the composition helper and drops the flags from the type.

**Not expected: github.com/billsix/Programming3DComputerGraphics is a consumer of the
class this task changes.** Its `mvpvisualization/` programs and
`tools/probe_fragment_tests.py` import `gacalc.gl._pipeline` as `_p` and annotate with
`_p.Pipeline` (through `cayley_gl`'s scene object, `standard_objects.cube_pipeline`);
`demo22a` and `demo24` import `GLenum` from the same module. Splitting or renaming
`Pipeline` breaks those files unless they change in step, and gacalc is installed there
from a pinned release. The module's leading underscore says "private", and a second
repository imports it.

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

## Open questions

1. Should `cayley_gl`'s five pipelines be converted in this task (which changes
   `github.com/billsix/Programming3DComputerGraphics`'s `mvpvisualization/` programs in
   step, and needs a gacalc release they can pin), or should this task stop at
   `grapher2d`, `grapher3d` and `labels`, which only gacalc uses, and leave `cayley_gl`
   to a second task? Recommended: stop at the three; they hold the loose locations the
   pattern fixes, and `cayley_gl`'s one-class shape is what the other repository depends
   on.
2. Should the module other repositories import be given a public name
   (`gacalc.gl.pipeline`, with `_pipeline` kept as an alias for a release)? Recommended:
   yes, in the second task, since a private name with an outside consumer is the thing
   that makes this change risky.
3. Should a task be added in github.com/billsix/Programming3DComputerGraphics to bring
   its single-program demos (22a, 23, 24) to the pattern, and to say the pattern's name
   in the book's prose? Recommended: yes, as `proposed`; you decide there, since it
   changes what the reader sees.
