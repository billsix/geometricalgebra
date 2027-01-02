import GacalcProofs.GnOperations
import GacalcProofs.GradeProjection
import GacalcProofs.Rotor
import GacalcProofs.Measures
import GacalcProofs.Cross
import GacalcProofs.HalfwayVector
import GacalcProofs.Contractions
import GacalcProofs.ReciprocalFrame2D
import GacalcProofs.ReciprocalFrame3D
import GacalcProofs.Exp
import GacalcProofs.GeneralInverse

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
theorem evenPart_two (A : Gn 2) : evenPart A = rVectorPart 0 A + rVectorPart 2 A := by
  simp [evenPart, sum_range_succ]

/-- The odd part in 𝒢₂, the sum over the grades written out: the odd one is 1. -/
theorem oddPart_two (A : Gn 2) : oddPart A = rVectorPart 1 A := by
  simp [oddPart, sum_range_succ]

/-- The even part in 𝒢₃, the sum over the grades 0 to 3 written out: the even ones are 0 and 2. -/
theorem evenPart_three (A : Gn 3) : evenPart A = rVectorPart 0 A + rVectorPart 2 A := by
  simp [evenPart, sum_range_succ, show ¬Even 3 from by decide]

/-- The odd part in 𝒢₃, the sum over the grades written out: the odd ones are 1 and 3. -/
theorem oddPart_three (A : Gn 3) : oddPart A = rVectorPart 1 A + rVectorPart 3 A := by
  simp [oddPart, sum_range_succ, show ¬Even 3 from by decide]

-- chain
/-- The even part crosses to `G2.evenPart`: grades 0 and 2. -/
theorem toG2_evenPart (A : Gn 2) : toG2 (evenPart A) = G2.evenPart (toG2 A) := by
  calc toG2 (evenPart A)
    -- the sum over the grades, written out: the even ones are 0 and 2
    _ = toG2 (rVectorPart 0 A + rVectorPart 2 A) := by rw [evenPart_two]
    -- a sum becomes a sum of `G2.lean`
    _ = G2.add (toG2 (rVectorPart 0 A)) (toG2 (rVectorPart 2 A)) := rfl
    -- and so do the grade parts
    _ = G2.add (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 2 (toG2 A)) := by rw [toG2_rVectorPart, toG2_rVectorPart]
    -- which is the definition of the even part there
    _ = G2.evenPart (toG2 A) := rfl

-- chain
/-- The odd part crosses to `G2.oddPart`: grade 1. -/
theorem toG2_oddPart (A : Gn 2) : toG2 (oddPart A) = G2.oddPart (toG2 A) := by
  calc toG2 (oddPart A)
    -- the sum over the grades, written out: the odd one is 1
    _ = toG2 (rVectorPart 1 A) := by rw [oddPart_two]
    -- the grade part becomes that of `G2.lean`
    _ = G2.rVectorPart 1 (toG2 A) := by rw [toG2_rVectorPart]
    -- which is the definition of the odd part there
    _ = G2.oddPart (toG2 A) := rfl

-- chain
/-- The even part crosses to `G3.evenPart`: grades 0 and 2. -/
theorem toG3_evenPart (A : Gn 3) : toG3 (evenPart A) = G3.evenPart (toG3 A) := by
  calc toG3 (evenPart A)
    -- the sum over the grades, written out: the even ones are 0 and 2
    _ = toG3 (rVectorPart 0 A + rVectorPart 2 A) := by rw [evenPart_three]
    -- a sum becomes a sum of `G3.lean`
    _ = G3.add (toG3 (rVectorPart 0 A)) (toG3 (rVectorPart 2 A)) := rfl
    -- and so do the grade parts
    _ = G3.add (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 2 (toG3 A)) := by rw [toG3_rVectorPart, toG3_rVectorPart]
    -- which is the definition of the even part there
    _ = G3.evenPart (toG3 A) := rfl

-- chain
/-- The odd part crosses to `G3.oddPart`: grades 1 and 3. -/
theorem toG3_oddPart (A : Gn 3) : toG3 (oddPart A) = G3.oddPart (toG3 A) := by
  calc toG3 (oddPart A)
    -- the sum over the grades, written out: the odd ones are 1 and 3
    _ = toG3 (rVectorPart 1 A + rVectorPart 3 A) := by rw [oddPart_three]
    -- a sum becomes a sum of `G3.lean`
    _ = G3.add (toG3 (rVectorPart 1 A)) (toG3 (rVectorPart 3 A)) := rfl
    -- and so do the grade parts
    _ = G3.add (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 3 (toG3 A)) := by rw [toG3_rVectorPart, toG3_rVectorPart]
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
theorem toG2_absSin (A B : Gn 2) : G2.absSin (toG2 A) (toG2 B) = absSin A B := by
  calc G2.absSin (toG2 A) (toG2 B)
    -- the definition there: the magnitude of the wedge over the two magnitudes
    _ = G2.magnitude (G2.wedge (toG2 A) (toG2 B)) / (G2.magnitude (toG2 A) * G2.magnitude (toG2 B)) := rfl
    -- the wedge there is the outer product, carried across
    _ = G2.magnitude (toG2 (outer A B)) / (G2.magnitude (toG2 A) * G2.magnitude (toG2 B)) := by
        rw [toG2_outer]
    -- each magnitude is the magnitude of `Gn`
    _ = magnitude (outer A B) / (magnitude A * magnitude B) := by
        rw [toG2_magnitude, toG2_magnitude, toG2_magnitude]
    -- which is the definition of the sine
    _ = absSin A B := rfl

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
theorem toG3_absSin (A B : Gn 3) : G3.absSin (toG3 A) (toG3 B) = absSin A B := by
  calc G3.absSin (toG3 A) (toG3 B)
    -- the definition there: the magnitude of the wedge over the two magnitudes
    _ = G3.magnitude (G3.wedge (toG3 A) (toG3 B)) / (G3.magnitude (toG3 A) * G3.magnitude (toG3 B)) := rfl
    -- the wedge there is the outer product, carried across
    _ = G3.magnitude (toG3 (outer A B)) / (G3.magnitude (toG3 A) * G3.magnitude (toG3 B)) := by
        rw [toG3_outer]
    -- each magnitude is the magnitude of `Gn`
    _ = magnitude (outer A B) / (magnitude A * magnitude B) := by
        rw [toG3_magnitude, toG3_magnitude, toG3_magnitude]
    -- which is the definition of the sine
    _ = absSin A B := rfl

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
/-- The halfway vector crosses to `G2.halfwayVector`. -/
theorem toG2_halfwayVector (a b : Gn 2) : toG2 (halfwayVector a b) = G2.halfwayVector (toG2 a) (toG2 b) := by
  calc toG2 (halfwayVector a b)
    -- the definition, and a sum of multiples becomes one of `G2.lean`
    _ = G2.add (G2.smul (magnitude b) (toG2 a)) (G2.smul (magnitude a) (toG2 b)) := rfl
    -- each magnitude is the magnitude there
    _ = G2.add (G2.smul (G2.magnitude (toG2 b)) (toG2 a)) (G2.smul (G2.magnitude (toG2 a)) (toG2 b)) := by
        rw [toG2_magnitude, toG2_magnitude]
    -- which is the definition of the halfway vector there
    _ = G2.halfwayVector (toG2 a) (toG2 b) := rfl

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
    _ = G2.normalize (G2.halfwayVector (toG2 a) (toG2 b)) := by rw [toG2_halfwayVector]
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
/-- The halfway vector crosses to `G3.halfwayVector`. -/
theorem toG3_halfwayVector (a b : Gn 3) : toG3 (halfwayVector a b) = G3.halfwayVector (toG3 a) (toG3 b) := by
  calc toG3 (halfwayVector a b)
    -- the definition, and a sum of multiples becomes one of `G3.lean`
    _ = G3.add (G3.smul (magnitude b) (toG3 a)) (G3.smul (magnitude a) (toG3 b)) := rfl
    -- each magnitude is the magnitude there
    _ = G3.add (G3.smul (G3.magnitude (toG3 b)) (toG3 a)) (G3.smul (G3.magnitude (toG3 a)) (toG3 b)) := by
        rw [toG3_magnitude, toG3_magnitude]
    -- which is the definition of the halfway vector there
    _ = G3.halfwayVector (toG3 a) (toG3 b) := rfl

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
    _ = G3.normalize (G3.halfwayVector (toG3 a) (toG3 b)) := by rw [toG3_halfwayVector]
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

