# Changelog

Notable changes to gacalc, emphasizing **breaking changes** — anything that would break
code that imports gacalc: renamed or removed public methods, changed defaults, changed
return types, new immutability. Not exhaustive; the bar is *"would a consumer bumping
the pin need to migrate?"*. Format loosely follows
[Keep a Changelog](https://keepachangelog.com); versions match the `git` tags and PyPI
releases (the tags `0.0.2`, `0.0.3` and `0.1.1` have no `v`).

Releases before 0.0.14 predate this changelog and are not retro-documented here — see
the `git log` and `tasks/archive/` for the older history.

## [Unreleased]

### Changed

- **`nbdisplay.show_equal` and `equality_chain_latex` raise `ValueError` when no side
  can be printed.** A chain whose values are all too wide to print displayed an empty
  equation. Give both sides a name: `show_equal("L", left, right, "R")`.

### Added

- **`nbdisplay.show_proof` and `proof_latex`** display a proof as a chain of equalities
  with a reason on each line, and raise `ValueError` if a line is not equal to the
  start.
- **`gacalc.everything`**, the functions, checks and proofs that the notebooks
  `everything-in-2d.py` and `everything-in-3d.py` call.

## [0.4.0] — 2026-12-31

### Changed

- **`gacalc.gl.grapher3d` plots in a right-handed system.** The plot's `e_2` (domain
  `y`) is on OpenGL's world `-z`; it was on `+z`, which mirrored every surface against
  its axis labels (`e_1 × e_2` pointed down). The starting camera is turned to match
  (`e_1` lower left, `e_2` lower right, `e_3` up), and the light's azimuth is measured
  in the plot's axes. A `Layer` that builds its own vertices must place them with the
  new `grapher3d.world_point(x, y, height)`.

- **`gacalc.gl` leaves no program, mesh or texture current after it draws.** Every draw
  routine of `cayley_gl.StandardObjects`, the graphers and `labels.LabelRenderer` now
  ends with program 0, the window's default vertex array, buffer 0 and texture 0
  current, where it used to leave its own. Code that called `glUniform*` after one of
  them, counting on its program still being current, must make the program current
  itself (`with gl_state.use_program(...)`). `LabelRenderer.end()` puts the vertex array
  and array buffer back to those defaults, not to what `begin()` found.

### Added

- `gacalc.gl.shader_pipelines`: one frozen class and one builder for each shader program
  the graphers draw with (`UniformColorPipeline`, `PerVertexColorPipeline`,
  `LitSurfacePipeline`), and `gacalc.gl.labels.BillboardPipeline`. Each holds its
  program and that program's own uniform and attribute locations.
  `gacalc.gl._pipeline.compile_program` is a module-level function. `_pipeline.Pipeline`
  and `build_pipeline` are unchanged.

- `gacalc.gl.gl_state`: context managers that set OpenGL state for a block and put it
  back when the block ends (`use_program`, `bound_vertex_array`, `bound_buffer`,
  `bound_texture`, `bound_framebuffer`, `enabled`, `disabled`), and
  `make_default_vertex_array` / `set_default_vertex_array` for the vertex array a
  core-profile window keeps bound.

- `gacalc.gl.grapher2d.run` takes `layers`: a `Layer` draws on top of the plot with the
  grapher's own mesh helpers (`LayerTools`) and may add ImGui windows.

- `gacalc.gl.integral_approximation`: the rectangle approximation of an integral
  (`rectangle_terms`, `rectangle_sum`) and `layer()`, which draws the rectangles under a
  plotted function and lists each one's width, height and area, and their sum, in an
  ImGui window. Run it with `python examples/integral_approximation.py`.

- `gacalc.gl.grapher3d.run` takes `layers` too (`grapher3d.Layer`, `LayerTools`): a
  layer draws in the 3D scene and may add ImGui windows.

- `grapher2d.open_pane` and `grapher3d.open_pane` return a grapher as a
  `cayley_gl.Pane`, and `cayley_gl.run_panes` runs a window made of several, each in its
  own rectangle with its own pan, orbit and zoom.

- `gacalc.gl.double_integral.run(surfaces)`: the double integral of `f(x, y)` over a
  rectangle as a sum of prisms. The 3D grapher shows the prisms under the surface; the
  2D grapher beside it shows the inner integral, exact and as a sum, with the outer
  sum's rectangles. ImGui windows list `dx`, `dy`, `dx * dy`, every prism, the outer and
  inner sums, the total and SymPy's exact value; a click on a row of any table selects
  that part or prism in every window and in both panes. The left pane also typesets the
  continuous problem (the iterated integral, the reduced function and their values). Run
  it with `python examples/double_integral.py`.

- `gacalc.gl.double_integral.run(surfaces, regions=[...])`: the same over a region
  bounded by curves, `y` between two functions of `x` or `x` between two functions of
  `y` (`double_integral.Region`). The prisms fill the region, its boundary is drawn on
  the ground, the formulas carry the curved limits, and a third pane shows the region
  and the prisms' cells from above.

- `gacalc.gl.grapher2d.LayerTools.draw_pinned_labels`, `gacalc.gl.labels`'
  `LabelRenderer.size` and the `anchor` argument of `LabelRenderer.draw`: typeset lines
  pinned to a corner of a pane.

- **Breaking:** `Gn` is immutable (a frozen dataclass, as the generated classes are).
  Assigning to `coefficient_of_blade` raises `dataclasses.FrozenInstanceError`; build a
  new value instead. The module constants (`gn.e_1` … `gn.e_10`, `zero`, `one`) can no
  longer be changed in place.

- **Breaking:** `Gn(...)` raises `ValueError` on a non-canonical blade key such as
  `(2, 1)`, as `Gn.from_blade_dict` already did. It used to store the key as given.

- **Breaking:** `Gn.__eq__` compares symbolic coefficients after simplifying their
  difference, as the generated classes do, so `(x + 1)**2 * e_1` equals
  `(x**2 + 2*x + 1) * e_1`. It used to compare the stored expressions' structure. A
  comparison of two unequal symbolic values now costs a `sympy.simplify`.

- **Breaking:** a `Gn` stores a floating-point coefficient as a Python `float` (it was a
  `sympy.Float`), so `magnitude()` and `inverse()` of float input return floats, as the
  generated classes do. Integers stay exact.

- **Breaking:** the inverses of `uniform_scale` and `scale_non_uniform` divide instead
  of multiplying by `1.0 / m`. With an integer or symbolic `m` the result is exact (a
  `sympy.Rational` where it was a float, no `1.0 *` in symbolic output); a float stays a
  float.

- **Breaking:** what was called "standard position" is named for the natural basis.
  `gacalc.standardposition` is now `gacalc.naturalbasis`, and its `project_sp` /
  `reject_sp` are `project_nb` / `reject_nb`. There are no aliases under the old names.

- **Breaking:** on a generated graded type (`Scalar`, `Vector`, `Bivector`, …), a left
  operand that is neither a number nor a multivector is rejected with `TypeError`.
  `fractions.Fraction(1, 2) * v` used to return a `G` holding `Fraction` coefficients;
  write `sympy.Rational(1, 2) * v`.

- **Breaking:** `CayleyGraph` rejects a second route between two spaces (a diamond, a
  shortcut beside a longer route, the same edge twice), with `ValueError`. It used to
  accept one and `path` returned whichever route its search met first.

- **Breaking:** `gacalc.gl.matrix_stack`'s `rotate_x`, `rotate_y`, `rotate_z`,
  `translate`, `scale`, `multiply` and `planar_shadow` raise `ValueError` for
  `MatrixStack.modelview` and `modelviewprojection`. Those are products computed on
  demand, and the call used to do nothing.

### Removed

- **Breaking:** `gacalc.nbplotutils`, the matplotlib plotting helpers, deprecated since
  2026-12-01. Every figure is drawn with ePiX (`gacalc.epixscene`). The `notebooks`
  extra no longer installs matplotlib, matplotlib-inline or pandas.
- **Breaking:** `nbdisplay.show_cancellation`, `show_difference` and
  `cancellation_latex`, which showed two sides equal by subtracting them. Use
  `show_equal(left_name, left, right, right_name)`.

### Fixed

- **Breaking:** a graded value combined with a `Gn` value, or with a value of another
  dimension, gives the `Gn` result of the same computation, as the full class `G`
  already did. `(1 * g2.Vector.e_1) * Gn(e_3)` returned the zero `g2.G`, `+` lost the
  `e_3` term, and `g2.Scalar * g3.Vector` returned zero. The result type of these mixes
  is now `Gn`, in both operand orders, for `+`, `-`, `*`, `^`, `dot`, `inner_product`
  and the two contractions.

- **Breaking:** `from_blade_dict` on a generated class raises `ValueError` on a blade
  the class has no field for (`g3.Vector.from_blade_dict({(1, 2): 5})`,
  `g2.G.from_blade_dict({(3,): 1})`). It used to drop the blade and return a value that
  was not the one asked for. `Gn.from_blade_dict` holds any blade and is unchanged.

