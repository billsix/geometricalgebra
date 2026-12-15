# A notebook that moves, turns and stretches a right triangle

**Status:** in progress (decisions recorded 2026-12-15)

**Priority:** 4

**Difficulty:** 5

**Started:** 2026-12-15 (William Emerison Six <billsix@gmail.com>)

**Related:** `tasks/parallelogram-foundational-narrative.md` (blocked; this notebook can
be its demo, Open question 6).

## BLUF

The maintainer asked for a notebook that opens by saying the book is about relative
number lines and relative graph paper. It then draws a right triangle and applies longer
and longer chains of transformations to it: a translate alone, then a rotate, then a
uniform scale, then a non-uniform scale. After each chain it measures the side lengths,
the angles and the area, and says which ones the chain kept. It ends by showing that a
non-uniform scale (and the other transformations around it) can deform the right
triangle into an isosceles triangle. Done means:

- the notebook and its book page exist;
- the notebook has a figure module;
- `make format`, `make check-notebooks` and `make docs` pass;
- the maintainer has read it.

The maintainer's request, verbatim (2026-12-15): *"I want a notebook, where it discusess
that this book is about relative number lines and relative graph paper. I want you do
draw a right triangle. I want you to do things like show sequences of tranformations to
it, starting with just translate. And then rotate. and then scale. and then non uniform
scale. I want it do discuss distance after transformations, area after transformations,
etc. I want to show that the right triangle can be deformed using non-uniform scale, and
others, to make a isoceles triangle."* They asked that the plan be made after reading
the whole of this book, the whole of Programming3DComputerGraphics, and the high-school
geometry material in impo, so that it reads the way a high-school student learns this.

## Context (read first)

### What this book already has, and what it lacks

Read on 2026-12-15. Part I was read in full; Parts II and III were searched by keyword.

