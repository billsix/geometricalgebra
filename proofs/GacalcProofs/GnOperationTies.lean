import GacalcProofs.GnOperations
import GacalcProofs.GradeProjection
import GacalcProofs.Rotor
import GacalcProofs.Measures
import GacalcProofs.Cross
import GacalcProofs.HalfwayVector

/-! # Each operation of `Gn`, tied to its coordinate form in `G1.lean`, `G2.lean`, `G3.lean`

    `GnG2G3.lean` ties the algebra (the product, the sums, the grade parts, the inner, outer and
    scalar products, the reverse, the magnitude) and `GnOperations.lean` the inverse, the dual,
    the sandwich, projection, rejection and reflection. This file ties the operations whose
    coordinate forms are defined in files that those two do not import. Every tie here is stated
    for every multivector: the coordinate definition is the `Gn` definition, carried across by
    `toG1`, `toG2` or `toG3`.

    The table of every operation, its `Gn` definition and its ties is
    `tasks/reference/lean-python-operation-map.md`. -/

open Finset

namespace GacalcProofs

namespace Gn

/-! ## The scalar part -/

/-- The scalar part of a multivector of 𝒢₁ is the field `.s`. -/
theorem toG1_scalarPart (A : Gn 1) : (toG1 A).s = scalarPart A := rfl

/-- The scalar part of a multivector of 𝒢₂ is the field `.s`. -/
theorem toG2_scalarPart (A : Gn 2) : (toG2 A).s = scalarPart A := rfl

/-- The scalar part of a multivector of 𝒢₃ is the field `.s`. -/
theorem toG3_scalarPart (A : Gn 3) : (toG3 A).s = scalarPart A := rfl

/-! ## The even and odd parts -/

/-- The even part in 𝒢₂, the sum over the grades 0, 1, 2 written out: the even ones are 0 and 2. -/
theorem evenPart_two (A : Gn 2) : evenPart A = gradePart 0 A + gradePart 2 A := by
  simp [evenPart, sum_range_succ]

/-- The odd part in 𝒢₂, the sum over the grades written out: the odd one is 1. -/
theorem oddPart_two (A : Gn 2) : oddPart A = gradePart 1 A := by
  simp [oddPart, sum_range_succ]

/-- The even part in 𝒢₃, the sum over the grades 0 to 3 written out: the even ones are 0 and 2. -/
theorem evenPart_three (A : Gn 3) : evenPart A = gradePart 0 A + gradePart 2 A := by
  simp [evenPart, sum_range_succ, show ¬Even 3 from by decide]

/-- The odd part in 𝒢₃, the sum over the grades written out: the odd ones are 1 and 3. -/
theorem oddPart_three (A : Gn 3) : oddPart A = gradePart 1 A + gradePart 3 A := by
  simp [oddPart, sum_range_succ, show ¬Even 3 from by decide]

-- chain
/-- The even part crosses to `G2.evenPart`: grades 0 and 2. -/
theorem toG2_evenPart (A : Gn 2) : toG2 (evenPart A) = G2.evenPart (toG2 A) := by
  calc toG2 (evenPart A)
    -- the sum over the grades, written out: the even ones are 0 and 2
    _ = toG2 (gradePart 0 A + gradePart 2 A) := by rw [evenPart_two]
    -- a sum becomes a sum of `G2.lean`
    _ = G2.add (toG2 (gradePart 0 A)) (toG2 (gradePart 2 A)) := rfl
    -- and so do the grade parts
    _ = G2.add (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 2 (toG2 A)) := by rw [toG2_gradePart, toG2_gradePart]
    -- which is the definition of the even part there
    _ = G2.evenPart (toG2 A) := rfl

-- chain
/-- The odd part crosses to `G2.oddPart`: grade 1. -/
theorem toG2_oddPart (A : Gn 2) : toG2 (oddPart A) = G2.oddPart (toG2 A) := by
  calc toG2 (oddPart A)
    -- the sum over the grades, written out: the odd one is 1
    _ = toG2 (gradePart 1 A) := by rw [oddPart_two]
    -- the grade part becomes that of `G2.lean`
    _ = G2.rVectorPart 1 (toG2 A) := by rw [toG2_gradePart]
    -- which is the definition of the odd part there
    _ = G2.oddPart (toG2 A) := rfl