- **Breaking:** with float input, `is_orthogonal_to`, `is_parallel_to`,
  `frame.are_linearly_independent` (and so `is_frame` and `Frame`) judge the product
  beside the vectors' lengths: `|a · b| <= 1e-5 * |a| * |b|`, and the same for the
  wedge. They compared the product with the fixed `1e-5`, so
  `(1e-3 * e_1).is_orthogonal_to(1e-3 * e_1)` was `True`, two perpendicular vectors of
  length 0.003 were not a frame, and long vectors a small angle apart were never
  parallel. The answer now depends on the angle only. Exact and symbolic input is
  unchanged. New: `base.is_negligible_product`, the shared test.

- `gacalc.gl`: two sibling groups with the same title in `cayley_gl.render_tree`, and
  two surfaces with the same label in `grapher3d.run`'s Surface menu, each get their own
  widget ID. With one ID, the second tree node opened and closed with the first, and the
  second menu item did not react. A program that draws several top-level groups with
  `render_tree` wraps each call in `imgui.push_id(index)` / `imgui.pop_id()`.

- `project` is linear over a value of several grades: `project(onto=e_1)(2 + 1 * e_1)`
  returned zero and now returns `2 + 1 * e_1`, each grade projected by itself.

- **Breaking:** `project` raises `ValueError` for an `onto` that is zero, a plain number
  or of several grades (it returned zero), and `outer_product_of_vectors` raises
  `ValueError` for no arguments or a non-vector (it raised `TypeError`, or wedged the
  value in), so `project`, `reject` and `reflect` refuse such a sequence.

- `show_equal(match_terms=True)` no longer prints part of a product that multiplies out
  to more than 24 terms: such a product is written whole, as one term.

- `grades()` returns the grades in increasing order. It returned them in set order,
  which can differ from the sorted lists its docstring shows.

- **Figure helpers on degenerate plot values** (`gacalc.epixscene`):
  `frame_scene.right_angle` and `angle_mark` draw nothing where they divided by zero (a
  direction of no length, two directions on one line), and
  `frame_scene.product_triangle_corners` and `line_scene.slanted_number_line` raise a
  `ValueError` that says to change the plot values. Nine helpers that set the label
  color now set it back to black, and `plot_row`, `count_across` and `carried_paper`
  draw their dots in the intended color.

- `versor_from_vectors`, `rotor_from_vectors` and `versor_rotation` raise `ValueError`
  for two vectors that point in opposite directions, as `projection_rotation` does. The
  first used to return the zero versor and the other two a bare `ZeroDivisionError`.
  `projection_rotation` no longer calls two parallel symbolic vectors of unknown sign
  "opposite"; its `ValueError` says it cannot tell.

- `3 @ f` for a `ComposableFunction` `f` raises `TypeError` (it was a `RecursionError`).

- `project_nb` and `reject_nb` raise `ValueError` for a vector with a coordinate past
  `e_3` (it was dropped without a word) and for a 𝒢₂ value (it was an unpacking error).

- `normalize` raises `ZeroDivisionError` for a symbolic value whose magnitude simplifies
  to zero, as its docstring says; it used to return `0/0`.

- `scale_non_uniform` and its inverse return Python floats for float input (they
  returned `sympy.Float`). Integers stay exact.

- `Versor.sandwich(x)` in 𝒢₁ to 𝒢₃ returns a `Gn` operand as a `Gn` (it returned the
  full class `G`), and a zero versor raises
  `ZeroDivisionError("cannot invert a zero magnitude")` where the message was a bare
  "division by zero".

- A `cayleyscene.Animation` whose `InverseOperations` path has several edges lists every
  edge's steps in `ndc_tree` (it listed the first edge's only), and a `CoordinateFrame`
  whose parent is more than one edge away raises a `ValueError` that says so (it was an
  unpacking error).

- `gacalc.gl.grapher2d` leaves a gap in a curve where the plotted function has no value
  (a pole, a square root of a negative number, an overflow); the exception used to close
  the window. `grapher3d`'s lighting falls back to a central difference for any
  arithmetic error and for a function that does not accept symbols.

- The graphers' label and Cayley views no longer divide by a zero window height.

### Added

- `halfway_vector(a, b)` and `halfway_vector_normalized(a, b)`, classmethods on every
  multivector type, with the instance forms `a.halfway_to(b)` and
  `a.halfway_to_normalized(b)`. The first is `|b| * a + |a| * b`, the vector that makes
  equal angles with `a` and `b` (the `h` that `versor_from_vectors` is derived from).
  The second is that vector at length 1: in Blinn-Phong lighting, `H` for the direction
  to the light and the direction to the eye. It raises `ValueError` when no direction is
  halfway (a zero vector, or opposite vectors). Lean:
  `proofs/GacalcProofs/HalfwayVector.lean`.

- `gacalc.nbdisplay.show_equal(*steps, match_terms=False)` and `equality_chain_latex`: a
  chain of equalities for a notebook, with the values checked equal and canceling or
  matching terms numbered. A long chain is one block with every `=` in one column and a
  row for each blade. When the two ends print alike, one of them must be given a name,
  or it raises `ValueError`.

- `gacalc.base.blade_term_groups` and the `TermGroup` alias: each blade's term of a
  value, in pieces a row can break between.

- **`gacalc.base.set_basis_names("time", "distance")`** names the basis vectors in
  printed LaTeX, in the `epixscene` figures, on the deprecated 3D plot's axes and on the
  `gl` graphers' axes. `basis_label` and `with_basis_names` give the current names to
  other labels. `line_scene.relative_number_line` takes `step=`, to mark every `step`-th
  integer, and draws no name when `text` is empty.

- **`gacalc.epixscene.frame_scene.turn_mark(start, angle, text="", radius=0.7, label_at=0.6)`**
  and **`equal_turns(pairs, text="", radius=0.7, step=0.35)`**: a signed turn drawn as a
  filled sector with an arrowhead, and several equal turns at stepped radii, each with
  the same label. The book notebooks' figures use them to mark the angles a rotation
  keeps equal.

## [0.3.0] — 2026-12-24

Breaking, so a minor bump before 1.0: a scene drawn with `gacalc.gl.cayley_gl` and a
perspective `Frustum` can look different. Nothing outside `gacalc.gl` changed.

### Changed

- **`gacalc.gl.cayley_gl.StandardObjects.draw_mesh` projects meshes with the scene's own
  `Frustum`.** It always used a 45 degree field of view and an aspect ratio of 1, so
  meshes did not match the frustum outline drawn around them. A scene whose `Frustum`
  has other values, the default 16/9 aspect ratio included, is drawn differently.

## [0.2.0] — 2026-12-22

Breaking, so a minor bump before 1.0. The changes a caller is most likely to hit:
`G.from_real` returns the algebra's `Scalar`; `symbolic_multivector` names its symbols
by blade (`a_{12}`) and makes them real; `g3.Odd_3` is renamed `Odd`; float input to the
orthogonality, parallel and frame checks is compared with a tolerance by default; and
the labels functions print use the book's notation. Each is under **Changed** below,
with what to write instead.

### Added

- **`gacalc.epixscene.figures`**: each notebook's live figures, one module per notebook
  (`notebooks/reflection-3d.py` → `figures.reflection_3d`), so a figure cell is one
  call; the package itself has the shared steps `point_at`, `point_of`, `tex` and the
  `SPACE_LOWER_LEFT`/`SPACE_UPPER_RIGHT` frame. Needs ePiX, like the rest of
  `gacalc.epixscene`.
- **`gacalc.nbdisplay.show(*values)` and `kind(value)`**: display each value as
  `Type:  <LaTeX>`, and the name of a value's runtime type; they were private to the
  `displaygraded` notebook.
- **`gacalc.gl.matrix_stack.rotate_around_axis(matrix_stack, axis, rads)`**: a rotation
  about an arbitrary axis through the origin (what `glRotatef(angle, x, y, z)` does),
  built from `rotate_z`/`rotate_y`/`rotate_x` by turning the axis onto X, rotating, and
  turning it back.
- **`gacalc.gn.BladeDictionaryEntry.reduce_grade()`**: the entry with its blade reduced
  to the canonical sorted, repeat-free blade (eᵢeᵢ = 1, an out-of-order pair swaps with
  a sign), the reduction `Gn`'s geometric product uses.
- **`gacalc.epixscene.line_scene.multivector_lines(value)`**: a multivector as one
  number line per blade, a dot at each coefficient, the ePiX picture
  `nbplotutils.plot_multivector` drew. **`gacalc.epixscene.paper_scene`**: `mapping_of`
  (a gacalc function as the `Mapping` `carried_paper` takes), `carried_circle`,
  `labelled_triangle` and `ISOSCELES`. **`frame_scene.scene_3d(camera=…)`** sets the
  figure's viewpoint (default `CAMERA`). **`line_scene`**: `relative_lines_scene`,
  `relative_number_line`, `count_across`, the relative number lines of `one-dimension`.
- **`G.symbolic_scalar`, `symbolic_vector`, `symbolic_bivector`, `symbolic_trivector`,
  `symbolic_versor`, `symbolic_odd`** (classmethods of the full class in `g1`, `g2`,
  `g3`; each exists where the algebra has that type): `g3.G.symbolic_vector(prefix="p")`
  is a `g3.Vector` with the real symbols `p_1, p_2, p_3`; a bivector gets
  `B_{12}, B_{13}, B_{23}`.