- **The thesis is stated in pieces, never on one page.**
  - `book/docs/one-dimension.rst` ("Two steps, counted on relative number lines") moves
    the number line, and reads `f = T_b ∘ S_m` both ways.
  - `book/docs/vectors-as-number-lines.rst` defines a vector as a relative number line:
    "a point's number depends on the line you read it from"; two number lines make graph
    paper.
  - `book/docs/vector-addition.rst` ("Translate…") says translating slides the whole
    sheet.
  - `book/docs/rotation-graph-paper.rst` says a rotation turns the plane, not the
    vector. It has no companion notebook.
  - `book/docs/relative-graph-paper.rst` reads `T_b ∘ R_θ` right to left, on the
    standard sheet, and left to right, on the relative sheet ("Reading direction is a
    choice of story. The order of the functions is not").
  - The thesis itself is written only in `tasks/reference/book-outline.md` §D and
    `tasks/reference/figure-graph-paper.md`.
  - **This notebook's opening is the first place a reader sees it said in one go.**
- **The measures arrive late.**
  - Distance `|b − a|` is in `book/docs/geometry-from-vectors.rst` (eq-distance).
  - Angle (eq-angle-measure, the cosine from the dot product, the right angle as
    `cos(θ) = 0`), triangle area (eq-triangle-area: half of `|u ∧ v|`) and the
    surveyor's formula are in `book/docs/product-from-projection.rst`, "Angle, area and
    perpendicular". That page's section "What has to wait" in `geometry-from-vectors`
    says so.
  - "A reflection keeps every length": `book/docs/reflection.rst`.
- **Never stated anywhere in the book:**
  - that a translation keeps distance;
  - what a scale does to length, angle or area: `m²`, or `m_1 * m_2`;
  - the word "determinant" on a page (it appears only in `notebooks/displayg2areas.py`);
  - any isosceles prose;
  - the non-uniform scale anywhere in Part I. It appears only in
    `notebooks/reference-scaling-translation.py` ("Scale each axis"),
    `notebooks/displaytransforms.py` and `notebooks/displayg2transforms.py`.
- **The code already has the pieces.**
  - The factories are in `src/gacalc/transforms.py`: `translate(b=)`,
    `uniform_scale(m=)`, `scale_non_uniform(m_1, m_2)` (it prints `S_{m_1,m_2}` and has
    an inverse) and `compose_intermediate_fns(fns, relative_basis=)`, the steps the
    `relative-graph-paper` notebook draws both ways.
  - The rotations are the taught ones: `Vector.rotate(θ)` and
    `standardposition.rotation_from_to(a, b)`.
  - The measures are `magnitude()`, `a.cosine(b)`, `a.area(b)` and `measure.area`.
  - In `src/gacalc/epixscene/paper_scene.py`:
    - `carried_paper(…, shape=…)` draws a shape on the carried sheet;
    - its default `_SHAPE`, `[(0.3, 0.3), (1.6, 0.3), (0.3, 1.1)]`, is already a right
      triangle (the purple one `relative-graph-paper` draws);
    - `ISOSCELES = [(0, 0), (1, 0), (0.5, 1)]` is drawn by
      `src/gacalc/epixscene/figures/_basics.py`;
    - `labelled_triangle` and `carried_circle` are also there. Under a non-uniform scale
      the circle becomes an ellipse.
- **Lean.**
  - Rotations keeping the dot product (lengths and angles) are proved:
    `rotPlane_preserves_dot`, `rotorSandwich_preserves_dot` (`Rotor.lean`) and
    `rotateFromToProj_preserves_dot` (`Bootstrap2D.lean`).
  - The wedge is linear in each argument: `wedge_smul_left` and `wedge_smul_right`
    (`G2.lean`).
  - Not proved: a translation keeps `|b − a|`, a non-uniform scale multiplies a wedge by
    `m_1 * m_2`, and a uniform scale multiplies it by `m²`.

### What Programming3DComputerGraphics already does (github.com/billsix/Programming3DComputerGraphics)

Read in full on 2026-12-15.

- **This is where the notebook's pictures come from.**
  - `src/programming3dcomputergraphics/notebooksrc/plot2d.py` already says "Draw two
    relative number lines, making a relative graph paper".
  - It draws a 3-4-5 right triangle with corners (0, 0), (3, 0), (3, 4) (and a second
    one), using `util/nbplotutils.py` `draw_right_triangle`.
  - It turns that triangle by 53.13°, which is `atan(4/3)`.
  - It draws an isosceles triangle under every intermediate step of a composition, read
    bottom up and top down (`compose_intermediate_fns`, `relative_basis=` both ways).
- **The order it teaches:**
  - translate (`ch04.rst`, `ch05.rst`);
  - `m * x + b` as `T_b ∘ S_m` (`mathhomework1.rst`);
  - uniform scale, then non-uniform scale (×2 wide, ×3 tall), in `ch06.rst` "Scaling";
  - rotate (`ch07.rst`);
  - rotation about a point: wrong (`ch07.rst`), sloppy (`ch08.rst`), then right
    (`ch09.rst`, "Reading transformations top-down / bottom-up");
  - inverses (`ch10.rst`).
  - That is the order the maintainer asked for, except that rotate comes before scale
    here.
- **It never says what a transformation keeps.**
  - The glossary says a rotation leaves "size and shape unchanged" and a uniform scale
    keeps the shape.
  - Its one picture of distortion is `ch03.rst`'s stretched paddles ("Yuck") when the
    window is resized.
  - There is no area, no determinant and no deformation of one triangle into another.
  - So the measures are this notebook's own material, and the pictures and the two
    readings echo the sister book.
- **Its moves worth reusing:**
  - **Three frames per step instead of an animation:** the shape on its own sheet, that
    sheet laid on the world sheet, then the world sheet reset (`ch06.rst`).
  - **A table of corner coordinates per step.**
  - **The wrong order first:** rotate then translate against translate then rotate.
  - **The formula as the figure's caption.**

### How a high-school student meets this

Read on 2026-12-15 from:

- impo's geometry study guide and literacy test (github.com/billsix/impo
  `study/cliffnotes/geometry.toml`, `study/bank/geometry.toml`; Common Core high-school
  geometry);