/-! ## The contractions -/

-- chain
/-- **The left contraction of any two multivectors of 𝒢₂** is `G2.leftContraction`: the double
    sum over grades, written out, is its definition. -/
theorem toG2_leftContraction (A B : Gn 2) :
    toG2 (leftContraction A B) = G2.leftContraction (toG2 A) (toG2 B) := by
  calc toG2 (leftContraction A B)
    -- the definition of the contraction at `n = 2`
    _ = toG2 (∑ r ∈ range 3, ∑ s ∈ range 3,
          if r ≤ s then rVectorPart (s - r) (rVectorPart r A * rVectorPart s B) else 0) := rfl
    -- the sum written out, nine terms
    _ = toG2 (((if 0 ≤ 0 then rVectorPart (0 - 0) (rVectorPart 0 A * rVectorPart 0 B) else 0)
              + (if 0 ≤ 1 then rVectorPart (1 - 0) (rVectorPart 0 A * rVectorPart 1 B) else 0)
              + (if 0 ≤ 2 then rVectorPart (2 - 0) (rVectorPart 0 A * rVectorPart 2 B) else 0))
          + ((if 1 ≤ 0 then rVectorPart (0 - 1) (rVectorPart 1 A * rVectorPart 0 B) else 0)
              + (if 1 ≤ 1 then rVectorPart (1 - 1) (rVectorPart 1 A * rVectorPart 1 B) else 0)
              + (if 1 ≤ 2 then rVectorPart (2 - 1) (rVectorPart 1 A * rVectorPart 2 B) else 0))
          + ((if 2 ≤ 0 then rVectorPart (0 - 2) (rVectorPart 2 A * rVectorPart 0 B) else 0)
              + (if 2 ≤ 1 then rVectorPart (1 - 2) (rVectorPart 2 A * rVectorPart 1 B) else 0)
              + (if 2 ≤ 2 then rVectorPart (2 - 2) (rVectorPart 2 A * rVectorPart 2 B) else 0))) := by
        rw [sum_range_three, sum_range_three, sum_range_three, sum_range_three]
    -- a pair of grades in the wrong order adds 0, and the difference of two grades is a number
    _ = toG2 ((rVectorPart 0 (rVectorPart 0 A * rVectorPart 0 B)
              + rVectorPart 1 (rVectorPart 0 A * rVectorPart 1 B)
              + rVectorPart 2 (rVectorPart 0 A * rVectorPart 2 B))
          + (0
              + rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 1 A * rVectorPart 2 B))
          + (0
              + 0
              + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B))) := rfl
    -- adding 0 changes nothing: six terms are left
    _ = toG2 ((rVectorPart 0 (rVectorPart 0 A * rVectorPart 0 B)
              + rVectorPart 1 (rVectorPart 0 A * rVectorPart 1 B)
              + rVectorPart 2 (rVectorPart 0 A * rVectorPart 2 B))
          + (rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 1 A * rVectorPart 2 B))
          + (rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B))) := by
        simp only [add_zero, zero_add]
    -- sums, grade parts and products become those of `G2.lean`
    _ = G2.add
        (G2.add
          (G2.add
            (G2.add
              (G2.rVectorPart 0 (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 0 (toG2 B))))
              (G2.rVectorPart 1 (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 1 (toG2 B)))))
            (G2.rVectorPart 2 (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 2 (toG2 B)))))
          (G2.add
            (G2.rVectorPart 0 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 1 (toG2 B))))
            (G2.rVectorPart 1 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 2 (toG2 B))))))
        (G2.rVectorPart 0 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 2 (toG2 B)))) := by
        simp only [toG2_add, toG2_rVectorPart, toG2_mul]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G2.sum [
        G2.rVectorPart 0 (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 0 (toG2 B))),
        G2.rVectorPart 1 (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 1 (toG2 B))),
        G2.rVectorPart 2 (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 2 (toG2 B))),
        G2.rVectorPart 0 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 1 (toG2 B))),
        G2.rVectorPart 1 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 2 (toG2 B))),
        G2.rVectorPart 0 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 2 (toG2 B)))] := by
        simp only [G2.sum_cons, G2.sum_nil, G2.add_assoc, G2.add_zero]
    -- which is the definition of the contraction there
    _ = G2.leftContraction (toG2 A) (toG2 B) := rfl

-- chain
/-- **The right contraction of any two multivectors of 𝒢₂** is `G2.rightContraction`: the double
    sum over grades, written out, is its definition. -/
theorem toG2_rightContraction (A B : Gn 2) :
    toG2 (rightContraction A B) = G2.rightContraction (toG2 A) (toG2 B) := by
  calc toG2 (rightContraction A B)
    -- the definition of the contraction at `n = 2`
    _ = toG2 (∑ r ∈ range 3, ∑ s ∈ range 3,
          if s ≤ r then rVectorPart (r - s) (rVectorPart r A * rVectorPart s B) else 0) := rfl
    -- the sum written out, nine terms
    _ = toG2 (((if 0 ≤ 0 then rVectorPart (0 - 0) (rVectorPart 0 A * rVectorPart 0 B) else 0)
              + (if 1 ≤ 0 then rVectorPart (0 - 1) (rVectorPart 0 A * rVectorPart 1 B) else 0)
              + (if 2 ≤ 0 then rVectorPart (0 - 2) (rVectorPart 0 A * rVectorPart 2 B) else 0))
          + ((if 0 ≤ 1 then rVectorPart (1 - 0) (rVectorPart 1 A * rVectorPart 0 B) else 0)
              + (if 1 ≤ 1 then rVectorPart (1 - 1) (rVectorPart 1 A * rVectorPart 1 B) else 0)
              + (if 2 ≤ 1 then rVectorPart (1 - 2) (rVectorPart 1 A * rVectorPart 2 B) else 0))
          + ((if 0 ≤ 2 then rVectorPart (2 - 0) (rVectorPart 2 A * rVectorPart 0 B) else 0)
              + (if 1 ≤ 2 then rVectorPart (2 - 1) (rVectorPart 2 A * rVectorPart 1 B) else 0)
              + (if 2 ≤ 2 then rVectorPart (2 - 2) (rVectorPart 2 A * rVectorPart 2 B) else 0))) := by
        rw [sum_range_three, sum_range_three, sum_range_three, sum_range_three]
    -- a pair of grades in the wrong order adds 0, and the difference of two grades is a number
    _ = toG2 ((rVectorPart 0 (rVectorPart 0 A * rVectorPart 0 B)
              + 0
              + 0)
          + (rVectorPart 1 (rVectorPart 1 A * rVectorPart 0 B)
              + rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B)
              + 0)
          + (rVectorPart 2 (rVectorPart 2 A * rVectorPart 0 B)
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 1 B)
              + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B))) := rfl
    -- adding 0 changes nothing: six terms are left
    _ = toG2 ((rVectorPart 0 (rVectorPart 0 A * rVectorPart 0 B))
          + (rVectorPart 1 (rVectorPart 1 A * rVectorPart 0 B)
              + rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B))
          + (rVectorPart 2 (rVectorPart 2 A * rVectorPart 0 B)
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 1 B)
              + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B))) := by
        simp only [add_zero]
    -- sums, grade parts and products become those of `G2.lean`
    _ = G2.add
        (G2.add
          (G2.rVectorPart 0 (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 0 (toG2 B))))
          (G2.add
            (G2.rVectorPart 1 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 0 (toG2 B))))
            (G2.rVectorPart 0 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 1 (toG2 B))))))
        (G2.add
            (G2.add
              (G2.rVectorPart 2 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 0 (toG2 B))))
              (G2.rVectorPart 1 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 1 (toG2 B)))))
            (G2.rVectorPart 0 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 2 (toG2 B))))) := by
        simp only [toG2_add, toG2_rVectorPart, toG2_mul]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G2.sum [
        G2.rVectorPart 0 (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 0 (toG2 B))),
        G2.rVectorPart 1 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 0 (toG2 B))),
        G2.rVectorPart 0 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 1 (toG2 B))),
        G2.rVectorPart 2 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 0 (toG2 B))),
        G2.rVectorPart 1 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 1 (toG2 B))),
        G2.rVectorPart 0 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 2 (toG2 B)))] := by
        simp only [G2.sum_cons, G2.sum_nil, G2.add_assoc, G2.add_zero]
    -- which is the definition of the contraction there
    _ = G2.rightContraction (toG2 A) (toG2 B) := rfl

