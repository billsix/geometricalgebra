# Angle arcs: radius 1 from the corner, and an arrowhead in the direction of the turn

**Created:** 2026-12-09 (William Emerison Six <billsix@gmail.com>)

**Done:** 2026-12-09

Every figure that draws an angle arc, in the notebooks and in the book, was checked
against two rules, and 42 figures changed:

1. The arc sits 1 unit from the angle's corner, or `0.8 *` the shorter side when that is
   closer.
2. Where the order of the two sides matters (a rotation, a wedge, any turn from one
   vector to the other), the arc ends in an arrowhead pointing in the direction of the
   turn. Where order does not matter (the dot product's θ), there is no arrowhead.

The maintainer had noticed that the e₁ → e₂ quarter-turn figure broke both. The rule is
recorded in `tasks/reference/book-and-docs-pipeline.md`, "Figure conventions".

## Decisions

Answered by William Emerison Six <billsix@gmail.com>, 2026-12-09.

1. **Radius when a side is shorter than 1:** `min(1, 0.8 * shorter side)`, so the arc
   always stays on the two arrows.
2. **Arrowhead:** only where the order of the two sides matters. An arc in a context
   where order does not matter gets no arrowhead; the dot product's θ
   (`figures/reference_dot_product.py`, where a · b = b · a) is one example. An arc
   whose order matters (a rotation, a wedge, a turn from one vector to another) gets an
   arrowhead pointing in the direction of the turn.

## What was done

The one-shot scripts named below are in this record's work commit; the archive commit
removed them.

- `src/gacalc/epixscene/scene2d.py` gained `arc_radius(shorter_side)`, which returns
  `min(1, 0.8 * shorter_side)`. `frame_scene.angle_mark`'s default `radius` uses it (it
  was `0.3 *` the shorter vector). `scene2d.wedge` takes `radius=None`, `turn=False` (an
  arrowhead at `finish`, drawn as `angle_mark` draws its arrowhead) and
  `shorter_side=math.inf` (left out, the arc sits at radius 1); its radius was a fixed
  `0.33`. `CHANGELOG.md` `[Unreleased]` lists it as a changed default.
- The explicit radii that broke the rule were removed: `displaygraded` (`0.6`),
  `line_scene.turn_picture` (`0.4 * length`), `geom_angle` (`0.3`), and the book wedges
  (`0.3` to `0.85`). The book's wedge calls pass `shorter_side=` from the figure's own
  lengths instead.
- Each arrowhead was decided by what the figure shows, not by the helper it calls. The
  existing `turn=True` calls were all on a wedge, a product or a rotation, so they
  stayed.
- Discovery: `tasks/adhoc/angle-arcs-radius-one-and-direction-arrow/discover.sh` (a
  `git grep` for `angle_mark(`, `wedge(`, `epix.arc`, `ellipse` and `turn=`), its 54
  hits against the unchanged tree logged in `data/arc-call-sites.txt`. Out of scope, as
  planned: the right-angle squares (`right_angle`, `right_angle_marker`).

## Call sites

Radii are in figure units. "Order matters" means the arc got (or kept) its arrowhead.