-- chain
/-- The even part crosses to `G3.evenPart`: grades 0 and 2. -/
theorem toG3_evenPart (A : Gn 3) : toG3 (evenPart A) = G3.evenPart (toG3 A) := by
  calc toG3 (evenPart A)
    -- the sum over the grades, written out: the even ones are 0 and 2
    _ = toG3 (gradePart 0 A + gradePart 2 A) := by rw [evenPart_three]
    -- a sum becomes a sum of `G3.lean`
    _ = G3.add (toG3 (gradePart 0 A)) (toG3 (gradePart 2 A)) := rfl
    -- and so do the grade parts
    _ = G3.add (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 2 (toG3 A)) := by rw [toG3_gradePart, toG3_gradePart]
    -- which is the definition of the even part there
    _ = G3.evenPart (toG3 A) := rfl

-- chain
/-- The odd part crosses to `G3.oddPart`: grades 1 and 3. -/
theorem toG3_oddPart (A : Gn 3) : toG3 (oddPart A) = G3.oddPart (toG3 A) := by
  calc toG3 (oddPart A)
    -- the sum over the grades, written out: the odd ones are 1 and 3
    _ = toG3 (gradePart 1 A + gradePart 3 A) := by rw [oddPart_three]
    -- a sum becomes a sum of `G3.lean`
    _ = G3.add (toG3 (gradePart 1 A)) (toG3 (gradePart 3 A)) := rfl
    -- and so do the grade parts
    _ = G3.add (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 3 (toG3 A)) := by rw [toG3_gradePart, toG3_gradePart]
    -- which is the definition of the odd part there
    _ = G3.oddPart (toG3 A) := rfl

/-! ## `normalize` -/

-- chain
/-- `normalize` crosses to `G2.normalize`. -/
theorem toG2_normalize (A : Gn 2) : toG2 (normalize A) = G2.normalize (toG2 A) := by
  calc toG2 (normalize A)
    -- the definition, and a multiple becomes one of `G2.lean`
    _ = G2.smul (1 / magnitude A) (toG2 A) := rfl
    -- the magnitude is that of `G2.lean`
    _ = G2.smul (1 / G2.magnitude (toG2 A)) (toG2 A) := by rw [toG2_magnitude]
    -- which is the definition of `normalize` there
    _ = G2.normalize (toG2 A) := rfl

-- chain
/-- `normalize` crosses to `G3.normalize`. -/
theorem toG3_normalize (A : Gn 3) : toG3 (normalize A) = G3.normalize (toG3 A) := by
  calc toG3 (normalize A)
    -- the definition, and a multiple becomes one of `G3.lean`
    _ = G3.smul (1 / magnitude A) (toG3 A) := rfl
    -- the magnitude is that of `G3.lean`
    _ = G3.smul (1 / G3.magnitude (toG3 A)) (toG3 A) := by rw [toG3_magnitude]
    -- which is the definition of `normalize` there
    _ = G3.normalize (toG3 A) := rfl

/-! ## The sine, the measures and the cross product -/

-- chain
/-- The sine of `Trig.lean` in `G2` is the sine of `Gn`, for any two multivectors. -/
theorem toG2_sin_between (A B : Gn 2) : G2.sin_between (toG2 A) (toG2 B) = sin_between A B := by
  calc G2.sin_between (toG2 A) (toG2 B)
    -- the definition there: the magnitude of the wedge over the two magnitudes
    _ = G2.magnitude (G2.wedge (toG2 A) (toG2 B)) / (G2.magnitude (toG2 A) * G2.magnitude (toG2 B)) := rfl
    -- the wedge there is the outer product, carried across
    _ = G2.magnitude (toG2 (outer A B)) / (G2.magnitude (toG2 A) * G2.magnitude (toG2 B)) := by
        rw [toG2_outer]
    -- each magnitude is the magnitude of `Gn`
    _ = magnitude (outer A B) / (magnitude A * magnitude B) := by
        rw [toG2_magnitude, toG2_magnitude, toG2_magnitude]
    -- which is the definition of the sine
    _ = sin_between A B := rfl

-- chain
/-- The area of `Measures.lean` in `G2` is the area of `Gn`, for any two multivectors. -/
theorem toG2_area (a b : Gn 2) : G2.area (toG2 a) (toG2 b) = area a b := by
  calc G2.area (toG2 a) (toG2 b)
    -- the definition there: the magnitude of the wedge
    _ = G2.magnitude (G2.wedge (toG2 a) (toG2 b)) := rfl
    -- the wedge there is the outer product, carried across
    _ = G2.magnitude (toG2 (outer a b)) := by rw [toG2_outer]
    -- its magnitude is the magnitude of `Gn`
    _ = magnitude (outer a b) := by rw [toG2_magnitude]
    -- which is the definition of the area
    _ = area a b := rfl

