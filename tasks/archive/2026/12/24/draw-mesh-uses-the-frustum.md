# `StandardObjects.draw_mesh` squashes meshes with the scene's own frustum

**Status:** done 2026-12-24

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

`draw_mesh` projected a scene's meshes with a fixed field of view (45 degrees) and
aspect ratio (1), whatever frustum the scene was built with; only near and far came from
the frustum. `draw_frustum` used all four, so meshes and the outline around them did not
match. It was found in the perspective demo of
github.com/billsix/Programming3DComputerGraphics, whose 2:1 frustum drew its paddles
twice as wide in NDC as it should have.

`StandardObjects._anim` in `src/gacalc/gl/cayley_gl.py` now uploads the frustum's field
of view and aspect ratio when the scene has a frustum. The constants `PIPELINE_FOV` and
`PIPELINE_ASPECT` remain for a scene without one: an orthographic volume has neither
value. The old comment called the difference intended but gave no reason.

A scene whose `Frustum` is not 45 degrees and 1:1 is drawn differently, and the default
aspect ratio is 16/9, so `CHANGELOG.md` lists it under Changed.

**Checked:**

- `tests/test_draw_mesh_frustum.py` records the uniforms, with no window. Its frustum
  case failed before the change.
- That repository's `tools/probe_fragment_tests.py` compares the drawn meshes with the
  same vertices projected on the CPU. With the demo's workaround removed it failed
  against the old code and passed, with no differing pixel, against the new. With the
  workaround kept it passed as well, so the demo works with either version.

The workaround is still in the demo, which pins the released gacalc 0.2.0. Its removal
is `tasks/remove-the-draw-mesh-workaround.md` in that repository.