| File / figure | Radius before → after | Arrow before → after | Reason |
| -- | -- | -- | -- |
| `figures/displaygraded.py` `quarter_turn` | 0.6 → 0.8 | no → yes | order matters: turn from e₁ to `rotated` |
| `figures/displaygraded.py` `sandwich` | 0.6 → 0.8 | no → yes | order matters: rotation w → R w R⁻¹ |
| `line_scene.turn_picture` (`figures/plotting_a_table.py` `turn`) | 0.4 * length → 1 | no → yes | order matters: quarter turn from e₁ to e₂ |
| `figures/reference_dot_product.py` `plane` | 0.3 * shorter → rule | no → no | order does not matter: a · b = b · a |
| `frame_scene.product_triangle` (`reference_dot_product`, `reference_geometric_product`, `reference_wedge_product`) | 0.3 * shorter → rule | `turn=wedge_leg` | dot-only triangle: symmetric, no arrow; wedge or product: order matters |
| `figures/_frames.py` `parallelogram`, `box` (`reference_angle_area_volume`, `reference_wedge_product`) | 0.3 * shorter → rule | yes → yes | order matters: the parallelogram's orientation a ∧ b |
| `figures/bootstrap_product.py`, `levels_of_abstraction.py`, `reference_geometric_product.py` `plane` | 0.3 * shorter → rule | yes → yes | order matters: geometric product, a ∧ b |
| `figures/bootstrap_projection_from_product.py`, `projection.py` | 0.3 * shorter → rule | yes → yes | order matters: the wedge part x ∧ a / the rejection's side |
| `figures/product_from_projection.py` (both figures) | 0.3 * shorter → rule | yes → yes | order matters: the product's wedge part, the triangle's signed area |
| `figures/reference_reverse.py` `product`, `reverse` | 0.3 * shorter → rule | yes → yes | order matters: a * b against b * a is the subject |
| `figures/reference_rotation.py` | 0.3 * shorter → rule | yes → yes | order matters: rotation x → r(x; θ) |
| `figures/reference_cross_product.py`, `dual_3d.py`, `three_dimensions.py` | 0.3 * shorter → rule | yes → yes | order matters: p ∧ q, whose sense sets p × q and the dual |
| `figures/reference_magnitude.py` (the parallelogram) | 0.3 * shorter → rule | yes → yes | order matters: the area is the magnitude of a ∧ b |
| `book/.../boot_product.py` | 0.3 * shorter → 1 | yes → yes | order matters: geometric product |
| `book/.../boot_project_product.py` | 0.45 → 1 | no → no | order does not matter: the projection's cosine |
| `book/.../geom_angle.py` | 0.3 → 1 | yes → yes | order matters: the turn from u to v, whose wedge is the area |
| `book/.../boot_rotate.py` | 0.4 → 0.96 | no → yes | order matters: rotation x → r(x; θ) |
| `book/.../boot_rotate_from_projection.py` (2 wedges) | 0.4 → 0.8, 0.92 | no → yes | order matters: turn a → b, and x → r(x; a, b) |
| `book/.../boot_rotate_onesided.py` (2 wedges) | 0.4 → 0.8, 0.88 | no → yes | order matters: turn a → b, and x → its rotation |
| `book/.../boot_rotate_sandwich.py` (2 halves) | 0.85 → 0.8 | no → yes | order matters: a → h → b; see the exemption below |
| `book/.../rotate1.py`, `rotate2.py` (β) | 0.33 → 0.8 * cos(β) = 0.33 | no → yes | order matters: β is measured from e₁ to x; see the exemption below |
| `book/.../rotate5.py`–`rotate9.py` (θ) | 0.33 → 0.8 | no → yes | order matters: rotation û → r(û; θ) |
| `book/.../rotate_ab_goal.py` (β, θ) | 0.3, 0.55 → 0.88, 0.64 | no → yes | order matters: e₁ → a, and a → b |
| `book/.../rotate_ab_step2.py` | 0.42 → 0.64 | no → yes | order matters: e₁ → b' |
| `book/.../sp2.py` | 0.45 → 0.8 | no → yes | order matters: the turn from e₁ to a, undone to reach standard position |

`book/.../` is `book/figures/epix/`; `figures/` is `src/gacalc/epixscene/figures/`.
"Rule" is `min(1, 0.8 * shorter side)`. Not arcs, though the discovery grep hit them:
`displaygraded.wedge` (a parallelogram), `plotting_a_table`'s `turn=` (a sign for
`plot_row`), `venn_scene`'s ellipses, and the `right_angle_marker` calls.

Two calls read the rule more narrowly than the vectors drawn, each with a comment at the
site:

- `rotate1.py`, `rotate2.py`: the sides of β, in the triangle the figure draws, are the
  cos(β) leg and the unit radius, so the shorter side is cos(β), giving radius 0.33.
  Read as the e₁ axis and the vector (both long), the arc would sit on the unit circle
  and its sector would cover the cos/sin triangle.
- `boot_rotate_sandwich.py`: both half-turns use the shortest of a, h and b (radius 0.8)
  so the two equal halves look equal. Per wedge, the second half would sit at 1.

## Verification

- Every figure was fingerprinted before and after (sha256 of its eepic; all 65 notebooks
  in one process, each book figure file in its own process):
  `tasks/adhoc/angle-arcs-radius-one-and-direction-arrow/figure_fingerprints.py`, with
  `compare.py`. The "before" run used an extracted copy of the unchanged tree
  (`git archive HEAD`) on `PYTHONPATH`. Exactly 42 figures changed, 17 book figures and
  25 notebook figures, and each is a row of the table above; nothing else moved.
- Looked at the changed PNGs of `plotting-a-table` (the quarter turn, now at radius 1
  with its arrowhead at e₂), `displaygraded`'s quarter turn, `reference-dot-product`'s
  plane (no arrowhead), and the book's `rotate1`, `rotate5` and `boot_rotate_sandwich`.
- Gates, each through `make shell-exec`: `entrypoint/format.sh` clean,
  `pytest -m "not slow"` 1475 passed (3 skipped), `basedpyright notebooks` 0 errors. A
  second fingerprint run after the formatter matched the first exactly.
- The sandbox's local `gacalc:latest` was an older image without ePiX, shadowing the
  host-built one; every run passed `CONTAINER_NAME=<the host image's ID>` (the Makefile
  mounts the checkout at `/gacalc` whatever the name).
