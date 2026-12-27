# Plane figures: the coordinate grid, and the unit circle where length is compared with 1

**Done:** 2026-11-30 (William Emerison Six <billsix@gmail.com> asked for it on
2026-11-29)

**Rule:** `tasks/reference/book-and-docs-pipeline.md`, "Figure conventions"

**Related:**
`tasks/archive/2026/11/29/figures-show-the-coordinate-plane-grid-in-space.md`

## What was asked

The figure in `notebooks/reference-inverse.py` should show a coordinate grid and the
unit circle, and every other figure that would gain from the same should get it. At the
plot values `a = (1.5, 0.75)`, `|a|` is about 1.68 and `|a^-1|` about 0.60, so the unit
circle falls between the two arrowheads: the sentence under the figure, drawn.

## What was done

- **The scenes rule the plane themselves.** `bootstrap_live.scene_around`,
  `frame_scene.scene_2d` and `scene2d.unit_circle_scene` draw the whole-step grid across
  their box, in the new `scene2d.COORDINATE_GRID` gray, which is fainter than the axes
  so labels stay readable over it. `ruled=False` leaves it out.
- **`unit_circle=True`** on `scene_around` and `scene_2d` draws the circle as an outline
  (`scene2d.unit_circle()`); both widen their box to hold the whole circle.
- **Live figures:** the 32 figures of list A pass `unit_circle=True`; the 38 of list B
  get the grid from the default; the 4 plane figures of list C pass `ruled=False`. The
  edits were made by a one-shot codemod, removed at archive.
- **Prebuilt figures:** all 42 listed get the grid from `unit_circle_scene`;
  `graphpaper1` to `5`, `trans1` and `trans2` pass `ruled=False`; `rotate_goal`, which
  builds its figure by hand, calls `grid` itself.
- **One label moved:** in `proof-reciprocal-frame`, first figure, the circle made the
  figure smaller and the `a^1` label landed on the `e_1` label; it now sits below its
  arrowhead.

## Findings

- A grid drawn in `scene2d.GRID`, the gray of the graph-paper figures, was as dark as
  the axes and struck through labels; hence the fainter `COORDINATE_GRID`.
- The grid spans the scene's box, not the canvas: a long label widens the canvas past
  the box, and the lines stop where the axes stop. Running the grid past the box makes
  the canvas grow and the drawing shrink, so it was not done.
- In the prebuilt circle figures the box is about -1.2 to 1.7, so the only grid lines
  besides the axes are the two tangent to the circle at 1; the grid adds little there.
- Label collisions that predate this work and were left alone: `orthogonal` first figure
  (`proj` on `b`), `reflection` fourth figure (`proj` on `e_2`), `rotation-from-vectors`
  both figures (a label on a basis label), `bootstrap-projection` third figure
  (`x * e_1` on `e_1`).

Follow-up for the collisions (ten, on a second look):
`tasks/archive/2026/11/30/figures-fix-label-collisions-in-plane-figures.md`.

## Verification

`entrypoint/format.sh`, pyright over `notebooks/`, the everyday tests and the full book
build (HTML and PDF, 0 boxes too wide or too tall) passed with every figure inspected on
contact sheets. The label move and the `rotate_goal` grid colour came after that build;
the gates, the notebook's execution and a re-render of the prebuilt figures passed after
them.

## The lists (survey of 2026-11-29, from the built images)

Names are `<notebook>#<n>`, the n-th figure on that notebook's page.

### A. Grid and unit circle (32 live figures)

A length is compared with 1, unit vectors are drawn, or a vector is turned.

- **Inverse and reciprocal (length against 1):** `reference-inverse#1` (the request),
  `bootstrap-projection-from-product#1` (draws `a^-1`), `frame-qr-2d#11`
  (`w_2 / |w_2|^2`), `reference-reciprocal-frame#1`, `proof-reciprocal-frame#1`,
  `proof-reciprocal-frame#2`.
- **Unit vectors drawn:** `rotation-from-vectors#1` (`a-hat`, `b-hat`),
  `rotation-from-vectors#2`, `bootstrap-rotation-from-product#1` and `#2`
  (`a-hat * b-hat`), `frame-qr-2d#1` and `#6` (`u_1`, `u_2`).
- **Magnitude:** `reference-magnitude#1`.
- **Turns (length kept):** `reference-rotation#1`, `bootstrap-rotation#1` and `#2`,
  `bootstrap-rotation-from-projection#2`, `geometric-product#1`, `rotate#1`,
  `proof-rotate-from-a-to-b#1` to `#5`, `reference-dual#1`, `dual#1`,
  `bootstrap-product#2` (the quarter turn), `reference-dot-product#2` (`v . B`, a
  quarter turn and a scale), `reflection#2` to `#4`, `reference-reflection#1` (a
  reflection keeps length too).