-- chain
/-- **The left contraction of any two multivectors of 𝒢₃** is `G3.leftContraction`: the double
    sum over grades, written out, is its definition. -/
theorem toG3_leftContraction (A B : Gn 3) :
    toG3 (leftContraction A B) = G3.leftContraction (toG3 A) (toG3 B) := by
  calc toG3 (leftContraction A B)
    -- the definition of the contraction at `n = 3`
    _ = toG3 (∑ r ∈ range 4, ∑ s ∈ range 4,
          if r ≤ s then rVectorPart (s - r) (rVectorPart r A * rVectorPart s B) else 0) := rfl
    -- the sum written out, sixteen terms
    _ = toG3 (((if 0 ≤ 0 then rVectorPart (0 - 0) (rVectorPart 0 A * rVectorPart 0 B) else 0)
              + (if 0 ≤ 1 then rVectorPart (1 - 0) (rVectorPart 0 A * rVectorPart 1 B) else 0)
              + (if 0 ≤ 2 then rVectorPart (2 - 0) (rVectorPart 0 A * rVectorPart 2 B) else 0)
              + (if 0 ≤ 3 then rVectorPart (3 - 0) (rVectorPart 0 A * rVectorPart 3 B) else 0))
          + ((if 1 ≤ 0 then rVectorPart (0 - 1) (rVectorPart 1 A * rVectorPart 0 B) else 0)
              + (if 1 ≤ 1 then rVectorPart (1 - 1) (rVectorPart 1 A * rVectorPart 1 B) else 0)
              + (if 1 ≤ 2 then rVectorPart (2 - 1) (rVectorPart 1 A * rVectorPart 2 B) else 0)
              + (if 1 ≤ 3 then rVectorPart (3 - 1) (rVectorPart 1 A * rVectorPart 3 B) else 0))
          + ((if 2 ≤ 0 then rVectorPart (0 - 2) (rVectorPart 2 A * rVectorPart 0 B) else 0)
              + (if 2 ≤ 1 then rVectorPart (1 - 2) (rVectorPart 2 A * rVectorPart 1 B) else 0)
              + (if 2 ≤ 2 then rVectorPart (2 - 2) (rVectorPart 2 A * rVectorPart 2 B) else 0)
              + (if 2 ≤ 3 then rVectorPart (3 - 2) (rVectorPart 2 A * rVectorPart 3 B) else 0))
          + ((if 3 ≤ 0 then rVectorPart (0 - 3) (rVectorPart 3 A * rVectorPart 0 B) else 0)
              + (if 3 ≤ 1 then rVectorPart (1 - 3) (rVectorPart 3 A * rVectorPart 1 B) else 0)
              + (if 3 ≤ 2 then rVectorPart (2 - 3) (rVectorPart 3 A * rVectorPart 2 B) else 0)
              + (if 3 ≤ 3 then rVectorPart (3 - 3) (rVectorPart 3 A * rVectorPart 3 B) else 0))) := by
        rw [sum_range_four, sum_range_four, sum_range_four, sum_range_four, sum_range_four]
    -- a pair of grades in the wrong order adds 0, and the difference of two grades is a number
    _ = toG3 ((rVectorPart 0 (rVectorPart 0 A * rVectorPart 0 B)
              + rVectorPart 1 (rVectorPart 0 A * rVectorPart 1 B)
              + rVectorPart 2 (rVectorPart 0 A * rVectorPart 2 B)
              + rVectorPart 3 (rVectorPart 0 A * rVectorPart 3 B))
          + (0
              + rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 1 A * rVectorPart 2 B)
              + rVectorPart 2 (rVectorPart 1 A * rVectorPart 3 B))
          + (0
              + 0
              + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B)
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 3 B))
          + (0
              + 0
              + 0
              + rVectorPart 0 (rVectorPart 3 A * rVectorPart 3 B))) := rfl
    -- adding 0 changes nothing: ten terms are left
    _ = toG3 ((rVectorPart 0 (rVectorPart 0 A * rVectorPart 0 B)
              + rVectorPart 1 (rVectorPart 0 A * rVectorPart 1 B)
              + rVectorPart 2 (rVectorPart 0 A * rVectorPart 2 B)
              + rVectorPart 3 (rVectorPart 0 A * rVectorPart 3 B))
          + (rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 1 A * rVectorPart 2 B)
              + rVectorPart 2 (rVectorPart 1 A * rVectorPart 3 B))
          + (rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B)
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 3 B))
          + (rVectorPart 0 (rVectorPart 3 A * rVectorPart 3 B))) := by
        simp only [add_zero, zero_add]
    -- sums, grade parts and products become those of `G3.lean`
    _ = G3.add
        (G3.add
          (G3.add
            (G3.add
            (G3.add
              (G3.add
                (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 0 (toG3 B))))
                (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 1 (toG3 B)))))
              (G3.rVectorPart 2 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart 3 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 3 (toG3 B)))))
            (G3.add
            (G3.add
              (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 1 (toG3 B))))
              (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart 2 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 3 (toG3 B))))))
          (G3.add
            (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 2 (toG3 B))))
            (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 3 (toG3 B))))))
        (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 3 (toG3 B)))) := by
        simp only [toG3_add, toG3_rVectorPart, toG3_mul]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G3.sum [
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 0 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart 2 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart 3 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 3 (toG3 B))),
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart 2 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 3 (toG3 B))),
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 3 (toG3 B))),
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 3 (toG3 B)))] := by
        simp only [G3.sum_cons, G3.sum_nil, G3.add_assoc, G3.add_zero]
    -- which is the definition of the contraction there
    _ = G3.leftContraction (toG3 A) (toG3 B) := rfl

-- chain
/-- **The right contraction of any two multivectors of 𝒢₃** is `G3.rightContraction`: the double
    sum over grades, written out, is its definition. -/
