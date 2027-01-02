# `everything-in-2d.py`: a proof of everything it does, the dual and project/reject first

**Status:** in progress on the branch `everything-in-2d-and-3d` (go-ahead: William
Emerison Six <billsix@gmail.com>, 2027-01-02)

**Priority:** 3

**Difficulty:** 5

**Created:** 2027-01-02 (asked for by William Emerison Six <billsix@gmail.com>: the
notebook "should have proofs of everything we do", with the proof that the dual is
perpendicular, and project and reject, shown in it)

## BLUF

`notebooks/everything-in-2d.py` holds all of 2D in one place. Make it prove what it
claims, with a reason on each line, and bring into it the work the Lean proofs did from
Hestenes' definitions on `Gn` down to coordinates, written for a high school or early
college student. Then make its twin for space, `notebooks/everything-in-3d.py`. Done
means every claim in the 2D notebook has a proof, is a definition, or is listed here
with the reason; the 3D notebook covers the same operations in space with their proofs;
and both run from top to bottom.

## Context

Read first: `tasks/reference/demo-and-book-notebooks.md` (the paragraph on the
standalone notebook: a bold claim, its figure, **Why**, **Check**) and
`tasks/reference/book-notebook-teaching-style.md` (item 14, which kinds of check are not
shown). The notebook is not a page of the book.

**What is there today** (read 2027-01-02, at commit `2035f5fd`):

- **The dual is perpendicular: proved already,** in the section "The dual". The steps
  are the book's (`book/docs/dual.rst`): the dot is the grade 0 part, regroup,
  `a * a = |a|²`, and a number times `I⁻¹` has no grade 0 part. It is spread over nine
  cells, has no **Why** label, and its middle step, `a * a = |a|²`, is stated and not
  shown.
- **Project and reject as products: a short proof,** in "The same operations, as
  products". It multiplies and divides by `a`, says that one part is along `a` and the
  other across, and uses "there is only one such split", proved in "Project onto a,
  reject from a". It is four lines of prose; no line of it is computed.
- **Missing:** the reason from the parts. With `x = c * a + r` and `r` perpendicular to
  `a`, `(c * a) * a = c * |a|²` is a number, `r * a = r ∧ a` is all area, and `a⁻¹`
  returns each part.
- **Missing:** projecting onto the whole plane, where each vector is its own projection
  and the rejection is 0. This is where swapping two perpendicular vectors is needed.
- **The rest:** of 180 cells that open with a bold claim, 114 have no **Why** in the
  cell. That is a rough count by a script: many are definitions, steps of a longer
  derivation, or have their reason in the same sentence, and each has to be read.

**The proofs to draw on:** `proofs/GacalcProofs/OrthogonalProducts.lean`
(`project_line_add`, `reject_line_add`, `swap_adjacent`, `right_mul_mul`,
`project_bivector_eq_self`, `reject_bivector_eq_zero`) and `dual_perp_dot` in
`proofs/GacalcProofs/Predicates2D.lean`. The notebook's first code cell lists its Lean
twins.

**Related:** `tasks/book-page-projection-by-swapping-orthogonal-vectors.md` is the book
page on the same argument. A draft for the plane, `book/docs/why-projection-works.rst`,
is in the working tree, uncommitted, for the maintainer to read.

**What the Lean proofs have that the 2D notebook does not** (survey of 2027-01-02; 31
chains marked `-- chain` start at a definition and end in coordinates, and the notebook
cites none of them):