- **`gacalc.nbdisplay.values_for(value, numbers)`**: the `(symbol, number)` pairs giving
  each symbolic coefficient its number, for `at_values`.
- **`gacalc.epixscene.frame_scene.product_triangle(first, second, dot_leg=True, wedge_leg=True)`**:
  the right triangle of the geometric product of two plane vectors, with legs
  `|a||b|cos θ` and `|a||b|sin θ` and hypotenuse `|a||b|`; `product_triangle_corners`
  gives its far corners for sizing a scene.
- **`gacalc.epixscene`: plane scenes rule the coordinate grid, and can draw the unit
  circle.** `bootstrap_live.scene_around`, `frame_scene.scene_2d` and
  `scene2d.unit_circle_scene` now draw the whole-step grid across the box; pass the new
  `ruled=False` to leave it out. `scene_around` and `scene_2d` take `unit_circle=True`
  (with it, `scene_around` fits the whole circle), and `scene2d.unit_circle()` draws the
  outline on its own. Existing figures gain grid lines.
- **`gacalc.epixscene.frame_scene.coordinate_grid(a, b, low=-1, high=3)`**: the graph
  paper of a coordinate plane (the floor by default), lines only, for a 3D figure.
  `scene3d.plane3` now rules its patch with a line at every whole step unless
  `faint=True`.
- **`gacalc.epixscene.frame_scene.angle_mark(first, second, text, turn=False, ...)`**:
  the angle between two vectors as a labeled sector, 2D or 3D; `turn=True` ends the arc
  in an arrowhead at the second vector. Re-exported by `bootstrap_live`.
- **`gacalc.epixscene`: the basis vectors carry a right-angle square.**
  `scene2d.basis_vectors` and `scene3d.basis_vectors3` now draw a small square at the
  origin between each pair, so every figure built on them gains the mark.
- **`gacalc.gl.grapher3d`: the solid surface is lit (Blinn-Phong, one directional
  light).** The solid mesh is now shaded per fragment instead of by height alone; the
  Light menu sets the light's azimuth, elevation and the shininess, and `T` switches
  lighting off to get the old height-colored solid. The normals come from sympy's
  derivatives of `Surface.fn`, so a `fn` built from gacalc operations with no `float`
  casts gets exact normals (any other `fn` falls back to central differences).
  `Surface.fn` is now typed `Callable[[Real, Real], Real]`.
- **`gacalc/py.typed`** (PEP 561): the package now says it ships its own type
  annotations, so mypy and pyright in a consumer read gacalc's signatures (the generated
  `@typing.overload` products included) instead of ignoring or inferring them. This can
  surface new type errors in code that uses gacalc.
- **`gacalc.epixscene`** — the ePiX scene helpers the book's figures and notebooks draw
  with (`scene2d`, `scene3d`, `frame_scene`, `bootstrap_live`, `line_scene`,
  `paper_scene`, `venn_scene`), moved into the package from `book/figures/epix/`. It
  needs ePiX (github.com/billsix/epix-mirror), which is not on PyPI; `import gacalc`
  never loads it.
- **`gacalc.epixscene.frame_scene.plane_grid(a, b, extent=2)` and `hidden_axes()`**: a
  plane in a 3D figure drawn as a patch ruled with its own graph paper (a line at every
  whole step of `a` and of `b`), and the axes dashed where a patch covers them.
- **`nbdisplay.show_cancellation(left, right, left_name, right_name)`** (and the
  `cancellation_latex` it displays): both sides of an identity expanded, then their
  difference blade by blade with each canceling pair of terms marked by a shared number
  under an `\underbrace`, instead of a bare `0`. Either side may be a multivector or a
  number.
- **`nbdisplay.show_difference(left, right)`**: just that numbered cancellation, for a
  check whose two sides were already shown. Each side is simplified first; a line too
  long to read term by term (`nbdisplay.LONGEST_CANCELLATION_LINE`) shows only what the
  difference simplifies to.
- **`nbdisplay.product_table_markdown` / `show_mult`** number the terms of the products
  that cancel in the sum, the same way.
- **`nbplotutils.draw_vectors`, `draw_bivector`, `draw_angle` and `create_graphs_3d`**:
  arrows from the origin, a bivector as its shaded oriented parallelogram, and the arc
  from one vector toward another, drawn in 2-D inside `create_graphs` or in 3-D inside
  `create_graphs_3d`.
- **`standardposition.rotation_from_to(from_vector, to_vector)`** — the 𝒢₂ rotation from
  one direction to another, built as `book/docs/proof-rotate-from-a-to-b.rst` builds it
  (cosine and sine read off the coordinates; no general projection, no geometric
  product), as an `InvertibleFunction` whose inverse rotates back. It was the private
  `_rotation_from_to`.
- **`standardposition.in_plane(rotation, first, second, v)`** — a 2D rotation applied to
  a vector's coordinates along two basis vectors (the rest left alone): one
  coordinate-plane turn of the standard-position constructions, which `project_sp` /
  `reject_sp` now use.
- **`nbdisplay.at_values(value, values)`** — a number or multivector with
  `(symbol, number)` pairs substituted, for drawing a symbolic notebook's figures at
  chosen values.
- **`gacalc.nbdisplay`** — display-only notebook helpers (no matplotlib):
  `show_mult(a, b)` and `product_table_markdown(a, b)`. `gacalc.nbplotutils.show_mult`
  still works (re-exported); the table is now built without pandas.
- **`transforms.line_to_line_rejection(from_vector=, away_from=)`** — the rejection away
  from `away_from`, restricted to the line of `from_vector`: an `InvertibleFunction`
  sending `c * a` to `c * R(a)` and back, raising `ValueError` on input off its line in
  either direction and at construction when the two vectors are parallel.
- **`transforms.require_on_line(vector, along)`** — the shared "must be on this line"
  guard (`ValueError` naming the caller), used by `coordinate_along` and both
  line-to-line maps.
- **`Vector.line_to_line_projection(to_vector=)` /
  `Vector.line_to_line_rejection(away_from=)`** on the generated 𝒢₂ and 𝒢₃ `Vector` (𝒢₁:
  the projection only, since every 𝒢₁ vector is parallel to every other) — the
  coordinate versions of the two factories, typed `InvertibleFunction[Vector]`.
- **`transforms.line_to_plane_projection(from_vector=, to_plane=)` /
  `transforms.line_from_plane_rejection(from_vector=, away_from_plane=)`** — the
  projection onto a plane (a bivector) and the rejection away from it, restricted to one
  line: `InvertibleFunction`s that raise `ValueError` on input off their line, and at
  construction when the line is perpendicular to the plane (projection) or lies in it
  (rejection). The generated 𝒢₃ `Vector` has coordinate versions of both, with the
  plane's normal written out from its coordinates.

### Changed

- **Breaking (default changed): `gacalc.epixscene` angle arcs sit at radius
  `min(1, 0.8 *` the shorter side`)`**: `frame_scene.angle_mark`'s default `radius` was
  `0.3 *` the shorter vector, and `scene2d.wedge`'s was `0.33`; both now use the new
  `scene2d.arc_radius(shorter_side)`. `scene2d.wedge` gains `turn=` (an arrowhead at
  `finish`, like `angle_mark`'s) and `shorter_side=` (left out, the arc sits at radius
  1); its `radius` is now optional. A figure that relied on the old defaults draws its
  arc farther out.
- **Breaking (validation tightened): `transforms.to_matrix` (and
  `ComposableFunction.to_matrix`) raises `ValueError` when `fn` sends the origin or a
  basis vector to a non-vector.** The matrix reads only the grade-1 coefficients of
  those images, so such a function used to give a wrong matrix silently; every linear or
  affine map of vectors is unaffected. Record:
  `tasks/archive/2026/12/01/show-the-grade-of-values-typed-multivectorbase.md`.
- **BREAKING: the labels gacalc's functions print follow the book's subscript
  notation.** `latex_repr` / `latex_repr_inv` (and so `_repr_latex_()` and composed
  labels) now read `\operatorname{proj}_{a}`, `\operatorname{rej}_{a}` and
  `\operatorname{ref}_{a}` for the projections, rejections and reflection (was `P_{a}`,
  `P^{\perp}_{a}` or `R_{a}`, `\mathrm{refl}_{a}`), `R_{a}^{b}` for `versor_rotation`
  (as `rotation_from_to` already did), `R_{\pi/2}` for `g2.rotate_90_degrees()`, and
  `f_{v_1, …, v_n}` for `Frame.to_invertible_function` (was `F`). A rotation's inverse
  is raised to `-1` with the same constants, `(R_{a}^{b})^{-1}` (`rotation_from_to`
  swapped them, `R_{b}^{a}`). `translate`, the scales and `plane_rotation` keep `T_{b}`,
  `S_{m}` and `R_{\theta}`. Code that compares a label string must update it; the
  `plane_rotation` label hooks are unchanged. New helper:
  `gacalc.functions.function_label(name, constants, superscript=None, inverse=False)`.