theorem toG3_rightContraction (A B : Gn 3) :
    toG3 (rightContraction A B) = G3.rightContraction (toG3 A) (toG3 B) := by
  calc toG3 (rightContraction A B)
    -- the definition of the contraction at `n = 3`
    _ = toG3 (∑ r ∈ range 4, ∑ s ∈ range 4,
          if s ≤ r then rVectorPart (r - s) (rVectorPart r A * rVectorPart s B) else 0) := rfl
    -- the sum written out, sixteen terms
    _ = toG3 (((if 0 ≤ 0 then rVectorPart (0 - 0) (rVectorPart 0 A * rVectorPart 0 B) else 0)
              + (if 1 ≤ 0 then rVectorPart (0 - 1) (rVectorPart 0 A * rVectorPart 1 B) else 0)
              + (if 2 ≤ 0 then rVectorPart (0 - 2) (rVectorPart 0 A * rVectorPart 2 B) else 0)
              + (if 3 ≤ 0 then rVectorPart (0 - 3) (rVectorPart 0 A * rVectorPart 3 B) else 0))
          + ((if 0 ≤ 1 then rVectorPart (1 - 0) (rVectorPart 1 A * rVectorPart 0 B) else 0)
              + (if 1 ≤ 1 then rVectorPart (1 - 1) (rVectorPart 1 A * rVectorPart 1 B) else 0)
              + (if 2 ≤ 1 then rVectorPart (1 - 2) (rVectorPart 1 A * rVectorPart 2 B) else 0)
              + (if 3 ≤ 1 then rVectorPart (1 - 3) (rVectorPart 1 A * rVectorPart 3 B) else 0))
          + ((if 0 ≤ 2 then rVectorPart (2 - 0) (rVectorPart 2 A * rVectorPart 0 B) else 0)
              + (if 1 ≤ 2 then rVectorPart (2 - 1) (rVectorPart 2 A * rVectorPart 1 B) else 0)
              + (if 2 ≤ 2 then rVectorPart (2 - 2) (rVectorPart 2 A * rVectorPart 2 B) else 0)
              + (if 3 ≤ 2 then rVectorPart (2 - 3) (rVectorPart 2 A * rVectorPart 3 B) else 0))
          + ((if 0 ≤ 3 then rVectorPart (3 - 0) (rVectorPart 3 A * rVectorPart 0 B) else 0)
              + (if 1 ≤ 3 then rVectorPart (3 - 1) (rVectorPart 3 A * rVectorPart 1 B) else 0)
              + (if 2 ≤ 3 then rVectorPart (3 - 2) (rVectorPart 3 A * rVectorPart 2 B) else 0)
              + (if 3 ≤ 3 then rVectorPart (3 - 3) (rVectorPart 3 A * rVectorPart 3 B) else 0))) := by
        rw [sum_range_four, sum_range_four, sum_range_four, sum_range_four, sum_range_four]
    -- a pair of grades in the wrong order adds 0, and the difference of two grades is a number
    _ = toG3 ((rVectorPart 0 (rVectorPart 0 A * rVectorPart 0 B)
              + 0
              + 0
              + 0)
          + (rVectorPart 1 (rVectorPart 1 A * rVectorPart 0 B)
              + rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B)
              + 0
              + 0)
          + (rVectorPart 2 (rVectorPart 2 A * rVectorPart 0 B)
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 1 B)
              + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B)
              + 0)
          + (rVectorPart 3 (rVectorPart 3 A * rVectorPart 0 B)
              + rVectorPart 2 (rVectorPart 3 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 3 A * rVectorPart 2 B)
              + rVectorPart 0 (rVectorPart 3 A * rVectorPart 3 B))) := rfl
    -- adding 0 changes nothing: ten terms are left
    _ = toG3 ((rVectorPart 0 (rVectorPart 0 A * rVectorPart 0 B))
          + (rVectorPart 1 (rVectorPart 1 A * rVectorPart 0 B)
              + rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B))
          + (rVectorPart 2 (rVectorPart 2 A * rVectorPart 0 B)
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 1 B)
              + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B))
          + (rVectorPart 3 (rVectorPart 3 A * rVectorPart 0 B)
              + rVectorPart 2 (rVectorPart 3 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 3 A * rVectorPart 2 B)
              + rVectorPart 0 (rVectorPart 3 A * rVectorPart 3 B))) := by
        simp only [add_zero]
    -- sums, grade parts and products become those of `G3.lean`
    _ = G3.add
        (G3.add
          (G3.add
            (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 0 (toG3 B))))
            (G3.add
            (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 0 (toG3 B))))
            (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 1 (toG3 B))))))
          (G3.add
            (G3.add
              (G3.rVectorPart 2 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 0 (toG3 B))))
              (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 1 (toG3 B)))))
            (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 2 (toG3 B))))))
        (G3.add
            (G3.add
              (G3.add
                (G3.rVectorPart 3 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 0 (toG3 B))))
                (G3.rVectorPart 2 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 1 (toG3 B)))))
              (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 3 (toG3 B))))) := by
        simp only [toG3_add, toG3_rVectorPart, toG3_mul]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G3.sum [
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 0 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 0 (toG3 B))),
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart 2 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 0 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart 3 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 0 (toG3 B))),
        G3.rVectorPart 2 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 3 (toG3 B)))] := by
        simp only [G3.sum_cons, G3.sum_nil, G3.add_assoc, G3.add_zero]
    -- which is the definition of the contraction there
    _ = G3.rightContraction (toG3 A) (toG3 B) := rfl

/-! ## The reciprocal frame and the map of a frame -/

-- chain
/-- The reciprocal vector of index 0 of a frame of 2 crosses to `G2.recip1`. -/
theorem toG2_recip1 (a1 a2 : Gn 2) :
    toG2 (reciprocalVector [a1, a2] 0) = G2.recip1 (toG2 a1) (toG2 a2) := by
  calc toG2 (reciprocalVector [a1, a2] 0)
    -- the definition: the sign, the outer product of the others, the inverse of that of all
    _ = toG2 (((-1 : ℝ) ^ 0) • (a2 * inverse (outer a1 a2))) := rfl
    -- the sign is `(−1)^0 = 1`
    _ = toG2 ((1 : ℝ) • (a2 * inverse (outer a1 a2))) := by rw [pow_zero]
    -- and multiplying by 1 changes nothing
    _ = toG2 (a2 * inverse (outer a1 a2)) := by rw [one_smul]
    -- the product, the inverse and the outer products become those of `G2.lean`
    _ = G2.mul (toG2 a2) (G2.inverse (G2.wedge (toG2 a1) (toG2 a2))) := by
        rw [toG2_mul, toG2_inverse, toG2_outer]
    -- which is the definition there
    _ = G2.recip1 (toG2 a1) (toG2 a2) := rfl

-- chain
/-- The reciprocal vector of index 1 of a frame of 2 crosses to `G2.recip2`. -/
theorem toG2_recip2 (a1 a2 : Gn 2) :
    toG2 (reciprocalVector [a1, a2] 1) = G2.recip2 (toG2 a1) (toG2 a2) := by
  calc toG2 (reciprocalVector [a1, a2] 1)
    -- the definition: the sign, the outer product of the others, the inverse of that of all
    _ = toG2 (((-1 : ℝ) ^ 1) • (a1 * inverse (outer a1 a2))) := rfl
    -- the sign is `(−1)^1 = −1`
    _ = toG2 ((-1 : ℝ) • (a1 * inverse (outer a1 a2))) := by rw [pow_one]
    -- the product, the inverse and the outer products become those of `G2.lean`
    _ = G2.smul (-1) (G2.mul (toG2 a1) (G2.inverse (G2.wedge (toG2 a1) (toG2 a2)))) := by
        rw [toG2_smul, toG2_mul, toG2_inverse, toG2_outer]
    -- which is the definition there
    _ = G2.recip2 (toG2 a1) (toG2 a2) := rfl

/-- The map of a frame of 2 crosses to `G2.frameMap`. -/
theorem toG2_frameMap (a1 a2 x : Gn 2) :
    toG2 (frameMap ![a1, a2] x) = G2.frameMap (toG2 a1) (toG2 a2) (toG2 x) := by
  rw [frameMap, Fin.sum_univ_two, G2.frameMap, ← toG2_e1, ← toG2_e2, toG2_scalarProduct, toG2_scalarProduct]
  rfl

/-- The inverse by the reciprocal frame crosses to `G2.invReciprocal`. -/
theorem toG2_invReciprocal (a1 a2 y : Gn 2) :
    toG2 (invReciprocal ![a1, a2] y) = G2.invReciprocal (toG2 a1) (toG2 a2) (toG2 y) := by
  rw [invReciprocal, Fin.sum_univ_two, G2.invReciprocal, ← toG2_recip1, ← toG2_recip2, toG2_scalarProduct, toG2_scalarProduct, ← toG2_e1, ← toG2_e2]
  rfl