-- chain
/-- The sine of `Trig.lean` in `G3` is the sine of `Gn`, for any two multivectors. -/
theorem toG3_sin_between (A B : Gn 3) : G3.sin_between (toG3 A) (toG3 B) = sin_between A B := by
  calc G3.sin_between (toG3 A) (toG3 B)
    -- the definition there: the magnitude of the wedge over the two magnitudes
    _ = G3.magnitude (G3.wedge (toG3 A) (toG3 B)) / (G3.magnitude (toG3 A) * G3.magnitude (toG3 B)) := rfl
    -- the wedge there is the outer product, carried across
    _ = G3.magnitude (toG3 (outer A B)) / (G3.magnitude (toG3 A) * G3.magnitude (toG3 B)) := by
        rw [toG3_outer]
    -- each magnitude is the magnitude of `Gn`
    _ = magnitude (outer A B) / (magnitude A * magnitude B) := by
        rw [toG3_magnitude, toG3_magnitude, toG3_magnitude]
    -- which is the definition of the sine
    _ = sin_between A B := rfl

-- chain
/-- The area of `Measures.lean` in `G3` is the area of `Gn`, for any two multivectors. -/
theorem toG3_area (a b : Gn 3) : G3.area (toG3 a) (toG3 b) = area a b := by
  calc G3.area (toG3 a) (toG3 b)
    -- the definition there: the magnitude of the wedge
    _ = G3.magnitude (G3.wedge (toG3 a) (toG3 b)) := rfl
    -- the wedge there is the outer product, carried across
    _ = G3.magnitude (toG3 (outer a b)) := by rw [toG3_outer]
    -- its magnitude is the magnitude of `Gn`
    _ = magnitude (outer a b) := by rw [toG3_magnitude]
    -- which is the definition of the area
    _ = area a b := rfl

-- chain
/-- The volume of `Measures.lean` is the volume of `Gn`, for any three multivectors. -/
theorem toG3_volume (a b c : Gn 3) : G3.volume (toG3 a) (toG3 b) (toG3 c) = volume a b c := by
  calc G3.volume (toG3 a) (toG3 b) (toG3 c)
    -- the definition there: the magnitude of the wedge of the three
    _ = G3.magnitude (G3.wedge (G3.wedge (toG3 a) (toG3 b)) (toG3 c)) := rfl
    -- each wedge there is the outer product, carried across
    _ = G3.magnitude (toG3 (outer (outer a b) c)) := by rw [toG3_outer, toG3_outer]
    -- its magnitude is the magnitude of `Gn`
    _ = magnitude (outer (outer a b) c) := by rw [toG3_magnitude]
    -- which is the definition of the volume
    _ = volume a b c := rfl

/-- The signed area of `Measures.lean` is the signed area of `Gn`: the field `.c12` is the
    coefficient on the unit pseudoscalar of 𝒢₂. -/
theorem toG2_signedArea (a b : Gn 2) : G2.signedArea (toG2 a) (toG2 b) = signedArea a b := by
  rw [G2.signedArea, ← toG2_outer, signedArea, show (univ : Blade 2) = {0, 1} from by decide]
  rfl

/-- The signed volume of `Cross.lean` is the signed volume of `Gn`: the field `.c123` is the
    coefficient on the unit pseudoscalar of 𝒢₃. -/
theorem toG3_signedVolume (a b c : Gn 3) :
    G3.signedVolume (toG3 a) (toG3 b) (toG3 c) = signedVolume a b c := by
  rw [G3.signedVolume, ← toG3_outer, ← toG3_outer, signedVolume,
    show (univ : Blade 3) = {0, 1, 2} from by decide]
  rfl

-- chain
/-- The cross product crosses to `G3.cross`, for any two multivectors. -/
theorem toG3_cross (a b : Gn 3) : toG3 (cross a b) = G3.cross (toG3 a) (toG3 b) := by
  calc toG3 (cross a b)
    -- the definition: the dual of the outer product
    _ = toG3 (dual (outer a b)) := rfl
    -- the dual becomes the dual of `G3.lean`
    _ = G3.dual (toG3 (outer a b)) := by rw [toG3_dual]
    -- and the outer product the wedge
    _ = G3.dual (G3.wedge (toG3 a) (toG3 b)) := by rw [toG3_outer]
    -- which is the definition of the cross product there
    _ = G3.cross (toG3 a) (toG3 b) := rfl