- **BREAKING: `symbolic_multivector` names its symbols by blade and makes them real.**
  They were `a0, a1, …` by position with no assumptions; they are now `a_0` (the
  scalar), `a_1`, `a_2`, `a_{12}`, … with `real=True`, in `MultiVectorBase` and in the
  generated `G` classes. Code that rebuilt those symbols by name
  (`sympy.symbols("a0 a1")`) no longer gets the same symbols.
- **BREAKING: the grade projections of the full class `G` (`g1`, `g2`, `g3`) return the
  graded type.** `G.r_vector_part(r)` returns `Scalar`, `Vector`, `Bivector` or
  `Trivector` for `r` = 0, 1, 2, 3 (typed through `Literal` overloads; a grade the
  algebra lacks gives the zero `Scalar`), `G.even_part()` returns `Versor` (`Scalar` in
  `g1`), and `G.odd_part()` returns `Vector` (`Odd` in `g3`). They returned `G`. The
  values are equal to the old ones; their class differs.
- **`base.latex_visible_length`** counts a `\frac` as the wider of its numerator and
  denominator (they stack), not both, so a long value with fractions breaks into fewer
  rows.
- **A long value's LaTeX breaks into rows.** `_repr_latex_` / `blade_dict_latex` (new
  `width` argument, default `base.LATEX_LINE_WIDTH`, 60 visible characters) set a value
  that fits on one line as before, and a longer one as an `aligned` block broken between
  whole terms: the monomials of each coefficient and the blades; a fraction too wide by
  itself, with a sum on top, is written `\frac{1}{D} * (n_1 + n_2 + …)`. The `nbdisplay`
  cancellation lines and product-table cells (`nbdisplay.TABLE_CELL_WIDTH`) break the
  same way. New helpers in `gacalc.base`: `latex_visible_length`, `latex_rows`,
  `latex_broken`, `term_tokens`, `signed_term_latex`. **Behaviour change:** a long
  value's `_repr_latex_` text is different.
- **`nbdisplay.product_table_markdown` has three columns**,
  `Left Component | * Right Component | = Product`, with `*` and `=` written in the
  cells, so the PDF's table spends no column on an operator.
- **The `gacalc.epixscene` 2D and 3D scenes label the basis vectors, not `x`/`y`/`z`.**
  `scene2d.unit_circle_scene`, `scene3d.axes3`, `frame_scene.scene_2d` / `scene_3d` and
  `bootstrap_live.scene_around` draw light, unlabeled axis lines and labeled unit arrows
  `\vec{\mathbf{e}}_1`, `\vec{\mathbf{e}}_2` (`\vec{\mathbf{e}}_3`), from the new
  `scene2d.basis_vectors` / `scene3d.basis_vectors3` (color `scene2d.BASIS`). Each scene
  takes `basis=False` for a figure that draws them itself. `scene_around` also fits the
  basis vectors in its box. `line_scene.graph_paper_scene`, the high-school graph of
  `y = m * x + b`, keeps its `x`/`y` labels. **Behaviour change:** a figure built on
  these scenes looks different.
- **`nbplotutils.create_x_and_y` labels its two segments** `e₁`, `e₂` (or `f(e₁)`,
  `f(e₂)` under a transform), in their colors.
- **`float_close_to_zero` defaults to `None`: float input is now compared with a
  tolerance unless you say otherwise.** This applies to `is_orthogonal_to`,
  `is_parallel_to`, `require_on_line`, `coordinate_along`, the line-to-line /
  line-to-plane factories (and the generated `Vector` methods), and
  `are_linearly_independent` / `is_frame` / `require_frame`. `None` means "a tolerance
  when the inputs hold a `float` or sympy `Float`, exact otherwise"
  (`base.resolve_float_tolerance`). **Behaviour change:** a caller passing float values
  and relying on the old exact default now gets the tolerant comparison. Pass
  `float_close_to_zero=False` to keep exact equality. Exact and symbolic input are
  unchanged.
- **Breaking: 𝒢₃'s odd-part type `Odd_3` is renamed `Odd`**, matching the bare `Vector`
  / `Bivector` / `Versor` names. Replace `g3.Odd_3` with `g3.Odd`; its `to_vector()` /
  `to_trivector()` casts are unchanged. The release-only 𝒢₄ and 𝒢₅ now have `Odd` too
  (the odd grades {1,3} and {1,3,5}), so their odd products no longer widen to `G`; 𝒢₅'s
  `Odd` also has `to_fivevector()`.
- **A blade of grade 2 or more typesets as one bold `\mathbf{e}_{12}`** in
  `_repr_latex_`, `blade_latex`, `blade_dict_latex` and `nbdisplay.show_mult`. It was
  its vectors side by side, `\mathbf{\vec{e}}_{1} \mathbf{\vec{e}}_{2}`, which reads as
  a product written without `*`.
- **A basis vector typesets as `\vec{\mathbf{e}}_{1}`**, the accent outside the bold. It
  was `\mathbf{\vec{e}}_{1}`, whose arrow lualatex draws as a garbled glyph from the
  bold text font, so the book's PDF showed no arrow; MathJax draws both the same. Code
  that compares the LaTeX string must update.
- **`standardposition.project_sp` / `reject_sp` are defined for `b` along the `e_3`
  axis.** They used to raise `ValueError` there; now the first plane rotation is
  zero-to-zero, the identity, and the result equals `a.projected_onto(b)`. A zero `b`
  raises `ValueError` (it used to hit the same `e_3` error). Each plane rotation is now
  the book's 2-D blend `cos * v + sin * v.rotate_90_degrees()` on a copied coordinate
  pair.
- **BREAKING: `G.from_real(x)` (`g1`, `g2`, `g3`) returns the algebra's `Scalar`, not a
  `G`,** so `G.from_real(s_1) * e_1` is typed `Vector`; it is now the spelling gacalc's
  docs, tests and notebooks use in place of `Scalar(s_1)`. Code that needs a `G` holding
  a number: `G.from_blade_dict({(): x})`. `G.one()` is still a `G`.
- **Breaking: `from_real` on a graded type with no scalar slot raises `ValueError`.**
  `g2.Vector.from_real(3)` (also `Bivector`, `Trivector`, `Odd_3`) used to return the
  zero value silently; use `Scalar.from_real` or the full class `G`. `zero()` is
  unaffected.
