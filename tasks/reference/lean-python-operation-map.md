# Lean: each Python operation, its `Gn` definition and its coordinate forms

**As of:** 2027-01-01, read from `src/gacalc/` and `proofs/GacalcProofs/`. The rules are
in `tasks/reference/lean-ga-proof-architecture.md`; the record of the work that filled
the table is `tasks/archive/2027/01/01/lean-gn-definition-for-each-python-operation.md`.
A new Python operation gets a row, a `Gn` definition and its ties.

One row per operation the Python offers on a multivector of any dimension (the methods
of `MultiVectorBase` in `src/gacalc/base.py`, and the functions of `measure.py`,
`frame.py` and `vectorcalc.py`). Display helpers, constructors of symbols, guards
(`require_…`) and the float-tolerance helpers are not operations of the algebra and have
no row.

**How to read a row.** "H&S" is the page and equation of Hestenes and Sobczyk that the
Python docstring cites. "`Gn`" is the definition in the general algebra. "`G1`", "`G2`",
"`G3`" are the coordinate definitions (`—` where the file has none). "Tie" is the
theorem that says the coordinate definition is the `Gn` one carried by `toG1`, `toG2`,
`toG3`; "all" means it is stated for every multivector, "vectors" that it carries
`IsVector` hypotheses. "State" is one of:

- **complete**: a `Gn` definition, and a tie for every multivector to each coordinate
  definition that exists;
- **no `Gn`**: the coordinate definitions exist and `Gn` has none;
- **tie for vectors only**: both ends are general and the tie is narrower than they are;
- **name**: the Lean name differs from the Python name;
- **coordinates**: a field read or a coordinate construction on purpose, with the
  reason.

The ties are in `GnG2G3.lean` (the algebra), `GnOperations.lean` (the inverse, the dual,
the sandwich, projection, rejection, reflection) and `GnOperationTies.lean` (the
operations whose coordinate forms are in files those two do not import).

## The algebra