-- chain
/-- The reciprocal vector of index 0 of a frame of 3 crosses to `G3.recip1`. -/
theorem toG3_recip1 (a1 a2 a3 : Gn 3) :
    toG3 (reciprocalVector [a1, a2, a3] 0) = G3.recip1 (toG3 a1) (toG3 a2) (toG3 a3) := by
  calc toG3 (reciprocalVector [a1, a2, a3] 0)
    -- the definition: the sign, the outer product of the others, the inverse of that of all
    _ = toG3 (((-1 : ℝ) ^ 0) • ((outer a2 a3) * inverse (outer (outer a1 a2) a3))) := rfl
    -- the sign is `(−1)^0 = 1`
    _ = toG3 ((1 : ℝ) • ((outer a2 a3) * inverse (outer (outer a1 a2) a3))) := by rw [pow_zero]
    -- and multiplying by 1 changes nothing
    _ = toG3 ((outer a2 a3) * inverse (outer (outer a1 a2) a3)) := by rw [one_smul]
    -- the product, the inverse and the outer products become those of `G3.lean`
    _ = G3.mul (G3.wedge (toG3 a2) (toG3 a3)) (G3.inverse (G3.wedge (G3.wedge (toG3 a1) (toG3 a2)) (toG3 a3))) := by
        rw [toG3_mul, toG3_inverse, toG3_outer, toG3_outer, toG3_outer]
    -- which is the definition there
    _ = G3.recip1 (toG3 a1) (toG3 a2) (toG3 a3) := rfl

-- chain
/-- The reciprocal vector of index 1 of a frame of 3 crosses to `G3.recip2`. -/
theorem toG3_recip2 (a1 a2 a3 : Gn 3) :
    toG3 (reciprocalVector [a1, a2, a3] 1) = G3.recip2 (toG3 a1) (toG3 a2) (toG3 a3) := by
  calc toG3 (reciprocalVector [a1, a2, a3] 1)
    -- the definition: the sign, the outer product of the others, the inverse of that of all
    _ = toG3 (((-1 : ℝ) ^ 1) • ((outer a1 a3) * inverse (outer (outer a1 a2) a3))) := rfl
    -- the sign is `(−1)^1 = −1`
    _ = toG3 ((-1 : ℝ) • ((outer a1 a3) * inverse (outer (outer a1 a2) a3))) := by rw [pow_one]
    -- the product, the inverse and the outer products become those of `G3.lean`
    _ = G3.smul (-1) (G3.mul (G3.wedge (toG3 a1) (toG3 a3)) (G3.inverse (G3.wedge (G3.wedge (toG3 a1) (toG3 a2)) (toG3 a3)))) := by
        rw [toG3_smul, toG3_mul, toG3_inverse, toG3_outer, toG3_outer, toG3_outer]
    -- which is the definition there
    _ = G3.recip2 (toG3 a1) (toG3 a2) (toG3 a3) := rfl

-- chain
/-- The reciprocal vector of index 2 of a frame of 3 crosses to `G3.recip3`. -/
theorem toG3_recip3 (a1 a2 a3 : Gn 3) :
    toG3 (reciprocalVector [a1, a2, a3] 2) = G3.recip3 (toG3 a1) (toG3 a2) (toG3 a3) := by
  calc toG3 (reciprocalVector [a1, a2, a3] 2)
    -- the definition: the sign, the outer product of the others, the inverse of that of all
    _ = toG3 (((-1 : ℝ) ^ 2) • ((outer a1 a2) * inverse (outer (outer a1 a2) a3))) := rfl
    -- the sign is `(−1)^2 = 1`
    _ = toG3 ((1 : ℝ) • ((outer a1 a2) * inverse (outer (outer a1 a2) a3))) := by rw [neg_one_sq]
    -- and multiplying by 1 changes nothing
    _ = toG3 ((outer a1 a2) * inverse (outer (outer a1 a2) a3)) := by rw [one_smul]
    -- the product, the inverse and the outer products become those of `G3.lean`
    _ = G3.mul (G3.wedge (toG3 a1) (toG3 a2)) (G3.inverse (G3.wedge (G3.wedge (toG3 a1) (toG3 a2)) (toG3 a3))) := by
        rw [toG3_mul, toG3_inverse, toG3_outer, toG3_outer, toG3_outer]
    -- which is the definition there
    _ = G3.recip3 (toG3 a1) (toG3 a2) (toG3 a3) := rfl

/-- The map of a frame of 3 crosses to `G3.frameMap`. -/
theorem toG3_frameMap (a1 a2 a3 x : Gn 3) :
    toG3 (frameMap ![a1, a2, a3] x) = G3.frameMap (toG3 a1) (toG3 a2) (toG3 a3) (toG3 x) := by
  rw [frameMap, Fin.sum_univ_three, G3.frameMap, G3.comb, ← toG3_e1, ← toG3_e2, ← toG3_e3, toG3_scalarProduct, toG3_scalarProduct, toG3_scalarProduct]
  rfl

/-- The inverse by the reciprocal frame crosses to `G3.invReciprocal`. -/
theorem toG3_invReciprocal (a1 a2 a3 y : Gn 3) :
    toG3 (invReciprocal ![a1, a2, a3] y) = G3.invReciprocal (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y) := by
  rw [invReciprocal, Fin.sum_univ_three, G3.invReciprocal, G3.comb, ← toG3_recip1, ← toG3_recip2, ← toG3_recip3, toG3_scalarProduct, toG3_scalarProduct, toG3_scalarProduct, ← toG3_e1, ← toG3_e2, ← toG3_e3]
  rfl

/-! ## The exponential of a bivector -/

/-- The exponential of the bivector `θ*e₁₂` of 𝒢₂ crosses to `G2.expBivector θ`: its magnitude is
    `|θ|`, and `cos(|θ|) = cos(θ)`, `(sin(|θ|)/|θ|)*θ = sin(θ)`. -/
theorem toG2_expBlade (θ : ℝ) : toG2 (expBlade (θ • e ({0, 1} : Blade 2))) = G2.expBivector θ := by
  have hmag : magnitude (θ • e ({0, 1} : Blade 2)) = |θ| := by
    rw [← toG2_magnitude, toG2_smul, toG2_e12, G2.magnitude, ← Real.sqrt_sq_eq_abs]
    congr 1
    simp [G2.magnitudeSquared, G2.smul, G2.e_12, G2.mul_table, G2.reverse_table]
    ring
  rw [expBlade, hmag, toG2_add, toG2_smul, toG2_smul, toG2_smul, toG2_one, toG2_e12, Real.cos_abs]
  rcases eq_or_ne θ 0 with rfl | hθ
  · ext <;> simp [G2.expBivector, fullAngleRotor, G2.add, G2.smul, G2.one, G2.e_12]
  · have h : Real.sin |θ| / |θ| * θ = Real.sin θ := by
      rcases abs_cases θ with ⟨h, _⟩ | ⟨h, _⟩ <;> rw [h]
      · field_simp
      · rw [Real.sin_neg]
        field_simp
    ext <;> simp [G2.expBivector, fullAngleRotor, G2.add, G2.smul, G2.one, G2.e_12, h]

/-- The exponential of a bivector of 𝒢₃ crosses to `G3.expBivectorGeneral` of its three
    coordinates: its magnitude is the square root of the sum of their squares. -/