- **`unit_pseudoscalar_squared` works on every graded type.** It used to raise ("cannot
  hold the basis blade"); it now returns the scalar `i²`, typed as the type itself when
  it has a scalar slot (`Scalar`, `Versor`) and as the algebra's `Scalar` otherwise, as
  `one()` does. Like the full class, `n` defaults to the algebra's dimension.
- **`transforms.coordinate_along` and `line_to_line_projection`'s forward map are built
  from projection** instead of dividing by a vector; their values are unchanged. The
  "not on the line" `ValueError` now names the caller and its call site
  (`coordinate_along (transforms.py:N): …`) rather than starting `coordinate_along: …`.

### Deprecated

- **`gacalc.nbplotutils`** (the matplotlib helpers: `create_graphs`, `create_graphs_3d`,
  `draw_*`, `plot_multivector`, `sine`, …). No notebook in the repository uses it now;
  the explorations draw with ePiX. It will be removed in a later version; its display
  helpers live on in `gacalc.nbdisplay`.

### Removed

- **Breaking: four helpers are no longer importable.** Each is now nested inside the one
  function that calls it: `gacalc.gl.cayley_gl.gui_button` and
  `rectangular_prism_lines`, `gacalc.gl.grapher2d.build_basis_shaft`, and the deprecated
  `gacalc.nbplotutils.generategridlines`. Code that imported one must keep its own copy.

### Fixed

- **`nbdisplay.product_table_markdown` / `show_mult`**: a bar in a cell (`|B|^2`,
  sympy's `\left|x\right|`) is written `\vert`, so it no longer ends the Markdown table
  cell early.
- **`nbplotutils` figures appear in a notebook's PDF/LaTeX output.** The inline backend
  now emits each figure as PDF as well as SVG; with SVG alone, myst-nb's LaTeX output
  fell back to the text `<Figure size … with 1 Axes>`.
- **`inverse()` accepts a float versor whose `Ã * A` carries rounding residue**, so
  `transforms.versor_rotation` works on float 3D vectors. It raised `RuntimeError`
  ("supports a blade or versor") when `Ã * A` had a non-scalar coefficient of about
  1e-16. Inexact input (Python `float` or sympy `Float`) now counts as a scalar when
  every non-scalar coefficient is at most 1e-9 times the scalar part. Exact input is
  still held to exact equality, and a genuinely mixed-grade element still raises.

## [0.1.1] — 2026-11-13

Additions only, nothing breaking: modelviewprojection's Cayley graph, OpenGL toolkit and
graphing calculators now live in gacalc. A plain `pip install gacalc` still needs only
numpy and sympy.

### Added

- **`gacalc.cayley`** — coordinate frames joined by `InvertibleFunction`s, moved from
  modelviewprojection (github.com/billsix/modelviewprojection). `cayley.cayleygraph` has
  the immutable, acyclic `CayleyGraph` (`Edge`, `Step`, `Path`, `node_label`), whose
  `path(a, b)` composes the edges and inverts any walked against its arrow.
  `cayley.cayleyscene` turns a graph plus a declarative `Scene` into a timed
  `Animation`, and its `to_matrix(f)` gives an affine function's 4×4. No new
  dependencies; neither module imports OpenGL.
- **A `gl` extra** (`pip install "gacalc[gl]"`): glfw, PyOpenGL, imgui-bundle[glfw] and
  Pillow, for the OpenGL code in `gacalc.gl`. A plain `pip install gacalc` still needs
  only numpy and sympy.
- **`gacalc.gl`** — modelviewprojection's OpenGL toolkit, moved here (needs the `gl`
  extra): `gl.matrix_stack` (model / view / projection matrix stacks), `gl._pipeline`
  (GLFW + imgui setup, shader compilation, VAO builders), `gl.cayley_gl` (draws
  `gacalc.cayley` scenes) and `gl.labels` (TeX billboard labels via `texExpToPng`, a
  no-op without it). The eleven shared GLSL shaders ship as package data;
  `gacalc.gl.SHADER_DIR` is their directory. `import gacalc` imports none of this.
- **Graphing calculators** `gacalc.gl.grapher2d` and `gacalc.gl.grapher3d`, from
  modelviewprojection's run-by-path programs, now library modules:
  `grapher2d.run(functions)` plots `PlottedFunction`s (`f(x)`) over pannable, zoomable
  axes, and `grapher3d.run(surfaces)` plots `Surface`s (`f(x, y)`) as wireframe /
  height-shaded meshes under an orbit camera. Their geometry builders are plain numpy
  and need no window. `examples/grapher2d.py` and `examples/grapher3d.py` are runners
  whose functions gacalc computes.

## [0.1.0] — 2026-11-10

### Added

- **`g2.Vector.rotate(angle_in_radians)`** — rotation by an angle in 𝒢₂, written as the
  book's `cos(θ) * v + sin(θ) * v.rotate_90_degrees()`. A float angle gives floats; an
  int or `sympy` angle stays exact. 𝒢₂ only, like `rotate_90_degrees`;
  `plane_rotation(a, b)(θ)` stays the rotor for any plane. (Restores, 𝒢₂-only, the
  planar `transforms.rotate(angle)` removed in `2081e18`.)
- **Validation guards for matrices and frames** —
  `transforms.require_linear_or_affine(fn)`,
  `transforms.require_dimension(cls, n) -> int`,
  `transforms.require_distinct_params(params)`,
  `transforms.require_params_cover(matrix, params)` and
  `frame.require_spanning_frame(vectors)`. `to_matrix`, `to_matrix_template` and
  `Frame.to_invertible_function` (and the
  `ComposableFunction.to_matrix`/`.to_matrix_template` methods that forward to them)
  open with these one-line guards. Same `ValueError`s as before, but each message now
  starts with the calling function and call site.
- **`frame.require_frame(vectors, float_close_to_zero=False)`** — the shared "must be a
  frame" guard: raises `ValueError` naming the calling function and its call site (read
  from the Python stack) on an empty sequence, a non-vector, or linearly dependent
  vectors. `make_orthogonal_frame`, its two Hestenes variants and `reciprocal_frame`
  raise through it; an empty input now gets the "needs at least one vector" message, and
  `reciprocal_frame`'s message says `a_k` instead of `a_n`.
- **`transforms.line_to_line_projection(from_vector=, to_vector=, *, float_close_to_zero=False)`**
  — the projection onto the line of `to_vector`, restricted to the line of
  `from_vector`, as an `InvertibleFunction`; each direction raises `ValueError` on input
  off its line, and perpendicular lines raise at construction.
  **`transforms.coordinate_along(vector, along, *, float_close_to_zero=False)`** — the
  `c` with `vector = c * along`, raising `ValueError` off the line. Additive. `Frame`'s
  two inverses use them; results are unchanged, and symbolic 3D frames are slower.
