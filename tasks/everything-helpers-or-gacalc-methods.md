# The everything helpers: keep them, or call gacalc's own functions?

**Status:** approved 2027-01-02, not started

**Priority:** 4

**Difficulty:** 4

**Source:** asked for by William Emerison Six <billsix@gmail.com>, 2027-01-02.

## BLUF

`src/gacalc/everything/operations_2d.py` holds 32 functions and `operations_3d.py` 3,
moved out of the two "everything" notebooks. Eight of them give the same value, and
print the same, as something gacalc already has; a ninth very likely does. Decide for
each whether the notebooks, checks and proofs should call gacalc's. Done means each has
been kept or replaced by decision, and the notebooks' outputs differ only where the
maintainer said they may.

## Context (read first)

- **The notebooks still call these directly.** Of the 32, 29 are used in
  `notebooks/everything-in-2d.py`; `rotate_90_degrees` alone is called 29 times. A
  reader sees the names, though no longer the definitions.
- **They were written to be compared.** The 2D notebook builds projection from a
  rotation and then shows that gacalc's agrees ("gacalc's projection"). 16 checks in
  `checks_2d.py` are named `gacalc_…`. Where the helper is replaced by gacalc's method,
  such a check compares a thing with itself and proves nothing.
- The comparison below was run on 2027-01-02 with symbolic vectors: the value, the LaTeX
  of a result, and the LaTeX of the function's own label.

## Each function

"Prints the same" means a result's LaTeX is identical.

| Helper | gacalc's own | Value | Prints the same | Recommendation |
| -- | -- | -- | -- | -- |
| `project` | `Vector.project(onto=a)` | equal | yes, label too | replace |
| `reject` | `Vector.reject(away_from=a)` | equal | yes, label too | replace |
| `reflect` | `Vector.reflect(across=a)` | equal | yes, label too | replace |
| `rotate_90_degrees` | `g2.rotate_90_degrees()` | equal | yes, label too | replace |
| `coordinate_1`, `coordinate_2` | `x.coefficient(e_1)`, `x.coefficient(e_2)` | equal | yes | replace |
| `is_parallel` | `a.is_parallel_to(b)` | equal (one example) | yes | replace |
| `is_perpendicular` | `a.is_orthogonal_to(b)` | equal (one example) | yes | replace |
| `sandwich` (3D) | `Versor.sandwich(x)` | both are `R * x * R⁻¹` by their text; not run | not run | replace |
| `rotation_by` | `plane_rotation(e_1, e_2)(theta)` | equal | label yes, result no | keep |
| `rotation_from_e_1`, `rotation_to_e_1` | `versor_rotation(e_1, a)`, `versor_rotation(a, e_1)` | equal | no | keep |
| `rotation_from_to` | `versor_rotation(a, b)`, `naturalbasis.rotation_from_to(a, b)` | equal | no | keep |
| `rotation_to_b_turned` | none |  |  | keep |
| `project_onto_e_1`, `reject_from_e_1`, `project_onto_e_2`, `reject_from_e_2` | `Vector.project(onto=e_1)` and the like | equal (the last not run) | result yes; label prints "1e₁" | keep |
| `wedge_by_grades`, `dot_by_grades` (2D and 3D) | `C ^ D`, `C.dot(D)` | equal (2D run) | yes | keep |
| `frame_map` | `Frame((a, b)).to_invertible_function()` | equal | result yes; label is long, not "f" | keep |
| `by_peeling` | `to_invertible_function(inverse_method=InverseMethod.PEEL)` | equal | yes | keep |
| `by_reciprocal_frame` | the same with `RECIPROCAL` | equal | yes | keep |
| `by_areas`, `by_triangle` | no such method |  |  | keep |
| `invertible_frame_map` | none: it pairs a map with a chosen inverse |  |  | keep |
| `matrix_of_columns` | `f.to_matrix()` may do | not run | not run | look again |
| `read_coordinate` | `coordinate_along` is close, with other arguments | not run | not run | look again |
| `ratio` | `(A * B.inverse()).scalar_part()` | it is that, simplified |  | keep |
| `shear` | none (`uniform_scale`, `scale_non_uniform`, `translate` exist) |  |  | keep |
| `square`, `output_at_of`, `output_number_of` | none: an example and two figure helpers |  |  | keep |

### Why each group is kept or replaced

- **Replaced: the reader loses nothing.** Same value, same printed output, and the
  reader learns the library's real name. `project` here turns `a` to `e_1`, projects
  there and turns back, which is a derivation. That derivation moves into the one check
  that shows it, written out as the turn, the projection and the turn back, and compared
  with `Vector.project(onto=a)(x)`. The check then still proves something.
- **Kept: the rotations.** gacalc's `versor_rotation` is a geometric product, and the
  notebook rotates 800 lines before it has that product. Using it would be circular,
  which is also why `naturalbasis.py` avoids it. Its results print in a different form
  too.
- **Kept: `wedge_by_grades` and `dot_by_grades`.** They exist to be compared with `^`
  and `.dot`: they are Hestenes' equations 1.21 and 1.22.
- **Kept: the four projections on the axes.** They are the definitions everything else
  starts from.
- **Kept: the inverses.** The section's point is that four methods agree. gacalc has
  two.

### Found on the way

- Three functions rotate one vector to another: this one,
  `naturalbasis.rotation_from_to` and `transforms.versor_rotation`. The 2D notebook
  compares the first two already.
- gacalc labels a projection onto `e_1` as "proj" with the subscript "1e₁", and the
  helper here writes "e₁". gacalc's is the intended form (decision 3).

## Plan

1. Record both notebooks' outputs (`shared-tools/record_notebook_outputs.py` of
   github.com/billsix/runClaudeInContainer, copied into `tools/`). Check: `record` exits
   0\.
2. Run what the table marks "not run" and settle the two "look again" rows.
3. Replace the approved helpers in the notebooks, `checks_2d.py`, `checks_3d.py`,
   `proofs_2d.py` and `proofs_3d.py`; write the derivations out in the checks that need
   them. Check: the recorder finds no difference, and
   `tests/test_everything_notebooks.py` passes.
4. Read each `gacalc_…` check and confirm its two sides are computed differently.
5. The voice rewrite of this task and the documents it changed.

## Decisions (William Emerison Six <billsix@gmail.com>, 2027-01-02)

1. **The nine functions marked "replace" go,** and the notebooks, checks and proofs call
   gacalc's.
2. **The derivations of projection, rejection and reflection are written out inside the
   checks** that compare them with gacalc's, so that the two sides stay different
   computations.
3. **gacalc's label "1e₁" stays as it is.** The maintainer wants the scalar written in
   front of a basis vector. It is not a flaw, and no task removes it.

## Related

- `tasks/book-notebooks-readable-code-review.md`: whether the other notebooks get named
  calls. Settle this task first, so they start from the right names.
