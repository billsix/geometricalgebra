# Show the geometric product in the plane through cos^2 + sin^2 = 1

**Status:** decided, ready to implement — needs go-ahead to start
**Priority:** 4
**Difficulty:** 4
**Created:** 2026-11-30 (William Emerison Six <billsix@gmail.com>)

## BLUF

The maintainer wants the geometric product of two vectors in the plane shown so that its main point is a
formula the student knows from high school, `cos^2 + sin^2 = 1`: the product `a * b` has a dot part of
size `|a| |b| cos(theta)` and a wedge part of size `|a| |b| sin(theta)`, and together they account for
exactly `|a| |b|`. Done = `notebooks/reference-geometric-product.py` shows the identity in symbols with gacalc, a
figure makes the two parts and the whole visible, the dot-product and wedge-product reference pages carry
the matching figure (decision 4), and `make format`, `make check-notebooks`, `make docs`
pass.

## Context

- The mathematics. `a * b = a . b + a ^ b`, with `a . b = |a| |b| cos(theta)` and
  `|a ^ b| = |a| |b| sin(theta)`. The magnitude of the versor is
  `|a * b|^2 = (a . b)^2 + |a ^ b|^2 = |a|^2 |b|^2 (cos^2 + sin^2) = |a|^2 |b|^2`, so `|a * b| = |a| |b|`.
  The squares matter: the two parts are the legs of a right triangle whose hypotenuse is `|a| |b|`; they
  do not add up to it directly.
- Where the product is shown today: `notebooks/reference-geometric-product.py` (plane section, "Two
  vectors", one figure with the projection, the dashed height, the parallelogram and the turn mark);
  the book page `book/docs/geometric-product.rst` with its companion `notebooks/geometric-product.py`;
  and the Part III derivation `notebooks/bootstrap-product.py`. The magnitude of a versor is on
  `notebooks/reference-magnitude.py` ("A versor").
- The Lean side: the dot and wedge angle formulas in any dimension are an open task,
  `tasks/lean-prove-dot-and-wedge-angle-formulas-any-dimension.md`; the plane split is
  `mul_eq_proj_dot_add_reject_wedge` in `proofs/GacalcProofs/StandardPosition.lean`.
- Figure helpers and rules: `src/gacalc/epixscene/frame_scene.py`, and "Figure conventions" in
  `tasks/reference/book-and-docs-pipeline.md` (right angles marked, the angle with its turn arrow, the
  grid by default, the unit circle where length is compared with 1).
- Teaching style for book pages: `tasks/reference/book-notebook-teaching-style.md`; reference pages:
  `tasks/reference/demo-and-book-notebooks.md`.

## Plan

1. Symbols first: with `a` and `b` symbolic, show `(a . b)^2 + |a ^ b|^2 - |a|^2 |b|^2` simplifying to
   zero (`show_difference`), then the same with the angle written in.
2. The figure: `a` and `b` with the angle and its turn arrow; `b` split into its projection on `a`
   (length `|b| cos(theta)`, green) and its rejection (length `|b| sin(theta)`, blue), right angle marked.
   That triangle, scaled by `|a|`, is the right triangle with legs `|a| |b| cos(theta)` and
   `|a| |b| sin(theta)` and hypotenuse `|a| |b|`, which is the Pythagorean theorem and `cos^2 + sin^2 = 1`
   at once. Label the three sides with those expressions.
3. One short paragraph tying the picture to the formula.
4. The matching figures (decision 4): in `notebooks/reference-dot-product.py`, plane section, the same
   triangle with the leg `|a| |b| cos(theta)` drawn strongly and labelled as `a . b`, the other leg faint;
   in `notebooks/reference-wedge-product.py`, plane section, the same triangle with the leg
   `|a| |b| sin(theta)` drawn strongly and labelled as `|a ^ b|`. Same plot values, same box and same
   colours on all three pages, so a reader who has seen one recognises the others. Each page says in one
   sentence which leg it is about and links the other two.
5. Execute the three notebooks, look at the three figures together, run the gates and the book build.

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-30; each item lists every option that was on the table.

1. **Which statement is the headline?**
   - (a) The squared form, `|a * b|^2 = (a . b)^2 + |a ^ b|^2 = |a|^2 |b|^2 (cos^2 + sin^2)`, where each
     term is a part of the product. **Chosen**: in the maintainer's words, the squared form is what shows
     how the parts relate. `|a * b| = |a| |b|` follows from it.
   - (b) The unsquared line as the request first read, `|a||b| = |a||b|(cos^2 + sin^2)`, with the squared
     form as the supporting step. Rejected: it is true only because the bracket is 1, and it does not say
     which quantities carry the cos and the sin.
2. **Which page?**
   - (a) `notebooks/reference-geometric-product.py`, a new subsection of the plane section after "Two
     vectors". **Chosen**: it is the page for looking the product up.
   - (b) The book page `geometric-product` and its companion notebook, where the product is taught.
     Rejected for this task.
   - (c) Both. Rejected for this task.
3. **One figure or two?**
   - (a) One: `b` split over `a`, the three sides labelled `|a| |b| cos(theta)`, `|a| |b| sin(theta)` and
     `|a| |b|`. **Chosen.**
   - (b) Two: the split of `b` first, the scaled triangle second. Rejected.
4. **The dot-product and wedge-product pages** (a requirement the maintainer added, not a choice between
   options): whatever plane figures the geometric-product page shows, `notebooks/reference-dot-product.py`
   and `notebooks/reference-wedge-product.py` show similar ones. Plan step 4 is the reading of "similar"
   used here, and it is this document's interpretation, not the maintainer's wording: the same triangle
   with the same values, box and colours, each page stressing its own leg. It covers the page's existing
   "Two vectors" figure too: check that the dot and wedge pages' plane figures match it, and bring them
   into line where they differ.