- **`gacalc.frame.kronecker_delta(k, j)`** — `δ^k_j`: 1 when `j = k`, 0 otherwise (H&S
  p. 28, eq 3.5's notation). Additive, non-breaking.
- **`Frame.to_invertible_function(*, inverse_method="reciprocal" | "peel")`** — a
  keyword-only choice of how the inverse recovers the coordinates. `"reciprocal"` (**the
  new default**) reads each coordinate as `x_i = vⁱ · y` with the reciprocal frame;
  `"peel"` is the earlier back-substitution from the last frame vector. Exact
  (int/Rational/symbolic) results are the same either way; float results may differ in
  the last bits, because the default now takes a different path. An unknown name raises
  `ValueError`.
- **`gacalc.frame.reciprocal_frame(vectors)`** — the reciprocal frame `a^1 … a^n` of a
  frame, built as Hestenes & Sobczyk p. 28 eqs 3.6–3.7 write it
  (`a^k = (−1)^(k−1) (a_1 ∧ … ǎ_k … ∧ a_n) A_n⁻¹`), with `a^k · a_j = δ^k_j` (eq 3.5).
  Returns a list, `result[k - 1] = a^k`; raises `ValueError` on a non-frame.
  **`Frame.reciprocal_vectors()`** returns the same as a tuple, and
  **`all_wedged_except_the_kth(vectors, k)`** is the eq-3.7 face
  `a_1 ∧ … ∧ ǎ_k ∧ … ∧ a_n` (k from 1). Additive, non-breaking.
- **`MultiVectorBase.require_vector(value)` / `require_vectors(vectors)`** — the shared
  "must be a vector (grade 1)" checks, raising `ValueError` that names the calling
  function and its call site, read from the Python stack (see the BREAKING entry under
  Changed). Also **`base.validation_guard`** (marks a guard so a guard calling a guard
  still names the real caller) and **`base.describe_caller()`**. They replace the
  private `measure._require_vectors`.
- **`MultiVectorBase.implied_minimal_number_of_dimensions()`** — the dimension of the
  smallest coordinate space holding a vector: its highest basis index with a nonzero
  coefficient (0 for the zero vector). Raises `ValueError` on a non-vector. Works on
  every representation; `measure` and `vectorcalc` now use it for `Gn`'s implied
  dimension in place of their private helper. Additive, non-breaking.
- **`gacalc.frame.Frame`** — a frozen dataclass built from a tuple of a frame's vectors
  (`Frame((v_1, …, v_k))`; `TypeError` on a non-tuple, `ValueError` on a non-frame). It
  stores the original `vectors` (yielded by `iter(frame)`); `orthogonal_vectors()`
  computes their orthogonal set (`w_j`, by rejection). `coefficients()` computes the
  triangular table `coefficients()[i][j] = (w_j · v_i) / |w_j|²`, so
  `v_i = Σ_j coefficients()[i][j] * w_j` (the QR decomposition with the lengths factored
  out; `tasks/reference/frames-qr-and-reciprocal-frames.md`); `orthonormal_vectors()`
  gives the `u_j`; and `to_invertible_function()` returns a `LINEAR`
  `InvertibleFunction` sending `e_i ↦ v_i`, inverted through the reciprocal frame by
  default or by peeling the frame from its last vector (the `inverse_method` entry
  above; raises `ValueError` unless the frame spans the space). The map and its inverse
  take vectors only and raise `ValueError` on any other grade. Additive, non-breaking.
- **`gacalc.frame.prefix_blades(vectors)`** — the prefix outer products of a frame,
  `A_0 = 1`, `A_k = v_1 ∧ … ∧ v_k` (Hestenes & Sobczyk p. 27, eq 3.1), lifted from a
  private closure inside `make_orthogonal_frame_hestenes` to a public,
  representation-agnostic free function (a reusable building block, e.g. for a
  reciprocal frame). Returns a lazy iterator; raises `ValueError` on an empty sequence.
  Additive, non-breaking; the orthogonalization output is unchanged.
- **`gacalc.frame.make_orthogonal_frame_hestenes_inverse(vectors)`** — a third
  orthogonalization sibling: the Hestenes closed form using `inverse(A_{k-1}) * A_k` in
  place of the reverse variant's `reverse(A_{k-1}) * A_k`. Because
  `inverse(A) = reverse(A) / |A|²` for a blade, the `|A_{k-1}|²` scaling cancels, so it
  equals `make_orthogonal_frame` (rejection) **exactly**, not merely up to a positive
  scalar. Additive, non-breaking.
- **`MultiVectorBase.symbolically_equal(other, *, subs=None)`** — the one public home of
  symbolic value equality (`simplify(a − b) == 0` blade by blade, delegating to the same
  per-coefficient rule as `==`; representation-agnostic; `subs` feeds sympy a relation
  such as `{s**2: 1 - c**2}` before simplifying). Replaces the hand-rolled test helpers.
  Additive. `gacalc.base.SymbolicSubstitution` is its mapping type.
- **Versor extraction: `angle()`, `conjugate()`, and a base-class
  `plane_of_rotation()`** — for a scalar + bivector versor `R = r (cos θ + I sin θ)`:
  `r = R.magnitude()`, `I = R.plane_of_rotation()` (now also on `G`/`Gn`, not only the
  generated `Versor`), `θ = R.angle() = atan2(|⟨R⟩₂|, ⟨R⟩₀)` (the angle between the two
  vectors whose product `R` is; the sandwich rotates by `2θ`), `R̄ = R.conjugate()` (=
  `reverse` for such a versor). `angle`/`conjugate` raise `ValueError` on other grades.
  Additive.
- **`MultiVectorBase.rotor_from_vectors(from, to)`** — the `versor_from_vectors` versor
  normalized to unit magnitude: a true *rotor*, applied with the textbook reverse
  sandwich `R v R.reverse()`. Equal to the versor's inverse sandwich and to
  `projection_rotation` (machine-checked in `proofs/GacalcProofs/Rotor.lean`;
  sympy-checked in `tests/test_rotor_from_vectors.py`, using the Lagrange closed form
  `|R|² = 2|a||b|(|a||b| + a·b)`). On `g2`/`g3` vectors it is typed `Versor`. Additive.
- **`gacalc.standardposition`** (`project_sp`, `reject_sp`) — a pedagogical, "reduction
  to standard position" duplicate of `project`/`reject`: it rotates the target vector
  onto the `e_1` axis with elementary coordinate-plane rotations, keeps the x-component
  there (no geometric product), and rotates back. Equal to the canonical
  `projected_onto`/`rejected_away_from` (machine-checked as
  `projectSP_eq_proj`/`rejectSP_eq_reject` in
  `proofs/GacalcProofs/StandardPosition.lean`). Additive, non-breaking; the
  Hestenes-formula `project`/`reject` remain the primary API.
- **Sine companions to `cosine`:** `MultiVectorBase.abs_sin` — the unsigned,
  any-dimension sine `|a∧b| / (|a||b|)` — and the 𝒢₂-only `gacalc.g2.Vector.sine` — the
  signed 2D sine `(a∧b).coeff_e_12 / (|a||b|)`, whose sign is the turn direction
  (swapping the operands negates it). Additive, non-breaking. `cosine² + sin² = 1` and
  `abs(sine) == abs_sin` are machine-checked in `proofs/GacalcProofs/TrigEquiv.lean`.

### Changed

- **Rotations from the zero vector.** `transforms.projection_rotation`,
  `transforms.versor_rotation`, `versor_from_vectors` and `rotor_from_vectors` now treat
  zero → zero as the identity (versor `1`) and raise `ValueError` from zero to a nonzero
  vector or back (the new guard `MultiVectorBase.require_rotation_endpoints`). Before,
  all of them failed on a zero vector (`ValueError` "opposite directions",
  `ZeroDivisionError`, or a zero versor).

- **BREAKING — option parameters are enums; strings are rejected with `TypeError`.**
  `Frame.to_invertible_function(inverse_method=...)` takes
  `frame.InverseMethod.RECIPROCAL` (the default) or `InverseMethod.PEEL`, not
  `"reciprocal"`/`"peel"`. `transforms.to_matrix(..., backend=...)` and
  `ComposableFunction.to_matrix(..., backend=...)` take `functions.MatrixBackend.NUMPY`
  (the default) or `MatrixBackend.SYMPY` (also re-exported from `gacalc.transforms`),
  not `"numpy"`/`"sympy"`. Migrate: `backend="sympy"` → `backend=MatrixBackend.SYMPY`,
  `inverse_method="peel"` → `inverse_method=InverseMethod.PEEL`.

- **BREAKING — a graded type with no scalar slot returns its algebra's `Scalar` from
  `one()`.** `Vector.one()`, `Bivector.one()`, `Trivector.one()` and `Odd_3.one()`
  (g1–g3, and g4/g5 when generated) used to return the zero value of their own type,
  because they cannot hold 1; they now return the unit `Scalar`, typed `-> Scalar`.
  Migrate: code that relied on `Vector.one()` being a `Vector` should use
  `Vector.zero()` or `Scalar.one()` as meant. The private helper `frame._scalar_one` is
  gone; the frame folds seed with `type(v).one()`.

- **BREAKING — Python 3.15 or later is required** (`requires-python = ">=3.15"`, was
  `>=3.13`). `Gn` stores its coefficients in the built-in `frozendict` (PEP 814), new in
  3.15.

- **BREAKING — `Gn.to_blade_dict()` returns an immutable `frozendict`**, the mapping
  `Gn` stores, instead of a `dict`. Writing into it raises `TypeError`; copy it with
  `dict(...)` to edit one. Every `to_blade_dict()` returns the read-only
  `Mapping[Blade, Real]` (a `dict` still satisfies it, and the specialized classes still
  return a fresh `dict`).

- **`uniform_scale(m)` and `scale_non_uniform(*factors)` annotate their factors as
  `Real`** (was `float`), matching the symbolic factors they already accepted at
  runtime. No behavior change.

- **`unit_pseudoscalar`, `bases` and `symbolic_multivector` raise `ValueError` on a
  graded type that cannot hold the blade** (e.g. `g3.Vector.unit_pseudoscalar(3)`),
  instead of returning a silent zero. Behavior change; use the full class (`g3.G`).

- **BREAKING — `reject` raises `ValueError` instead of a bare `Exception`.**
  `reject(away_from=…)` with `away_from` neither a vector nor a bivector raised
  `Exception` with a message naming `project`; it now raises `ValueError` naming
  `reject`. Code catching `Exception` still works.

- **BREAKING — `reflect` raises `ValueError` instead of a bare `Exception` /
  `AssertionError`.** `reflect(across=…)` with `across` neither a vector nor a bivector
  now raises `ValueError` (it raised `Exception` with a message naming `project`), and
  applying a reflection to a non-vector raises `ValueError` from `require_vector` (it
  was a bare `assert`, so `python -O` skipped the check). Code catching `Exception`
  still works; code catching `AssertionError` must catch `ValueError`.

- **BREAKING — every "must be a vector" check now raises `ValueError`.**
  `bivector_from_vectors` (`MultiVectorBase` and `Gn`) and `transforms.plane_rotation`
  raised `TypeError`; `is_orthogonal_to`, `is_parallel_to`, `versor_from_vectors`,
  `rotor_from_vectors` and `transforms.projection_rotation` used bare `assert`s (an
  `AssertionError`, and no check at all under `python -O`). All of them, and `measure`,
  `frame` and `vectorcalc.cross`, now go through the new shared checks
  `MultiVectorBase.require_vector(value)` / `require_vectors(vectors)`, whose message
  names the caller. Migrate: catch `ValueError` instead of `TypeError`/`AssertionError`.
  Unchanged: `g2.rotate_90_degrees` and `bivector_rotation` still raise `TypeError` (a
  type check and a bivector check, respectively).

- **BREAKING — `Coef` → `Real`, `BladeCoef` removed, `from_scalar`/`from_coef` →
  `from_real`.** The Python real number (`int | float | sympy.Expr`) that goes into the
  algebra and comes back out of every extraction is now named `Real`; the one
  constructor `from_real(real)` lifts any real, numeric or symbolic, into the grade-0
  element (`from_coef` is gone). The grade-0 *class* stays `Scalar`, its field
  `coeff_scalar`, and `scalar_part`/`scalar_product`/`is_scalar`/`pseudoscalar` keep the
  literature's word. The blade-dict alias `BladeCoef` is gone with no replacement alias:
  write `Mapping[Blade, Real]` (`Mapping` from `collections.abc`, `Blade` and `Real`
  from `gacalc.base`). Migration: rename the imports and the two constructors; nothing
  else changes. Rationale and the full keep/rename map:
  `tasks/reference/scalar-vs-real-naming.md`.

- **`MultiVectorBase.inverse` now rejects a general mixed-grade multivector.** The
  formula `A⁻¹ = Ã/|A|²` is a correct inverse only when `Ã A` is a scalar — i.e. for a
  **blade** (a grade-pure simple element: scalar, vector, bivector,
  trivector/pseudoscalar) or a **versor** (a product of vectors, e.g. a rotor). For a
  mixed-grade `A` the formula previously returned a silently *wrong* result; it now
  raises `RuntimeError` (the general multivector inverse is not implemented — tracked in
  `tasks/archive/2026/11/18/lean-general-multivector-inverse.md`). Only affects inputs
  that were already getting a wrong answer — blades and versors are unchanged.
  `A A⁻¹ = 1` for the vector, versor, bivector and trivector cases is machine-checked in
  `proofs/GacalcProofs/`.

- **Angle-based methods now raise `ValueError` on a zero-vector operand** (breaking).
  `cosine`, `abs_sin`, `is_orthogonal_to`, `is_parallel_to` (`MultiVectorBase`), the 𝒢₂
  `Vector.sine`, and the notebook helper `nbplotutils.sine` previously returned a
  meaningless `0/0` value or raised a bare `ZeroDivisionError` when given the zero
  vector; they now raise a clear `ValueError` — the angle (hence its cosine/sine, and
  orthogonality/parallelism framed through it) is undefined there. `area`/`volume` are
  unaffected (no division; a degenerate measure of 0 is meaningful). Mirrors the Lean
  proofs' nonzero hypothesis on the sine/cosine theorems
  (`proofs/GacalcProofs/StudentTrigForms.lean`).

- **Lean proofs (not the Python API):** a rotor layer in
  `proofs/GacalcProofs/Sandwich.lean` — `IsRotor` (unit even versor) with `R⁻¹ = R̃` and
  `sandwich R v = R v R̃` — and the 2D names aligned to the vocabulary *versor = even,
  any magnitude; rotor = unit versor*: `Rotation2D.versor` → `rotor` (`sandwich_versor`
  → `sandwich_rotor`, `versor_unit` → `rotor_unit`, `versor_mul` → `rotor_mul`,
  `MathlibBridge.versor_sandwich_eq_rotation` → `rotor_sandwich_eq_rotation`), and the
  one-sided full-angle `rotor` → `fullAngleRotor` (`vec_mul_rotor` →
  `vec_mul_fullAngleRotor`, `rotorFromTo` → `fullAngleRotorFromTo`). `Rotation2D.rot θ`
  now acts on a 𝒢₂ vector by its named components `c1`/`c2` instead of a bare `ℝ × ℝ`
  pair (`polar` likewise; `scale` dropped for `G2.smul`; `rot_cossin` → `rot_uvec`;
  `MathlibBridge.toC` reads a 𝒢₂ vector). New `proofs/GacalcProofs/Rotor.lean`: the
  rotor chain with the reverse sandwich
  (`rotorFromVectors = normalize ∘ versorFromVectors` is a rotor; the bridge
  `(R/|R|) v (R/|R|)~ = R v R⁻¹`; = `projRotation`, carries from→to, isometry; Lagrange
  closed form of the versor's magnitude; 2D: the from-vectors rotor of two unit
  directions is the half-angle `rotor θ`). New `PlaneRotation3D.lean`: the 3D half-angle
  rotor `planeRotor θ i` of a unit bivector is a rotor and
  `R v R̃ = v⊥ + cos θ·v∥ + sin θ·(v ⌋ i)` — what `plane_rotation`/`bivector_rotation`
  compute, proven for a general plane (previously only `e₁₂` in 𝒢₂). The object `√`
  lemmas (`normSq_nonneg`, `magnitude_sq_eq_normSq`, …) now live in `G2.lean`/`G3.lean`;
  `ProjectionRotation2D.lean`, the carries-from-to theorems, `cos_sq_add_sin_sq` and the
  Lagrange area form are getter-native with their coordinate scaffolds removed
  (`lagrange_property_coord`, `sandwich_ahat_coord`, … are gone). No Python name
  changed.

- **Typing refinement (non-breaking): `Gn.bivector_from_vectors` and `Gn.i` now return
  `Gn`.** The hand-written `Gn` previously inherited the base `-> MultiVectorBase`
  signatures, so adopting the plane helpers in `Gn`-typed code downgraded the binding;
  it now narrows to `Gn`, matching how the generated graded classes narrow to
  `Bivector`. Runtime behavior and the Python names are unchanged; only the static
  return type is more precise.

- **BREAKING — the "rotor" API is renamed to "versor".** Strictly, a *rotor* is the unit
  special case (`R R̃ = 1`) of a *versor*; gacalc's objects are generally un-normalized
  versors (e.g. `versor_from_vectors` builds `|a||b| + b a`, applied via the
  scale-invariant inverse sandwich `R v R⁻¹`), so the general term is now used. Renamed
  public names: the graded type **`Rotor` → `Versor`**;
  **`MultiVectorBase.rotor_from_vectors` → `versor_from_vectors`**;
  **`transforms.rotor_rotation` → `versor_rotation`**. `Bivector.exp()` now returns a
  `Versor` (its value is still a unit rotor at runtime). The word "rotor" is retained
  only where an object is genuinely unit — the `exp` / `plane_rotation` /
  `bivector_rotation` half-angle rotor `cos(θ/2) − sin(θ/2) i`. Consumers pinning gacalc
  must update these names. Rationale: `tasks/reference/unit-bivector-and-rotors.md` §6;
  work record: `tasks/archive/2026/10/04/rename-rotor-to-versor.md`.

- **Read-only container parameters widened to their covariant supertypes.**
  `transforms.compose_intermediate_fns` and `compose_intermediate_fns_and_fn` now take
  `Sequence[InvertibleFunction[V]]` rather than `list[...]`, so any sequence is
  accepted. Purely permissive — existing calls passing a list are unaffected. Part of
  the repo-wide type-annotation sweep, whose deliberate exemptions are recorded in
  `tasks/reference/type-annotation-exemptions.md`.

### Fixed

- **A caller can no longer corrupt a `Gn` through `to_blade_dict()`.** Writing into the
  returned dict changed the value it came from, or a shared constant such as `gn.e_1`;
  the mapping is now immutable (see Changed).
- **`gacalc.frame.prefix_blades` on the graded types** (`g2`/`g3`/… `Vector`) returned
  all-zero blades: it seeded the wedge with `type(v).one()`, and a graded `Vector` type
  has no scalar slot, so that is the zero vector. It now seeds with the scalar 1 of the
  algebra (`Scalar_n.one()`). This also fixes `make_orthogonal_frame_hestenes` and
  `make_orthogonal_frame_hestenes_inverse` on the graded types, which consume it. `Gn`
  was unaffected.
- **`MultiVectorBase.is_parallel_to` now tests `A ∧ B = 0`** (the
  wedge/linear-dependence criterion) instead of `cos θ == 1`. The old test wrongly
  returned `False` for **anti-parallel** vectors (whose cosine is −1) even though they
  are geometrically parallel. Behavior change: anti-parallel inputs now return `True`.
  For vectors with `A ≠ 0`, the equivalence `A ∧ B = 0 ⟺ B = k * A` is machine-checked
  as `wedge_eq_zero_iff_parallel` in `proofs/GacalcProofs/Predicates3D.lean` and
  `Predicates2D.lean`.
- **`MultiVectorBase.project(onto=B)` returned a higher-grade blade unchanged** when
  projecting it onto a lower-grade blade: `project(onto=e_1)(e_1 ^ e_2)` gave `e_12`. It
  now returns 0, because a grade-r blade has no part inside a grade-s blade when r > s.
  Behavior change for those inputs, in `Gn` and in every generated class; projections
  with r ≤ s are unchanged.
- **Iterating a generated `Scalar` yielded the `Scalar` itself, and nothing when it was
  zero.** It now yields its coefficient, like every other type:
  `list(Scalar.from_real(3)) == [3]` and `list(Scalar.from_real(0)) == [0]`. Behavior
  change.
- **The full class `G` sent a graded operand of its own algebra to the slow `Gn`
  reference.** `G.e_1 * Vector.e_1`, `G.e_1 + Vector.e_1` and `G.e_1 - Vector.e_1`
  returned a `Gn`; they now return a `G`, as the reverse order (`Vector * G`) already
  did. Values are unchanged; the result type changes. An operand of another
  representation (`Gn`, another algebra) still goes through `Gn`.
- **The closed-form `Versor.sandwich` turned integer input into floats.** It divided by
  `|R|²` with Python's `/`; `(1 + 1 * Versor.e_12).sandwich(1 * e_1)` now gives the
  exact `-1 * e_2` rather than `Vector(0.0, -1.0)`. Float input still gives floats.
- **`standardposition.project_sp` / `reject_sp` returned `Vector(nan, nan, nan)` when
  `b` lay along e₃**, and crashed on `Gn` input. They now raise `ValueError` for a `b`
  along e₃ or a non-vector input, and read coordinates by blade, so `Gn` input works.
- **Dividing a multivector by an int gave floats, and dividing by `sympy.Integer(0)`
  gave `zoo`/`nan`.** `(1 * e_1) / 3` now has the exact coefficient `1/3` (a float
  coefficient stays a float), and dividing by any zero number raises
  `ZeroDivisionError`, as documented. Behavior change.
- **`transforms.projection_rotation(a, a)` raised `ZeroDivisionError`;** it is now the
  identity, as `versor_rotation(a, a)` is. For opposite vectors, where no plane of
  rotation is defined, it raises `ValueError` naming that. Both rotation functions now
  check their operand with `require_vector` (a `ValueError`, not an `assert`).
- **`transforms.scale_non_uniform` with fewer factors than the dimension zeroed the
  remaining axes;** `scale_non_uniform(2, 3)` on a 𝒢₃ vector now leaves `e_3` unchanged.
  Behavior change.
- **`transforms.bivector_rotation` raises `ValueError`, not `TypeError`, for a
  non-bivector.** Behavior change for code that catches `TypeError`.
- **`uniform_scale(m)`'s inverse is labeled `S_{1/m}`**, not `S_{-m}`.
- **Numeric `==` no longer calls `sympy.simplify`.** Comparing two multivectors whose
  coefficients are plain numbers now short-circuits on the native `==` in both outcomes;
  sympy is reached only when a coefficient is symbolic. `simplify` can never make two
  unequal numbers equal, so this is a pure speedup with **no change in results** —
  symbolic equality, including structurally-different-but-equal forms, is unchanged. A
  differing `g2.Vector` comparison drops from ~48 µs to ~0.4 µs. The rule now lives in
  one place, `base._coef_eq`, shared by the generated same-type and blade-dict paths.

## [0.0.20] — 2026-09-06

### Added

- **`rotate_90_degrees` — the 𝒢₂ quarter turn, in two forms** (additive; a PATCH bump).
  `g2.Vector.rotate_90_degrees()` (generated, closed form, `Vector -> Vector`) and the
  module-level `g2.rotate_90_degrees()` factory returning an
  `InvertibleFunction[Vector]` (composes: four turns are the identity; inverts to the
  −90° turn; `at(t)` interpolates through `plane_rotation(e_1, e_2)(t·π/2)`). Both ARE
  `v * e_12` — multiplication by the unit pseudoscalar, `(x, y) -> (-y, x)`, exact on
  integer and symbolic coefficients (no `cos`/`sin`). 𝒢₂ only (`g1`/`g3` deliberately
  have neither), and the factory rejects anything but a `g2.Vector` with `TypeError`.
  `g2.py` now imports `gacalc.transforms` (for the interpolation law; acyclic). Design
  record: `tasks/archive/2026/09/06/add-quarter-turn-to-g2.md`.
- **Compile-once matrix templates: `to_matrix_template(fn, cls, params, n=None)` and
  `MatrixTemplate`** (`gacalc.transforms`; additive). Compiles a linear/affine function
  built over sympy symbols into a template whose `fill(*numbers)` returns the
  homogeneous `np.float32` matrix by copying constants and assigning the parameter
  entries — no basis probing per call (the per-sprite model matrix of a game renderer is
  the motivating case). Entries that are expressions in the parameters (a symbolic
  rotation angle's `cos`/`sin`) are evaluated per fill through one lambdified call.
  Works in 𝒢₂ (3×3), 𝒢₃ (4×4) and `Gn` with explicit `n`, linear or affine. Also
  **method forms on `ComposableFunction`** (inherited by `InvertibleFunction`):
  `fn.to_matrix(cls, n=None, *, backend=...)` and
  `fn.to_matrix_template(cls, params, n=None)`. Record:
  `tasks/archive/2026/09/06/matrix-template-compile-once.md`.

### Changed

- `to_matrix`'s `fn` parameter is now typed `ComposableFunction[Any]` (was
  `InvertibleFunction[Any]`) — a widening, no call changes: a matrix needs only the
  forward map and the `linearity` tag, both on the base type. A hand-built linear
  `ComposableFunction` is now matrix-able.

## [0.0.19] — 2026-09-05

### Changed

- **Typing precision for the scalar transform factories and `to_matrix`** (no runtime
  change). `uniform_scale(m)` and `scale_non_uniform(*factors)` now return
  `InvertibleFunction[V]` (was `[MultiVectorBase]`), so a caller annotating
  `InvertibleFunction[g3.Vector]` type-checks under ty ≥ 0.0.72's invariance
  enforcement; `to_matrix` takes `InvertibleFunction[typing.Any]` (was
  `[MultiVectorBase]`) so concrete and representation-agnostic functions both pass. Not
  breaking: every previously valid call still checks; a `typing.cast` at the two
  factories' return is now visible in any book region that `literalinclude`s their
  bodies. Driven by modelviewprojection's ty sweep; record:
  `tasks/archive/2026/09/06/ty-invariance-transform-factories-bind-v.md`.

## [0.0.18] — 2026-08-31

### Added

- **The cross product.** New `gacalc.vectorcalc` module with `cross(a, b)` — the dual of
  the wedge, `(a ∧ b) I₃⁻¹` — for 3-D vectors (`g3` or `Gn` with basis indices ≤ 3); a
  `MultiVectorBase.cross(other)` pass-through method; and a **generated closed-form
  `g3.Vector.cross`** typed precisely (`Vector -> Vector` overload). Dot and the scalar
  triple product intentionally get no aliases — they are `scalar_product` and
  `measure.signed_volume` (the identity `a · (b × c) = signed_volume(a, b, c)` is gated
  by tests).
- **Custom blade display symbols** (LaTeX display only):
  `set_blade_symbols({(1,): r"\mathbf{i}", ...})` in a notebook setup cell makes every
  later display render mapped blades under custom names (e.g. calc-3 **i**/**j**/**k**);
  `blade_latex` and a `symbols` parameter on `blade_dict_latex` are the pure layer
  underneath. The blade-tuple interchange format and `__repr__` are untouched. New demo
  notebook `notebooks/displayvectorcalc.py`.

### Changed

- Cosmetic rendering unification (`blade_dict_latex` and the plot labels now share one
  blade renderer): basis subscripts are braced (`\mathbf{\vec{e}}_{1}` — renders
  identically), and plot blade labels dropped their `\,` thin-space join.

## [0.0.17] — 2026-08-23

*(Retro-filled 2026-08-31 — this release originally shipped without a changelog entry;
reconstructed from `git log v0.0.16..v0.0.17`.)*

### Breaking

- **`exp()` of a vector now raises `ValueError`.** The old galgebra-derived hyperbolic
  (`cosh/sinh`) vector branch was removed — it is a Minkowski boost with no meaning in
  this Euclidean library. `exp` remains defined for scalars and negative-square blades,
  and **exp of a bivector is now typed as a `Rotor`** (`Bivector.exp() -> Rotor`).
- **The generated `dual()` is dimension-locked.** On `g1`/`g2`/`g3` types, `dual(n)` now
  defaults to the algebra's own dimension and **raises on any other `n`** (it previously
  coerced through the full class). `Gn.dual(n)` is unchanged.