- `tasks/sources/pearson-geo.toml` and `tasks/sources/im-geo.toml`;
- `tasks/reference/high-school-geometry-objects.md`.

What the sources teach:

- **Rigid motions keep lengths and angles.**
  - The study guide's "Transformations and Congruence (G-CO.1-8)" gives the coordinate
    rules: `(x, y) ↦ (x + a, y + b)` and the 90° turn `(−y, x)`.
  - Its worked example applies two steps in order ("rotate 180° then translate").
  - Congruent figures are ones a chain of rigid motions maps onto each other.
- **A dilation multiplies lengths by `k`, keeps angles, makes a similar figure, and
  multiplies area by `k²`.**
  - The study guide's dilation example ("similar, not congruent") and its Similarity
    chapter.
  - Bank question `ge-tr-4` is nearly this notebook: the right triangle (0, 0), (4, 0),
    (0, 3) is dilated by 2, so the area goes from 6 to 24. One wrong choice is 12 (`k`
    times instead of `k²`). It is then reflected, and the area does not change.
- **Equal sides are proved with the distance formula.** Bank `ge-co-b` (a rhombus from
  four lengths) and the "Coordinate Geometry (G-GPE.4-7)" chapter.
  - Isosceles base angles are equal: "Lines, Angles and Triangles", bank `ge-ang-3`.
  - The 45-45-90 triangle is the isosceles right triangle: Pearson
    `right-triangles/special`, IM 4.2 "Half a Square".
- **No source has a non-uniform stretch.**
  - Common Core G-CO.2 contrasts transformations that keep distance and angle with ones
    that do not, such as a horizontal stretch. This is the reader's own knowledge of the
    standard, not read in any source.
  - The study guide and the bank cite G-CO.2 but have no stretch question.
  - So the stretch is the notebook's one step past high school, and the step a student
    will mistake most.
- **Mistakes to expect, each to be answered in a cell:**
  - Area scales by `k`, not `k²`.
  - "Stretching keeps angles". The isosceles demo invites this, because a stretch along
    the legs keeps the right angle. Show the acute angles changing, and show a tilted
    stretch losing the right angle.
  - Calling a stretch a dilation or a similarity.
  - The order of composed steps, which the book reads right to left.
  - Scaling and rotating about the origin even after the triangle has been translated
    away from it.
  - The vertex names: use A, A′, A″ for successive images, as bank `ge-tr-3` does.
  - Checking two equal sides but forgetting to check the triangle is still right (the
    converse of Pythagoras).

### Conventions this must follow

- **Notebook rules:**
  - `tasks/reference/book-notebook-teaching-style.md` (its checklist, and "Symbolic
    notebooks");
  - `tasks/reference/demo-and-book-notebooks.md` (figure modules, imports, gates);
  - `tasks/reference/book-outline.md` "Structural conventions".
- **Notation:** `tasks/reference/function-notation.md` (`S_m`, `T_b`, `R_θ`, input `x`,
  `∘` read right to left), and CLAUDE.md "Math notation for readers" (an explicit `*`,
  parentheses for application, every angle named).
- **Teaching order:** `tasks/reference/teaching-order-and-dependencies.md`. Every
  construction uses only earlier pages, which is what decides where this page goes (Open
  question 1).
- **Figures:**
  - `tasks/reference/figure-graph-paper.md` (both sheets; the right-angle square on
    every right angle, from `frame_scene.right_angle`);
  - `tasks/reference/book-and-docs-pipeline.md` "Figure conventions".
- **Citing the sources:** `tasks/reference/high-school-geometry-objects.md`, and the
  `covers: <key>/<entry id>` comment above the passage that covers each entry. Rules:
  the external-source-outlines.md reference doc of
  github.com/billsix/runClaudeInContainer.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-15)

The maintainer answered the eight questions; each answer is quoted, then what it means.

