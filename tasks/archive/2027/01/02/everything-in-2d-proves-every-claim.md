# The 2D notebook proves every claim, and has a companion for space

**Done:** 2027-01-02, on the branch `everything-in-2d-and-3d`. Asked for by William
Emerison Six <billsix@gmail.com>: the notebook "should have proofs of everything we do",
with what the Lean proofs had and it lacked, written for a high school or early college
student, and a 3D notebook done the same way.

`notebooks/everything-in-2d.py` proves its claims with a reason on each line, from
Hestenes' definitions down to coordinates. `notebooks/everything-in-3d.py` is new and
does the same for space, in thirteen sections from vectors to frames. Neither is a page
of the book. The book gained one page, `book/docs/why-projection-works.rst`. The rules
both notebooks follow are in `tasks/reference/demo-and-book-notebooks.md`, and the
display of a proof in `tasks/reference/equality-chain-layout.md`.

## What the Lean proofs had and the 2D notebook did not

31 chains marked `-- chain` start at a definition and end in coordinates, and the
notebook cited none of them. Each row below is now in the notebook.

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

1. **A proof can be shown:** `gacalc.nbdisplay.show_proof` prints a chain with a reason
   on each line and raises if a line is not equal to the first. Commit: `63a45f12`.
2. **The 2D notebook goes from Hestenes' definitions to coordinates** for the product,
   the dot, the wedge, the size and the inverse. Commit: `225f8437`.
3. **Projection, rejection, reflection and the dual are proved in the 2D notebook,**
   line by line, the whole plane included. Commit: `9caedf2e`.
4. **Every other claim of the 2D notebook is sorted,** and the missing reasons are
   written. Commit: `f54cfbf5`.
5. **The 3D notebook runs from vectors to the cross product and volume.** Commit:
   `cb6c92b6`.
6. **The 3D notebook is complete:** rotations, frames and the algebra in one place.
   Commit: `736214e3`.
7. **One voice:** this record and the reference documents.

The book page came in its own commit, `37e76668`.

## Decisions

By William Emerison Six <billsix@gmail.com>, 2027-01-02:

- A theorem's proof shows every line, computed; a claim that is one step keeps its short
  **Why**.
- The book keeps its own page on why projection works, as the plane half of
  `tasks/book-page-projection-by-swapping-orthogonal-vectors.md`.
- The 3D notebook is part of this work, and all of it is on one branch.

By the agent, told to use its discretion:

- **The 3D notebook starts from the product,** where the 2D one ends with it. The plane
  is taken as known, so repeating its constructions in space would prove again what the
  rules already give.
- **A plane is written as `u * v` with `u` and `v` perpendicular** before anything is
  proved about it. Every proof about a plane is then a count of swaps.
- **The rotation by an angle is computed over the floor.** With a general unit plane the
  check carries nested square roots and did not finish in 45 seconds. The rotation
  itself is shown for a general number plus area, which needs no square root.
- **The frame example has whole numbers,** because its symbols fill a page; the
  reciprocal vectors are symbolic.
- **A check with fractions in nine symbols is stated without its denominator,** times
  `|B|²` or before dividing by the volume.
- `show_proof` puts the reasons beside the lines, or above them when the two do not fit
  side by side, decided by looking at the pages in a browser.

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
