# `StandardObjects.draw_mesh` squashes meshes with the scene's own frustum

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

`draw_mesh` projects a scene's meshes with a fixed field of view (45 degrees) and aspect
ratio (1), whatever frustum the scene was built with. Only near and far come from the
frustum. Done = a mesh and the frustum outline drawn around it use the same four values,
and the workaround in github.com/billsix/Programming3DComputerGraphics can be removed.

## Context

- The code is `StandardObjects._anim` in `src/gacalc/gl/cayley_gl.py`. It uploads
  `PIPELINE_FOV` and `PIPELINE_ASPECT`; `draw_frustum`, in the same class, uploads
  `self.frustum.field_of_view` and `self.frustum.aspect_ratio`.
- A comment above the two constants says the difference is intended ("the frustum
  outline uses the real frustum aspect instead"). It gives no reason.
- **Seen in** that project's perspective demo, which has a 20x10 framebuffer: the
  paddles were drawn twice as wide in NDC as its 2:1 frustum called for, and its FOV
  slider moved the outline but not the paddles.
- **Its workaround** sets the triangle pipeline's `u_fov` to -1, so `_anim` skips the
  upload, and uploads the frustum's values itself. Record:
  `tasks/archive/2026/12/24/perspective-demo-ignored-its-frustum.md` in that repository.

## Plan

1. In `_anim`, when `self.frustum` is set, upload its field of view and aspect ratio.
   Otherwise keep the constants: an orthographic scene has no field of view, and
   `draw_rect_prism` uses them too.
2. Correct the comment above the constants.
3. Add a `CHANGELOG.md` entry under Changed: a scene built with a `Frustum` whose field
   of view is not 45 or whose aspect ratio is not 1 is drawn differently. `Frustum`'s
   default aspect ratio is 16/9, so that includes the default.
4. Check it by drawing: the silhouette from `draw_mesh` against the same vertices
   projected on the CPU. `probe_raster.py` in that repository's
   `tasks/adhoc/fragment-depth-test-visualization/` does this for its demo.
5. After a release, remove the workaround (`MESH_FOV_LOCATION`) from the demo and raise
   its gacalc pin.