theorem toG3_expBlade {B : Gn 3} (hB : IsBivector B) :
    toG3 (expBlade B)
      = G3.expBivectorGeneral (toG3 B).c12 (toG3 B).c13 (toG3 B).c23 := by
  have hcoords := G3.eq_bivector_of_isBivector (isBivector_toG3 hB)
  have hsq : G3.magnitudeSquared (toG3 B) = (toG3 B).c12 ^ 2 + (toG3 B).c13 ^ 2 + (toG3 B).c23 ^ 2 := by
    obtain ⟨hs, h1, h2, h3, h123⟩ := isBivector_toG3 hB
    simp [G3.magnitudeSquared, G3.mul_table, G3.reverse_table, hs, h1, h2, h3, h123]
    ring
  have hmag : magnitude B
      = Real.sqrt ((toG3 B).c12 ^ 2 + (toG3 B).c13 ^ 2 + (toG3 B).c23 ^ 2) := by
    rw [← toG3_magnitude, G3.magnitude, hsq]
  rw [expBlade, hmag, toG3_add, toG3_smul, toG3_smul, toG3_one, G3.expBivectorGeneral, ← hcoords]

/-- The exponential of `θ*e₁₂` in 𝒢₃ crosses to `G3.expBivector12 θ`. Its magnitude is `|θ|`, and
    the sign of `θ` cancels between `sin(|θ|)` and `|θ|`. -/
theorem toG3_expBlade_e12 (θ : ℝ) :
    toG3 (expBlade (θ • e ({0, 1} : Blade 3))) = G3.expBivector12 θ := by
  have hmag : magnitude (θ • e ({0, 1} : Blade 3)) = |θ| := by
    rw [← toG3_magnitude, toG3_smul, toG3_e12, G3.magnitude, ← Real.sqrt_sq_eq_abs]
    congr 1
    simp [G3.magnitudeSquared, G3.smul, G3.e_12, G3.mul_table, G3.reverse_table]
    ring
  rw [expBlade, hmag, toG3_add, toG3_smul, toG3_smul, toG3_smul, toG3_one, toG3_e12, Real.cos_abs]
  rcases eq_or_ne θ 0 with rfl | hθ
  · ext <;> simp [G3.expBivector12, G3.add, G3.smul, G3.one, G3.e_12]
  · have h : Real.sin |θ| / |θ| * θ = Real.sin θ := by
      rcases abs_cases θ with ⟨h, _⟩ | ⟨h, _⟩ <;> rw [h]
      · field_simp
      · rw [Real.sin_neg]
        field_simp
    ext <;> simp [G3.expBivector12, G3.add, G3.smul, G3.one, G3.e_12, h]

/-! ## The unit bivector of a plane, and its half-angle rotor -/

-- chain
/-- The unit bivector of the plane of two vectors crosses to `G3.unitPlane`. -/
theorem toG3_unitPlane (a b : Gn 3) : toG3 (unitPlane a b) = G3.unitPlane (toG3 a) (toG3 b) := by
  calc toG3 (unitPlane a b)
    -- the definition: the wedge, normalized
    _ = toG3 (normalize (outer a b)) := rfl
    -- `normalize` becomes that of `G3`
    _ = G3.normalize (toG3 (outer a b)) := by rw [toG3_normalize]
    -- and the outer product the wedge of `G3`
    _ = G3.normalize (G3.wedge (toG3 a) (toG3 b)) := by rw [toG3_outer]
    -- which is the definition there
    _ = G3.unitPlane (toG3 a) (toG3 b) := rfl

-- chain
/-- The half-angle rotor of a plane crosses to `G3.planeRotor`. -/
theorem toG3_planeRotor (θ : ℝ) (i : Gn 3) : toG3 (planeRotor θ i) = G3.planeRotor θ (toG3 i) := by
  calc toG3 (planeRotor θ i)
    -- the definition
    _ = toG3 (Real.cos (θ / 2) • 1 + (-Real.sin (θ / 2)) • i) := rfl
    -- a sum and its multiples become those of `G3`
    _ = G3.add (G3.smul (Real.cos (θ / 2)) (toG3 1)) (G3.smul (-Real.sin (θ / 2)) (toG3 i)) := rfl
    -- and so does 1
    _ = G3.add (G3.smul (Real.cos (θ / 2)) G3.one) (G3.smul (-Real.sin (θ / 2)) (toG3 i)) := by
        rw [toG3_one]
    -- which is the definition there
    _ = G3.planeRotor θ (toG3 i) := rfl

/-! ## The grade involution and the rotor sandwich -/

/-- The grade involution crosses to `G2.involute`: a sign on the two vector coefficients. -/
theorem toG2_involute (A : Gn 2) : toG2 (involute A) = G2.involute (toG2 A) := by
  ext <;> simp [toG2, involute, G2.involute]

/-- The grade involution crosses to `G3.involute`: a sign on the vector and trivector
    coefficients. -/
theorem toG3_involute (A : Gn 3) : toG3 (involute A) = G3.involute (toG3 A) := by
  ext <;> simp [toG3, involute, G3.involute]
  norm_num

-- chain
/-- The rotor sandwich crosses to `G2.rotorSandwich`. -/
theorem toG2_rotorSandwich (R A : Gn 2) :
    toG2 (rotorSandwich R A) = G2.rotorSandwich (toG2 R) (toG2 A) := by
  calc toG2 (rotorSandwich R A)
    -- the definition
    _ = toG2 (R * A * reverse R) := rfl
    -- the outer product of the two becomes `G2.mul`
    _ = G2.mul (toG2 (R * A)) (toG2 (reverse R)) := by rw [toG2_mul]
    -- and so does the inner one
    _ = G2.mul (G2.mul (toG2 R) (toG2 A)) (toG2 (reverse R)) := by rw [toG2_mul]
    -- the reverse becomes that of `G2`
    _ = G2.mul (G2.mul (toG2 R) (toG2 A)) (G2.reverse (toG2 R)) := by rw [toG2_reverse]
    -- which is the definition there
    _ = G2.rotorSandwich (toG2 R) (toG2 A) := rfl

-- chain
/-- The rotor sandwich crosses to `G3.rotorSandwich`. -/
theorem toG3_rotorSandwich (R A : Gn 3) :
    toG3 (rotorSandwich R A) = G3.rotorSandwich (toG3 R) (toG3 A) := by
  calc toG3 (rotorSandwich R A)
    -- the definition
    _ = toG3 (R * A * reverse R) := rfl
    -- the outer product of the two becomes `G3.mul`
    _ = G3.mul (toG3 (R * A)) (toG3 (reverse R)) := by rw [toG3_mul]
    -- and so does the inner one
    _ = G3.mul (G3.mul (toG3 R) (toG3 A)) (toG3 (reverse R)) := by rw [toG3_mul]
    -- the reverse becomes that of `G3`
    _ = G3.mul (G3.mul (toG3 R) (toG3 A)) (G3.reverse (toG3 R)) := by rw [toG3_reverse]
    -- which is the definition there
    _ = G3.rotorSandwich (toG3 R) (toG3 A) := rfl

/-! ## The orthogonal frame, and the inverse by peeling -/

/-- The orthogonal frame of 2 vectors in `G2`. -/
theorem toG2_orthogonalFrame (a1 a2 : Gn 2) :
    (orthogonalFrame [a1, a2]).map toG2 = [toG2 a1, G2.reject (toG2 a1) (toG2 a2)] := by
  simp [orthogonalFrame, toG2_reject]

/-- The orthogonal frame of 3 vectors in `G3`: the third is rejected from the first two in turn. -/
theorem toG3_orthogonalFrame (a1 a2 a3 : Gn 3) :
    (orthogonalFrame [a1, a2, a3]).map toG3 =
      [toG3 a1, G3.reject (toG3 a1) (toG3 a2),
        G3.reject (G3.reject (toG3 a1) (toG3 a2)) (G3.reject (toG3 a1) (toG3 a3))] := by
  simp [orthogonalFrame, toG3_reject]

/-- The second orthogonal vector of a frame of 2. -/
theorem toG2_orthogonalVector_one (a1 a2 : Gn 2) :
    toG2 (orthogonalVector [a1, a2] 1) = G2.reject (toG2 a1) (toG2 a2) := toG2_reject a1 a2

/-- The second orthogonal vector of a frame of 3. -/
theorem toG3_orthogonalVector_one (a1 a2 a3 : Gn 3) :
    toG3 (orthogonalVector [a1, a2, a3] 1) = G3.reject (toG3 a1) (toG3 a2) := toG3_reject a1 a2

