import GacalcProofs.GnOperations
import GacalcProofs.GradeProjection
import GacalcProofs.Rotor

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

end Gn

end GacalcProofs