/-! ## The halfway vector, the versor and the rotor from two vectors -/

-- chain
/-- The halfway vector crosses to `G2.bisector`. -/
theorem toG2_halfwayVector (a b : Gn 2) : toG2 (halfwayVector a b) = G2.bisector (toG2 a) (toG2 b) := by
  calc toG2 (halfwayVector a b)
    -- the definition, and a sum of multiples becomes one of `G2.lean`
    _ = G2.add (G2.smul (magnitude b) (toG2 a)) (G2.smul (magnitude a) (toG2 b)) := rfl
    -- each magnitude is the magnitude there
    _ = G2.add (G2.smul (G2.magnitude (toG2 b)) (toG2 a)) (G2.smul (G2.magnitude (toG2 a)) (toG2 b)) := by
        rw [toG2_magnitude, toG2_magnitude]
    -- which is the definition of the halfway vector there
    _ = G2.bisector (toG2 a) (toG2 b) := rfl

-- chain
/-- The unit halfway vector crosses to `G2.halfwayVectorNormalized`. -/
theorem toG2_halfwayVectorNormalized (a b : Gn 2) :
    toG2 (halfwayVectorNormalized a b) = G2.halfwayVectorNormalized (toG2 a) (toG2 b) := by
  calc toG2 (halfwayVectorNormalized a b)
    -- the definition: the halfway vector, normalized
    _ = toG2 (normalize (halfwayVector a b)) := rfl
    -- `normalize` becomes that of `G2`
    _ = G2.normalize (toG2 (halfwayVector a b)) := by rw [toG2_normalize]
    -- and the halfway vector the one there
    _ = G2.normalize (G2.bisector (toG2 a) (toG2 b)) := by rw [toG2_halfwayVector]
    -- which is the definition there
    _ = G2.halfwayVectorNormalized (toG2 a) (toG2 b) := rfl

-- chain
/-- The versor from two vectors crosses to `G2.versorFromVectors`. -/
theorem toG2_versorFromVectors (a b : Gn 2) :
    toG2 (versorFromVectors a b) = G2.versorFromVectors (toG2 a) (toG2 b) := by
  calc toG2 (versorFromVectors a b)
    -- the definition, and a sum and a multiple become those of `G2.lean`
    _ = G2.add (toG2 (b * a)) (G2.smul (magnitude a * magnitude b) (toG2 1)) := rfl
    -- the product becomes the product there, and 1 is `one`
    _ = G2.add (G2.mul (toG2 b) (toG2 a)) (G2.smul (magnitude a * magnitude b) G2.one) := by
        rw [toG2_mul, toG2_one]
    -- each magnitude is the magnitude there
    _ = G2.add (G2.mul (toG2 b) (toG2 a)) (G2.smul (G2.magnitude (toG2 a) * G2.magnitude (toG2 b)) G2.one) := by
        rw [toG2_magnitude, toG2_magnitude]
    -- which is the definition of the versor there
    _ = G2.versorFromVectors (toG2 a) (toG2 b) := rfl

-- chain
/-- The rotor from two vectors crosses to `G2.rotorFromVectors`. -/
theorem toG2_rotorFromVectors (a b : Gn 2) :
    toG2 (rotorFromVectors a b) = G2.rotorFromVectors (toG2 a) (toG2 b) := by
  calc toG2 (rotorFromVectors a b)
    -- the definition: the versor, normalized
    _ = toG2 (normalize (versorFromVectors a b)) := rfl
    -- `normalize` becomes that of `G2`
    _ = G2.normalize (toG2 (versorFromVectors a b)) := by rw [toG2_normalize]
    -- and the versor the one there
    _ = G2.normalize (G2.versorFromVectors (toG2 a) (toG2 b)) := by rw [toG2_versorFromVectors]
    -- which is the definition of the rotor there
    _ = G2.rotorFromVectors (toG2 a) (toG2 b) := rfl

-- chain
/-- The halfway vector crosses to `G3.bisector`. -/
theorem toG3_halfwayVector (a b : Gn 3) : toG3 (halfwayVector a b) = G3.bisector (toG3 a) (toG3 b) := by
  calc toG3 (halfwayVector a b)
    -- the definition, and a sum of multiples becomes one of `G3.lean`
    _ = G3.add (G3.smul (magnitude b) (toG3 a)) (G3.smul (magnitude a) (toG3 b)) := rfl
    -- each magnitude is the magnitude there
    _ = G3.add (G3.smul (G3.magnitude (toG3 b)) (toG3 a)) (G3.smul (G3.magnitude (toG3 a)) (toG3 b)) := by
        rw [toG3_magnitude, toG3_magnitude]
    -- which is the definition of the halfway vector there
    _ = G3.bisector (toG3 a) (toG3 b) := rfl