| Python | H&S | `Gn` | `G1` / `G2` / `G3` | Tie | State |
| -- | -- | -- | -- | -- | -- |
| `zero`, `one` |  | `0`, `1` | `zero`, `one` in each | `toG1_one`, `toG2_one`, `toG3_one`; zero by `rfl` | complete |
| `basis_vector`, `bases` |  | `e S` | `e_1` … `e_123` | `toG1_e1`, `toG2_e1` … `toG3_e123` | complete |
| `unit_pseudoscalar` |  | `I` | `I`, `I_inv` in each | `toG1_I`, `toG2_I`, `toG3_I`, and `_inverse_I` | complete |
| `+`, `-`, unary `-`, a number times |  | the function type's | `add`, `sub`, `neg`, `smul` | `toG1_add` … `toG3_smul`, all | complete |
| `*` (geometric product) |  | the `Mul` instance | `mul` | `toG1_mul`, `toG2_mul`, `toG3_mul`, all | complete |
| `r_vector_part` |  | `rVectorPart` | `rVectorPart` | `toG1_rVectorPart`, `toG2_rVectorPart`, `toG3_rVectorPart`, all | complete |
| `scalar_part` |  | `scalarPart` (`GnOperations.lean`) | the field `.s` | `toG1_scalarPart`, `toG2_scalarPart`, `toG3_scalarPart`, all | complete |
| `even_part`, `odd_part` |  | `evenPart`, `oddPart` (`GnOperations.lean`) | — / `evenPart`, `oddPart` (`GradeProjection.lean`) | `toG2_evenPart`, `toG2_oddPart`, `toG3_evenPart`, `toG3_oddPart`, all | complete |
| `reverse` | p. 5, 1.19 | `reverse` | `reverse` | `toG1_reverse`, `toG2_reverse`, `toG3_reverse`, all | complete |
| `outer_product`, `wedge` | p. 6, 1.22a | `outer`, `wedge` | `wedge` | `toG1_outer`, `toG2_outer`, `toG3_outer`, `toG1_wedge`, `toG2_wedge`, `toG3_wedge`, all | complete; name: Lean has no `outer` in coordinates |
| `inner_product`, `dot` | p. 6, 1.21a | `inner`, `dot` | `inner`, `dot` | `toG1_inner` … `toG3_dot`, all | complete |
| `scalar_product` | p. 13, 1.44 | `scalarProduct` | `scalarProduct` | `toG1_scalarProduct`, `toG2_…`, `toG3_…`, all | complete |
| `left_contraction`, `right_contraction` | (Taylor 2021 p. 103) | `leftContraction`, `rightContraction` (`GnOperations.lean`) | — / `leftContraction`, `rightContraction` in `G2` and `G3`, each the sum over the grades written out (`Contractions.lean`) | `toG2_leftContraction`, `toG2_rightContraction`, `toG3_leftContraction`, `toG3_rightContraction`, all | complete; the theorems about them (`_of_grades`, `_vec_vec`, …) are stated in `G3` only |
| `magnitude_squared`, `magnitude` | p. 13, 1.49 | `magnitudeSquared`, `magnitude` | `magnitudeSquared`, `magnitude` | `toG1_magnitudeSquared` … `toG3_magnitude`, all | the coordinate forms write `A*Ã` where H&S and `Gn` write `Ã*A` |
| `normalize` |  | `normalize` (`GnOperations.lean`) | — / `normalize` (`ProjectionRotation2D.lean`, `ProjectionRotation3D.lean`) | `toG2_normalize`, `toG3_normalize`, all | complete |
| `inverse` |  | `inverse` | `inverse` (`G1.lean`, `Sandwich.lean`) | `toG1_inverse`, `toG2_inverse`, `toG3_inverse`, all | complete |
| `dual` |  | `dual` | `dual` | `toG1_dual`, `toG2_dual`, `toG3_dual`, all | complete |
| `is_vector`, `is_bivector`, `is_trivector`, `is_scalar`, `is_homogeneous_of_grade_r` |  | `IsRVector r`, and `IsScalar`, `IsVector`, `IsBivector`, `IsTrivector` (`Gn.lean`) | `IsVector`; `IsBivector` (`G2`, `G3`); `IsTrivector` (`G3`) | `isVector_toG1`, `isVector_toG2`, `isVector_toG3` and back; `isBivector_toG2`, `isBivector_toG3`, `isTrivector_toG3` | complete; `is_r_vector` (of some one grade) has no Lean form |

## Angles, projection, reflection

| Python | H&S | `Gn` | `G1` / `G2` / `G3` | Tie | State |
| -- | -- | -- | -- | -- | -- |
| `cosine` | p. 14, 1.53b | `cosine` (`GnAngle.lean`) | — / `cosine` (`Trig.lean`) | `toG2_cosine`, `toG3_cosine`, all | complete |
| `abs_sin` |  | `absSin` (`GnAngle.lean`) | — / `absSin` (`Trig.lean`) | `toG2_absSin`, `toG3_absSin`, all | complete |
| `is_orthogonal_to` |  | `Perp` (the Pythagorean form) | theorems only (`perp_iff_mul_eq_wedge`) | none | coordinates: a predicate, stated as theorems |
| `is_parallel_to` |  | none | theorems only (`wedge_eq_zero_iff_parallel`) | none | coordinates: a predicate, stated as theorems |
| `max_grade` |  | `maxGrade` | — / `maxGrade` | `toG2_maxGrade`, `toG3_maxGrade`, all | complete |
| `project` | p. 18, 2.9a–2.9c | `project` | — / `project` | `toG2_project`, `toG3_project`, all | complete |
| `reject` |  | `reject` | — / `reject` | `toG2_reject`, `toG3_reject`, all | complete |
| `reflect` |  | `reflect` | — / `reflect` | `toG2_reflect`, `toG3_reflect`, all | complete |
| `sandwich` |  | `sandwich` | — / `sandwich` (`Sandwich.lean`) | `toG2_sandwich`, `toG3_sandwich`, all | complete |
| the rotor sandwich `R*A*R̃` (the `rotor_from_vectors` rotation) |  | `rotorSandwich` | — / `rotorSandwich` (`Rotor.lean`) | `toG2_rotorSandwich`, `toG3_rotorSandwich`, all | complete |
| (none: `R*v*R̃`) |  | none | — / `rotorSandwich` (`Rotor.lean`) | none | a Lean helper: the sandwich of a rotor, with the reverse for the inverse |