/-- The third orthogonal vector of a frame of 3: the plane of the first two is rejected. -/
theorem toG3_orthogonalVector_two (a1 a2 a3 : Gn 3) :
    toG3 (orthogonalVector [a1, a2, a3] 2) =
      G3.reject (G3.wedge (toG3 a1) (toG3 a2)) (toG3 a3) := by
  rw [show orthogonalVector [a1, a2, a3] 2 = reject (outer a1 a2) a3 from rfl, toG3_reject, toG3_outer]

/-- Hestenes' second vector of a frame of 2, the left side of `G2.hestenes_second`. -/
theorem toG2_orthogonalVectorHestenes_one (a1 a2 : Gn 2) :
    toG2 (orthogonalVectorHestenes [a1, a2] 1) =
      G2.mul (G2.reverse (toG2 a1)) (G2.wedge (toG2 a1) (toG2 a2)) := by
  rw [show orthogonalVectorHestenes [a1, a2] 1 = reverse a1 * outer a1 a2 from rfl, toG2_mul,
    toG2_reverse, toG2_outer]

/-- Hestenes' third vector of a frame of 3, the left side of `G3.hestenes_third`. -/
theorem toG3_orthogonalVectorHestenes_two (a1 a2 a3 : Gn 3) :
    toG3 (orthogonalVectorHestenes [a1, a2, a3] 2) =
      G3.mul (G3.reverse (G3.wedge (toG3 a1) (toG3 a2))) (G3.vol3 (toG3 a1) (toG3 a2) (toG3 a3)) := by
  rw [show orthogonalVectorHestenes [a1, a2, a3] 2
      = reverse (outer a1 a2) * outer (outer a1 a2) a3 from rfl, toG3_mul, toG3_reverse, toG3_outer,
    toG3_outer, toG3_outer, G3.vol3]

/-- The second vector with the inverse, of a frame of 2, the left side of
    `G2.hestenes_inverse_second`. -/
theorem toG2_orthogonalVectorHestenesInverse_one (a1 a2 : Gn 2) :
    toG2 (orthogonalVectorHestenesInverse [a1, a2] 1) =
      G2.mul (G2.inverse (toG2 a1)) (G2.wedge (toG2 a1) (toG2 a2)) := by
  rw [show orthogonalVectorHestenesInverse [a1, a2] 1 = inverse a1 * outer a1 a2 from rfl, toG2_mul,
    toG2_inverse, toG2_outer]

/-- The third vector with the inverse, of a frame of 3, the left side of
    `G3.hestenes_inverse_third`. -/
theorem toG3_orthogonalVectorHestenesInverse_two (a1 a2 a3 : Gn 3) :
    toG3 (orthogonalVectorHestenesInverse [a1, a2, a3] 2) =
      G3.mul (G3.inverse (G3.wedge (toG3 a1) (toG3 a2))) (G3.vol3 (toG3 a1) (toG3 a2) (toG3 a3)) := by
  rw [show orthogonalVectorHestenesInverse [a1, a2, a3] 2
      = inverse (outer a1 a2) * outer (outer a1 a2) a3 from rfl, toG3_mul, toG3_inverse, toG3_outer,
    toG3_outer, toG3_outer, G3.vol3]

/-- **The peel's coordinates in 𝒢₂** are `G2.peelFirst` and `G2.peelLast`. -/
theorem peelCoordinates_eq_peel_toG2 (a1 a2 y : Gn 2) :
    peelCoordinates [a1, a2] 2 y =
      [G2.peelFirst (toG2 a1) (toG2 a2) (toG2 y), G2.peelLast (toG2 a1) (toG2 a2) (toG2 y)] := by
  have h2 : scalarProduct (orthogonalVector [a1, a2] 1) y / magnitudeSquared (orthogonalVector [a1, a2] 1)
      = G2.peelLast (toG2 a1) (toG2 a2) (toG2 y) := by
    rw [G2.peelLast, ← toG2_orthogonalVector_one, toG2_scalarProduct, toG2_magnitudeSquared]
  have h1 : scalarProduct a1 (y - G2.peelLast (toG2 a1) (toG2 a2) (toG2 y) • a2) / magnitudeSquared a1
      = G2.peelFirst (toG2 a1) (toG2 a2) (toG2 y) := by
    rw [G2.peelFirst, ← toG2_smul, ← toG2_sub, toG2_scalarProduct, toG2_magnitudeSquared]
  rw [← h1, ← h2]
  rfl

/-- **The peel's coordinates in 𝒢₃** are `G3.peelFirst`, `G3.peelMid` and `G3.peelLast`. -/
theorem peelCoordinates_eq_peel_toG3 (a1 a2 a3 y : Gn 3) :
    peelCoordinates [a1, a2, a3] 3 y =
      [G3.peelFirst (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y),
        G3.peelMid (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y),
        G3.peelLast (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y)] := by
  have h3 : scalarProduct (orthogonalVector [a1, a2, a3] 2) y
        / magnitudeSquared (orthogonalVector [a1, a2, a3] 2)
      = G3.peelLast (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y) := by
    rw [G3.peelLast, ← toG3_orthogonalVector_two, toG3_scalarProduct, toG3_magnitudeSquared]
  have h2 : scalarProduct (orthogonalVector [a1, a2, a3] 1)
          (y - G3.peelLast (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y) • a3)
        / magnitudeSquared (orthogonalVector [a1, a2, a3] 1)
      = G3.peelMid (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y) := by
    rw [G3.peelMid, ← toG3_orthogonalVector_one a1 a2 a3, ← toG3_smul, ← toG3_sub, toG3_scalarProduct,
      toG3_magnitudeSquared]
  have h1 : scalarProduct a1 (y - G3.peelLast (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y) • a3
          - G3.peelMid (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y) • a2) / magnitudeSquared a1
      = G3.peelFirst (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y) := by
    rw [G3.peelFirst, ← toG3_smul, ← toG3_sub, ← toG3_smul, ← toG3_sub, toG3_scalarProduct,
      toG3_magnitudeSquared]
  rw [← h1, ← h2, ← h3]
  rfl

/-- The inverse by peeling crosses to `G2.invPeel`. -/
theorem toG2_invPeel (a1 a2 y : Gn 2) :
    toG2 (invPeel ![a1, a2] y) = G2.invPeel (toG2 a1) (toG2 a2) (toG2 y) := by
  rw [invPeel, Fin.sum_univ_two, show List.ofFn ![a1, a2] = [a1, a2] from rfl, peelCoordinates_eq_peel_toG2,
    G2.invPeel, ← toG2_e1, ← toG2_e2]
  rfl

/-- The inverse by peeling crosses to `G3.invPeel`. -/
theorem toG3_invPeel (a1 a2 a3 y : Gn 3) :
    toG3 (invPeel ![a1, a2, a3] y) = G3.invPeel (toG3 a1) (toG3 a2) (toG3 a3) (toG3 y) := by
  rw [invPeel, Fin.sum_univ_three, show List.ofFn ![a1, a2, a3] = [a1, a2, a3] from rfl,
    peelCoordinates_eq_peel_toG3, G3.invPeel, G3.comb, ← toG3_e1, ← toG3_e2, ← toG3_e3]
  rfl

/-! ## What is built on the projection -/