-- chain
/-- The unit halfway vector crosses to `G3.halfwayVectorNormalized`. -/
theorem toG3_halfwayVectorNormalized (a b : Gn 3) :
    toG3 (halfwayVectorNormalized a b) = G3.halfwayVectorNormalized (toG3 a) (toG3 b) := by
  calc toG3 (halfwayVectorNormalized a b)
    -- the definition: the halfway vector, normalized
    _ = toG3 (normalize (halfwayVector a b)) := rfl
    -- `normalize` becomes that of `G3`
    _ = G3.normalize (toG3 (halfwayVector a b)) := by rw [toG3_normalize]
    -- and the halfway vector the one there
    _ = G3.normalize (G3.bisector (toG3 a) (toG3 b)) := by rw [toG3_halfwayVector]
    -- which is the definition there
    _ = G3.halfwayVectorNormalized (toG3 a) (toG3 b) := rfl

-- chain
/-- The versor from two vectors crosses to `G3.versorFromVectors`. -/
theorem toG3_versorFromVectors (a b : Gn 3) :
    toG3 (versorFromVectors a b) = G3.versorFromVectors (toG3 a) (toG3 b) := by
  calc toG3 (versorFromVectors a b)
    -- the definition, and a sum and a multiple become those of `G3.lean`
    _ = G3.add (toG3 (b * a)) (G3.smul (magnitude a * magnitude b) (toG3 1)) := rfl
    -- the product becomes the product there, and 1 is `one`
    _ = G3.add (G3.mul (toG3 b) (toG3 a)) (G3.smul (magnitude a * magnitude b) G3.one) := by
        rw [toG3_mul, toG3_one]
    -- each magnitude is the magnitude there
    _ = G3.add (G3.mul (toG3 b) (toG3 a)) (G3.smul (G3.magnitude (toG3 a) * G3.magnitude (toG3 b)) G3.one) := by
        rw [toG3_magnitude, toG3_magnitude]
    -- which is the definition of the versor there
    _ = G3.versorFromVectors (toG3 a) (toG3 b) := rfl

-- chain
/-- The rotor from two vectors crosses to `G3.rotorFromVectors`. -/
theorem toG3_rotorFromVectors (a b : Gn 3) :
    toG3 (rotorFromVectors a b) = G3.rotorFromVectors (toG3 a) (toG3 b) := by
  calc toG3 (rotorFromVectors a b)
    -- the definition: the versor, normalized
    _ = toG3 (normalize (versorFromVectors a b)) := rfl
    -- `normalize` becomes that of `G3`
    _ = G3.normalize (toG3 (versorFromVectors a b)) := by rw [toG3_normalize]
    -- and the versor the one there
    _ = G3.normalize (G3.versorFromVectors (toG3 a) (toG3 b)) := by rw [toG3_versorFromVectors]
    -- which is the definition of the rotor there
    _ = G3.rotorFromVectors (toG3 a) (toG3 b) := rfl

/-! ## The grade predicates -/

/-- A bivector of `Gn 2` is a bivector of `G2.lean`: the coefficients on the blades of grades 0 and
    1 are zero. -/
theorem isBivector_toG2 {B : Gn 2} (hB : IsBivector B) : G2.IsBivector (toG2 B) :=
  ⟨hB _ (by decide), hB _ (by decide), hB _ (by decide)⟩

/-- A bivector of `Gn 3` is a bivector of `G3.lean`. -/
theorem isBivector_toG3 {B : Gn 3} (hB : IsBivector B) : G3.IsBivector (toG3 B) :=
  ⟨hB _ (by decide), hB _ (by decide), hB _ (by decide), hB _ (by decide), hB _ (by decide)⟩

/-- A trivector of `Gn 3` is a trivector of `G3.lean`. -/
theorem isTrivector_toG3 {T : Gn 3} (hT : IsTrivector T) : G3.IsTrivector (toG3 T) :=
  ⟨hT _ (by decide), hT _ (by decide), hT _ (by decide), hT _ (by decide), hT _ (by decide),
    hT _ (by decide), hT _ (by decide)⟩

end Gn

end GacalcProofs
