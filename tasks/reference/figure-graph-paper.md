# Figure graph paper: the standard sheet and the relative sheet

The book's idea is relative graph paper: a vector carries its own sheet, ruled in steps
of the vector and of the vector turned a quarter, and a point is read off on that sheet
as so many of each. So a 2D figure about vectors draws **both sheets** where the second
one says something: the standard sheet of `e_1` and `e_2`, and the relative sheet the
figure's vector implies. The rule comes from the maintainer (William Emerison Six
<billsix@gmail.com>, 2026-12-10: "for many many contexts, it's good to show it for both,
because the whole idea is relative graph paper"); it was applied to the figures in
`tasks/archive/2026/12/10/figures-draw-both-graph-papers.md`, which lists every figure
that got the second sheet.

## How a figure draws them

- **The standard sheet** is the whole-step grid every 2D scene rules by default
  (`scene2d.grid` in `COORDINATE_GRID`, faint gray), from `scene2d.unit_circle_scene`,
  `frame_scene.scene_2d` and `bootstrap_live.scene_around`; `ruled=False` turns it off.
- **The relative sheet** is
  `scene2d.relative_grid(lower_left, upper_right, along, across=None)`, in
  `scene2d.RELATIVE_GRID` (brown), clipped to the figure's box: a line at every whole
  step of `along` and of `across`, the two through the origin twice as heavy. `across`
  defaults to `along` turned a quarter, `(-y, x)`. A figure asks for it through its
  scene: `scene_around(points=[…], relative_along=P_A)`, or
  `relative_along=P_A_1, relative_across=P_A_2` for a frame. It is drawn after the
  standard sheet and before the figure's own vectors.
- **It steps by the vector itself, not its unit vector**, so a coordinate on it is "so
  many `a`" (`transforms.coordinate_along`), as `frame_scene.plane_grid` and
  `paper_scene.carried_paper` already did.
- `paper_scene.carried_paper` (the explorations' carried sheet) uses the same brown.

## Which vector's sheet

| Figure is about | Relative sheet of |
| -- | -- |
| projection, rejection, `proj_a(x)`, `rej_a(x)` | `a` (the constant) |
| reflection `ref_a(x)` | `a` (the mirror's direction) |
| dot, wedge and geometric product of `a` and `b` (the product triangle, `b` measured against `a`) | `a` |
| rotation from `a` to `b`, `R_a^b(x)` | `a` (the subscript) |
| rotation by an angle, `R_θ(x)` | `x` (the rotated vector is `cos(θ)` of `x` plus `sin(θ)` of its quarter turn) |
| a frame (`a_1`, `a_2`; the reciprocal frame) | the frame's own two vectors |
| a step that turned the figure so `a` lies on the `e_1` axis | the turned `a` |

When two vectors each imply a sheet, only the constant's is drawn: a figure carries at
most two grids.

## Where the second sheet is left out

- **Vector addition and subtraction, translation**: the subject is moving along arrows;
  a second sheet adds lines and no reading.
- **Number lines, tables and the school graph** (`one-dimension`, `plotting-a-table`,
  `vectors-as-number-lines`): the subject is a line, not a plane;
  `tasks/reference/function-notation.md` rule 9 exempts the school graph.
- **Venn diagrams and subset pictures** (`defining_g2.subsets`, `g2subsets`).
- **Figures already about a carried or relative sheet** (`relative_graph_paper`,
  `displaytransforms`, `displayg2transforms`, `_basics`, `graphpaper1`–`5`,
  `frame_qr_2d`'s ruled parallelograms, `preview_moving_a_triangle`'s sheet ruled by the
  triangle's legs): they draw it already.
- **3D figures**: the floor keeps `frame_scene.coordinate_grid`; a relative plane
  appears only where a figure already draws one (`frame_scene.plane_grid`).
- **One vector and its image a quarter turn away** (dual, inverse, the quarter turn,
  `geometric_product.rotor`): the image lies on the relative sheet's axis, so the sheet
  shows nothing the arrow does not.
- **Step-by-step constructions whose vectors change sheet from step to step**
  (`rotate1`–`4`, the `rotate_ab` and `proof_rotate_from_a_to_b` turns, `sp3`–`4`, the
  `boot_rotate*` one-sided and sandwich figures): the given figure and the result carry
  the sheet; the intermediate turns do not, so the reader is not shown a new grid at
  every step.
- **Geometry from vectors** (segment, line, triangle, parallelogram): the objects are
  built from points; no one vector's sheet is the subject.