| The Lean work | Where | In the notebook before |
| -- | -- | -- |
| The product of two vectors multiplied out, a reason on each line | `Gn.Dim2.mul_coords` | a table of terms, no chain |
| The dot and the wedge from Hestenes' definition by grades, to coordinates | `Gn.Dim2.inner_vec_coords`, `outer_vec_coords`, `scalarProduct_coords` | the grade 2 part is checked; the definitions are not stated |
| A product is the sum of the products of the grade parts | `G2.mul_eq_sum_rVectorPart_mul`, `wedge_table`, `inner_table` | missing |
| A vector's inverse, and why it is one | `Gn.inverse_vec`, `mul_inverse_vec` | computed, no steps |
| Projection and rejection, from `(b·a)*a⁻¹` to coordinates | `Gn.project_vec`, `project_add_reject`, `Dim2.project_coords`, `reject_coords` | four lines of prose |
| Why each part survives; the whole plane | `G2.project_line_add`, `reject_line_add`, `swap_adjacent`, `project_bivector_eq_self` | missing |
| Hestenes' projection of any element, in three cases | `G2.project`, `Gn.project` | missing |
| Reflection, and why it is a sandwich | `Gn.reflect_vec`, `sandwich_vec`, `Dim2.reflect_coords` | prose, no steps |
| The dual in coordinates, and perpendicular | `Gn.Dim2.dual_coords`, `G2.dual_perp_dot` | proved, over nine cells |
| The sandwich keeps dots and wedges | `G2.sandwich_preserves_scalarProduct`, `sandwich_preserves_wedge` | missing |

## Milestones

The check of each notebook milestone: the notebook runs from top to bottom with no
error, `make check-notebooks` reports 0 errors, and the format gate passes.

1. **A proof can be shown:** `gacalc.nbdisplay.show_proof` prints a chain with a reason
   on each line and raises if a line is not equal to the one before. Check: its tests
   pass.
2. **The 2D notebook goes from Hestenes' definitions to coordinates** for the product,
   the dot, the wedge, the size and the inverse.
3. **Projection, rejection, reflection and the dual are proved in the 2D notebook,**
   line by line, the whole plane included.
4. **Every other claim of the 2D notebook is sorted,** and the missing proofs are
   written. Check: the table below has no "missing".
5. **The 3D notebook runs, from vectors to the product,** and to projection, rejection,
   reflection, the dual and the cross product.
6. **The 3D notebook is complete:** rotations, frames and the algebra in one place.
7. **One voice:** this document as a done-record, and the notebooks' reference
   documents.

## Decisions

- A theorem's proof shows every line, computed; a claim that is one step keeps its short
  **Why** (William Emerison Six <billsix@gmail.com>, 2027-01-02).
- The book keeps its own page, `book/docs/why-projection-works.rst`, and it is the plane
  half of `tasks/book-page-projection-by-swapping-orthogonal-vectors.md` (William
  Emerison Six <billsix@gmail.com>, 2027-01-02).
- The 3D notebook is part of this task (William Emerison Six <billsix@gmail.com>,
  2027-01-02).
- Everything is on one branch, which also holds the page and the answers for the two
  book tasks. Made by the agent, who was told to use one branch.
- The layout of a proof: `show_proof` puts the reasons beside the lines, or above them
  when the widest line and the longest reason do not fit side by side. Made by the agent
  after looking at the pages in a browser.

## The claims of the 2D notebook, sorted

The cells that open with a bold claim numbered 180 before the work, 114 of them with no
**Why** in the cell. Read one by one:

| What they are | What was done |
| -- | -- |
| Definitions and names (length, parallel, a sheet, the dot, a rotor), and gacalc's names for them | nothing to prove |
| A step of a construction, with its result computed under it | the computation is the proof |
| A claim with its reason in the same sentence ("since", "because", "so") | left as it is |
| A claim proved by the computation or the check under it | left as it is |
| Missing a reason, 16 | a **Why** added: the order of a scale and a slide; twice a quarter turn; the order of a slide and a turn; `a` lands on `b`; the dot in either order; the triangle is half; the product in the other order; a vector plus an area has no inverse of this form; a matrix's columns; composing multiplies matrices; what four maps do to areas; the diagonal is the signed area; what a shear and a stretch do not keep |
| Missing a proof, milestones 2 and 3 | the product, the wedge, the dot, the size, `a * a`, the inverse, projection, rejection, the swap, the whole plane, reflection, the sandwich and the dual, each a chain with a reason on every line |
