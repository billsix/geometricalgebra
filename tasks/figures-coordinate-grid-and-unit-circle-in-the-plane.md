# Plane figures: draw the coordinate grid, and the unit circle where length is compared with 1

**Status:** decided, ready to implement — needs go-ahead to start
**Priority:** 4
**Difficulty:** 4
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)
**Related:** `tasks/archive/2026/11/29/figures-show-the-coordinate-plane-grid-in-space.md` (the floor grid in
space figures, done), `tasks/reference/book-and-docs-pipeline.md` ("Figure conventions")

## BLUF

The maintainer asked (2026-11-29) for the figure in `notebooks/reference-inverse.py` to show a coordinate
grid and the unit circle, and for a survey of every other figure that would gain from the same. The survey
is below: none of the 74 plane figures drawn live in notebooks has either, 32 of them are about a length
compared with 1 or about a turn, and the prebuilt figures split into ones with the circle and no grid and
ones with neither. Done = the listed figures draw the grid (and the circle where listed), the rule is in
"Figure conventions", and `make format`, `make check-notebooks`, `make test`, `make docs` pass with no
label made unreadable.

## Context

- Why the inverse figure wants both: at the plot values `a = (1.5, 0.75)`, `|a|` is about 1.68 and
  `|a^-1|` about 0.60. The unit circle falls between the two arrowheads, which is the sentence under the
  figure ("a vector longer than 1 has an inverse shorter than 1") drawn. The grid lets the reader read the
  coordinates off the picture.
- Live plane figures are drawn with `scene_around` (`src/gacalc/epixscene/bootstrap_live.py`, fits the box
  to the points) or `scene_2d` (`src/gacalc/epixscene/frame_scene.py`, explicit box). Both draw two gray
  axes and the basis vectors and nothing else.
- Prebuilt figures (`book/figures/epix/*.py`) use `scene2d.unit_circle_scene`, which draws the unit circle
  as a light filled disc with a gray outline when `disc=True`. `scene2d.grid(lower_left, upper_right)`
  draws whole-step lines and skips the two that fall on the axes; only the graph-paper and translation
  figures call it.
- In space, `frame_scene.coordinate_grid()` already rules the floor (previous task).
- `tools/check_epix_keywords.py` reports nested helper functions in the epixscene modules as unknown
  callees and fails `make format`: write the new drawing code without nested functions.
- To look at every figure at once, build the book (`make docs`), then montage the images each
  `output/gacalc/html/notebooks/*.html` page references (`_images/<64 hex>.png`, in page order) and
  `output/gacalc/html/_static/epix/*.png` into contact sheets with ImageMagick `montage -label`. That is
  how this survey was made.

## Survey (2026-11-29, from the built images)

Names are `<notebook>#<n>`, the n-th figure on that notebook's page.

### A. Grid and unit circle (32 live figures)

A length is compared with 1, unit vectors are drawn, or a vector is turned.

- **Inverse and reciprocal (length against 1):** `reference-inverse#1` (the request),
  `bootstrap-projection-from-product#1` (draws `a^-1`), `frame-qr-2d#11` (`w_2 / |w_2|^2`),
  `reference-reciprocal-frame#1`, `proof-reciprocal-frame#1`, `proof-reciprocal-frame#2`.
- **Unit vectors drawn:** `rotation-from-vectors#1` (`a-hat`, `b-hat`), `rotation-from-vectors#2`,
  `bootstrap-rotation-from-product#1` and `#2` (`a-hat * b-hat`), `frame-qr-2d#1` and `#6` (`u_1`, `u_2`).
- **Magnitude:** `reference-magnitude#1`.
- **Turns (length kept):** `reference-rotation#1`, `bootstrap-rotation#1` and `#2`,
  `bootstrap-rotation-from-projection#2`, `geometric-product#1`, `rotate#1`,
  `proof-rotate-from-a-to-b#1` to `#5`, `reference-dual#1`, `dual#1`, `bootstrap-product#2`
  (the quarter turn), `reference-dot-product#2` (`v . B`, a quarter turn and a scale),
  `reflection#2` to `#4`, `reference-reflection#1` (a reflection keeps length too).

