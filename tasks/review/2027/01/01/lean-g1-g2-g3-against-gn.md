# Lean: every definition of `G1`, `G2` and `G3` against `Gn`, Python and Hestenes

**Date:** 2027-01-01. A frozen record: it says what was true of the tree on that day, at
the commit that adds it. Act on it through `tasks/lean-audit-g1-g2-g3-against-gn.md`;
do not edit it.

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2027-01-01, after two
definitions (`proj`, `cos_between`) were found on one day to hold a formula that is
right only for vectors.

## What was read, and how

- Every `def` of the namespaces `G1`, `G2` and `G3` in `proofs/GacalcProofs/`: 194 of
  them, listed by `tools/check_lean_gn_ties.py --tsv` with the theorems of the `Gn`
  files whose statement names each.
- A tie says that a coordinate definition equals the `Gn` one. It does not say that the
  `Gn` one is right. So each `Gn` definition was also read against the body of the
  Python operation of the same name (`src/gacalc/base.py`, `measure.py`,
  `vectorcalc.py`) and the page of Hestenes and Sobczyk that its docstring cites.
- Where the reading found a difference, both sides were evaluated:
  `tasks/adhoc/lean-audit-g1-g2-g3-against-gn/project_against_python.py`.
- The book itself was not open to the agent that did this (Claude). "As Hestenes" below
  means as the Python docstring cites it. A row that turns on the book's exact words
  says so.

## Findings

### 1. `project` is not the projection of Hestenes and of Python, off one case

`Gn.project`, `G2.project` and `G3.project` are all `(A·B)*B⁻¹` with Hestenes' inner
product, for every `A`, and the three are tied for every multivector. Python's
`project`, which cites H&S p. 18, eqs. 2.9a to 2.9c, works grade by grade: a scalar part
is kept, a part of a grade above the blade's gives 0, and a part of grade `r` from 1 to
the blade's grade gives `(A_r·B)*B⁻¹`. The Lean formula agrees only in the last case.
The inner product drops a scalar, and for a grade above the blade's it is not 0.

Measured in 𝒢₃, five blades by five values (a scalar, a vector, a bivector, a
trivector, a sum of all four): the Lean formula differs from Python in 16 of the 25.
Three of them:

| Onto | Value | Python | `(A·B)*B⁻¹` |
| -- | -- | -- | -- |
| `e₁₂` | `5` | `5` | `0` |
| `e₁₂` | `4*e₁₂₃` | `0` | `4*e₁₂₃` |
| `2*e₁ + e₂` | `2*e₁₂ + 3*e₁₃ + 7*e₂₃` | `0` | `2*e₁₂ + (26/5)*e₁₃ + (13/5)*e₂₃` |

`(A⌋B)*B⁻¹`, with the left contraction in place of the inner product, agrees with Python
in all 25: the contraction keeps a scalar (`λ⌋B = λ*B`) and is 0 for a grade above the
blade's.

The doc comment of `Gn.project` says it is the projection "for an `A` of one grade, no
higher than the grade of `B` and not 0", so the limit was written down; but the
definition takes every multivector, and the rule is that such a definition states the
formula that is right for every multivector. The definitions were given this form on
2027-01-01, on the agent's recommendation
(`tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md`): that
repair made `project` right for a vector onto a blade of any grade and stopped there.

Not repaired. The formula to put in its place is a decision: question 1 of the task.

### 2. `inner_vb` is `inner` for one pair of grades, typed for every multivector

`G3.inner_vb a b` is the vector part of `a*b`. For a vector and a bivector that is
Hestenes' inner product, and `G3.inner` says the same for that pair; for any other pair
it is not. 22 uses in 4 files. It is a candidate for removal, its uses written with
`inner`.

### 3. Twenty definitions have no tie and are not exempt

None was found to hold a wrong formula. Each is a definition `Gn` could state and does
not:

- `IsEvenVersor`, `IsRotor` and the constructor `evenVersor`, in `G2` and `G3` (138
  uses): "the odd coefficients are 0" is `evenPart R = R`. In 𝒢₂ and 𝒢₃ every even
  multivector is a versor; from 𝒢₄ up it is not, so the `Gn` statement needs a decision
  about what it says.
