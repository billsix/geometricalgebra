# A preview notebook that slides, turns and stretches a right triangle

**Done:** 2026-12-15 (William Emerison Six <billsix@gmail.com>; agent-built on branch
`right-triangle-transformations-notebook`)

**Related:** `tasks/parallelogram-foundational-narrative.md`, whose notebook half this
is; its book-prose half stays open there.

## What was asked

The maintainer, verbatim (2026-12-15): *"I want a notebook, where it discusess that this
book is about relative number lines and relative graph paper. I want you do draw a right
triangle. I want you to do things like show sequences of tranformations to it, starting
with just translate. And then rotate. and then scale. and then non uniform scale. I want
it do discuss distance after transformations, area after transformations, etc. I want to
show that the right triangle can be deformed using non-uniform scale, and others, to
make a isoceles triangle."* The plan was to come from reading the whole of this book,
the whole of Programming3DComputerGraphics, and the high-school geometry material in
impo.

## What the reading found (2026-12-15)

- **This book.**
  - The thesis was spread across five pages, from `one-dimension` to
    `relative-graph-paper`. It was written in one place only in the reference docs
    `book-outline.md` §D and `figure-graph-paper.md`.
  - No page said what a scale does to length, angle or area.
  - Part I never introduced the non-uniform scale.
  - There was no isosceles prose.
  - Angle and area arrive only in `product-from-projection`.
- **Programming3DComputerGraphics (github.com/billsix/Programming3DComputerGraphics).**
  - Its `src/programming3dcomputergraphics/notebooksrc/plot2d.py` already draws relative
    graph paper, a 3-4-5 right triangle and an isosceles triangle, step by step and read
    both ways.
  - It measures nothing: there is no area, no determinant and no deformation of one
    triangle into another.
  - It teaches in this order: translate, `m * x + b`, uniform then non-uniform scale,
    rotate, rotation about a point, inverses.
  - Possible bug, not confirmed and not changed: in `book/docs/ch06.rst`, the table
    "Modelspace of Paddle 1 Superimposed on Worldspace after the translation" adds
    (9,3), but its results imply (−9,2).
- **High school** (github.com/billsix/impo `study/cliffnotes/geometry.toml` and
  `study/bank/geometry.toml`; `tasks/sources/pearson-geo.toml`,
  `tasks/sources/im-geo.toml`).
  - Rigid motions keep lengths and angles. A dilation by `k` keeps angles, makes a
    similar figure, and multiplies area by `k²`.
  - Bank question `ge-tr-4` is nearly this page: the right triangle (0, 0), (4, 0), (0,
    3\) is dilated by 2, so the area goes from 6 to 24, not 12.
  - Equal sides are proved with the distance formula.
  - No source has a non-uniform stretch. It is the page's one step past high school.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-15)

1. **An intro near the start of the book, "so that the students can get motivation for
   what they will learn, with no explanations of how, and be written as such."**
   - The notebook is a Part I page by itself, right after `hook`.
   - Every code cell is `remove-input`.
   - It may show results taught later and adds no node to the dependency graph.
2. **Not a companion.** It uses numbers throughout and makes no symbolic checks.
3. **`S_{m_1, m_2}(x)`** is the notation for the non-uniform scale, with
   `S_m = S_{m, m}`.
4. **A shear** is one of the ways to make the triangle isosceles, written as a function
   inside the notebook: `H_k(x) = x + k * x_2 * e_1`.
5. **"Volume change", not "determinant":** *"We will introduce "determinant" later,
   which I don't like the word of, as thinking about it as a verb and a function makes
   more sense to the new reader, not "if the determinant is 0 we can determine linear
   dependence"."*
6. **The parallelogram is the cell of relative graph paper:** *"the parallelogram is the
   relative graph paper! By showing graph paper embedded in graph paper, it should be
   very clear why the parallelogram is so important!"* Every figure draws the triangle's
   own sheet, ruled by its legs, with one cell shaded.
7. **Lean twins**, each with a Python twin test.
8. **Plot values:** legs 4 and 3 on the axes. The prose names the sister book's 3-4-5
   triangle.

