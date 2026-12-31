# The 3D grapher's axes were left-handed

**Done:** 2026-12-31, on branch `double-integral-grapher`

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31: "it looks like a
lot of the plots in geometricalgebra seem to have the latex label of x and y, or e_1
e_2, reversed. like, it looks like a left handed system. please fix that if you agree",
and then: "for these math demos, it should use a math coordinate system, right handed,
not graphics coordinate system (which is typically left handed at the end of the
pipeline)".

## What was wrong

`gacalc.gl.grapher3d` put the plot's `e_1` on OpenGL's world `+x`, `e_2` on world `+z`
and `e_3` (the height) on world `+y`. OpenGL's world is right-handed, `x × y = z`, so
`x × z = -y`: the plot's `e_1 × e_2` pointed down, opposite to its `e_3`. The labels
were at the tips of the geometry; the geometry was mirrored.

## What was done

- **Milestone 1, `1152f785`.** `grapher3d.world_point(x, y, height) = (x, height, -y)`
  states the mapping once, with a doctest that `e_1 × e_2 = e_3` (by `g3`'s `cross`).
  The wireframe, the solid, `surface_normal` (tangent along domain `y` is
  `(0, df/dy, -1)`, normal `(-df/dx, 1, df/dy)`), the `e_2` label and `light_vector`
  (its azimuth now turns from the plot's `+e_2` toward `+e_1`) go through it. The
  starting camera is at `rot_y = 135°`: `e_1` to the lower left, `e_2` to the lower
  right, `e_3` up. `tools/grapher3d_render_probe.py` took a `labels` switch.
- **Milestone 2, `06d4f579`.** `double_integral.in_world` flips the plot's `y` in the
  flat vertex arrays of the prisms, their wireframe, the selected prism's edges and the
  inner sum's section.
- **Milestone 3 (this commit).** The convention is in `tasks/reference/gl-toolkit.md`
  ("A math demo draws a right-handed math coordinate system"), the change in
  `CHANGELOG.md`, and `tasks/double-integral-grapher.md` states the new mapping.

## Checks

- Headless picture with the TeX labels on (`... OUT.png lit 0 labels`): `x` at the lower
  left, `y` at the lower right, `z` at the top, the cone above them.
- Double integral, `x * y` over `[0, 2] × [0, 2]`, prism `(3, 1)` selected: the prisms
  stand under the surface in the quadrant toward the camera, and the selected one is on
  the `e_1` side.
- 79 GL tests pass; ruff and ty clean; `examples/grapher3d.py` and
  `examples/double_integral.py` run until the 12-second timeout.
- No face culling is enabled in `src/gacalc/gl`, so the mirror's reversed triangle
  winding changed nothing drawn.

## What was not affected

- `cayley_gl`'s scenes put `e_1, e_2, e_3` on world `x, y, z`: right-handed already.
- The 2D grapher: `x` right, `y` up.
- github.com/billsix/multivariate-math, which the maintainer asked about: its
  cross-product demo reaches its math frame by a rotation only (`rotate_x(-90°)` of the
  model matrix: math `x, y, z` on world `x, -z, y`) and labels the axes in that frame,
  so it is right-handed. No task was made there.

## Owed to a person at a display

- A look at `python examples/grapher3d.py` and `examples/double_integral.py`: that the
  orbit drag still feels right from the new starting angle.

## Found, not fixed

- `tools/grapher3d_render_probe.py OUT.png lit 1` draws no solid for surface 1 (the
  plane): 2,284 lit pixels, the axes alone, at the commit before this task as well. Not
  looked into.