1. **Placement — "it should go near the beginning of the book, set as an intro so that
   the students can get motivation for what they will learn, with no explanations of
   how, and be written as such."** The notebook is a page of Part I right after `hook`
   (itself the placeholder "Preview" page), before `canonical-form` and `notation`. It
   shows results and pictures and says what later pages will explain; it derives
   nothing. Every code cell is tagged `remove-input`, so the book page shows prose,
   figures and tables, and the notebook still holds the code for a reader who runs it.
   Because it explains nothing, it may show results taught later (the rotation from one
   direction to another, area): `tasks/reference/teaching-order-and-dependencies.md`
   gets that exception. It adds no node to `book/docs/proof-dependencies.dot`.
2. **Not a companion ("no, per the answer to 1").** Numbers throughout, no symbolic
   checks, no `show_difference`. It has no `.rst` page: the notebook is the page.
3. **`S_{m_1, m_2}(x)` — "yes".** A row in `tasks/reference/function-notation.md` and a
   line on `book/docs/notation.rst`. The preview's prose uses plain words (slide, turn,
   stretch) and shows the functions only in figure captions, since it comes before
   `notation`.
4. **A shear — "yes".** A notebook-local function, `x ↦ x + k * x_2 * e_1`, that slides
   the top corner parallel to the base until it sits over the base's midpoint: an
   isosceles triangle with the same area.
5. **No "determinant" — "no, volume change. We will introduce "determinant" later, which
   I don't like the word of, as thinking about it as a verb and a function makes more
   sense to the new reader, not "if the determinant is 0 we can determine linear
   dependence"".** The factor an area is multiplied by is called the **volume change**
   (in the plane, volume is area). The word "determinant" does not appear. The book's
   later introduction of it treats it as a function that measures volume change, not as
   a test; recorded in `tasks/reference/book-outline.md`.
6. **The parallelogram — "yes, absolutely! the parallelogram is the relative graph
   paper! By showing graph paper embedded in graph paper, it should be very clear why
   the parallelogram is so important!"** Every figure draws the standard sheet and, on
   it, the triangle's own sheet, ruled in steps of its two legs, so each cell of that
   sheet is the parallelogram the legs make and the triangle is half a cell. After each
   step the cell is still a parallelogram, and its area changes by the volume change.
   This is the demo half of `tasks/parallelogram-foundational-narrative.md`.
7. **Lean twins — "sure".** The non-uniform scale multiplies a wedge by `m_1 * m_2`, the
   uniform case by `m * m`, and a translation keeps a side vector; each with a Python
   twin test.
8. **Plot values — "sure".** Legs 4 and 3 on the axes, right angle at the origin (impo's
   bank question `ge-tr-4`); the prose names the 3-4-5 triangle of
   Programming3DComputerGraphics.

## Plan

Notebook `notebooks/preview-moving-a-triangle.py`, title "Preview: Sliding, Turning and
Stretching a Triangle"; figures in
`src/gacalc/epixscene/figures/preview_moving_a_triangle.py`.

- [ ] Opening: the book is about relative number lines and relative graph paper; the
  parallelogram is a cell of relative graph paper; this page shows, later pages explain.
- [ ] The triangle `A = 0`, `B = 4 * e_1`, `C = 3 * e_2` on its own sheet, with a table
  of side lengths, angles, area and the parallelogram's area.
- [ ] Slide; turn then slide (both readings, the order matters); stretch evenly; stretch
  each axis (the circle becomes an ellipse; a tilted stretch loses the right angle); the
  triangle becomes isosceles (stretch along its legs, also from a tilted position, and
  the shear). A table after each step.
- [ ] Closing table: what each step keeps, with its volume change; where the book
  explains each.
- [ ] Figure module; `book/docs/index.rst`; `notebooks/README.md`; `covers:` tags.
- [ ] `S_{m_1, m_2}` in `function-notation.md` and `notation.rst`; the teaching-order
  exception; the volume-change wording in `book-outline.md`.
- [ ] Lean `proofs/GacalcProofs/VolumeChange2D.lean` and `tests/test_volume_change.py`.
- [ ] Gates: `make format`, `make check-notebooks`, `make test`, `make lean`,
  `make docs`, `make ci-local`.
