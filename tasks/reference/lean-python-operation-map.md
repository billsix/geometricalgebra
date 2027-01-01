# Lean: each Python operation, its `Gn` definition and its coordinate forms

**As of:** 2027-01-01, after milestone 8 of the task named next; first read from
`src/gacalc/` and `proofs/GacalcProofs/` at the start of
`tasks/lean-gn-definition-for-each-python-operation.md`. That task fills the gaps this
table lists and updates the rows as it goes; the rules are in
`tasks/reference/lean-ga-proof-architecture.md`.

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
| `r_vector_part` |  | `gradePart` | `rVectorPart` | `toG1_gradePart`, `toG2_gradePart`, `toG3_gradePart`, all | name: `gradePart` and `rVectorPart` against `r_vector_part` |
| `scalar_part` |  | `scalarPart` (`GnOperations.lean`) | the field `.s` | `toG1_scalarPart`, `toG2_scalarPart`, `toG3_scalarPart`, all | complete |
| `even_part`, `odd_part` |  | `evenPart`, `oddPart` (`GnOperations.lean`) | — / `evenPart`, `oddPart` (`GradeProjection.lean`) | `toG2_evenPart`, `toG2_oddPart`, `toG3_evenPart`, `toG3_oddPart`, all | complete |
| `reverse` | p. 5, 1.19 | `reverse` | `reverse` | `toG1_reverse`, `toG2_reverse`, `toG3_reverse`, all | complete |
| `outer_product`, `wedge` | p. 6, 1.22a | `outer`, `wedge` | `wedge` | `toG1_outer`, `toG2_outer`, `toG3_outer`, `toG1_wedge`, `toG2_wedge`, `toG3_wedge`, all | complete; name: Lean has no `outer` in coordinates |
| `inner_product`, `dot` | p. 6, 1.21a | `inner`, `dot` | `inner`, `dot` | `toG1_inner` … `toG3_dot`, all | complete |
| `scalar_product` | p. 13, 1.44 | `scalarProduct` | `scalarProduct` | `toG1_scalarProduct`, `toG2_…`, `toG3_…`, all | complete |
| `left_contraction`, `right_contraction` | (Taylor 2021 p. 103) | `leftContraction`, `rightContraction` (`GnOperations.lean`) | — / `leftContraction`, `rightContraction` in `G2` and `G3`, each the sum over the grades written out (`Contractions.lean`) | `toG2_leftContraction`, `toG2_rightContraction`, `toG3_leftContraction`, `toG3_rightContraction`, all | complete; the theorems about them (`_of_grades`, `_vec_vec`, …) are stated in `G3` only |
| `magnitude_squared`, `magnitude` | p. 13, 1.49 | `normSq`, `magnitude` | `normSq`, `magnitude` | `toG1_normSq` … `toG3_magnitude`, all | name: `normSq` against `magnitude_squared`; the coordinate forms write `A*Ã` where H&S and `Gn` write `Ã*A` |
| `normalize` |  | `normalize` (`GnOperations.lean`) | — / `normalize` (`ProjectionRotation2D.lean`, `ProjectionRotation3D.lean`) | `toG2_normalize`, `toG3_normalize`, all | complete |
| `inverse` |  | `inverse` | `inverse` (`G1.lean`, `Sandwich.lean`) | `toG1_inverse`, `toG2_inverse`, `toG3_inverse`, all | complete |
| `dual` |  | `dual` | `dual` | `toG1_dual`, `toG2_dual`, `toG3_dual`, all | complete |
| `is_vector`, `is_bivector`, `is_trivector`, `is_scalar`, `is_homogeneous_of_grade_r` |  | `IsRVector r`, and `IsScalar`, `IsVector`, `IsBivector`, `IsTrivector` (`Gn.lean`) | `IsVector`; `IsBivector` (`G2`, `G3`); `IsTrivector` (`G3`) | `isVector_toG1`, `isVector_toG2`, `isVector_toG3` and back; `isBivector_toG2`, `isBivector_toG3`, `isTrivector_toG3` | complete; `is_r_vector` (of some one grade) has no Lean form |

## Angles, projection, reflection

| Python | H&S | `Gn` | `G1` / `G2` / `G3` | Tie | State |
| -- | -- | -- | -- | -- | -- |
| `cosine` | p. 14, 1.53b | `cos_between` (`GnAngle.lean`) | — / `cos_between` (`Trig.lean`) | `toG2_cos_between`, `toG3_cos_between`, all | name: `cos_between` against `cosine` |
| `abs_sin` |  | `sin_between` (`GnAngle.lean`) | — / `sin_between` (`Trig.lean`) | `toG2_sin_between`, `toG3_sin_between`, all | name: `sin_between` against `abs_sin` |
| `is_orthogonal_to` |  | `Perp` (the Pythagorean form) | theorems only (`perp_iff_mul_eq_wedge`) | none | coordinates: a predicate, stated as theorems |
| `is_parallel_to` |  | none | theorems only (`wedge_eq_zero_iff_parallel`) | none | coordinates: a predicate, stated as theorems |
| `project` |  | `project` | — / `proj`, and `project_onto` (`G3`) | `toG2_project`, `toG3_project`, `toG3_project_plane`, all | complete; name: `proj` and `project_onto` are both `project` |
| `reject` |  | `reject` | — / `reject` | `toG2_reject`, `toG3_reject`, all | complete |
| `reflect` |  | `reflect` | — / `reflectVec`, and `reflectPlane` (`G3`) | `toG2_reflect`, `toG3_reflect`, `toG3_reflect_plane`, all | complete; name: `reflectVec` and `reflectPlane` are both `reflect` |
| `sandwich` |  | `sandwich` | — / `sandwich` (`Sandwich.lean`) | `toG2_sandwich`, `toG3_sandwich`, all | complete |
| (none: `R*v*R̃`) |  | none | — / `rotorSandwich` (`Rotor.lean`) | none | a Lean helper: the sandwich of a rotor, with the reverse for the inverse |