### Added

- `gacalc.frame` — frames (linear independence via the wedge test): `is_frame`,
  `make_orthogonal_frame`, `make_orthogonal_frame_hestenes`.
- `gacalc.measure` — named measures: `content` / `content_by_rejection` / `area` /
  `volume` and the signed determinants `signed_content` / `signed_area` /
  `signed_volume`, plus pass-through methods on vectors (`v.area(w)`).
- Unit-bivector plane helpers: `cls.i(a, b)` (the plane of two vectors) and `.i()` (a
  bivector/rotor's own unit plane); rotation transforms gained LaTeX label customization
  (`latex_repr=` on `plane_rotation`).
- `g4`/`g5` are generated at release time (`GACALC_DIMS=1,2,3,4,5` in `make dist`) and
  ship in the wheel.

## [0.0.16] — 2026-08-13

### Breaking

- **All generated types lost their dimension suffix; the module now carries the
  dimension.** `Vector2`/`Vector3` → `Vector`, and likewise `Bivector`/`Trivector`/
  `Rotor`/`Scalar`; the full class `G2`/`G3` → `G`. Import module-qualified —
  `import gacalc.g2 as g2` then `g2.Vector`, `g2.G` (or `from gacalc.g2 import Vector`
  in single-dimension code). `Gn` (the dimension-agnostic reference in `gacalc.gn`) is
  **unchanged**. Reprs are now module-qualified (`g2.Vector(coeff_e_1=3, coeff_e_2=4)`)
  so a value's dimension stays visible despite the shorter class name. Migrate a
  multi-dimension consumer by module-qualifying its imports (do **not** alias
  `Vector as Vector2` — that re-adds the suffix).

### Fixed

- **`normalize()` / `inverse()` of a zero-magnitude multivector now raise
  `ZeroDivisionError` for every coefficient kind.** Previously a float zero raised, but
  an int/symbolic zero silently returned `nan`-poisoned coefficients (sympy `0 ** -1` →
  `zoo`, `0 * zoo` → `nan`).

## [0.0.15] — 2026-08-03

### Breaking

- **`is_close` → `isclose`, and its tolerances no longer default to `1e-5`.** Both
  `rel_tol` and `abs_tol` now default to `0.0`, so a bare `isclose(a, b)` is **exact**
  equality; callers pass the tolerance they want (e.g.
  `a.isclose(b, rel_tol=1e-5, abs_tol=1e-5)`). Rationale and the standard-library
  grounding: `tasks/reference/approximate-float-equality.md`. *(This is the change that
  motivated starting this changelog — it broke a downstream consumer's 36 call sites
  silently.)*
- **Module basis constants are now the graded type, not the full class.**
  `from gacalc.g2 import e_1` is a **`Vector2`** (was `G2`); `e_12` a `Bivector2`;
  `zero`/`one` a `Scalar_n`. Runtime values are identical — only the static type
  tightened (`e_1 * e_2` now types as `Rotor2`). To build a general `G_n` concisely use
  the full class's own constant (`G2.e_1`), `G2(...)`, or `Gn`. See
  `tasks/reference/design-decisions.md` ("Two ways to name a basis blade").

## [0.0.14] — 2026-07-22

### Breaking

- **Generated value types are now frozen (immutable) — `@dataclass(frozen=True)`.**
  Coefficient fields cannot be reassigned and the `x`/`y`/`z` coordinate properties are
  read-only; "changing a coordinate" means **rebinding** a new value
  (`v = Vector2(-v.x, v.y)`), not `v.x = …`. Consumers that mutated multivectors in
  place must convert to rebinding. (Frozen types are also **not hashable** — the custom
  `__eq__` leaves `__hash__ = None`.) See `tasks/reference/design-decisions.md` (the
  frozen/slots entry).