The prebuilt counterparts of most of these (`rotate*`, `rotate-ab-*`, `boot-rotate*`)
already draw the circle, so the live figures currently look different from the prebuilt
figure of the same idea.

### B. Grid only (38 live figures)

Coordinates, areas and projections: the grid lets the reader count squares; the circle
would add a curve unrelated to the point.

- **Projection and rejection:** `projection#1`, `reference-projection-rejection#1`,
  `bootstrap-projection#1` to `#4`, `proof-projection#1` to `#4`,
  `bootstrap-rotation-from-projection#1`, `orthogonal#1` and `#2`, `reflection#1`,
  `product-from-projection#1`.
- **Areas (count the squares):** `reference-wedge-product#1`,
  `reference-geometric-product#1`, `reference-angle-area-volume#1`,
  `reference-dot-product#1`, `levels-of-abstraction#1`, `bootstrap-product#1`,
  `product-from-projection#2`, `frame-qr-2d#2` to `#5` and `#7` to `#10`,
  `defining-g2#2`.
- **Coordinates and sums:** `reference-scaling-translation#1`, `vector-addition#1` and
  `#2`, `geometry-from-vectors#1` to `#4` (points located by coordinates).

### C. Leave as they are (live)

- `vector-addition#3` and `vectors-as-number-lines#1` to `#3`: they draw their own grid
  or number lines, which are the subject; a second grid underneath would compete.
- `defining-g2#1`: a set diagram, not a coordinate figure.
- The space figures: the floor grid is there already. A unit circle on the floor was not
  judged useful for any of them, with one possible exception, `reference-rotation#2` (a
  turn in a plane in space).

### Prebuilt figures (`book/figures/epix/`)

- **Have the circle, no grid (28):** `boot-project-product`, `boot-rotate`,
  `boot-rotate-from-projection`, `boot-rotate-onesided`, `boot-rotate-sandwich`,
  `boot-nb2` to `boot-nb5`, `rotate-goal`, `rotate1` to `rotate9`, `rotate-ab-goal`,
  `rotate-ab-step1` to `step3`, `nb1` to `nb5`. The disc is drawn in nearly the
  background's gray, so in most of them only the outline shows.
- **Have neither (14):** `add1` to `add3`, `sub1`, `sub2`, `proj1` to `proj3`,
  `boot-product`, `geom-angle`, `geom-line`, `geom-parallelogram`, `geom-segment`,
  `geom-triangle`.
- **Leave:** `graphpaper1` to `5`, `trans1`, `trans2` (the grid is the subject),
  `g2subsets`, the four `proj3d-*` (ruled planes already).

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-29; each item lists every
option that was on the table.

1. **Is the grid on by default?**
   - (a) `scene_around` and `scene_2d` draw it unless told `ruled=False`, and the 4
     plane figures of list C opt out. **Chosen**: 70 of the 74 live plane figures wanted
     it, and a new figure gets it without anyone remembering.
   - (b) Each figure asks for it. Rejected.
2. **Which figures get the unit circle?**
   - (a) List A only. **Chosen.**
   - (b) Every plane figure, the way most prebuilt figures have it. Rejected: in a
     projection or area figure the circle is a curve with no meaning.
3. **Do the prebuilt figures get the grid in the same task?**
   - (a) Yes, all 42 listed, so a prebuilt figure and the live figure of the same idea
     look alike. **Chosen.**
   - (b) Live figures only, prebuilt in a follow-up. Rejected.
4. **A unit circle on the plane of the space figure `reference-rotation#2`?**
   - (a) No. **Chosen**: its tilted ruled plane already carries a lot.
   - (b) Yes, as the one space figure where it might help. Rejected.

Choices made during the work, without a question to the maintainer:

- **The argument is named `ruled`**, not `grid`, because `grid` is the name of the
  function that draws it.
- **A fainter gray for this grid** (`COORDINATE_GRID`) instead of the graph-paper
  figures' `GRID`; see Findings.
- **The grid stops at the scene's box** instead of running to the canvas edge; see
  Findings.
- **A scene with the unit circle widens its box to hold the whole circle**, instead of
  letting the box clip it: a clipped arc is hard to recognise as the unit circle. The
  cost is a smaller drawing.
- **The live circle is an outline**, not the filled disc of the prebuilt figures: on the
  gray background the disc's fill is barely visible, and an outline hides nothing.
