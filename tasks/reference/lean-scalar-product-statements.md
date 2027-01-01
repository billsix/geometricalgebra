# Lean: the theorems stated with `scalarProduct`, by what they mean

**As of:** 2027-01-01, at the end of branch
`lean-dot-or-scalar-product-and-proj-as-the-general-formula`. The table below is
generated; when theorems are restated, regenerate it and do not edit a row by hand. The
summary, the three forms and the recommendation are in
`tasks/reference/lean-ga-proof-architecture.md` ("Dot or scalar product in a statement
about two vectors"). The investigation that produced it:
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`.

177 theorems of `proofs/GacalcProofs/` have `scalarProduct` in their statement. Each row
gives the theorem, its file, how each application `scalarProduct X Y` in the statement
is used, its class and the form recommended for it.

**Uses.** `number`: the product is used as a real number (a factor, a divisor, a
coordinate, a term of a sum). `zero`: it is compared with 0. `wrapped`: it is made a
multivector again, `scalar (scalarProduct a b)`.

**Classes.**

| Class | Theorems |
| -- | -- |
| the dot product of two vectors is meant | 100 |
| about vectors, stated with no vector hypothesis | 21 |
| a law of the scalar product, for all multivectors | 21 |
| the link between the two products | 24 |
| the scalar product is meant | 11 |

**Forms.** (i) `scalarProduct a b`, a real number, as the statement is now. (ii)
`dot a b`, a multivector. (iii) `(dot a b).s`, the number read out of the dot product. A
row marked "stays until its hypotheses are decided" is a theorem about vectors with no
`IsVector` hypothesis: forms (ii) and (iii) need both operands to be vectors.

**To regenerate** (while the investigation task is open and its scripts are in the
tree): `bash tasks/adhoc/lean-restate-vector-theorems-with-dot/discover.sh`, then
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
| `Gn.scalarProduct_eq_magnitude_mul_cos` | `GnAngle` | 1 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `Gn.scalarProduct_eq_zero_of_mem_span` | `GnWedgeList` | 2 zero | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.rotXY_preserves_scalarProduct` | `NaturalBasis` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.rotXZ_preserves_scalarProduct` | `NaturalBasis` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.rotPlane_preserves_scalarProduct` | `NaturalBasis2D` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.coord1_of_perp` | `ReciprocalFrame2D` | 2 number, 2 zero | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.coord2_of_perp` | `ReciprocalFrame2D` | 2 number, 2 zero | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.peelLast_eq_coordinate` | `ReciprocalFrame2D` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.peelFirst_eq_coordinate` | `ReciprocalFrame2D` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.coord1_of_perp` | `ReciprocalFrame3D` | 2 number, 3 zero | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.coord2_of_perp` | `ReciprocalFrame3D` | 2 number, 3 zero | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.coord3_of_perp` | `ReciprocalFrame3D` | 2 number, 3 zero | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.peelLast_eq_coordinate` | `ReciprocalFrame3D` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.peelMid_eq_coordinate` | `ReciprocalFrame3D` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.peelFirst_eq_coordinate` | `ReciprocalFrame3D` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.rotorSandwich_preserves_scalarProduct` | `Rotor` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.rotorSandwich_preserves_scalarProduct` | `Rotor` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.sandwich_preserves_scalarProduct` | `Sandwich` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.sandwich_preserves_scalarProduct` | `Sandwich` | 2 number | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.scalarProduct_eq_zero_of_cos_between` | `StudentTrigForms` | 1 zero | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G3.scalarProduct_eq_zero_of_cos_between` | `StudentTrigForms` | 1 zero | about vectors, stated with no vector hypothesis | stays until its hypotheses are decided |
| `G2.proj_eq_scalarProduct_mul_inverse` | `Bootstrap2D` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G2.mul_proj_eq_scalarProduct` | `Bootstrap2D` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G2.rotPlane_fromTo_eq_vec_mul` | `Bootstrap2D` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.rotateFromToProj_preserves_scalarProduct` | `Bootstrap2D` | 2 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.rotPlane_fromTo_eq_rotateFromToProj` | `Bootstrap2D` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.leftContraction_vec_vec` | `Contractions` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G3.rightContraction_vec_vec` | `Contractions` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G3.cross_perp_left_scalarProduct` | `Cross` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.cross_perp_right_scalarProduct` | `Cross` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.scalarProduct_cross_eq_signedVolume` | `Cross` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G1.vec_mul` | `G1` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G1.vec_mul_eq_scalarProduct_add_wedge` | `G1` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.mul_eq_scalarProduct_add_wedge` | `G2` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G2.mul_eq_wedge_of_perp` | `G2` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G2.vec_anticomm_perp` | `G2` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G2.scalarProduct_is_sym_part` | `G2` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G2.scalarProduct_self_vec_eq_normSq` | `G2` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.normSq_add_of_perp` | `G2` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G2.normSq_sub_of_perp` | `G2` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.mul_eq_scalarProduct_add_wedge` | `G3` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G3.mul_eq_wedge_of_perp` | `G3` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.vec_anticomm_perp` | `G3` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.scalarProduct_self_vec_eq_normSq` | `G3` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.normSq_add_of_perp` | `G3` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.normSq_sub_of_perp` | `G3` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.scalarProduct_is_sym_part` | `G3` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G2.equidistant_iff_perp_bisector` | `GeometryObjects2D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `Gn.mul_eq_scalarProduct_add_wedge` | `Gn` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `Gn.scalarProduct_is_sym_part` | `Gn` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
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
| `G2.abs_scalarProduct_le_magnitude_mul` | `MathlibBridge` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.abs_scalarProduct_le_magnitude_mul` | `MathlibBridge` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.mul_proj_eq_scalarProduct` | `NaturalBasis` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G3.mul_eq_proj_scalarProduct_add_reject_wedge` | `NaturalBasis` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G2.proj_perp_reject` | `NaturalBasis2D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G2.dual_perp_scalarProduct` | `Predicates2D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.perp_iff_mul_eq_wedge` | `Predicates3D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G2.proj_vec_eq` | `Projection2D` | 2 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.reject_perp_scalarProduct` | `Projection2D` | 2 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.proj_eq_scalarProduct_mul_inverse` | `Projection3D` | 1 wrapped | the dot product of two vectors is meant | (ii) dot a b |
| `G3.proj_vec_eq` | `Projection3D` | 2 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.reject_perp_scalarProduct` | `Projection3D` | 2 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.mul_wedge_self` | `Projection3D` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.dual_wedge_perp_left_scalarProduct` | `Projection3D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.dual_wedge_perp_right_scalarProduct` | `Projection3D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.proj_perp_reject` | `Projection3D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.proj_plane_perp_normal_scalarProduct` | `Projection3D` | 2 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.scalar_mul_four_vectors` | `ProjectionRotation3D` | 6 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.normSq_versorFromVectors_eq` | `ProjectionRotation3D` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.normSq_versorFromVectors` | `ProjectionRotation3D` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.normSq_versorFromVectors_ne_zero` | `ProjectionRotation3D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.magnitude_mul_add_scalarProduct_ne_zero_of_wedge` | `ProjectionRotation3D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G2.scalarProduct_recip_kronecker` | `ReciprocalFrame2D` | 2 number, 2 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G2.reconstruct` | `ReciprocalFrame2D` | 2 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.recip1_eq_normal_div` | `ReciprocalFrame2D` | 1 number, 2 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G2.recip2_eq_normal_div` | `ReciprocalFrame2D` | 1 number, 2 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G2.scalarProduct_reject_self` | `ReciprocalFrame2D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G2.scalarProduct_reject_second` | `ReciprocalFrame2D` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.frame_coefficients_triangular` | `ReciprocalFrame2D` | 2 number, 1 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G2.rebuild_second` | `ReciprocalFrame2D` | 2 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.scalarProduct_recip_kronecker` | `ReciprocalFrame3D` | 3 number, 6 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G3.reconstruct` | `ReciprocalFrame3D` | 3 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.reconstruct_dual` | `ReciprocalFrame3D` | 3 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.recip1_eq_normal_div` | `ReciprocalFrame3D` | 1 number, 3 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G3.recip2_eq_normal_div` | `ReciprocalFrame3D` | 1 number, 3 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G3.recip3_eq_normal_div` | `ReciprocalFrame3D` | 1 number, 3 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G3.reject_plane_perp` | `ReciprocalFrame3D` | 1 number, 2 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G3.reject_plane_facts` | `ReciprocalFrame3D` | 1 number, 2 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G3.reject_line_facts` | `ReciprocalFrame3D` | 1 number, 1 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G3.comb_basis_scalarProduct` | `ReciprocalFrame3D` | 3 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.scalarProduct_comb_basis` | `ReciprocalFrame3D` | 3 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.invPeel_eq_reciprocal_coords` | `ReciprocalFrame3D` | 3 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.scalarProduct_reject_plane_reject_line` | `ReciprocalFrame3D` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.frame_coefficients_triangular` | `ReciprocalFrame3D` | 3 number, 3 zero | the dot product of two vectors is meant | (ii) where it is a multivector or zero, (iii) where a number |
| `G3.rebuild_second` | `ReciprocalFrame3D` | 2 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G3.rebuild_third` | `ReciprocalFrame3D` | 3 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.eq_add_proj_of_perp` | `RightTriangle` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G2.bprime_coords` | `RotateFromTo2D` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.rotateFromTo_carries` | `RotateFromTo2D` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.normSq_versorFromVectors_eq` | `Rotor` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.normSq_versorFromVectors` | `Rotor` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.normSq_versorFromVectors_ne_zero` | `Rotor` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G2.reject_perp` | `StudentTrigForms` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.reject_perp` | `StudentTrigForms` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.proj_plane_perp_normal` | `StudentTrigForms` | 1 zero | the dot product of two vectors is meant | (ii) dot a b |
| `G3.lagrange_property` | `Trig` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G2.lagrange_property` | `Trig` | 1 number | the dot product of two vectors is meant | (iii) (dot a b).s |
| `G1.scalarProduct_vec` | `G1` | 1 number | the link between the two products | (i) stays |
| `G1.inner_vec` | `G1` | 1 number | the link between the two products | (i) stays |
| `G1.dot_vec` | `G1` | 1 number | the link between the two products | (i) stays |
| `G1.dot_s_vec` | `G1` | 1 number | the link between the two products | (i) stays |
| `G1.dot_eq_zero_iff` | `G1` | 1 zero | the link between the two products | (i) stays |
| `G2.scalarProduct_vec` | `G2` | 1 number | the link between the two products | (i) stays |
| `G2.inner_vec` | `G2` | 1 wrapped | the link between the two products | (i) stays |
| `G2.dot_vec` | `G2` | 1 wrapped | the link between the two products | (i) stays |
| `G2.dot_s_vec` | `G2` | 1 number | the link between the two products | (i) stays |
| `G2.dot_eq_zero_iff` | `G2` | 1 zero | the link between the two products | (i) stays |
| `G3.scalarProduct_vec` | `G3` | 1 number | the link between the two products | (i) stays |
| `G3.inner_vec` | `G3` | 1 wrapped | the link between the two products | (i) stays |
| `G3.dot_vec` | `G3` | 1 wrapped | the link between the two products | (i) stays |
| `G3.dot_s_vec` | `G3` | 1 number | the link between the two products | (i) stays |
| `G3.dot_eq_zero_iff` | `G3` | 1 zero | the link between the two products | (i) stays |
| `Gn.inner_vec` | `Gn` | 1 number | the link between the two products | (i) stays |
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
| `G2.normSq_eq_scalarProduct_reverse` | `Sandwich` | 1 number | the scalar product is meant | (i) stays |
| `G2.scalarProduct_reverse_conj` | `Sandwich` | 1 number | the scalar product is meant | (i) stays |
| `G2.scalarProduct_reverse_sandwich` | `Sandwich` | 2 number | the scalar product is meant | (i) stays |
| `G3.normSq_eq_scalarProduct_reverse` | `Sandwich` | 1 number | the scalar product is meant | (i) stays |
| `G3.scalarProduct_reverse_conj` | `Sandwich` | 1 number | the scalar product is meant | (i) stays |
| `G3.scalarProduct_reverse_sandwich` | `Sandwich` | 2 number | the scalar product is meant | (i) stays |