-- chain
/-- The rotation built from projection and rejection crosses to `G2.projRotation`. -/
theorem toG2_projRotation (f t v : Gn 2) :
    toG2 (projRotation f t v) = G2.projRotation (toG2 f) (toG2 t) (toG2 v) := by
  calc toG2 (projRotation f t v)
    -- the definition, and a sum becomes a sum of `G2.lean`
    _ = G2.add (toG2 (project (outer f t) v * normalize f * normalize t))
          (toG2 (reject (outer f t) v)) := rfl
    -- so do the products
    _ = G2.add (G2.mul (G2.mul (toG2 (project (outer f t) v)) (toG2 (normalize f))) (toG2 (normalize t)))
          (toG2 (reject (outer f t) v)) := by rw [toG2_mul, toG2_mul]
    -- and the projection, the rejection, the unit vectors and the plane
    _ = G2.add (G2.mul (G2.mul (G2.project (G2.wedge (toG2 f) (toG2 t)) (toG2 v)) (G2.normalize (toG2 f)))
            (G2.normalize (toG2 t)))
          (G2.reject (G2.wedge (toG2 f) (toG2 t)) (toG2 v)) := by
        rw [toG2_project, toG2_reject, toG2_normalize, toG2_normalize, toG2_outer]
    -- which is the definition in `G2.lean`
    _ = G2.projRotation (toG2 f) (toG2 t) (toG2 v) := rfl

-- chain
/-- The rotation built from projection and rejection crosses to `G3.projRotation`. -/
theorem toG3_projRotation (f t v : Gn 3) :
    toG3 (projRotation f t v) = G3.projRotation (toG3 f) (toG3 t) (toG3 v) := by
  calc toG3 (projRotation f t v)
    -- the definition, and a sum becomes a sum of `G3.lean`
    _ = G3.add (toG3 (project (outer f t) v * normalize f * normalize t))
          (toG3 (reject (outer f t) v)) := rfl
    -- so do the products
    _ = G3.add (G3.mul (G3.mul (toG3 (project (outer f t) v)) (toG3 (normalize f))) (toG3 (normalize t)))
          (toG3 (reject (outer f t) v)) := by rw [toG3_mul, toG3_mul]
    -- and the projection, the rejection, the unit vectors and the plane
    _ = G3.add (G3.mul (G3.mul (G3.project (G3.wedge (toG3 f) (toG3 t)) (toG3 v)) (G3.normalize (toG3 f)))
            (G3.normalize (toG3 t)))
          (G3.reject (G3.wedge (toG3 f) (toG3 t)) (toG3 v)) := by
        rw [toG3_project, toG3_reject, toG3_normalize, toG3_normalize, toG3_outer]
    -- which is the definition in `G3.lean`
    _ = G3.projRotation (toG3 f) (toG3 t) (toG3 v) := rfl

-- chain
/-- The projection onto a plane by its normal crosses to `G3.project_plane`. -/
theorem toG3_project_plane (a b c : Gn 3) :
    toG3 (project_plane a b c) = G3.project_plane (toG3 a) (toG3 b) (toG3 c) := by
  calc toG3 (project_plane a b c)
    -- the definition, and a difference becomes one of `G3.lean`
    _ = G3.sub (toG3 c) (toG3 (project (dual (outer a b)) c)) := rfl
    -- so do the projection, the dual and the plane
    _ = G3.sub (toG3 c) (G3.project (G3.dual (G3.wedge (toG3 a) (toG3 b))) (toG3 c)) := by
        rw [toG3_project, toG3_dual, toG3_outer]
    -- which is the definition in `G3.lean`
    _ = G3.project_plane (toG3 a) (toG3 b) (toG3 c) := rfl

/-! ## The even multivector and the rotor -/

/-- **Even in 𝒢₂:** a multivector is its own even part exactly when `G2.IsEvenVersor` says its odd
    coefficients are 0. -/
theorem isEven_iff_isEvenVersor_toG2 {R : Gn 2} : IsEven R ↔ G2.IsEvenVersor (toG2 R) := by
  constructor
  · intro h
    have h' : G2.evenPart (toG2 R) = toG2 R := by rw [← toG2_evenPart, h]
    rw [← h']
    simp [G2.IsEvenVersor, G2.evenPart, G2.rVectorPart, G2.add, G2.smul, G2.one, G2.e_12]
  · intro h
    have h' : toG2 (evenPart R) = toG2 R := by
      obtain ⟨h1, h2⟩ := h
      rw [toG2_evenPart]
      ext <;> simp [G2.evenPart, G2.rVectorPart, G2.add, h1, h2, G2.smul, G2.one, G2.e_12]
    rw [IsEven, ← ofG2_toG2 (evenPart R), h', ofG2_toG2]

/-- **A rotor in 𝒢₂:** `Gn.IsRotor` is `G2.IsRotor`. Here an even multivector of magnitude 1 has
    `R*R̃ = 1` and takes vectors to vectors, so `G2.IsRotor` need not ask for either. -/
theorem isRotor_iff_isRotor_toG2 {R : Gn 2} : IsRotor R ↔ G2.IsRotor (toG2 R) := by
  constructor
  · rintro ⟨heven, hunit, -⟩
    refine ⟨isEven_iff_isEvenVersor_toG2.mp heven, ?_⟩
    have h : toG2 (R * reverse R) = G2.one := by rw [hunit, toG2_one]
    rw [toG2_mul, toG2_reverse] at h
    rw [G2.magnitudeSquared, h]; rfl
  · intro h
    refine ⟨isEven_iff_isEvenVersor_toG2.mpr h.1, ?_, fun v hv => ?_⟩
    · have h' : toG2 (R * reverse R) = toG2 1 := by
        rw [toG2_mul, toG2_reverse, G2.mul_reverse_self_of_isEvenVersor h.1, h.2, G2.one_smul, toG2_one]
      rw [← ofG2_toG2 (R * reverse R), h', ofG2_toG2]
    · have h' := isVector_ofG2 (G2.isVector_rotorSandwich h (isVector_toG2 hv))
      rwa [← toG2_rotorSandwich, ofG2_toG2] at h'

/-- **Even in 𝒢₃:** a multivector is its own even part exactly when `G3.IsEvenVersor` says its odd
    coefficients are 0. -/
theorem isEven_iff_isEvenVersor_toG3 {R : Gn 3} : IsEven R ↔ G3.IsEvenVersor (toG3 R) := by
  constructor
  · intro h
    have h' : G3.evenPart (toG3 R) = toG3 R := by rw [← toG3_evenPart, h]
    rw [← h']
    simp [G3.IsEvenVersor, G3.evenPart, G3.rVectorPart, G3.add]
  · intro h
    have h' : toG3 (evenPart R) = toG3 R := by
      obtain ⟨h1, h2, h3, h123⟩ := h
      rw [toG3_evenPart]
      ext <;> simp [G3.evenPart, G3.rVectorPart, G3.add, h1, h2, h3, h123]
    rw [IsEven, ← ofG3_toG3 (evenPart R), h', ofG3_toG3]

/-- **A rotor in 𝒢₃:** `Gn.IsRotor` is `G3.IsRotor`. Here an even multivector of magnitude 1 has
    `R*R̃ = 1` and takes vectors to vectors, so `G3.IsRotor` need not ask for either. -/
theorem isRotor_iff_isRotor_toG3 {R : Gn 3} : IsRotor R ↔ G3.IsRotor (toG3 R) := by
  constructor
  · rintro ⟨heven, hunit, -⟩
    refine ⟨isEven_iff_isEvenVersor_toG3.mp heven, ?_⟩
    have h : toG3 (R * reverse R) = G3.one := by rw [hunit, toG3_one]
    rw [toG3_mul, toG3_reverse] at h
    rw [G3.magnitudeSquared, h]; rfl
  · intro h
    refine ⟨isEven_iff_isEvenVersor_toG3.mpr h.1, ?_, fun v hv => ?_⟩
    · have h' : toG3 (R * reverse R) = toG3 1 := by
        rw [toG3_mul, toG3_reverse, G3.mul_reverse_self_of_isEvenVersor h.1, h.2, G3.one_smul, toG3_one]
      rw [← ofG3_toG3 (R * reverse R), h', ofG3_toG3]
    · have h' := isVector_ofG3 (G3.isVector_rotorSandwich h (isVector_toG3 hv))
      rwa [← toG3_rotorSandwich, ofG3_toG3] at h'

end Gn

end GacalcProofs