## Measures, the cross product, rotations

| Python | H&S | `Gn` | `G1` / `G2` / `G3` | Tie | State |
| -- | -- | -- | -- | -- | -- |
| `outer_product_of_vectors` |  | `wedgeList` | none; written `wedge (wedge a b) c` | none | no coordinate form; no tie |
| `content`, `area`, `volume` |  | `content` (`GnWedgeList.lean`, of a list), `area`, `volume` (`GnOperations.lean`) | — / `area` / `area`, `volume` (`Measures.lean`) | `toG2_area`, `toG3_area`, `toG3_volume`, all; none for `content`, which has no coordinate form | complete; no theorem yet says `content [a, b] = area a b` |
| `signed_content`, `signed_area`, `signed_volume` |  | `signedContent` (`GnWedgeList.lean`), `signedArea` (`Gn 2`), `signedVolume` (`Gn 3`): the coefficient on the pseudoscalar | — / `signedArea` / `signedVolume` (the field `.c12`, `.c123`) | `toG2_signedArea`, `toG3_signedVolume`, all | complete |
| `cross` (`G3` only) |  | `cross` (`Gn 3`, `GnOperations.lean`) | — / — / `cross` (`Cross.lean`) | `toG3_cross`, all | complete |
| `bivector_from_vectors` |  | `wedge` | `wedge` | as `wedge` | complete |
| `halfway_vector`, `halfway_to` |  | `halfwayVector` (`GnOperations.lean`) | — / `bisector` (`Versor2D.lean`, `Rotation3D.lean`) | `toG2_halfwayVector`, `toG3_halfwayVector`, all | name: `bisector` against `halfway_vector` |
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
| `prefix_blades`, `all_wedged_except_the_kth` | p. 27, 3.1 | `wedgeList` of a prefix | written out | none | no `Gn` name |
| `make_orthogonal_frame` and its two Hestenes forms | p. 27 | none | `reject` of each vector, written out | none | no `Gn` |
| `Frame.to_invertible_function` (`forward`, the two inverses) |  | `frameMap`, `invReciprocal` of a frame `Fin n → Gn n`; none for the peel | — / `frameMap`, `invReciprocal`, `peelLast`, `peelMid`, `peelFirst`, `invPeel` | `toG2_frameMap`, `toG2_invReciprocal`, `toG3_frameMap`, `toG3_invReciprocal`, all | the peel inverse has no `Gn` form; it needs the orthogonal frame in `Gn` first |
| `are_linearly_independent`, `is_frame` | p. 27 | none (`wedgeList … ≠ 0` in statements) | `normSq (wedge a1 a2) ≠ 0` in statements | none | a predicate, stated as hypotheses |

## Lean definitions with no Python operation

The natural-basis constructions (`rotPlane`, `rot90`, `rotXY`, `rotXZ`, `rotYZ`,
`alignNB`, `unalignNB`, `projectNB`, `rejectNB`, `rejectNBByRotation`, `vecReject`,
`reduceToPlane`, `rotateFromToProj`) are the book's bootstrap and are in coordinates on
purpose (`tasks/reference/reduction-to-natural-basis.md`); Python has their twins in
`naturalbasis.py`. `proj_plane` and `inner_vb` (`Projection3D.lean`), `projRotation`,
`planeRotor`, `segmentMidpoint`, `comb`, `vol3`, `evenVersor`, `IsEvenVersor`,
`IsRotor`, the angle-built rotations of `Rotation2D.lean`, the general inverse of
`GeneralInverse.lean`, `scaleNonUniform`, and the Mathlib bridges are Lean's own
helpers. `Gn` has `involute`, `Perp`, `wedgeVec` and `vec` with no Python method of the
same name.

## What the table says

- **Complete:** the algebra itself (the product, the sums, `reverse`, the inner, outer
  and scalar products, the magnitude, the inverse, the dual), and `reject`, `sandwich`
  and the cosine.
- **No tie is narrower than its two ends.** `toG2_project`, `toG3_project`,
  `toG2_reflect` and `toG3_reflect` carried two `IsVector` hypotheses until 2027-01-01,
  though both ends were `(A·B)*B⁻¹`; they are stated for every multivector now.
- **No `Gn` definition** for 2 groups: the orthogonal frame (`make_orthogonal_frame` and
  its two Hestenes forms), and the peel inverse of a frame's map, which is built on it.
  `is_r_vector` (homogeneous of some one grade) and the scalar case of `exp` have no
  Lean form at all.
- **Names that differ from Python's:** `cos_between` (`cosine`), `sin_between`
  (`abs_sin`), `bisector` (`halfway_vector`), `proj`/`project_onto` (`project`),
  `reflectVec`/`reflectPlane` (`reflect`), `normSq` (`magnitude_squared`),
  `gradePart`/`rVectorPart` (`r_vector_part`).
- **`G1`** has the algebra and its ties, and none of the operations of the later files.
- **`G3.project_onto` is `G3.proj` with another name:** both are
  `mul (inner b a) (inverse a)`, and each has its own tie to `Gn.project`.
