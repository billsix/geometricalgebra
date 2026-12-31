# OpenGL programs: one pipeline object per shader program

**Done:** 2026-12-31, on branch `double-integral-grapher`, for `grapher2d`, `grapher3d`
and `labels`. `cayley_gl`'s five programs are a second, proposed task:
`tasks/gl-pipeline-objects-in-cayley-gl.md`.

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31: "study if
programming 3D computer graphics has some notion of a pipeline object. If so, take a
look at all of the OpenGL programs we have in geometric algebra, and make a task to
update them to use that pattern. And then, make a task in RunClaude and RunCrush to
document that as a pattern that we want to do for OpenGL or 3d graphics programs."

**Related:** `tasks/gl-global-state-in-context-managers.md` (the calls that use these
objects); in github.com/billsix/runClaudeInContainer and its mirror
github.com/billsix/runCrushInContainer,
`tasks/opengl-pipeline-objects-and-state-context-managers.md` (the document).

## What the study found

The pattern exists in github.com/billsix/Programming3DComputerGraphics from demo 21 on:
a small frozen dataclass per shader program, named for the program, holding the program
and the locations of its own uniforms (`u_…`) and attributes (`attr_…`). It is used
exactly where a file has two or more programs (`demo21`, `demo21a`, `demo22`,
`demo22b`); the single-program demos after it (22a, 23, 24) keep loose module-level
names, and the book's prose never names the pattern. gacalc had one `Pipeline` class for
every program, with eleven fields that are `-1` where a program lacks them, and the 3D
grapher's lit program and the label renderer kept locations outside any object. The
study's answers are now the convention in `tasks/reference/gl-toolkit.md` ("One pipeline
object per shader program").

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

All were the agent's recommendations, which he took.

1. This task converted gacalc only; a demo of the other repository that lacks the
   pattern is a task there (`tasks/pipeline-object-in-the-single-program-demos.md`,
   proposed).
2. It stopped at `grapher2d`, `grapher3d` and `labels`, because
   github.com/billsix/Programming3DComputerGraphics imports the shared `Pipeline` that
   `cayley_gl` uses.
3. The module's public name, `gacalc.gl.pipeline`, belongs to the second task.

Chosen by the agent while building:

- **A new module, `gacalc.gl.shader_pipelines`,** for the three classes, so that
  `_pipeline.Pipeline` and `build_pipeline` could stay as they are for the second
  repository.
- **No `typing.Protocol`.** The study expected one for "any pipeline"; no function takes
  any pipeline, since `set_uniforms` takes three integers.
- **`compile_program` moved to module level** in `_pipeline.py`: it was nested in
  `build_pipeline` and now has four callers.
- **The billboard's attribute locations are read from the program** in place of the
  literals 0, 1 and 2.

## Milestones (commits on `double-integral-grapher`)

1. The study, as the convention in `tasks/reference/gl-toolkit.md` (in the done-record
   commit).
2. and 3. `4773e823`: `shader_pipelines` with `UniformColorPipeline`,
   `PerVertexColorPipeline` and `LitSurfacePipeline`; both graphers use them.
3. `7396296f`: `labels.BillboardPipeline`.

## Checks

- **Nine pictures byte-identical** to the ones taken before the task, after each of the
  two code commits: the 2D grapher plain, with the integral layer and with Dear ImGui;
  the 3D grapher lit, unlit (two surfaces) and with TeX labels; the double integral's
  scene and its labeled window.
- `tests/test_gl_shader_pipelines.py`, without a window: each class is frozen, has no
  default, and holds the program and exactly the names its own shader sources declare.
- `entrypoint/format.sh` exits 0; `pytest -m "not slow"`: 2,795 passed, 2 skipped, 15
  deselected.

Not checked: a real display; `make test-full`; `make ci-local` (run once for the branch
before the merge request).
