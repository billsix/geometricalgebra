# Lean: the theorems stated with `scalarProduct`, by what they mean

**As of:** 2027-01-01, at the end of branch
`lean-dot-or-scalar-product-and-project-as-the-general-formula`. The table below is
generated; when theorems are restated, regenerate it and do not edit a row by hand. The
rule it follows, and the links a restated proof uses, are in
`tasks/reference/lean-ga-proof-architecture.md` ("Dot or scalar product in a statement
about two vectors"). The investigation that first produced it, when 177 theorems said
`scalarProduct`:
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`.

82 theorems of `proofs/GacalcProofs/` have `scalarProduct` in their statement. Each row
gives the theorem, its file, how each application `scalarProduct X Y` in the statement
is used, its class and the form the rule gives it.

**Uses.** `number`: the product is used as a real number (a factor, a divisor, a
coordinate, a term of a sum). `zero`: it is compared with 0. `wrapped`: it is made a
multivector again, `scalar (scalarProduct a b)`.

**Classes.**

| Class | Theorems |
| -- | -- |
| the link between the two products | 28 |
| a law of the scalar product, for all multivectors | 21 |
| the dot product of two vectors is meant | 15 |
| the scalar product is meant | 11 |
| about vectors, stated with no vector hypothesis | 7 |

The first, second and fourth classes keep `scalarProduct`: it is the operation they are
about. The other two are what is left to restate:

- **14 theorems of `Gn`** (and `Gn.scalarProduct_eq_magnitude_mul_cos`,
  `Gn.scalarProduct_eq_zero_of_mem_span` and `Gn.cosine_vec`, which also lack a vector
  hypothesis on one operand). A `Gn` multivector is a function on blades and has no `.s`
  field, so the number read out of a dot product would be written `dot a b ∅`. Whether
  that form is wanted is an open question of
  `tasks/lean-restate-vector-theorems-with-dot.md`.
- **`G3.scalarProduct_reject_plane_reject_line`.** The evidence that `reject a1 a2` is a
  vector needs `magnitudeSquared_ne_zero_of_wedge_left`, which is proved in
  `ProjectionRotation3D.lean`, a file that imports this theorem's.
- **The four `sandwich_preserves_scalarProduct` and
  `rotorSandwich_preserves_scalarProduct` theorems** stay as they are: they hold for any
  two multivectors, and a vector hypothesis would weaken them.

**Forms.** (i) `scalarProduct a b`, a real number. (ii) `dot a b`, a multivector. (iii)
`(dot a b).s`, the number read out of the dot product. A row marked "stays until its
hypotheses are decided" is a theorem about vectors with no `IsVector` hypothesis: forms
(ii) and (iii) need both operands to be vectors.

**To regenerate** (while the restatement task is open and its scripts are in the tree):
`bash tasks/adhoc/lean-restate-vector-theorems-with-dot/discover.sh`, then
`python3 tasks/adhoc/lean-restate-vector-theorems-with-dot/classify.py`, which writes
`data/classification.md` beside itself; the table is that file.

## The table

| Theorem | File | Uses | Class | Recommended form |
| -- | -- | -- | -- | -- |
| `G2.scalarProduct_sub_left` | `G2` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `G2.scalarProduct_smul_left` | `G2` | 2 number | a law of the scalar product, for all multivectors | (i) stays |
| `G2.scalarProduct_comm` | `G2` | 2 number | a law of the scalar product, for all multivectors | (i) stays |
| `G2.scalarProduct_add_left` | `G2` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `G2.scalarProduct_add_right` | `G2` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `G2.scalarProduct_sub_right` | `G2` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `G2.scalarProduct_smul_right` | `G2` | 2 number | a law of the scalar product, for all multivectors | (i) stays |
| `G3.scalarProduct_comm` | `G3` | 2 number | a law of the scalar product, for all multivectors | (i) stays |
| `G3.scalarProduct_add_left` | `G3` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `G3.scalarProduct_sub_left` | `G3` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `G3.scalarProduct_smul_left` | `G3` | 2 number | a law of the scalar product, for all multivectors | (i) stays |
| `G3.scalarProduct_add_right` | `G3` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `G3.scalarProduct_sub_right` | `G3` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `G3.scalarProduct_smul_right` | `G3` | 2 number | a law of the scalar product, for all multivectors | (i) stays |
| `Gn.scalarProduct_comm` | `Gn` | 2 number | a law of the scalar product, for all multivectors | (i) stays |
| `Gn.scalarProduct_add_left` | `Gn` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `Gn.scalarProduct_sub_left` | `Gn` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `Gn.scalarProduct_smul_left` | `Gn` | 2 number | a law of the scalar product, for all multivectors | (i) stays |
| `Gn.scalarProduct_add_right` | `Gn` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `Gn.scalarProduct_sub_right` | `Gn` | 3 number | a law of the scalar product, for all multivectors | (i) stays |
| `Gn.scalarProduct_smul_right` | `Gn` | 2 number | a law of the scalar product, for all multivectors | (i) stays |
| `Gn.cosine_vec` | `GnAngle` | 1 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `Gn.scalarProduct_eq_magnitude_mul_cos` | `GnAngle` | 1 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `Gn.scalarProduct_eq_zero_of_mem_span` | `GnWedgeList` | 2 zero | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.rotorSandwich_preserves_scalarProduct` | `Rotor` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.rotorSandwich_preserves_scalarProduct` | `Rotor` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.sandwich_preserves_scalarProduct` | `Sandwich` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.sandwich_preserves_scalarProduct` | `Sandwich` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `Gn.scalarProduct_self` | `Gn` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.lagrange` | `Gn` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.abs_scalarProduct_le` | `Gn` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.mul_add_mul_swap` | `Gn` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.perp_iff_scalarProduct_eq_zero` | `GnAngle` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `Gn.toG2_mul_of_vectors` | `GnG2G3` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `Gn.toG3_mul_of_vectors` | `GnG2G3` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `Gn.project_vec` | `GnOperations` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.reject_vec` | `GnOperations` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.reflect_vec` | `GnOperations` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.Dim2.projection_coefficient` | `GnOperations` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.Dim3.projection_coefficient` | `GnOperations` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.perp_mul_wedgeList` | `GnWedgeList` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `Gn.exists_span_add_scalarProduct_eq_zero` | `GnWedgeList` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.scalarProduct_reject_plane_reject_line` | `ReciprocalFrame3D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G1.scalarProduct_vec` | `G1` | 1 number | the link between the two products | (i) stays |
| `G1.inner_vec` | `G1` | 1 number | the link between the two products | (i) stays |
| `G1.dot_vec` | `G1` | 1 number | the link between the two products | (i) stays |
| `G1.dot_s_vec` | `G1` | 1 number | the link between the two products | (i) stays |
| `G1.dot_eq_zero_iff` | `G1` | 1 zero | the link between the two products | (i) stays |
| `G1.dot_ne_zero_iff` | `G1` | 1 zero | the link between the two products | (i) stays |
| `G2.scalarProduct_vec` | `G2` | 1 number | the link between the two products | (i) stays |
| `G2.inner_vec` | `G2` | 1 wrapped | the link between the two products | (i) stays |
| `G2.dot_vec` | `G2` | 1 wrapped | the link between the two products | (i) stays |
| `G2.dot_s_vec` | `G2` | 1 number | the link between the two products | (i) stays |
| `G2.dot_eq_zero_iff` | `G2` | 1 zero | the link between the two products | (i) stays |
| `G2.dot_ne_zero_iff` | `G2` | 1 zero | the link between the two products | (i) stays |
| `G3.scalarProduct_vec` | `G3` | 1 number | the link between the two products | (i) stays |
| `G3.inner_vec` | `G3` | 1 wrapped | the link between the two products | (i) stays |
| `G3.dot_vec` | `G3` | 1 wrapped | the link between the two products | (i) stays |
| `G3.dot_s_vec` | `G3` | 1 number | the link between the two products | (i) stays |
| `G3.dot_eq_zero_iff` | `G3` | 1 zero | the link between the two products | (i) stays |
| `G3.dot_ne_zero_iff` | `G3` | 1 zero | the link between the two products | (i) stays |
| `Gn.inner_vec` | `Gn` | 1 number | the link between the two products | (i) stays |
| `Gn.dot_vec` | `Gn` | 1 number | the link between the two products | (i) stays |
| `Gn.scalarProduct_vec` | `Gn` | 1 number | the link between the two products | (i) stays |
| `Gn.Dim1.scalarProduct_coords` | `GnG2G3` | 1 number | the link between the two products | (i) stays |
| `Gn.Dim2.scalarProduct_coords` | `GnG2G3` | 1 number | the link between the two products | (i) stays |
| `Gn.Dim3.scalarProduct_coords` | `GnG2G3` | 1 number | the link between the two products | (i) stays |
| `G2.scalarProduct_eq_inner` | `MathlibBridge` | 1 number | the link between the two products | (i) stays |
| `G2.scalarProduct_comm_of_inner` | `MathlibBridge` | 2 number | the link between the two products | (i) stays |
| `G3.scalarProduct_eq_inner` | `MathlibBridge` | 1 number | the link between the two products | (i) stays |
| `G3.scalarProduct_comm_of_inner` | `MathlibBridge` | 2 number | the link between the two products | (i) stays |
| `Gn.toG1_scalarProduct` | `GnG2G3` | 1 number | the scalar product is meant | (i) stays |
| `Gn.toG2_scalarProduct` | `GnG2G3` | 1 number | the scalar product is meant | (i) stays |
| `Gn.toG3_scalarProduct` | `GnG2G3` | 1 number | the scalar product is meant | (i) stays |
| `G2.scalarProduct_eq_rVectorPart_zero` | `GradeProjection` | 1 wrapped | the scalar product is meant | (i) stays |
| `G3.scalarProduct_eq_rVectorPart_zero` | `GradeProjection` | 1 wrapped | the scalar product is meant | (i) stays |
| `G2.magnitudeSquared_eq_scalarProduct_reverse` | `Sandwich` | 1 number | the scalar product is meant | (i) stays |
| `G2.scalarProduct_reverse_conj` | `Sandwich` | 1 number | the scalar product is meant | (i) stays |
| `G2.scalarProduct_reverse_sandwich` | `Sandwich` | 2 number | the scalar product is meant | (i) stays |
| `G3.magnitudeSquared_eq_scalarProduct_reverse` | `Sandwich` | 1 number | the scalar product is meant | (i) stays |
| `G3.scalarProduct_reverse_conj` | `Sandwich` | 1 number | the scalar product is meant | (i) stays |
| `G3.scalarProduct_reverse_sandwich` | `Sandwich` | 2 number | the scalar product is meant | (i) stays |
