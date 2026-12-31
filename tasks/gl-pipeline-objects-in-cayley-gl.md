# OpenGL programs: pipeline objects for `cayley_gl`'s five programs, and a public module name

**Status:** proposed — needs go-ahead (it changes a class a second repository imports)

**Priority:** 6

**Difficulty:** 6

**Created:** 2026-12-31, by the agent, as the second task that
`tasks/archive/2026/12/31/gl-one-pipeline-object-per-shader-program.md` left for it (its
"Decisions from the study", 1 and 2; William Emerison Six <billsix@gmail.com>,
2026-12-31).

## BLUF

`gacalc.gl.cayley_gl` still builds its five shader programs as the shared
`_pipeline.Pipeline`, one class with eleven fields that are `-1` where a program lacks
them. Give each a pipeline class of its own, as the graphers and the label renderer now
have, and rename the module `gacalc.gl._pipeline` to `gacalc.gl.pipeline` with the old
name kept as an alias for one release. Done means no optional location is left in
`gacalc.gl`, github.com/billsix/Programming3DComputerGraphics's programs that import the
class run against the new release, and every picture is unchanged.

## Context

Read first: `tasks/reference/gl-toolkit.md` ("One pipeline object per shader program"),
`src/gacalc/gl/shader_pipelines.py` (the model), and the archived first task named
above.

The five programs (`cayley_gl`, the function that builds the scene's objects), by the
flags `build_pipeline` is given today:

| Name | Shaders | Flags | Optional locations it really has |
| -- | -- | -- | -- |
| `triangle` | `per_vertex_color.vert`, `passthrough.frag` | `per_vertex_color`, `anim` when animated, a `project_*.glsl` | `attr_color`; the five frustum uniforms when animated; `u_squash` with `project_perspective.glsl` |
| `ground_p` | `uniform_color.vert`, `passthrough.frag` | `color` | `u_color` |
| `axis_p` | the same | `color`, `anim` when animated, a `project_*.glsl` | `u_color`; the frustum uniforms when animated; `u_squash` |
| `cube_p` | the same | `color` | `u_color` |
| the frustum-edge program | `uniform_color.vert`, `passthrough_geom.frag`, `thick_lines.geom` | `color`, `anim`, `screenspace`, a `project_*.glsl` | `u_color`, the frustum uniforms, `u_thickness`, `u_viewport`, `u_squash` |

Two things make this harder than the graphers were:

- **Whether a location exists depends on the scene, not only on the program.** `anim` is
  true only for an animated scene, and `u_squash` exists only when the appended snippet
  is `project_perspective.glsl`. Today's code tests `p.u_squash != -1` at the draw. A
  class per program cannot say "sometimes": either the animated and the static variants
  are two classes, or the animation's uniforms become one object
  (`FrustumAnimationUniforms`) that a pipeline holds or holds `None` for. `ty` checks
  the second form too (`if pipeline.animation is not None`).
- **A second repository reads these objects.**
  github.com/billsix/Programming3DComputerGraphics
  `src/programming3dcomputergraphics/mvpvisualization/modelviewperspectiveprojection.py`
  and `rasterize.py`, and `tools/probe_fragment_tests.py`, import
  `gacalc.gl._pipeline as _p`, annotate with `_p.Pipeline`, take
  `standard_objects.cube_pipeline` from `cayley_gl`'s scene object, and read `p.u_color`
  and `p.u_squash` (16 sites on 2026-12-31). It installs gacalc from a pinned release,
  so the change reaches it only after a gacalc release, and its files change in the same
  step as its pin.

## Plan

1. Pictures of every `cayley_gl` scene before the change. No probe covers them today;
   github.com/billsix/Programming3DComputerGraphics `tools/render_probe.py` drives a
   module-level script and may serve, or write one here beside
   `tools/render_probe_common.py`.
2. The static programs (`ground_p`, `cube_p`): `shader_pipelines.UniformColorPipeline`
   as it is.
3. The animated ones, in the form question 1 settles.
4. `gacalc.gl.pipeline` as the module's name; `_pipeline` re-exports it for one release,
   and `Pipeline` and `build_pipeline` stay importable for that release.
5. `CHANGELOG.md`: breaking for an importer of `_pipeline.Pipeline`; a version bump
   (`0.Y.0`).
6. After the maintainer releases: the other repository's three files and its pin, as a
   task there.

## Open questions

1. Should an animated program be (a) a second class beside the static one
   (`AnimatedPerVertexColorPipeline`), or (b) one class holding an optional
   `FrustumAnimationUniforms` object? Recommended: (b); the draw code already asks "is
   this scene animated" once, and (a) doubles three classes.
2. Is `gacalc.gl._pipeline` public for the changelog's purposes, given that a second
   repository imports it? Recommended: yes from the rename on, and say so there.