## What was built

- **`notebooks/preview-moving-a-triangle.py`**, "Preview: Sliding, Turning and
  Stretching a Triangle". It is listed in `book/docs/index.rst` (Part I, after `hook`)
  and `notebooks/README.md`.
  - **Opening:** relative number lines and relative graph paper; the parallelogram is a
    cell of it; the page shows and does not explain.
  - **The steps:**
    - the triangle on its own sheet;
    - a slide;
    - turn then slide, with the two stories (`compose_intermediate_fns`, both readings)
      and the swapped order;
    - an even stretch by 2, where the area goes from 6 to 24 and the "volume change" is
      named;
    - a stretch of one axis, `S_{2, 1}`: the circle becomes an ellipse, and a tilted
      triangle loses its right angle;
    - the isosceles right triangle by `S_{3/4, 1}`, also from a turned position by
      squeezing on the triangle's own sheet, `R ∘ S ∘ R⁻¹`;
    - the shear `H_{2/3}`: an isosceles triangle with the area kept.
  - After each step, a table gives the side lengths, the angles (exact when whole), the
    area, the parallelogram's area and the volume change.
  - The closing table says what each step kept, and points to the pages that explain
    each step.
  - `covers:` tags for ten outline entries: `pearson-geo` `transformations/congruence`,
    `…/dilations`, `…/similarity`, `area/similar-figures`,
    `congruent-triangles/isosceles-equilateral` and `right-triangles/special`; `im-geo`
    `constructions/rigid-transformations`, `similarity/measuring-dilations`,
    `solids/scaling-area` and `coordinate/types-transformations`.
- **`src/gacalc/epixscene/figures/preview_moving_a_triangle.py`**, `triangle_sheet`.
  - It draws the standard sheet, then the triangle's sheet carried by a function, with
    the cell shaded, an optional circle, and the corners labelled with primes.
  - A corner gets the right-angle square only while its angle is still right.
- **Lean `proofs/GacalcProofs/VolumeChange2D.lean`:**
  - `slide_keeps_side`;
  - `wedge_scaleNonUniform`, with its own `scaleNonUniform`;
  - `wedge_smul_smul`.
  - The Python twins are in `tests/test_volume_change.py`.
- **Notation:**
  - an `S_{m_1, m_2}` paragraph on `book/docs/notation.rst`;
  - `S_{m_1, m_2}` and `H_k` rows in `tasks/reference/function-notation.md`.
- **Reference docs:**
  - `book-outline.md`: the preview, the parallelogram and the volume-change wording;
  - `teaching-order-and-dependencies.md`: rule 6, a preview may show anything;
  - `demo-and-book-notebooks.md`: the preview kind;
  - `figure-graph-paper.md`;
  - `high-school-geometry-objects.md`;
  - `lean-ga-proof-architecture.md`;
  - `proofs/README.md`;
  - `CLAUDE.md`: the notebook kinds are now four.

## Verification

- The tables were read at every step: 4, 5, 3, a 90° angle and an area of 6; doubled,
  24; widened, √73 and an area of 12; squeezed, 3, 3√2, 3 with 45° angles; sheared, 4,
  √13, √13 with the area still 6.
- The figures were rendered and looked at.
- Gates, in the `localhost/gacalc` image:
  - `entrypoint/format.sh` passes;
  - `tools/check_annotations.py` reports no row for the new files;
  - `basedpyright notebooks/`: 0 errors;
  - `pytest -m "not slow"`: 1479 passed;
  - `proofs/check.sh`: the build and the axioms gate pass, 1148 declarations;
  - the book build (`entrypoint/docs.sh`) executes the page.
- A deliberately wrong volume change (`m_1 + m_2`) compares unequal.
- `/source-coverage` lists all ten tagged entries as covered by the notebook.

## Left open

- The parallelogram thesis as book prose:
  `tasks/parallelogram-foundational-narrative.md`.
- `book/docs/hook.rst`, the page before this one, is still a placeholder.