The prebuilt counterparts of most of these (`rotate*`, `rotate-ab-*`, `boot-rotate*`) already draw the
circle, so the live figures currently look different from the prebuilt figure of the same idea.

### B. Grid only (38 live figures)

Coordinates, areas and projections: the grid lets the reader count squares; the circle would add a curve
unrelated to the point.

- **Projection and rejection:** `projection#1`, `reference-projection-rejection#1`,
  `bootstrap-projection#1` to `#4`, `proof-projection#1` to `#4`, `bootstrap-rotation-from-projection#1`,
  `orthogonal#1` and `#2`, `reflection#1`, `product-from-projection#1`.
- **Areas (count the squares):** `reference-wedge-product#1`, `reference-geometric-product#1`,
  `reference-angle-area-volume#1`, `reference-dot-product#1`, `levels-of-abstraction#1`,
  `bootstrap-product#1`, `product-from-projection#2`, `frame-qr-2d#2` to `#5` and `#7` to `#10`,
  `defining-g2#2`.
- **Coordinates and sums:** `reference-scaling-translation#1`, `vector-addition#1` and `#2`,
  `geometry-from-vectors#1` to `#4` (points located by coordinates).

### C. Leave as they are (live)

- `vector-addition#3` and `vectors-as-number-lines#1` to `#3`: they draw their own grid or number lines,
  which are the subject; a second grid underneath would compete.
- `defining-g2#1`: a set diagram, not a coordinate figure.
- The space figures: the floor grid is there already. A unit circle on the floor was not judged useful
  for any of them, with one possible exception, `reference-rotation#2` (a turn in a plane in space).

### Prebuilt figures (`book/figures/epix/`)

- **Have the circle, no grid (28):** `boot-project-product`, `boot-rotate`, `boot-rotate-from-projection`,
  `boot-rotate-onesided`, `boot-rotate-sandwich`, `boot-sp2` to `boot-sp5`, `rotate-goal`, `rotate1` to
  `rotate9`, `rotate-ab-goal`, `rotate-ab-step1` to `step3`, `sp1` to `sp5`. The disc is drawn in nearly
  the background's gray, so in most of them only the outline shows.
- **Have neither (14):** `add1` to `add3`, `sub1`, `sub2`, `proj1` to `proj3`, `boot-product`,
  `geom-angle`, `geom-line`, `geom-parallelogram`, `geom-segment`, `geom-triangle`.
- **Leave:** `graphpaper1` to `5`, `trans1`, `trans2` (the grid is the subject), `g2subsets`, the four
  `proj3d-*` (ruled planes already).

## Plan

1. `scene_around` and `scene_2d` gain the grid (whole steps across the box, the gray of `scene2d.GRID`,
   drawn first so it is under everything) and a `unit_circle` argument that draws the circle as an
   outline. The grid is on by default (decision 1).
2. Apply list A and list B; build; look at every changed figure on a contact sheet; move or drop any
   label the grid or circle makes hard to read, and log each one here.
3. Prebuilt figures: the grid for all 42 listed (decision 3).
4. Add the rule to "Figure conventions" in `tasks/reference/book-and-docs-pipeline.md`, a pointer in
   `CLAUDE.md` if the rule needs one, and a `CHANGELOG.md` `[Unreleased]` entry for the new arguments.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-11-29)

1. **The grid is on by default.** `scene_around` and `scene_2d` draw it unless told `grid=False`; the 4 plane
   figures of list C opt out. A new figure then gets the grid without anyone remembering.
2. **The unit circle goes on list A only**, not on every plane figure: in a projection or area figure it would
   be a curve with no meaning.
3. **The prebuilt figures get the grid in this task**, all 42 listed, so a prebuilt figure and the live figure
   of the same idea look alike.
4. **No unit circle in the space figure `reference-rotation#2`**: its tilted ruled plane already carries a lot.