## Measures, the cross product, rotations

| Python | H&S | `Gn` | `G1` / `G2` / `G3` | Tie | State |
| -- | -- | -- | -- | -- | -- |
| `outer_product_of_vectors` |  | `wedgeList` | none; written `wedge (wedge a b) c` | none | no coordinate form; no tie |
| `content`, `area`, `volume` |  | `content` (`GnWedgeList.lean`, of a list), `area`, `volume` (`GnOperations.lean`) | — / `area` / `area`, `volume` (`Measures.lean`) | `toG2_area`, `toG3_area`, `toG3_volume`, all; none for `content`, which has no coordinate form | complete; no theorem yet says `content [a, b] = area a b` |
| `signed_content`, `signed_area`, `signed_volume` |  | `signedContent` (`GnWedgeList.lean`), `signedArea` (`Gn 2`), `signedVolume` (`Gn 3`): the coefficient on the pseudoscalar | — / `signedArea` / `signedVolume` (the field `.c12`, `.c123`) | `toG2_signedArea`, `toG3_signedVolume`, all | complete |
| `cross` (`G3` only) |  | `cross` (`Gn 3`, `GnOperations.lean`) | — / — / `cross` (`Cross.lean`) | `toG3_cross`, all | complete |
| `bivector_from_vectors` |  | `wedge` | `wedge` | as `wedge` | complete |
| `halfway_vector`, `halfway_to` |  | `halfwayVector` (`GnOperations.lean`) | — / `halfwayVector` (`Versor2D.lean`, `Rotation3D.lean`) | `toG2_halfwayVector`, `toG3_halfwayVector`, all | complete |
| `halfway_vector_normalized` |  | `halfwayVectorNormalized` | — / `halfwayVectorNormalized` | `toG2_halfwayVectorNormalized`, `toG3_halfwayVectorNormalized`, all | complete |
| `versor_from_vectors` |  | `versorFromVectors` | — / `versorFromVectors` | `toG2_versorFromVectors`, `toG3_versorFromVectors`, all | complete |
| `rotor_from_vectors` |  | `rotorFromVectors` | — / `rotorFromVectors` (`Rotor.lean`) | `toG2_rotorFromVectors`, `toG3_rotorFromVectors`, all | complete |
| `exp` |  | `expBlade` (`GnOperations.lean`): `cos(\|A\|) + (sin(\|A\|)/\|A\|)*A`, the formula for a blade of negative square | — / `expBivector` (from an angle) / `expBivector12`, `expBivectorGeneral` (from three coordinates) (`Exp.lean`) | `toG2_expBlade` (for `θ*e₁₂`), `toG3_expBlade` (for a bivector) | the coordinate forms take an angle or coordinates, not a multivector; the scalar case of `exp` (`e^s`) has no Lean form |
| `plane_of_rotation`, `angle`, `conjugate` |  | none | none; `unitPlane` (`G3`) is `i(a, b)` | none | no Lean definition |
| `unit_pseudoscalar_squared` |  | a theorem, not a definition | theorems | — | not a definition |

## Frames

