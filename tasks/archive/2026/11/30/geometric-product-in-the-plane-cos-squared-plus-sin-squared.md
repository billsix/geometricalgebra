# Show the geometric product in the plane through cos^2 + sin^2 = 1

**Done:** 2026-11-30, asked for the same day by William Emerison Six <billsix@gmail.com>

## What was asked

The maintainer wanted the geometric product of two vectors in the plane shown so that
its main point is a formula the student knows from high school, `cos^2 + sin^2 = 1`: the
product `a * b` has a dot part of size `|a| |b| cos(theta)` and a wedge part of size
`|a| |b| sin(theta)`, and together they account for exactly `|a| |b|`. Done meant that
`notebooks/reference-geometric-product.py` showed the identity in symbols with gacalc, a
figure made the two parts and the whole visible, the dot-product and wedge-product
reference pages carried the matching figure (decision 4), and `make format`,
`make check-notebooks` and `make docs` passed.

## Background

- The mathematics. `a * b = a . b + a ^ b`, with `a . b = |a| |b| cos(theta)` and
  `|a ^ b| = |a| |b| sin(theta)`. The magnitude of the versor is
  `|a * b|^2 = (a . b)^2 + |a ^ b|^2 = |a|^2 |b|^2 (cos^2 + sin^2) = |a|^2 |b|^2`, so
  `|a * b| = |a| |b|`. The squares matter: the two parts are the legs of a right
  triangle whose hypotenuse is `|a| |b|`; they do not add up to it directly.
- Where the product is shown today: `notebooks/reference-geometric-product.py` (plane
  section, "Two vectors", one figure with the projection, the dashed height, the
  parallelogram and the turn mark); the book page `book/docs/geometric-product.rst` with
  its companion `notebooks/geometric-product.py`; and the Part III derivation
  `notebooks/bootstrap-product.py`. The magnitude of a versor is on
  `notebooks/reference-magnitude.py` ("A versor").
- The Lean side: the dot and wedge angle formulas in any dimension are an open task,
  `tasks/archive/2026/12/19/lean-prove-dot-and-wedge-angle-formulas-any-dimension.md`;
  the plane split is `mul_eq_proj_dot_add_reject_wedge` in
  `proofs/GacalcProofs/NaturalBasis.lean`.
- Figure helpers and rules: `src/gacalc/epixscene/frame_scene.py`, and "Figure
  conventions" in `tasks/reference/book-and-docs-pipeline.md` (right angles marked, the
  angle with its turn arrow, the grid by default, the unit circle where length is
  compared with 1).
- Teaching style for book pages: `tasks/reference/book-notebook-teaching-style.md`;
  reference pages: `tasks/reference/demo-and-book-notebooks.md`.

## What was done

- **A shared helper.** `frame_scene.product_triangle(first, second, dot_leg, wedge_leg)`
  draws the triangle of `b` over `a` scaled by `|a|`: the green leg `|a||b|cos(theta)`,
  the blue leg `|a||b|sin(theta)`, the purple hypotenuse `|a||b|`, both vectors, the
  angle and the right angle. Three pages draw the same picture, so it is one function;
  `product_triangle_corners` gives the two far corners for sizing a scene. The labelled
  triangle is the scaled one because only that triangle has sides of those lengths.
- **`notebooks/reference-geometric-product.py`**, new subsection "The size of the
  product": the squared formula, the sum of the two squared parts in coordinates, its
  difference from `|a|^2 |b|^2`, and the triangle with both legs coloured.
- **`notebooks/reference-dot-product.py`** and
  **`notebooks/reference-wedge-product.py`**: the same triangle after each page's plane
  figure, with the other page's leg thin and gray, and links to the other two pages.
- **Same plot values on the pages:** `reference-wedge-product` (and `reference-reverse`)
  used `a = (2, 0.5)`; they now use `a = (2, 1)` like the dot and geometric-product
  pages. The existing plane figures of the three pages were compared: same values and
  colours; they differ only in what each page is about (the dot page has no
  parallelogram, the wedge page no projection).
- **Label placement:** the label of `a` first sat inside the right-angle square; it is
  set back from the tip.
- **`tools/check_epix_keywords.py`** reports a positional argument to a helper it does
  not know, so the private `_label_side` is called by keyword.
- The rule that the three pages share their plane figures is in "Figure conventions",
  `tasks/reference/book-and-docs-pipeline.md`; the helper is in `CHANGELOG.md`.
- Checked: the four notebooks format, lint, type-check and execute; the six plane
  figures were looked at together. The gates and the book build were run once for the
  whole batch of four tasks.

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-30; each item lists every
option that was on the table.

1. **Which statement is the headline?**
   - (a) The squared form,
     `|a * b|^2 = (a . b)^2 + |a ^ b|^2 = |a|^2 |b|^2 (cos^2 + sin^2)`, where each term
     is a part of the product. **Chosen**: in the maintainer's words, the squared form
     is what shows how the parts relate. `|a * b| = |a| |b|` follows from it.
   - (b) The unsquared line as the request first read, `|a||b| = |a||b|(cos^2 + sin^2)`,
     with the squared form as the supporting step. Rejected: it is true only because the
     bracket is 1, and it does not say which quantities carry the cos and the sin.
2. **Which page?**
   - (a) `notebooks/reference-geometric-product.py`, a new subsection of the plane
     section after "Two vectors". **Chosen**: it is the page for looking the product up.
   - (b) The book page `geometric-product` and its companion notebook, where the product
     is taught. Rejected for this task.
   - (c) Both. Rejected for this task.
3. **One figure or two?**
   - (a) One: `b` split over `a`, the three sides labelled `|a| |b| cos(theta)`,
     `|a| |b| sin(theta)` and `|a| |b|`. **Chosen.**
   - (b) Two: the split of `b` first, the scaled triangle second. Rejected.
4. **The dot-product and wedge-product pages** (a requirement the maintainer added, not
   a choice between options): whatever plane figures the geometric-product page shows,
   `notebooks/reference-dot-product.py` and `notebooks/reference-wedge-product.py` show
   similar ones. The reading of "similar" used here is this document's interpretation,
   not the maintainer's wording: the same triangle with the same values, box and
   colours, each page stressing its own leg. It covers the page's existing "Two vectors"
   figure too: check that the dot and wedge pages' plane figures match it, and bring
   them into line where they differ.
