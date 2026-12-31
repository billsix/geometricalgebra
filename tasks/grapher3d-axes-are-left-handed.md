# The 3D grapher's axes are left-handed

**Status:** in progress — the maintainer reported it and gave the go-ahead 2026-12-31

**Priority:** 2

**Difficulty:** 3

**Started:** 2026-12-31

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31: "it looks like a
lot of the plots in geometricalgebra seem to have the latex label of x and y, or e_1
e_2, reversed. like, it looks like a left handed system. please fix that if you agree".

## BLUF

`gacalc.gl.grapher3d` puts domain `x` on world `+x`, domain `y` on world `+z` and the
height on world `+y`. OpenGL's world is right-handed, with `x × y = z`, so `x × z = -y`:
the plot's `e_1 × e_2` points down, opposite to its `e_3`. The labels are where the
geometry is; the geometry is mirrored. This task puts domain `y` on world `-z`, in the
grapher and in the double-integral layer that draws in its scene, and turns the starting
camera so that `e_1` and `e_2` both come toward the viewer. Done means `e_1 × e_2 = e_3`
in the plot, checked by a doctest and seen in a picture with the labels on.

## Context

- **Agreed, and why.** World basis `X, Y, Z` with `X × Y = Z`. The grapher's basis is
  `e_1 = X`, `e_2 = Z`, `e_3 = Y`, and `X × Z = -Y = -e_3`. With `e_2 = -Z`:
  `X × (-Z) = Y = e_3`.
- **Where the mapping is written** (`git grep -n 'world z' -- src/gacalc/gl`):
  `grapher3d.py`: `build_wireframe`, `build_solid`, `surface_normal` (the tangent along
  domain `y`, and the order of its cross product), `build_axes` (symmetric, unchanged),
  `draw_labels` (the `e_2` label's place), the `LayerTools` docstring.
  `double_integral.py`: `build_prisms`, `build_prism_wireframe`, `build_prism_edges`,
  `build_section`.
- **No face culling** is enabled anywhere in `src/gacalc/gl`
  (`git grep -n -E 'CULL|glFrontFace'` prints nothing), so the mirror's reversed
  triangle winding changes nothing drawn. The lit solid takes its normals from
  `surface_normal`, which is changed with the positions.
- **The camera** (`cayley_gl.setup_orbit_view`): with `rot_y = 45°` it sits over the
  `+x, +z` quadrant. After the change `e_2` would point away from it; at `rot_y = 135°`
  it sits over `+x, -z`, and `e_1` runs to the lower left, `e_2` to the lower right,
  `e_3` up: the picture a textbook draws.
- **`cayley_gl`'s scenes are not affected:** they draw `g3` vectors with `e_1, e_2, e_3`
  on world `x, y, z`, which is right-handed already.
- **The 2D grapher** has `x` to the right and `y` up, which is right-handed.
- **The light's direction** (`light_vector`) is given in world axes and stays; the
  default light now falls on the surface from the other side of the domain's `y`.

## Plan

One function says where a domain point is in the world, and every builder uses it:

```python
def world_point(x: float, y: float, height: float) -> tuple[float, float, float]:
    return (x, height, -y)
```

## Milestones

1. **The 3D grapher is right-handed.** `world_point`; the wireframe, the solid, the
   normals, the `e_2` label, the camera. Check: a doctest that the world directions of
   `e_1`, `e_2`, `e_3` satisfy `e_1 × e_2 = e_3` (with `gacalc.g3`'s `cross`); the
   render probe's picture is the old one mirrored (not byte-identical: say what
   changed); a picture with the TeX labels on.
2. **The double integral's layer follows.** Prisms, their wireframe, the selected
   prism's edges, the section. Check: the prisms stand under the surface in the picture
   (the bowl `x² + y² + x`-like asymmetric integrand shows a mismatch), the tests pass.
3. **Documents.** `tasks/reference/gl-toolkit.md`, `CHANGELOG.md`, the docstrings, the
   open double-integral tasks that state the mapping.