| Python | H&S | `Gn` | `G1` / `G2` / `G3` | Tie | State |
| -- | -- | -- | -- | -- | -- |
| `reciprocal_frame` | p. 28, 3.7 | `reciprocalVector` of a list and an index, with `outerList` (`GnOperations.lean`) | — / `recip1`, `recip2` / `recip1`, `recip2`, `recip3` | `toG2_recip1`, `toG2_recip2`, `toG3_recip1`, `toG3_recip2`, `toG3_recip3`, all | complete |
| `prefix_blades`, `all_wedged_except_the_kth` | p. 27, 3.1 | `outerList` of a prefix, or of the list with one vector erased (`GnOperations.lean`) | written out | by `rfl`, inside the `toG2_recip1` … `toG3_recip3` chains | complete; no definition of their own in the coordinate files |
| `make_orthogonal_frame` and its two Hestenes forms | p. 27, 3.1–3.2 | `orthogonalFrame` (one at a time), `orthogonalVector` (the span at once), `orthogonalVectorHestenes`, `orthogonalVectorHestenesInverse` | `reject` of each vector, written out | `toG2_orthogonalFrame`, `toG3_orthogonalFrame`, `toG2_orthogonalVector_one`, `toG3_orthogonalVector_one`, `toG3_orthogonalVector_two`, and the same for the Hestenes forms, all | complete |
| `Frame.to_invertible_function` (`forward`, the two inverses) |  | `frameMap`, `invReciprocal`, `invPeel` of a frame `Fin n → Gn n`, `peelCoordinates` of a list | — / `frameMap`, `invReciprocal`, `peelLast`, `peelMid`, `peelFirst`, `invPeel` | `toG2_frameMap`, `toG2_invReciprocal`, `toG3_frameMap`, `toG3_invReciprocal`, `toG2_invPeel`, `toG3_invPeel`, `peelCoordinates_eq_peel_toG2`, `peelCoordinates_eq_peel_toG3`, all | complete |
| `are_linearly_independent`, `is_frame` | p. 27 | none (`wedgeList … ≠ 0` in statements) | `magnitudeSquared (wedge a1 a2) ≠ 0` in statements | none | a predicate, stated as hypotheses |

## Lean definitions with no Python operation

The natural-basis constructions (`rotPlane`, `rot90`, `rotXY`, `rotXZ`, `rotYZ`,
`alignNB`, `unalignNB`, `projectNB`, `rejectNB`, `rejectNBByRotation`, `vecReject`,
`reduceToPlane`, `rotateFromToProj`) are the book's bootstrap and are in coordinates on
purpose (`tasks/reference/reduction-to-natural-basis.md`); Python has their twins in
`naturalbasis.py`. `project_plane` (`Projection3D.lean`), `projRotation`,
`segmentMidpoint`, `comb`, `vol3`, `evenVersor`, `IsEvenVersor`, `IsRotor`, the
angle-built rotations of `Rotation2D.lean`, the general inverse of
`GeneralInverse.lean`, `scaleNonUniform`, and the Mathlib bridges are Lean's own
helpers. `Gn` has `involute` (the grade involution; `G2.involute` and `G3.involute` in
`GeneralInverse.lean`, tied by `toG2_involute` and `toG3_involute`), `Perp`, `wedgeVec`
and `vec` with no Python method of the same name.

`unitPlane` and `planeRotor` are defined in `Gn` and in `G3` (`toG3_unitPlane`,
`toG3_planeRotor`); Python builds both inside `plane_rotation`. `Gn.IsEven` and
`Gn.IsRotor` are `IsEvenVersor` and `IsRotor` of `G2` and `G3` for any dimension
(`isEven_iff_isEvenVersor_toG2`, `isRotor_iff_isRotor_toG2` and the `toG3` two).
`projRotation` is `transforms.projection_rotation` (`toG2_projRotation`,
`toG3_projRotation`), and `project_plane` is the projection onto a plane by its normal
(`toG3_project_plane`).

`project` has a form with no cases, `(A⌋B)*B⁻¹` with the left contraction. It is a
theorem in `Gn` (`project_eq_leftContraction_mul_inverse`, for a `B` of one grade with
an inverse), and the definition is the book's three cases. The maintainer may want the
one line as the definition later; the theorem is then what shows the two agree.

## What the table says

- **Complete:** every operation but the two the third item names: a `Gn` definition, and
  a tie to each coordinate form that exists. `python tools/check_lean_gn_ties.py` counts
  the coordinate definitions with no tie and no exemption; there are none.
- **No tie is narrower than its two ends:** where both definitions take every
  multivector, so does the theorem that ties them.
- **No Lean form at all** for `is_r_vector` (homogeneous of some one grade) and the
  scalar case of `exp`.
- **Names:** each Lean definition has its Python name in the casing of the Lean files
  (`absSin` for `abs_sin`, `magnitudeSquared` for `magnitude_squared`).
- **`G1`** has the algebra and its ties, and none of the operations of the later files.