- `unitPlane` (`a∧b` over its magnitude, Python's `i(a, b)`) and `planeRotor`
  (`cos(θ/2) − sin(θ/2)*i`) of `PlaneRotation3D.lean`; `expBivector12`.
- `projRotation` in `G2` and `G3` (Python's `transforms.projection_rotation`). The two
  are written differently: `G2` writes the part in the plane as `v − reject`, `G3` as
  `project`.
- `project_plane`: a second construction of the projection onto a plane.
- The peel inverse (`peelLast`, `peelMid`, `peelFirst`, `invPeel`): `Gn` has no
  orthogonal frame to build it on.

### 4. Definitions that are the book's or Python's for one kind of argument

Twenty-six definitions are stated, in the book or in Python, for vectors, for a frame,
or for a blade or versor, and Python refuses anything else (`reject`, `reflect`, the
halfway vector, the versor and rotor from two vectors, the measures, `cross`, the
reciprocal vectors, `inverse`). Their `Gn` and coordinate forms agree on every
multivector; off the stated arguments the formula means nothing, and no theorem uses it
there. By the maintainer's decision of 2027-01-01 they stay, and the doc comment says
what each is defined for.

### 5. Spellings that differ and values that do not

- `G2.magnitudeSquared` and `G3.magnitudeSquared` write the scalar part of `A*Ã`; H&S
  eq. 1.49, Python and `Gn` write `Ã*A`. The two numbers are equal, and the ties hold
  for every multivector.
- `signedArea` and `signedVolume` read the coefficient on the pseudoscalar; Python
  writes the scalar part of the dual of the outer product. Equal.
- `Gn.content` folds `wedgeVec` (`½*(A*v + v*Â)`) over the list; Python folds the outer
  product. Equal for vectors, which is what Python takes.

### 6. Repaired with this record

- `toG1_zero`, `toG2_zero`, `toG3_zero` exist.
- The grade involution has one name: `G2.gradeInvolution` and `G3.gradeInvolution` are
  `involute`, as in `Gn`, with `toG2_involute` and `toG3_involute`.
- `Gn.rotorSandwich` exists, with `toG2_rotorSandwich` and `toG3_rotorSandwich`.
- The doc comments of `Gn.reject` and `Gn.reflect` say they are stated for a vector.

### 7. The theorems: names counted, statements not compared

`G1` has 50 theorems, `G2` 325 and `G3` 456; 9, 31 and 31 of them have a theorem of the
same name in `Gn` (286 theorems)
(`tasks/adhoc/lean-audit-g1-g2-g3-against-gn/theorem_names.py`). Whether each pair of
statements agrees after `toG2` or `toG3` was not checked. It is step 5 of the task's
plan and is still to do.

### 8. Definitions outside the three namespaces

`Rotation2D.lean` defines `rot`, `fullAngleRotor`, `uvec`, `polar`,
`fullAngleRotorFromTo` and `rotor` in the namespace `GacalcProofs`, typed over `G2`;
`TrigEquiv.lean` defines `signed_absSin`; `MathlibBridge.lean` defines `toC`. The tie
report does not read them. `rot` reads two coordinates and is part of the book's
bootstrap; `fullAngleRotor` is tied through `G2.expBivector`; the others are built from
angles. None was found to hold a wrong formula.

## The table

The verdicts: **same** (a tie for every argument); **narrower** (the formula is the
book's for fewer arguments than the definition takes, and the book says what it is for
the others); **as Hestenes** or **as Python**, for the kind of argument named (the
source states it for that kind and for no other); **not in Hestenes** (a helper of this
project; the note is the reason in `tools/lean_gn_tie_exemptions.toml`); **no tie**.

| Definition | File | Ties | Verdict | Note |
| -- | -- | -- | -- | -- |
| `G2.rotateFromToProj` | `Bootstrap2D.lean` | none | not in Hestenes | the book's rotation from one vector to another, built from the bootstrap's coordinates |
| `G2.leftContraction` | `Contractions.lean` | `toG2_leftContraction` | same |  |
| `G2.rightContraction` | `Contractions.lean` | `toG2_rightContraction` | same |  |
| `G3.leftContraction` | `Contractions.lean` | `toG3_leftContraction` | same |  |
| `G3.rightContraction` | `Contractions.lean` | `toG3_rightContraction` | same |  |
| `G3.cross` | `Cross.lean` | `toG3_cross` | as Python, for vectors | the dual of `a∧b`; Python requires two vectors |
| `G3.signedVolume` | `Cross.lean` | `toG3_signedVolume` | as Python, for vectors | the `e₁₂₃` coefficient of `a∧b∧c`; Python writes the scalar part of the dual, which is the same number |
| `G3.rotYZ` | `CrossNaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: a rotation of two coordinates, in coordinates on purpose |
| `G3.reduceToPlane` | `CrossNaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: three coordinate rotations that put two vectors in the e_1 e_2 plane |
| `G3.unreduceToPlane` | `CrossNaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: those rotations undone |
| `G2.expBivector` | `Exp.lean` | `toG2_expBlade` | same | takes the angle `θ`; the tie is stated for `θ*e₁₂` |
| `G3.expBivector12` | `Exp.lean` | none | no tie | the `e₁₂` case of `expBivectorGeneral`; `Gn.expBlade` of `θ*e₁₂` |
| `G3.expBivectorGeneral` | `Exp.lean` | `toG3_expBlade` | same | takes three coefficients; the tie is stated for a bivector, which is what three coefficients are |
| `G1.zero` | `G1.lean` | `toG1_zero` | same |  |
| `G1.one` | `G1.lean` | `toG1_one` | same |  |
| `G1.e_1` | `G1.lean` | `toG1_e1` | same |  |
| `G1.vec` | `G1.lean` | `toG1_vec` | same |  |
| `G1.I` | `G1.lean` | `toG1_I` | same |  |
| `G1.I_inv` | `G1.lean` | `toG1_inverse_I` | same |  |
| `G1.add` | `G1.lean` | `toG1_add` | same |  |
| `G1.smul` | `G1.lean` | `toG1_smul` | same |  |
| `G1.sub` | `G1.lean` | `toG1_sub` | same |  |
| `G1.neg` | `G1.lean` | `toG1_neg` | same |  |
| `G1.sum` | `G1.lean` | none | not in Hestenes | adds a list of terms, so that a long sum is written as a list; in Gn the sum is Mathlib's |
| `G1.mul` | `G1.lean` | `toG1_mul` | same |  |
| `G1.rVectorPart` | `G1.lean` | `toG1_rVectorPart` | same |  |
| `G1.wedge` | `G1.lean` | `toG1_outer`, `toG1_wedge` | same |  |
| `G1.inner` | `G1.lean` | `toG1_inner` | same |  |
| `G1.dot` | `G1.lean` | `toG1_dot` | same |  |
| `G1.reverse` | `G1.lean` | `toG1_reverse` | same |  |
| `G1.magnitudeSquared` | `G1.lean` | `toG1_magnitudeSquared` | same |  |
| `G1.magnitude` | `G1.lean` | `toG1_magnitude` | same |  |
| `G1.scalarProduct` | `G1.lean` | `toG1_scalarProduct` | same |  |
| `G1.dual` | `G1.lean` | `toG1_dual` | same |  |
| `G1.inverse` | `G1.lean` | `toG1_inverse` | as Hestenes, for a blade or versor | the reverse over the squared magnitude, H&S p. 18; Python raises on anything else |
| `G1.IsVector` | `G1.lean` | `isVector_toG1`, `isVector_ofG1` | same | a predicate or a constructor: its tie is an `iff` or carries the shape as a hypothesis |
| `G2.zero` | `G2.lean` | `toG2_zero` | same |  |
| `G2.one` | `G2.lean` | `toG2_one` | same |  |
| `G2.e_1` | `G2.lean` | `toG2_e1` | same |  |
| `G2.e_2` | `G2.lean` | `toG2_e2` | same |  |
| `G2.e_12` | `G2.lean` | `toG2_e12`, `toG2_outer_coords` | same |  |
| `G2.vec` | `G2.lean` | `toG2_vec` | same |  |
| `G2.scalar` | `G2.lean` | `toG2_mul_of_vectors` | same | a predicate or a constructor: its tie is an `iff` or carries the shape as a hypothesis |
| `G2.I` | `G2.lean` | `toG2_I` | same |  |
| `G2.add` | `G2.lean` | `toG2_add`, `toG2_mul_of_vectors` | same |  |
| `G2.sub` | `G2.lean` | `toG2_sub` | same |  |
| `G2.neg` | `G2.lean` | `toG2_neg` | same |  |
| `G2.smul` | `G2.lean` | `toG2_smul`, `toG2_outer_coords` | same |  |
| `G2.sum` | `G2.lean` | none | not in Hestenes | adds a list of terms, so that a long sum is written as a list; in Gn the sum is Mathlib's |
| `G2.mul` | `G2.lean` | `toG2_mul` | same |  |
| `G2.rVectorPart` | `G2.lean` | `toG2_rVectorPart` | same |  |
| `G2.wedge` | `G2.lean` | `toG2_outer`, `toG2_wedge`, `toG2_mul_of_vectors` | same |  |
| `G2.inner` | `G2.lean` | `toG2_inner` | same |  |
| `G2.dot` | `G2.lean` | `toG2_dot` | same |  |
| `G2.scalarProduct` | `G2.lean` | `toG2_scalarProduct` | same |  |
| `G2.reverse` | `G2.lean` | `toG2_reverse` | same |  |
| `G2.magnitudeSquared` | `G2.lean` | `toG2_magnitudeSquared` | same |  |
| `G2.magnitude` | `G2.lean` | `toG2_magnitude` | same |  |
| `G2.IsVector` | `G2.lean` | `isVector_toG2`, `isVector_ofG2` | same | a predicate or a constructor: its tie is an `iff` or carries the shape as a hypothesis |
| `G2.IsBivector` | `G2.lean` | `isBivector_toG2` | same | a predicate or a constructor: its tie is an `iff` or carries the shape as a hypothesis |
| `G2.I_inv` | `G2.lean` | `toG2_inverse_I` | same |  |
| `G2.dual` | `G2.lean` | `toG2_dual` | same |  |
| `G3.zero` | `G3.lean` | `toG3_zero` | same |  |
| `G3.one` | `G3.lean` | `toG3_one` | same |  |
| `G3.e_1` | `G3.lean` | `toG3_e1` | same |  |
| `G3.e_2` | `G3.lean` | `toG3_e2` | same |  |
| `G3.e_3` | `G3.lean` | `toG3_e3` | same |  |
| `G3.e_12` | `G3.lean` | `toG3_e12`, `toG3_outer_coords` | same |  |
| `G3.e_13` | `G3.lean` | `toG3_e13`, `toG3_outer_coords` | same |  |
| `G3.e_23` | `G3.lean` | `toG3_e23`, `toG3_outer_coords` | same |  |
| `G3.e_123` | `G3.lean` | `toG3_e123` | same |  |
| `G3.vec` | `G3.lean` | `toG3_vec` | same |  |
| `G3.I` | `G3.lean` | `toG3_I` | same |  |
| `G3.bivector` | `G3.lean` | none | not in Hestenes | a constructor: the bivector with three given coefficients, as vec is for a vector |
| `G3.trivector` | `G3.lean` | none | not in Hestenes | a constructor: the trivector with a given coefficient |
| `G3.scalar` | `G3.lean` | `toG3_mul_of_vectors` | same | a predicate or a constructor: its tie is an `iff` or carries the shape as a hypothesis |
| `G3.add` | `G3.lean` | `toG3_add`, `toG3_outer_coords`, `toG3_mul_of_vectors` | same |  |
| `G3.sub` | `G3.lean` | `toG3_sub` | same |  |
| `G3.neg` | `G3.lean` | `toG3_neg` | same |  |
| `G3.smul` | `G3.lean` | `toG3_smul`, `toG3_outer_coords` | same |  |
| `G3.sum` | `G3.lean` | none | not in Hestenes | adds a list of terms, so that a long sum is written as a list; in Gn the sum is Mathlib's |
| `G3.mul` | `G3.lean` | `toG3_mul` | same |  |
| `G3.rVectorPart` | `G3.lean` | `toG3_rVectorPart` | same |  |
| `G3.wedge` | `G3.lean` | `toG3_outer`, `toG3_wedge`, `toG3_mul_of_vectors` | same |  |
| `G3.inner` | `G3.lean` | `toG3_inner` | same |  |
| `G3.dot` | `G3.lean` | `toG3_dot` | same |  |
| `G3.scalarProduct` | `G3.lean` | `toG3_scalarProduct` | same |  |
| `G3.reverse` | `G3.lean` | `toG3_reverse` | same |  |
| `G3.magnitudeSquared` | `G3.lean` | `toG3_magnitudeSquared` | same |  |
| `G3.magnitude` | `G3.lean` | `toG3_magnitude` | same |  |
| `G3.I_inv` | `G3.lean` | `toG3_inverse_I` | same |  |
| `G3.dual` | `G3.lean` | `toG3_dual` | same |  |
| `G3.IsVector` | `G3.lean` | `isVector_toG3`, `isVector_ofG3` | same | a predicate or a constructor: its tie is an `iff` or carries the shape as a hypothesis |
| `G3.IsBivector` | `G3.lean` | `isBivector_toG3` | same | a predicate or a constructor: its tie is an `iff` or carries the shape as a hypothesis |
| `G3.IsTrivector` | `G3.lean` | `isTrivector_toG3` | same | a predicate or a constructor: its tie is an `iff` or carries the shape as a hypothesis |
| `G2.involute` | `GeneralInverse.lean` | `toG2_involute` | same |  |
| `G2.cliffordConjugate` | `GeneralInverse.lean` | none | not in Hestenes | Hitzer and Sangwine's general inverse, which is not in Hestenes and Sobczyk and is proved for G2 and G3 only |
| `G2.conjNorm` | `GeneralInverse.lean` | none | not in Hestenes | Hitzer and Sangwine's general inverse, proved for G2 and G3 only |
| `G2.generalInverse` | `GeneralInverse.lean` | none | not in Hestenes | Hitzer and Sangwine's general inverse, proved for G2 and G3 only |
| `G3.involute` | `GeneralInverse.lean` | `toG3_involute` | same |  |
| `G3.cliffordConjugate` | `GeneralInverse.lean` | none | not in Hestenes | Hitzer and Sangwine's general inverse, which is not in Hestenes and Sobczyk and is proved for G2 and G3 only |
| `G3.conjProduct` | `GeneralInverse.lean` | none | not in Hestenes | Hitzer and Sangwine's general inverse, proved for G2 and G3 only |
| `G3.conjNorm` | `GeneralInverse.lean` | none | not in Hestenes | Hitzer and Sangwine's general inverse, proved for G2 and G3 only |
| `G3.generalInverse` | `GeneralInverse.lean` | none | not in Hestenes | Hitzer and Sangwine's general inverse, proved for G2 and G3 only |
| `G2.segmentMidpoint` | `GeometryObjects2D.lean` | none | not in Hestenes | a point of a figure, (a + b)/2, written with add and smul |
| `G2.evenPart` | `GradeProjection.lean` | `toG2_evenPart` | same |  |
| `G2.oddPart` | `GradeProjection.lean` | `toG2_oddPart` | same |  |
| `G3.evenPart` | `GradeProjection.lean` | `toG3_evenPart` | same |  |
| `G3.oddPart` | `GradeProjection.lean` | `toG3_oddPart` | same |  |
| `G2.halfwayVectorNormalized` | `HalfwayVector.lean` | `toG2_halfwayVectorNormalized` | as Python, for vectors | the halfway vector, normalized |
| `G3.halfwayVectorNormalized` | `HalfwayVector.lean` | `toG3_halfwayVectorNormalized` | as Python, for vectors | the halfway vector, normalized |
| `G2.toE` | `MathlibBridge.lean` | none | not in Hestenes | the bridge to Mathlib's Euclidean space, not an operation of the algebra |
| `G3.toE` | `MathlibBridge.lean` | none | not in Hestenes | the bridge to Mathlib's Euclidean space, not an operation of the algebra |
| `G3.toF` | `MathlibBridge.lean` | none | not in Hestenes | the bridge to Mathlib's functions on Fin 3, not an operation of the algebra |
| `G3.area` | `Measures.lean` | `toG3_area` | as Python, for vectors | the magnitude of `a∧b`; Python's `content` requires vectors |
| `G3.volume` | `Measures.lean` | `toG3_volume` | as Python, for vectors | the magnitude of `a∧b∧c`; Python's `content` requires vectors |
| `G2.area` | `Measures.lean` | `toG2_area` | as Python, for vectors | the magnitude of `a∧b`; Python's `content` requires vectors |
| `G2.signedArea` | `Measures.lean` | `toG2_signedArea` | as Python, for vectors | the `e₁₂` coefficient of `a∧b`; Python writes the scalar part of the dual, which is the same number |
| `G3.rotXY` | `NaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: a rotation of two coordinates, in coordinates on purpose (tasks/reference/reduction-to-natural-basis.md) |
| `G3.rotXZ` | `NaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: a rotation of two coordinates, in coordinates on purpose |
| `G3.vecReject` | `NaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: the rejection read from coordinates, in coordinates on purpose |
| `G3.xyMagnitude` | `NaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: the length of the part in the e_1 e_2 plane, read from coordinates |
| `G3.xyCos` | `NaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: a cosine read from coordinates |
| `G3.xySin` | `NaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: a sine read from coordinates |
| `G3.alignNB` | `NaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: the two rotations that put a vector on e_1, in coordinates on purpose |
| `G3.unalignNB` | `NaturalBasis.lean` | none | not in Hestenes | the book's bootstrap: the rotations back, in coordinates on purpose |
| `G3.projectNB` | `NaturalBasis.lean` | none | not in Hestenes | the natural-basis duplicate of project, proved equal to it (projectNB_eq_project) |
| `G3.rejectNB` | `NaturalBasis.lean` | none | not in Hestenes | the natural-basis duplicate of reject, proved equal to it (rejectNB_eq_reject) |
| `G3.rejectNBByRotation` | `NaturalBasis.lean` | none | not in Hestenes | the natural-basis rejection by rotation, proved equal to reject |
| `G2.rotPlane` | `NaturalBasis2D.lean` | none | not in Hestenes | the book's bootstrap: a rotation of two coordinates, in coordinates on purpose (tasks/reference/reduction-to-natural-basis.md) |
| `G2.rot90` | `NaturalBasis2D.lean` | none | not in Hestenes | the book's bootstrap: the quarter turn of two coordinates, in coordinates on purpose |
| `G2.vecReject` | `NaturalBasis2D.lean` | none | not in Hestenes | the book's bootstrap: the rejection read from coordinates, in coordinates on purpose |
| `G2.alignNB` | `NaturalBasis2D.lean` | none | not in Hestenes | the book's bootstrap: the rotation that puts a vector on e_1, in coordinates on purpose |
| `G2.unalignNB` | `NaturalBasis2D.lean` | none | not in Hestenes | the book's bootstrap: the rotation back, in coordinates on purpose |
| `G2.projectNB` | `NaturalBasis2D.lean` | none | not in Hestenes | the natural-basis duplicate of project, proved equal to it (projectNB_eq_project) |
| `G2.rejectNB` | `NaturalBasis2D.lean` | none | not in Hestenes | the natural-basis duplicate of reject, proved equal to it (rejectNB_eq_reject) |
| `G2.rejectNBByRotation` | `NaturalBasis2D.lean` | none | not in Hestenes | the natural-basis rejection by a quarter turn, proved equal to reject |
| `G3.planeRotor` | `PlaneRotation3D.lean` | none | no tie | `cos(θ/2) − sin(θ/2)*i`: `Gn.expBlade` of `−(θ/2)*i` |
| `G3.unitPlane` | `PlaneRotation3D.lean` | none | no tie | `a∧b` over its magnitude, Python's `i(a, b)`: `Gn.normalize (outer a b)` written out |
| `G2.project` | `Projection2D.lean` | `toG2_project` | narrower | the same formula as `Gn.project`, `(A·B)*B⁻¹`, and both differ from Python's `project` (H&S 2.9a to 2.9c) on a scalar part and on a grade above the blade's |
| `G2.reject` | `Projection2D.lean` | `toG2_reject` | as Hestenes, for vectors | H&S p. 18 and Python's `reject` take a vector |
| `G3.project` | `Projection3D.lean` | `toG3_project` | narrower | as `G2.project` |
| `G3.reject` | `Projection3D.lean` | `toG3_reject` | as Hestenes, for vectors | H&S p. 18 and Python's `reject` take a vector |
| `G3.project_plane` | `Projection3D.lean` | none | no tie | the projection onto the plane of two vectors, built from the normal; `project` onto `a∧b` is the same vector (`project_plane_eq_project`) |
| `G3.inner_vb` | `Projection3D.lean` | none | narrower | the vector part of `a*b`: Hestenes' `inner` only for a vector and a bivector, and typed for every multivector; `inner` now says the same for that pair |
| `G2.normalize` | `ProjectionRotation2D.lean` | `toG2_normalize` | same |  |
| `G2.projRotation` | `ProjectionRotation2D.lean` | none | no tie | Python's `transforms.projection_rotation`; written with `v − reject`, where `G3.projRotation` writes `project` |
| `G3.normalize` | `ProjectionRotation3D.lean` | `toG3_normalize` | same |  |
| `G3.projRotation` | `ProjectionRotation3D.lean` | none | no tie | Python's `transforms.projection_rotation` |
| `G2.recip1` | `ReciprocalFrame2D.lean` | `toG2_recip1` | as Hestenes, for a frame | H&S eq. 3.7 |
| `G2.recip2` | `ReciprocalFrame2D.lean` | `toG2_recip2` | as Hestenes, for a frame | H&S eq. 3.7 |
| `G2.frameMap` | `ReciprocalFrame2D.lean` | `toG2_frameMap` | same |  |
| `G2.invReciprocal` | `ReciprocalFrame2D.lean` | `toG2_invReciprocal` | same |  |
| `G2.peelLast` | `ReciprocalFrame2D.lean` | none | no tie | the peel inverse of a frame's map; `Gn` has no orthogonal frame to build it on |
| `G2.peelFirst` | `ReciprocalFrame2D.lean` | none | no tie | as `peelLast` |
| `G2.invPeel` | `ReciprocalFrame2D.lean` | none | no tie | as `peelLast` |
| `G3.vol3` | `ReciprocalFrame3D.lean` | none | not in Hestenes | the outer product of three vectors, a shorthand of the reciprocal-frame file (Gn.outerList of three) |
| `G3.recip1` | `ReciprocalFrame3D.lean` | `toG3_recip1` | as Hestenes, for a frame | H&S eq. 3.7 |
| `G3.recip2` | `ReciprocalFrame3D.lean` | `toG3_recip2` | as Hestenes, for a frame | H&S eq. 3.7 |
| `G3.recip3` | `ReciprocalFrame3D.lean` | `toG3_recip3` | as Hestenes, for a frame | H&S eq. 3.7 |
| `G3.comb` | `ReciprocalFrame3D.lean` | none | not in Hestenes | the sum x_1*a_1 + x_2*a_2 + x_3*a_3, a shorthand of the reciprocal-frame file |
| `G3.frameMap` | `ReciprocalFrame3D.lean` | `toG3_frameMap` | same |  |
| `G3.invReciprocal` | `ReciprocalFrame3D.lean` | `toG3_invReciprocal` | same |  |
| `G3.peelLast` | `ReciprocalFrame3D.lean` | none | no tie | as `G2.peelLast` |
| `G3.peelMid` | `ReciprocalFrame3D.lean` | none | no tie | as `G2.peelLast` |
| `G3.peelFirst` | `ReciprocalFrame3D.lean` | none | no tie | as `G2.peelLast` |
| `G3.invPeel` | `ReciprocalFrame3D.lean` | none | no tie | as `G2.peelLast` |
| `G3.det3` | `ReciprocalFrame3D.lean` | none | not in Hestenes | a determinant of nine real numbers, used inside proofs |
| `G3.crossSq` | `ReciprocalFrame3D.lean` | none | not in Hestenes | a sum of three squares of real numbers, used inside proofs |
| `G3.reflect` | `Reflect.lean` | `toG3_reflect` | as Hestenes, for vectors | Python's `reflect` takes a vector; built on `project` and `reject` |
| `G2.reflect` | `Reflect.lean` | `toG2_reflect` | as Hestenes, for vectors | Python's `reflect` takes a vector; built on `project` and `reject` |
| `G3.halfwayVector` | `Rotation3D.lean` | `toG3_halfwayVector` | as Python, for vectors | each vector times the magnitude of the other, added; Python requires two vectors |
| `G3.versorFromVectors` | `Rotation3D.lean` | `toG3_versorFromVectors` | as Python, for vectors | `b*a` plus the product of the two magnitudes; Python requires two vectors |
| `G2.rotorSandwich` | `Rotor.lean` | `toG2_rotorSandwich` | same |  |
| `G2.rotorFromVectors` | `Rotor.lean` | `toG2_rotorFromVectors` | as Python, for vectors | the versor, normalized |
| `G3.rotorSandwich` | `Rotor.lean` | `toG3_rotorSandwich` | same |  |
| `G3.rotorFromVectors` | `Rotor.lean` | `toG3_rotorFromVectors` | as Python, for vectors | the versor, normalized |
| `G2.inverse` | `Sandwich.lean` | `toG2_inverse` | as Hestenes, for a blade or versor | the reverse over the squared magnitude, H&S p. 18; Python raises on anything else |
| `G2.sandwich` | `Sandwich.lean` | `toG2_sandwich` | same |  |
| `G2.evenVersor` | `Sandwich.lean` | none | no tie | a constructor: the even multivector with given coefficients |
| `G2.IsEvenVersor` | `Sandwich.lean` | none | no tie | the odd coefficients are 0: `Gn.evenPart R = R`. In 𝒢₂ and 𝒢₃ every even multivector is a versor; from 𝒢₄ up it is not, so `Gn` needs its own statement |
| `G2.IsRotor` | `Sandwich.lean` | none | no tie | an even versor of magnitude 1 |
| `G3.inverse` | `Sandwich.lean` | `toG3_inverse` | as Hestenes, for a blade or versor | the reverse over the squared magnitude, H&S p. 18; Python raises on anything else |
| `G3.sandwich` | `Sandwich.lean` | `toG3_sandwich` | same |  |
| `G3.evenVersor` | `Sandwich.lean` | none | no tie | a constructor: the even multivector with given coefficients |
| `G3.IsEvenVersor` | `Sandwich.lean` | none | no tie | as `G2.IsEvenVersor` |
| `G3.IsRotor` | `Sandwich.lean` | none | no tie | an even versor of magnitude 1 |
| `G3.cosine` | `Trig.lean` | `toG3_cosine`, `cosine_toG3` | same |  |
| `G3.absSin` | `Trig.lean` | `absSin_toG3`, `toG3_absSin` | same |  |
| `G2.cosine` | `Trig.lean` | `toG2_cosine`, `cosine_toG2` | same |  |
| `G2.absSin` | `Trig.lean` | `absSin_toG2`, `toG2_absSin` | same |  |
| `G2.halfwayVector` | `Versor2D.lean` | `toG2_halfwayVector` | as Python, for vectors | each vector times the magnitude of the other, added; Python requires two vectors |
| `G2.versorFromVectors` | `Versor2D.lean` | `toG2_versorFromVectors` | as Python, for vectors | `b*a` plus the product of the two magnitudes; Python requires two vectors |
| `G2.scaleNonUniform` | `VolumeChange2D.lean` | none | not in Hestenes | the stretch of the two axes, a coordinate map by definition (Python's scale_non_uniform) |

## Counts

- same: 102
- not in Hestenes: 44
- no tie: 19
- as Python, for vectors: 14
- as Hestenes, for a frame: 5
- as Hestenes, for vectors: 4
- as Hestenes, for a blade or versor: 3
- narrower: 3
- in all: 194
