# A notebook that moves, turns and stretches a right triangle

**Status:** proposed — needs go-ahead (the Open questions below block it)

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

## Plan (draft; the Open questions may change it)

Working name: `book/docs/transforming-a-triangle.rst` and
`notebooks/transforming-a-triangle.py` (title: "Moving, Turning and Stretching a
Triangle"). Figures go in `src/gacalc/epixscene/figures/transforming_a_triangle.py`.

The notebook would be a companion: symbolic throughout, numbers only in the plot-values
cell and the figures (Open question 2).

The triangle has its right angle at the origin, `A = 0`, `B = p * e_1` and
`C = q * e_2`, with the symbols `p, q > 0`. The plot values are `p = 4`, `q = 3`, the
impo bank's triangle; its area is 6 and its hypotenuse 5.

01. **Opening: the book is about relative number lines and relative graph paper.**
    - Recall, in a few sentences with links, the one-dimension relative number line, the
      vector as a relative number line, the sheet `vector-addition` slides and the two
      readings of `relative-graph-paper`.
    - Then say what this notebook adds: on a moving sheet, what stays the same?
02. **The triangle and its measures.**
    - Draw it with the right-angle square.
    - Compute three side lengths with the distance formula (`(b − a).magnitude()`), and
      check the right angle (the cosine at `A` is 0).
    - Compute the area twice: ½ · base · height, as a student knows it, and `½ |u ∧ v|`
      (eq-triangle-area). Show the two agree with `show_difference`.
    - Close with a small table: sides, the angles' cosines, the area. Every later
      section ends with the same table, so a student compares rows.
03. **Translate only, `T_b`.**
    - Draw it on both readings (`compose_intermediate_fns`), with the image named A′.
    - Each side `(B + b) − (A + b)` is the same vector, so every length, angle and the
      area are unchanged. Prove it symbolically with `show_difference` on one side; one
      cell is the proof for every `b`.
    - Prediction prompt first: "Did anything change?"
04. **Rotate, then translate: `T_b ∘ R_θ`.**
    - Both readings, as `relative-graph-paper` does.
    - Lengths, the right angle and the area are kept. Name the result: a rigid motion
      makes a congruent triangle.
    - The rotation keeping length was already shown on `rotate`; state it in a sentence,
      not a repeat check (teaching-style item 14). The area check is new: show it.
    - Show the order matters (`R_θ ∘ T_b` against `T_b ∘ R_θ`): the triangle ends in a
      different place, and has the same measures.
05. **Add a uniform scale: `T_b ∘ R_θ ∘ S_m`.**
    - Every length is multiplied by `|m|`, every angle is kept, and the area is
      multiplied by `m²`. Show the `m²` symbolically, with the `k` mistake named. Echo
      `ge-tr-4`: at the plot values, `m = 2` turns area 6 into 24, not 12.
    - Name it: a similar triangle, not a congruent one.
    - A negative `m` flips through the origin (as `one-dimension` says). A one-line
      aside: the area is still positive.
    - Note that scaling after a translate also moves the triangle (scaling is about the
      origin), and draw it.
06. **Swap in a non-uniform scale: `T_b ∘ R_θ ∘ S_{m_1, m_2}`.**
    - Define `S_{m_1, m_2}(x) = m_1 * x_1 * e_1 + m_2 * x_2 * e_2` (Open question 3).
    - Before the chain, the unit circle becomes an ellipse (`carried_circle`).
    - Lengths change by different factors, so the triangle is neither congruent nor
      similar, and the area is multiplied by `m_1 * m_2`. Show it symbolically. The
      uniform case is `m_1 = m_2 = m`, which gives back `m²`.
    - The acute angles change. Show the cosines before and after.
    - The right angle at `A` survives only because the legs lie on the axes. A
      prediction prompt, then a tilted triangle (rotate first, then stretch: `S ∘ R_θ`)
      that loses its right angle. Drop the right-angle square in that figure; its
      absence is the point.
07. **The right triangle becomes isosceles.**
    - With the legs on the axes, `S_{q/p, 1}` makes both legs `q`. Check it three ways a
      student would:
      - two equal sides, by the distance formula;
      - equal base angles, by their cosines;
      - still a right triangle, by Pythagoras' converse.
    - Name it: the 45-45-90 triangle.
    - Then a right triangle in any position, legs not on the axes. Turn it so a leg lies
      on the `e_1` axis (`rotation_from_to`), stretch, and turn back:
      `R⁻¹ ∘ S_{q/p, 1} ∘ R`.
    - Read left to right, this is the relative-graph-paper idea itself: the stretch is
      done on the triangle's own sheet, the one its legs rule. Draw that sheet in brown.
    - If Open question 4 says yes, a shear does the same job with the area kept.
08. **What each step kept: a closing table.**
    - Rows: translate, rotate, uniform scale, non-uniform scale (and shear if added).
    - Columns: lengths, angles, area factor.
    - One optional, labelled paragraph says that "area factor" is the name of a
      determinant, and points to `notebooks/displayg2areas.py` (Open question 5).
09. **The book page, `transforming-a-triangle.rst`.**
    - It states each result with its LaTeX derivation, so the PDF reads alone. Each
      derivation is short: the side vectors, and the wedge's linearity.
    - It goes into `book/docs/index.rst` where Open question 1 places it, and into
      `notebooks/README.md`.
    - It carries the `covers:` comments for:
      - `pearson-geo/transformations/dilations`, `…/congruence`, `…/similarity`;
      - `pearson-geo/congruent-triangles/isosceles-equilateral`,
        `pearson-geo/right-triangles/special`, `pearson-geo/area/similar-figures`;
      - `im-geo/constructions/rigid-transformations`,
        `im-geo/coordinate/types-transformations`,
        `im-geo/similarity/measuring-dilations`, `im-geo/solids/scaling-area`.
    - Before tagging, confirm each id in the `.toml` files, and run `/source-coverage`
      afterwards.
10. **Notation and graph.**
    - Add the `S_{m_1, m_2}` row to `tasks/reference/function-notation.md`'s table, and
      to `book/docs/notation.rst` if Open question 3 says so.
    - Add any new construction to `book/docs/proof-dependencies.dot`.
11. **Lean twins (Open question 7).** Possible theorems:
    - a translation keeps `b − a`;
    - `wedge (S u) (S v) = m_1 * m_2 * wedge u v` for the non-uniform scale on `G2`;
    - the uniform case.
    - They would be in the house style of CLAUDE.md "Coordinates only when needed", each
      `twin:`-tagged with its notebook cell.
12. **Gates:**
    - `make format`, `make check-notebooks`, `make docs`. The last runs the notebook in
      myst-nb and checks for math running past the margin.
    - `PYTHONPATH=src python tools/run_notebook_cells.py` on the notebook, for reading
      the check cells.
    - `make lean` if there are twins.
    - `make ci-local` before asking to merge.

## Open questions

1. **Where does the page go?**
   - It needs angle and area, which arrive in `product-from-projection` ("Angle, area
     and perpendicular"). So the earliest it can sit without forward references is after
     that page.
   - Recommended: right after `reflection`, so the closing table can add a reflection
     row (keeps lengths and area, flips the order of the corners) using taught material.
   - The other choice is right after `relative-graph-paper`, where the thesis lives. The
     area would then be ½ · base · height only for the axis-aligned triangle, and
     forward links would stand in for the rest.
2. **Companion or exploration?**
   - Recommended: a companion with its own page, symbolic throughout, so every
     kept-or-changed claim is a proof for every triangle.
   - An exploration (Part IV, numbers first, no page) is lighter, but its checks would
     be examples only.
3. **How is the non-uniform scale written?**
   - Recommended: `S_{m_1, m_2}(x)`, matching what gacalc already prints, with
     `S_m = S_{m, m}`.
   - It needs a row in `function-notation.md`. Should it also get a line on `notation`?
4. **Should a shear be added as one of the "others" that make the triangle isosceles?**
   - Slide `C` parallel to the base until it sits over the base's midpoint: the triangle
     becomes isosceles and the area is kept. That is base × height, and the
     parallelogram idea of `tasks/parallelogram-foundational-narrative.md`.
   - gacalc has no shear factory. It would be a notebook-local function, or a
     `Frame((1 * e_1, k * e_1 + 1 * e_2))` map, but frames come in Part II.
   - Recommended: yes, as a notebook-local function, with a one-line note that frames
     come later.
5. **Should the word "determinant" appear?**
   - Recommended: say "area factor" in the lesson, and give the word once in an
     optional, labelled paragraph.
6. **Should this notebook carry the parallelogram thesis?** That task's Open question 1
   asks whether the thesis is book prose, a notebook, or both.
   - The triangle is half the parallelogram of its two legs, and each linear step maps
     that parallelogram to another one with the same area factor. So this notebook can
     be the parallelogram task's demo: one section, drawing the parallelogram behind the
     triangle at each step.
   - Recommended: yes. The parallelogram task then keeps only the prose half.
7. **Should the three-forms rule apply, with Lean twins for the translate, uniform-scale
   and non-uniform-scale area results (Plan step 11)?**
   - Recommended: yes for the non-uniform-scale wedge theorem, the page's main result.
     The uniform case follows from it.
   - The translate one is one line, `(b + t) − (a + t) = b − a`, and earns a theorem
     only if you want the set complete.
8. **Should the plot values be the impo bank's triangle (legs 4 and 3, area 6) or the
   sister book's 3-4-5 at (0, 0), (3, 0), (3, 4)?**
   - Recommended: legs 4 and 3 with the right angle at the origin, so the legs lie on
     the axes, which step 7 needs. Name the 3-4-5 link in the prose.
