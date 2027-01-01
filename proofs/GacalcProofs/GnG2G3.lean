import GacalcProofs.G1
import GacalcProofs.GnAngle
import GacalcProofs.Trig

/-! # The hand-written 𝒢₁, 𝒢₂ and 𝒢₃ are 𝒢ₙ at `n = 1`, `n = 2` and `n = 3`

    `toG1`, `toG2` and `toG3` read a `Gn 1`, `Gn 2` or `Gn 3` as the coefficient structures of
    `G1.lean`, `G2.lean` and `G3.lean`, and `ofG1`, `ofG2` and `ofG3` go back. Each operation of 𝒢ₙ
    becomes the one written out there, for all multivectors:

    * the product (`toG2_mul`; the three proofs are tables, each coefficient of the product, one
      line per blade);
    * the sum, difference, negative and scalar multiple, `1`, and the reverse;
    * `|A|²`, the magnitude, and the scalar product;
    * the grade part, and the outer and inner products (`toG2_rVectorPart`, `toG2_outer`,
      `toG2_inner`), whose definitions in `G2.lean` are Hestenes' sums with the grades filled in;
    * the wedge of two vectors (`toG2_wedge`), which is the outer product of them.

    So `Trig.lean`'s `cosine` and `absSin`, which for two vectors are `a·b / (|a|*|b|)` and
    `|a∧b| / (|a|*|b|)`, are the cosine and sine of the right triangle's angle of `GnAngle.lean`
    (`cosine_toG2`, `absSin_toG2`, and the same for `G3`). -/

open Finset
open scoped symmDiff

namespace GacalcProofs

namespace Gn

/-! A sum over the grades of 𝒢₁, 𝒢₂ and 𝒢₃, written out. -/

theorem sum_range_two {M : Type*} [AddCommMonoid M] (f : ℕ → M) : ∑ r ∈ range 2, f r = f 0 + f 1 := by
  simp [Finset.sum_range_succ]
theorem sum_range_three {M : Type*} [AddCommMonoid M] (f : ℕ → M) :
    ∑ r ∈ range 3, f r = f 0 + f 1 + f 2 := by
  simp [Finset.sum_range_succ]
theorem sum_range_four {M : Type*} [AddCommMonoid M] (f : ℕ → M) :
    ∑ r ∈ range 4, f r = f 0 + f 1 + f 2 + f 3 := by
  simp [Finset.sum_range_succ]

/-! The sign `(−1)^(r*(r−1)/2)` that the reverse gives grade `r`. Grades 0 and 1 have the
    same exponent, 0, so `reverse_sign_0` serves both. -/

theorem reverse_sign_0 : (-1 : ℝ) ^ (0 * (0 - 1) / 2) = 1 := by norm_num
theorem reverse_sign_2 : (-1 : ℝ) ^ (2 * (2 - 1) / 2) = -1 := by norm_num
theorem reverse_sign_3 : (-1 : ℝ) ^ (3 * (3 - 1) / 2) = -1 := by norm_num

/-! ### 𝒢₁ -/

/-- The 2 blades of 𝒢₁, listed. -/
theorem univ_blade1 : (univ : Finset (Blade 1)) = {(∅ : Blade 1), ({0} : Blade 1)} := by decide

/-- A sum over the blades of 𝒢₁, written out. -/
theorem sum_blade1 (f : Blade 1 → ℝ) : ∑ S, f S = f (∅ : Blade 1) + f ({0} : Blade 1) := by
  rw [univ_blade1, Finset.sum_insert (by decide), Finset.sum_singleton]

/-- Read a `Gn 1` as the hand-written `G1`. -/
def toG1 (A : Gn 1) : GacalcProofs.G1 := ⟨A (∅ : Blade 1), A ({0} : Blade 1)⟩

/-- **The general product at `n = 1` is the product written out in `G1.lean`.** -/
theorem toG1_mul (A B : Gn 1) : toG1 (A * B) = GacalcProofs.G1.mul (toG1 A) (toG1 B) := by
  have h0 : (A * B) (∅ : Blade 1) = A (∅ : Blade 1) * B (∅ : Blade 1) + A ({0} : Blade 1) * B ({0} : Blade 1) := by
    rw [mul_apply, sum_blade1]
    simp only [show (∅ : Blade 1) ∆ (∅ : Blade 1) = (∅ : Blade 1) from by decide, show ({0} : Blade 1) ∆ (∅ : Blade 1) = ({0} : Blade 1) from by decide]
    simp only [show sign (∅ : Blade 1) (∅ : Blade 1) = 1 from by decide, show sign ({0} : Blade 1) ({0} : Blade 1) = 1 from by decide]
    push_cast; ring
  have h1 : (A * B) ({0} : Blade 1) = A (∅ : Blade 1) * B ({0} : Blade 1) + A ({0} : Blade 1) * B (∅ : Blade 1) := by
    rw [mul_apply, sum_blade1]
    simp only [show (∅ : Blade 1) ∆ ({0} : Blade 1) = ({0} : Blade 1) from by decide, show ({0} : Blade 1) ∆ ({0} : Blade 1) = (∅ : Blade 1) from by decide]
    simp only [show sign (∅ : Blade 1) ({0} : Blade 1) = 1 from by decide, show sign ({0} : Blade 1) (∅ : Blade 1) = 1 from by decide]
    push_cast; ring
  ext <;> simp only [toG1, GacalcProofs.G1.mul_table, h0, h1] <;> ring

theorem toG1_add (A B : Gn 1) : toG1 (A + B) = G1.add (toG1 A) (toG1 B) := rfl
theorem toG1_sub (A B : Gn 1) : toG1 (A - B) = G1.sub (toG1 A) (toG1 B) := rfl
theorem toG1_neg (A : Gn 1) : toG1 (-A) = G1.neg (toG1 A) := rfl
theorem toG1_smul (k : ℝ) (A : Gn 1) : toG1 (k • A) = G1.smul k (toG1 A) := rfl

/-- Zero crosses to `G1.zero`. -/
theorem toG1_zero : toG1 (0 : Gn 1) = G1.zero := by
  ext <;> simp [toG1, G1.zero]

theorem toG1_one : toG1 (1 : Gn 1) = G1.one := by
  ext <;> simp [toG1, G1.one, one_apply]

/-- The grade part: the coefficients on the blades of `r` basis vectors, as `G1.lean` lists them. -/
theorem toG1_rVectorPart (r : ℕ) (A : Gn 1) :
    toG1 (rVectorPart r A) = G1.rVectorPart r (toG1 A) := by
  rcases r with _ | _ | r <;> ext <;> simp [toG1, rVectorPart, G1.rVectorPart,
    show (∅ : Blade 1).card = 0 from by decide,
    show ({0} : Blade 1).card = 1 from by decide]

-- chain
/-- **The reverse** (H&S eq. 1.19): grade `r` takes the sign `(−1)^(r*(r−1)/2)`, and the sum over
    grades, written out, is the definition in `G1.lean`. -/
theorem toG1_reverse (A : Gn 1) : toG1 (reverse A) = G1.reverse (toG1 A) := by
  calc toG1 (reverse A)
    -- the reverse is the signed sum of the grade parts
    _ = toG1 (∑ r ∈ range 2, ((-1 : ℝ) ^ (r * (r - 1) / 2)) • rVectorPart r A) := by
        rw [reverse_eq_sum_rVectorPart]
    -- the sum written out
    _ = toG1 (((-1 : ℝ) ^ (0 * (0 - 1) / 2)) • rVectorPart 0 A
          + ((-1 : ℝ) ^ (1 * (1 - 1) / 2)) • rVectorPart 1 A) := by
        rw [sum_range_two]
    -- the sign of each grade (the exponent is 0 for grades 0 and 1)
    _ = toG1 ((1 : ℝ) • rVectorPart 0 A + (1 : ℝ) • rVectorPart 1 A) := by
        rw [reverse_sign_0]
    -- 1 times a multivector is itself
    _ = toG1 (rVectorPart 0 A + rVectorPart 1 A) := by
        simp only [one_smul]
    -- sums and grade parts become those of `G1.lean`
    _ = G1.add (G1.rVectorPart 0 (toG1 A)) (G1.rVectorPart 1 (toG1 A)) := by
        simp only [toG1_add, toG1_rVectorPart]
    -- which is the definition of the reverse there
    _ = G1.reverse (toG1 A) := rfl

/-- `G1.lean` takes the plain-number part of `A*A~`, 𝒢ₙ of `A~*A`; they are the same number. -/
theorem toG1_magnitudeSquared (A : Gn 1) : G1.magnitudeSquared (toG1 A) = magnitudeSquared A := by
  rw [magnitudeSquared, scalar_mul_comm, G1.magnitudeSquared, ← toG1_reverse, ← toG1_mul]; rfl

theorem toG1_magnitude (A : Gn 1) : G1.magnitude (toG1 A) = magnitude A := by
  rw [G1.magnitude, toG1_magnitudeSquared]; rfl

theorem toG1_scalarProduct (a b : Gn 1) : G1.scalarProduct (toG1 a) (toG1 b) = scalarProduct a b := by
  rw [G1.scalarProduct, ← toG1_mul]; rfl

theorem isVector_toG1 {a : Gn 1} (ha : IsVector a) : G1.IsVector (toG1 a) :=
  ha _ (by decide)

-- chain
/-- **The outer product of any two multivectors of 𝒢₁** (H&S eq. 1.22) is `G1.wedge`: the double
    sum over grades, written out, is its definition. -/
theorem toG1_outer (A B : Gn 1) : toG1 (outer A B) = G1.wedge (toG1 A) (toG1 B) := by
  calc toG1 (outer A B)
    -- the definition of the outer product at `n = 1`
    _ = toG1 (∑ r ∈ range 2, ∑ s ∈ range 2, rVectorPart (r + s) (rVectorPart r A * rVectorPart s B)) := rfl
    -- the sum written out, four terms
    _ = toG1 ((rVectorPart (0 + 0) (rVectorPart 0 A * rVectorPart 0 B) + rVectorPart (0 + 1) (rVectorPart 0 A * rVectorPart 1 B))
          + (rVectorPart (1 + 0) (rVectorPart 1 A * rVectorPart 0 B) + rVectorPart (1 + 1) (rVectorPart 1 A * rVectorPart 1 B))) := by
        rw [sum_range_two, sum_range_two, sum_range_two]
    -- sums, grade parts and products become those of `G1.lean`
    _ = G1.add
          (G1.add (G1.rVectorPart (0 + 0) (G1.mul (G1.rVectorPart 0 (toG1 A)) (G1.rVectorPart 0 (toG1 B))))
            (G1.rVectorPart (0 + 1) (G1.mul (G1.rVectorPart 0 (toG1 A)) (G1.rVectorPart 1 (toG1 B)))))
          (G1.add (G1.rVectorPart (1 + 0) (G1.mul (G1.rVectorPart 1 (toG1 A)) (G1.rVectorPart 0 (toG1 B))))
            (G1.rVectorPart (1 + 1) (G1.mul (G1.rVectorPart 1 (toG1 A)) (G1.rVectorPart 1 (toG1 B))))) := by
        simp only [toG1_add, toG1_rVectorPart, toG1_mul]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G1.sum [
        G1.rVectorPart (0 + 0) (G1.mul (G1.rVectorPart 0 (toG1 A)) (G1.rVectorPart 0 (toG1 B))),
        G1.rVectorPart (0 + 1) (G1.mul (G1.rVectorPart 0 (toG1 A)) (G1.rVectorPart 1 (toG1 B))),
        G1.rVectorPart (1 + 0) (G1.mul (G1.rVectorPart 1 (toG1 A)) (G1.rVectorPart 0 (toG1 B))),
        G1.rVectorPart (1 + 1) (G1.mul (G1.rVectorPart 1 (toG1 A)) (G1.rVectorPart 1 (toG1 B)))] := by
        simp only [G1.sum_cons, G1.sum_nil, G1.add_assoc, G1.add_zero]
    -- which is the definition of the wedge there
    _ = G1.wedge (toG1 A) (toG1 B) := rfl

/-- **The wedge of any two multivectors of 𝒢₁** is `G1.wedge`: `Gn.wedge` is a spelling of
    `Gn.outer`. -/
theorem toG1_wedge (a b : Gn 1) :
    toG1 (wedge a b) = G1.wedge (toG1 a) (toG1 b) :=
  toG1_outer a b

-- chain
/-- **The inner product of any two multivectors of 𝒢₁** (H&S eq. 1.21) is `G1.inner`: the double
    sum over grades, written out from grade 1, is its definition. -/
theorem toG1_inner (A B : Gn 1) : toG1 (inner A B) = G1.inner (toG1 A) (toG1 B) := by
  calc toG1 (inner A B)
    -- the definition of the inner product at `n = 1`
    _ = toG1 (∑ r ∈ range 2, ∑ s ∈ range 2, if r = 0 ∨ s = 0 then 0 else
          rVectorPart (max r s - min r s) (rVectorPart r A * rVectorPart s B)) := rfl
    -- the sum written out, four terms
    _ = toG1 (((if 0 = 0 ∨ 0 = 0 then 0 else
              rVectorPart (max 0 0 - min 0 0) (rVectorPart 0 A * rVectorPart 0 B)) + (if 0 = 0 ∨ 1 = 0 then 0 else
              rVectorPart (max 0 1 - min 0 1) (rVectorPart 0 A * rVectorPart 1 B)))
          + ((if 1 = 0 ∨ 0 = 0 then 0 else
              rVectorPart (max 1 0 - min 1 0) (rVectorPart 1 A * rVectorPart 0 B)) + (if 1 = 0 ∨ 1 = 0 then 0 else
              rVectorPart (max 1 1 - min 1 1) (rVectorPart 1 A * rVectorPart 1 B)))) := by
        rw [sum_range_two, sum_range_two, sum_range_two]
    -- a term with a grade 0 is 0, and `|r − s|` is a number
    _ = toG1 ((0 + 0)
          + (0 + rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B))) := rfl
    -- adding 0 changes nothing: one term is left
    _ = toG1 ((rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B))) := by
        simp only [add_zero, zero_add]
    -- grade parts and products become those of `G1.lean`
    _ = G1.rVectorPart 0 (G1.mul (G1.rVectorPart 1 (toG1 A)) (G1.rVectorPart 1 (toG1 B))) := by
        simp only [toG1_rVectorPart, toG1_mul]
    -- which is the definition of the inner product there
    _ = G1.inner (toG1 A) (toG1 B) := rfl

theorem toG1_dot (A B : Gn 1) : toG1 (dot A B) = G1.dot (toG1 A) (toG1 B) := toG1_inner A B

/-- Write a hand-written `G1` as a `Gn 1`. -/
noncomputable def ofG1 (a : G1) : Gn 1 := fun S => if S = (∅ : Blade 1) then a.s else a.c1

/-- Every `G1` is a `Gn 1` read by `toG1` … -/
theorem toG1_ofG1 (a : G1) : toG1 (ofG1 a) = a := by
  ext <;> simp (decide := true) [toG1, ofG1]

/-- … and exactly one. -/
theorem ofG1_toG1 (A : Gn 1) : ofG1 (toG1 A) = A := by
  ext S
  have hS := Finset.mem_univ S
  rw [univ_blade1] at hS
  simp only [Finset.mem_insert, Finset.mem_singleton] at hS
  rcases hS with rfl | rfl <;> simp (decide := true) [toG1, ofG1]

/-- A vector of `G1.lean` is a vector of 𝒢ₙ: the converse of `isVector_toG1`. -/
theorem isVector_ofG1 {a : G1} (ha : G1.IsVector a) : IsVector (ofG1 a) := by
  unfold G1.IsVector at ha
  intro S hS
  have hS' := Finset.mem_univ S
  rw [univ_blade1] at hS'
  simp only [Finset.mem_insert, Finset.mem_singleton] at hS'
  rcases hS' with rfl | rfl <;>
    first
    | exact absurd (by decide) hS
    | simpa (decide := true) [ofG1] using ha

/-! ### Named facts for the chains at `n = 1`: the basis blades, and a vector in coordinates -/

namespace Dim1

scoped notation "e₁" => e ({0} : Blade 1)

/-! The products of the basis vectors. -/

theorem e1_mul_e1 : e₁ * e₁ = 1 := by
  rw [e_mul_e, show sign ({0} : Blade 1) {0} = 1 from by decide,
    show ({0} : Blade 1) ∆ {0} = ∅ from by decide, e_empty]; norm_num

/-- A vector of 𝒢₁ in coordinates. -/
theorem vector_eq_coords {a : Gn 1} (ha : IsVector a) :
    a = a ({0} : Blade 1) • e₁ := by
  ext S
  have hS := Finset.mem_univ S
  rw [univ_blade1] at hS
  simp only [Finset.mem_insert, Finset.mem_singleton] at hS
  rcases hS with rfl | rfl <;>
    simp (decide := true) [e, ha (∅ : Blade 1) (by decide)]

-- chain
/-- **The product of two vectors of 𝒢₁ in coordinates**: a number. -/
theorem mul_coords (x₁ y₁ : ℝ) :
    (x₁ • e₁) * (y₁ • e₁)
      = (x₁ * y₁) • 1 := by
  calc (x₁ • e₁) * (y₁ • e₁)
    -- numbers move to the front
    _ = (x₁ * y₁) • (e₁ * e₁) := by
        simp only [smul_mul_smul_comm]
    -- the products of the basis vectors
    _ = (x₁ * y₁) • 1 := by
        simp only [e1_mul_e1]

-- chain
/-- **The scalar product of two vectors, from its definition `⟨a*b⟩₀` (H&S eq. 1.44) to
    coordinates.** -/
theorem scalarProduct_coords {a b : Gn 1} (ha : IsVector a) (hb : IsVector b) :
    scalarProduct a b = a ({0} : Blade 1) * b ({0} : Blade 1) := by
  calc scalarProduct a b
    -- the definition: the coefficient of 1 in the product
    _ = (a * b) ∅ := rfl
    -- a vector in coordinates
    _ = ((a ({0} : Blade 1) • e₁)
          * (b ({0} : Blade 1) • e₁)) ∅ := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- the product in coordinates, above
    _ = ((a ({0} : Blade 1) * b ({0} : Blade 1)) • (1 : Gn 1)) ∅ := by
        rw [mul_coords]
    -- the coefficient of a sum, term by term
    _ = (a ({0} : Blade 1) * b ({0} : Blade 1)) * (1 : Gn 1) ∅ := rfl
    -- the coefficient of 1 is 1 in `1`
    _ = (a ({0} : Blade 1) * b ({0} : Blade 1)) * 1 := by
        rw [one_apply_empty]
    -- a number times 1 is itself
    _ = a ({0} : Blade 1) * b ({0} : Blade 1) := by
        simp only [mul_one]

-- chain
/-- The inner product of two vectors in coordinates: their scalar product, as a multiple of
    `1`. -/
theorem inner_vec_coords {a b : Gn 1} (ha : IsVector a) (hb : IsVector b) :
    inner a b = (a ({0} : Blade 1) * b ({0} : Blade 1)) • 1 := by
  calc inner a b
    -- on two vectors the one term left is the scalar part of `a*b`
    _ = scalarProduct a b • 1 := inner_vec ha hb
    -- the scalar product in coordinates, above
    _ = (a ({0} : Blade 1) * b ({0} : Blade 1)) • 1 := by rw [scalarProduct_coords ha hb]

end Dim1

/-! `toG1` of each basis blade, and of a vector given by its coordinates. -/

theorem toG1_e1 : toG1 (e ({0} : Blade 1)) = G1.e_1 := by
  ext <;> simp (decide := true) [toG1, e, G1.e_1]
theorem toG1_vec (x : Fin 1 → ℝ) : toG1 (vec x) = G1.vec (x 0) := by
  ext
  · exact isVector_vec x _ (by decide)
  · exact vec_singleton x 0

/-! ### 𝒢₂ -/

/-- The 4 blades of 𝒢₂, listed. -/
theorem univ_blade2 : (univ : Finset (Blade 2)) = {(∅ : Blade 2), ({0} : Blade 2), ({1} : Blade 2), ({0, 1} : Blade 2)} := by decide

/-- A sum over the blades of 𝒢₂, written out. -/
theorem sum_blade2 (f : Blade 2 → ℝ) : ∑ S, f S = f (∅ : Blade 2) + f ({0} : Blade 2) + f ({1} : Blade 2) + f ({0, 1} : Blade 2) := by
  rw [univ_blade2]
  repeat rw [Finset.sum_insert (by decide)]
  rw [Finset.sum_singleton]; ring

/-- Read a `Gn 2` as the hand-written `G2`. -/
def toG2 (A : Gn 2) : GacalcProofs.G2 :=
  ⟨A (∅ : Blade 2), A ({0} : Blade 2), A ({1} : Blade 2), A ({0, 1} : Blade 2)⟩

/-- **The general product at `n = 2` is the product written out in `G2.lean`.** -/
theorem toG2_mul (A B : Gn 2) : toG2 (A * B) = GacalcProofs.G2.mul (toG2 A) (toG2 B) := by
  have h0 : (A * B) (∅ : Blade 2) = (A (∅ : Blade 2) * B (∅ : Blade 2)) + (A ({0} : Blade 2) * B ({0} : Blade 2)) + (A ({1} : Blade 2) * B ({1} : Blade 2)) + -(A ({0, 1} : Blade 2) * B ({0, 1} : Blade 2)) := by
    rw [mul_apply, sum_blade2]
    simp only [show (∅ : Blade 2) ∆ (∅ : Blade 2) = (∅ : Blade 2) from by decide, show ({0} : Blade 2) ∆ (∅ : Blade 2) = ({0} : Blade 2) from by decide, show ({1} : Blade 2) ∆ (∅ : Blade 2) = ({1} : Blade 2) from by decide, show ({0, 1} : Blade 2) ∆ (∅ : Blade 2) = ({0, 1} : Blade 2) from by decide]
    simp only [show sign (∅ : Blade 2) (∅ : Blade 2) = 1 from by decide, show sign ({0} : Blade 2) ({0} : Blade 2) = 1 from by decide, show sign ({1} : Blade 2) ({1} : Blade 2) = 1 from by decide, show sign ({0, 1} : Blade 2) ({0, 1} : Blade 2) = -1 from by decide]
    push_cast; ring
  have h1 : (A * B) ({0} : Blade 2) = (A (∅ : Blade 2) * B ({0} : Blade 2)) + (A ({0} : Blade 2) * B (∅ : Blade 2)) + -(A ({1} : Blade 2) * B ({0, 1} : Blade 2)) + (A ({0, 1} : Blade 2) * B ({1} : Blade 2)) := by
    rw [mul_apply, sum_blade2]
    simp only [show (∅ : Blade 2) ∆ ({0} : Blade 2) = ({0} : Blade 2) from by decide, show ({0} : Blade 2) ∆ ({0} : Blade 2) = (∅ : Blade 2) from by decide, show ({1} : Blade 2) ∆ ({0} : Blade 2) = ({0, 1} : Blade 2) from by decide, show ({0, 1} : Blade 2) ∆ ({0} : Blade 2) = ({1} : Blade 2) from by decide]
    simp only [show sign (∅ : Blade 2) ({0} : Blade 2) = 1 from by decide, show sign ({0} : Blade 2) (∅ : Blade 2) = 1 from by decide, show sign ({1} : Blade 2) ({0, 1} : Blade 2) = -1 from by decide, show sign ({0, 1} : Blade 2) ({1} : Blade 2) = 1 from by decide]
    push_cast; ring
  have h2 : (A * B) ({1} : Blade 2) = (A (∅ : Blade 2) * B ({1} : Blade 2)) + (A ({0} : Blade 2) * B ({0, 1} : Blade 2)) + (A ({1} : Blade 2) * B (∅ : Blade 2)) + -(A ({0, 1} : Blade 2) * B ({0} : Blade 2)) := by
    rw [mul_apply, sum_blade2]
    simp only [show (∅ : Blade 2) ∆ ({1} : Blade 2) = ({1} : Blade 2) from by decide, show ({0} : Blade 2) ∆ ({1} : Blade 2) = ({0, 1} : Blade 2) from by decide, show ({1} : Blade 2) ∆ ({1} : Blade 2) = (∅ : Blade 2) from by decide, show ({0, 1} : Blade 2) ∆ ({1} : Blade 2) = ({0} : Blade 2) from by decide]
    simp only [show sign (∅ : Blade 2) ({1} : Blade 2) = 1 from by decide, show sign ({0} : Blade 2) ({0, 1} : Blade 2) = 1 from by decide, show sign ({1} : Blade 2) (∅ : Blade 2) = 1 from by decide, show sign ({0, 1} : Blade 2) ({0} : Blade 2) = -1 from by decide]
    push_cast; ring
  have h3 : (A * B) ({0, 1} : Blade 2) = (A (∅ : Blade 2) * B ({0, 1} : Blade 2)) + (A ({0} : Blade 2) * B ({1} : Blade 2)) + -(A ({1} : Blade 2) * B ({0} : Blade 2)) + (A ({0, 1} : Blade 2) * B (∅ : Blade 2)) := by
    rw [mul_apply, sum_blade2]
    simp only [show (∅ : Blade 2) ∆ ({0, 1} : Blade 2) = ({0, 1} : Blade 2) from by decide, show ({0} : Blade 2) ∆ ({0, 1} : Blade 2) = ({1} : Blade 2) from by decide, show ({1} : Blade 2) ∆ ({0, 1} : Blade 2) = ({0} : Blade 2) from by decide, show ({0, 1} : Blade 2) ∆ ({0, 1} : Blade 2) = (∅ : Blade 2) from by decide]
    simp only [show sign (∅ : Blade 2) ({0, 1} : Blade 2) = 1 from by decide, show sign ({0} : Blade 2) ({1} : Blade 2) = 1 from by decide, show sign ({1} : Blade 2) ({0} : Blade 2) = -1 from by decide, show sign ({0, 1} : Blade 2) (∅ : Blade 2) = 1 from by decide]
    push_cast; ring
  ext <;> simp only [toG2, GacalcProofs.G2.mul_table, h0, h1, h2, h3] <;> ring

/-! ### The other operations at `n = 2` -/

theorem toG2_add (A B : Gn 2) : toG2 (A + B) = G2.add (toG2 A) (toG2 B) := rfl
theorem toG2_sub (A B : Gn 2) : toG2 (A - B) = G2.sub (toG2 A) (toG2 B) := rfl
theorem toG2_neg (A : Gn 2) : toG2 (-A) = G2.neg (toG2 A) := rfl
theorem toG2_smul (k : ℝ) (A : Gn 2) : toG2 (k • A) = G2.smul k (toG2 A) := rfl

/-- Zero crosses to `G2.zero`. -/
theorem toG2_zero : toG2 (0 : Gn 2) = G2.zero := by
  ext <;> simp [toG2, G2.zero]

theorem toG2_one : toG2 (1 : Gn 2) = G2.one := by
  ext <;> simp [toG2, G2.one, one_apply]

/-- The grade part: the coefficients on the blades of `r` basis vectors, as `G2.lean` lists them. -/
theorem toG2_rVectorPart (r : ℕ) (A : Gn 2) :
    toG2 (rVectorPart r A) = G2.rVectorPart r (toG2 A) := by
  rcases r with _ | _ | _ | r <;> ext <;> simp [toG2, rVectorPart, G2.rVectorPart, G2.add, G2.smul, G2.one, G2.e_1, G2.e_2, G2.e_12,
    show (∅ : Blade 2).card = 0 from by decide,
    show ({0} : Blade 2).card = 1 from by decide,
    show ({1} : Blade 2).card = 1 from by decide,
    show ({0, 1} : Blade 2).card = 2 from by decide]

-- chain
/-- **The reverse** (H&S eq. 1.19): grade `r` takes the sign `(−1)^(r*(r−1)/2)`, and the sum over
    grades, written out, is the definition in `G2.lean`. -/
theorem toG2_reverse (A : Gn 2) : toG2 (reverse A) = G2.reverse (toG2 A) := by
  calc toG2 (reverse A)
    -- the reverse is the signed sum of the grade parts
    _ = toG2 (∑ r ∈ range 3, ((-1 : ℝ) ^ (r * (r - 1) / 2)) • rVectorPart r A) := by
        rw [reverse_eq_sum_rVectorPart]
    -- the sum written out
    _ = toG2 (((-1 : ℝ) ^ (0 * (0 - 1) / 2)) • rVectorPart 0 A
          + ((-1 : ℝ) ^ (1 * (1 - 1) / 2)) • rVectorPart 1 A
          + ((-1 : ℝ) ^ (2 * (2 - 1) / 2)) • rVectorPart 2 A) := by
        rw [sum_range_three]
    -- the sign of each grade (the exponent is 0 for grades 0 and 1)
    _ = toG2 ((1 : ℝ) • rVectorPart 0 A + (1 : ℝ) • rVectorPart 1 A + (-1 : ℝ) • rVectorPart 2 A) := by
        rw [reverse_sign_0, reverse_sign_2]
    -- 1 times a multivector is itself, and −1 times it is its negative
    _ = toG2 (rVectorPart 0 A + rVectorPart 1 A + -rVectorPart 2 A) := by
        simp only [one_smul, neg_one_smul]
    -- sums, negatives and grade parts become those of `G2.lean`
    _ = G2.add (G2.add (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 1 (toG2 A))) (G2.neg (G2.rVectorPart 2 (toG2 A))) := by
        simp only [toG2_add, toG2_neg, toG2_rVectorPart]
    -- which is the definition of the reverse there
    _ = G2.reverse (toG2 A) := rfl

/-- `G2.lean` takes the plain-number part of `A*A~`, 𝒢ₙ of `A~*A`; they are the same number. -/
theorem toG2_magnitudeSquared (A : Gn 2) : G2.magnitudeSquared (toG2 A) = magnitudeSquared A := by
  rw [magnitudeSquared, scalar_mul_comm, G2.magnitudeSquared, ← toG2_reverse, ← toG2_mul]; rfl

theorem toG2_magnitude (A : Gn 2) : G2.magnitude (toG2 A) = magnitude A := by
  rw [G2.magnitude, toG2_magnitudeSquared]; rfl

theorem toG2_scalarProduct (a b : Gn 2) : G2.scalarProduct (toG2 a) (toG2 b) = scalarProduct a b := by
  rw [G2.scalarProduct, ← toG2_mul]; rfl

theorem isVector_toG2 {a : Gn 2} (ha : IsVector a) : G2.IsVector (toG2 a) :=
  ⟨ha _ (by decide), ha _ (by decide)⟩

-- chain
/-- **The outer product of any two multivectors of 𝒢₂** (H&S eq. 1.22) is `G2.wedge`: the double
    sum over grades, written out, is its definition. -/
theorem toG2_outer (A B : Gn 2) : toG2 (outer A B) = G2.wedge (toG2 A) (toG2 B) := by
  calc toG2 (outer A B)
    -- the definition of the outer product at `n = 2`
    _ = toG2 (∑ r ∈ range 3, ∑ s ∈ range 3, rVectorPart (r + s) (rVectorPart r A * rVectorPart s B)) := rfl
    -- the sum written out, nine terms
    _ = toG2 ((rVectorPart (0 + 0) (rVectorPart 0 A * rVectorPart 0 B)
              + rVectorPart (0 + 1) (rVectorPart 0 A * rVectorPart 1 B)
              + rVectorPart (0 + 2) (rVectorPart 0 A * rVectorPart 2 B))
          + (rVectorPart (1 + 0) (rVectorPart 1 A * rVectorPart 0 B)
              + rVectorPart (1 + 1) (rVectorPart 1 A * rVectorPart 1 B)
              + rVectorPart (1 + 2) (rVectorPart 1 A * rVectorPart 2 B))
          + (rVectorPart (2 + 0) (rVectorPart 2 A * rVectorPart 0 B)
              + rVectorPart (2 + 1) (rVectorPart 2 A * rVectorPart 1 B)
              + rVectorPart (2 + 2) (rVectorPart 2 A * rVectorPart 2 B))) := by
        rw [sum_range_three, sum_range_three, sum_range_three, sum_range_three]
    -- sums, grade parts and products become those of `G2.lean`
    _ = G2.add (G2.add
          (G2.add (G2.add (G2.rVectorPart (0 + 0) (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 0 (toG2 B))))
            (G2.rVectorPart (0 + 1) (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 1 (toG2 B)))))
            (G2.rVectorPart (0 + 2) (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 2 (toG2 B)))))
          (G2.add (G2.add (G2.rVectorPart (1 + 0) (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 0 (toG2 B))))
            (G2.rVectorPart (1 + 1) (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 1 (toG2 B)))))
            (G2.rVectorPart (1 + 2) (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 2 (toG2 B))))))
          (G2.add (G2.add (G2.rVectorPart (2 + 0) (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 0 (toG2 B))))
            (G2.rVectorPart (2 + 1) (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 1 (toG2 B)))))
            (G2.rVectorPart (2 + 2) (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 2 (toG2 B))))) := by
        simp only [toG2_add, toG2_rVectorPart, toG2_mul]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G2.sum [
        G2.rVectorPart (0 + 0) (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 0 (toG2 B))),
        G2.rVectorPart (0 + 1) (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 1 (toG2 B))),
        G2.rVectorPart (0 + 2) (G2.mul (G2.rVectorPart 0 (toG2 A)) (G2.rVectorPart 2 (toG2 B))),
        G2.rVectorPart (1 + 0) (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 0 (toG2 B))),
        G2.rVectorPart (1 + 1) (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 1 (toG2 B))),
        G2.rVectorPart (1 + 2) (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 2 (toG2 B))),
        G2.rVectorPart (2 + 0) (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 0 (toG2 B))),
        G2.rVectorPart (2 + 1) (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 1 (toG2 B))),
        G2.rVectorPart (2 + 2) (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 2 (toG2 B)))] := by
        simp only [G2.sum_cons, G2.sum_nil, G2.add_assoc, G2.add_zero]
    -- which is the definition of the wedge there
    _ = G2.wedge (toG2 A) (toG2 B) := rfl

-- chain
/-- **The inner product of any two multivectors of 𝒢₂** (H&S eq. 1.21) is `G2.inner`: the double
    sum over grades, written out from grade 1, is its definition. -/
theorem toG2_inner (A B : Gn 2) : toG2 (inner A B) = G2.inner (toG2 A) (toG2 B) := by
  calc toG2 (inner A B)
    -- the definition of the inner product at `n = 2`
    _ = toG2 (∑ r ∈ range 3, ∑ s ∈ range 3, if r = 0 ∨ s = 0 then 0 else
          rVectorPart (max r s - min r s) (rVectorPart r A * rVectorPart s B)) := rfl
    -- the sum written out, nine terms
    _ = toG2 (((if 0 = 0 ∨ 0 = 0 then 0 else
              rVectorPart (max 0 0 - min 0 0) (rVectorPart 0 A * rVectorPart 0 B))
              + (if 0 = 0 ∨ 1 = 0 then 0 else
              rVectorPart (max 0 1 - min 0 1) (rVectorPart 0 A * rVectorPart 1 B))
              + (if 0 = 0 ∨ 2 = 0 then 0 else
              rVectorPart (max 0 2 - min 0 2) (rVectorPart 0 A * rVectorPart 2 B)))
          + ((if 1 = 0 ∨ 0 = 0 then 0 else
              rVectorPart (max 1 0 - min 1 0) (rVectorPart 1 A * rVectorPart 0 B))
              + (if 1 = 0 ∨ 1 = 0 then 0 else
              rVectorPart (max 1 1 - min 1 1) (rVectorPart 1 A * rVectorPart 1 B))
              + (if 1 = 0 ∨ 2 = 0 then 0 else
              rVectorPart (max 1 2 - min 1 2) (rVectorPart 1 A * rVectorPart 2 B)))
          + ((if 2 = 0 ∨ 0 = 0 then 0 else
              rVectorPart (max 2 0 - min 2 0) (rVectorPart 2 A * rVectorPart 0 B))
              + (if 2 = 0 ∨ 1 = 0 then 0 else
              rVectorPart (max 2 1 - min 2 1) (rVectorPart 2 A * rVectorPart 1 B))
              + (if 2 = 0 ∨ 2 = 0 then 0 else
              rVectorPart (max 2 2 - min 2 2) (rVectorPart 2 A * rVectorPart 2 B)))) := by
        rw [sum_range_three, sum_range_three, sum_range_three, sum_range_three]
    -- a term with a grade 0 is 0, and `|r − s|` is a number
    _ = toG2 ((0
              + 0
              + 0)
          + (0
              + rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 1 A * rVectorPart 2 B))
          + (0
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 1 B)
              + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B))) := rfl
    -- adding 0 changes nothing: four terms are left
    _ = toG2 ((rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B) + rVectorPart 1 (rVectorPart 1 A * rVectorPart 2 B))
          + (rVectorPart 1 (rVectorPart 2 A * rVectorPart 1 B) + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B))) := by
        simp only [add_zero, zero_add]
    -- sums, grade parts and products become those of `G2.lean`
    _ = G2.add
          (G2.add (G2.rVectorPart 0 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 1 (toG2 B))))
            (G2.rVectorPart 1 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 2 (toG2 B)))))
          (G2.add (G2.rVectorPart 1 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 1 (toG2 B))))
            (G2.rVectorPart 0 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 2 (toG2 B))))) := by
        simp only [toG2_add, toG2_rVectorPart, toG2_mul]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G2.sum [
        G2.rVectorPart 0 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 1 (toG2 B))),
        G2.rVectorPart 1 (G2.mul (G2.rVectorPart 1 (toG2 A)) (G2.rVectorPart 2 (toG2 B))),
        G2.rVectorPart 1 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 1 (toG2 B))),
        G2.rVectorPart 0 (G2.mul (G2.rVectorPart 2 (toG2 A)) (G2.rVectorPart 2 (toG2 B)))] := by
        simp only [G2.sum_cons, G2.sum_nil, G2.add_assoc, G2.add_zero]
    -- which is the definition of the inner product there
    _ = G2.inner (toG2 A) (toG2 B) := rfl

theorem toG2_dot (A B : Gn 2) : toG2 (dot A B) = G2.dot (toG2 A) (toG2 B) := toG2_inner A B

/-- The wedge crosses to the wedge written out in `G2.lean`, for all multivectors: on both
    sides it is the outer product. -/
theorem toG2_wedge (a b : Gn 2) :
    toG2 (wedge a b) = G2.wedge (toG2 a) (toG2 b) :=
  toG2_outer a b

/-- **The cosine of `Trig.lean` in `G2` is the cosine of `Gn`**, for any two multivectors. -/
theorem toG2_cosine (A B : Gn 2) : G2.cosine (toG2 A) (toG2 B) = cosine A B := by
  rw [G2.cosine, ← toG2_reverse, toG2_scalarProduct, toG2_magnitude, toG2_magnitude]
  rfl

/-- **`Trig.lean`'s cosine is the cosine of the right triangle's angle**, at `n = 2`. -/
theorem cosine_toG2 {a b : Gn 2} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (h : IsAngleBetween θ a b) : G2.cosine (toG2 a) (toG2 b) = Real.cos θ := by
  have hma := (magnitude_pos ha0).ne'
  have hmb := (magnitude_pos hb0).ne'
  rw [G2.cosine, G2.reverse_of_isVector (isVector_toG2 ha), toG2_scalarProduct, toG2_magnitude, toG2_magnitude,
    scalarProduct_eq_magnitude_mul_cos ha ha0 h]
  field_simp

/-- **`Trig.lean`'s sine is the sine of the right triangle's angle**, at `n = 2`. -/
theorem absSin_toG2 {a b : Gn 2} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (h : IsAngleBetween θ a b) : G2.absSin (toG2 a) (toG2 b) = Real.sin θ := by
  have hma := (magnitude_pos ha0).ne'
  have hmb := (magnitude_pos hb0).ne'
  rw [G2.absSin, ← toG2_wedge, toG2_magnitude, toG2_magnitude,
    toG2_magnitude, magnitude_wedge_eq_magnitude_mul_sin ha h]
  field_simp

/-- Write a hand-written `G2` as a `Gn 2`. -/
noncomputable def ofG2 (a : G2) : Gn 2 := fun S =>
  if S = (∅ : Blade 2) then a.s else if S = ({0} : Blade 2) then a.c1 else if S = ({1} : Blade 2) then a.c2 else a.c12

/-- Every `G2` is a `Gn 2` read by `toG2` … -/
theorem toG2_ofG2 (a : G2) : toG2 (ofG2 a) = a := by
  ext <;> simp (decide := true) [toG2, ofG2]

/-- … and exactly one. -/
theorem ofG2_toG2 (A : Gn 2) : ofG2 (toG2 A) = A := by
  ext S
  have hS := Finset.mem_univ S
  rw [univ_blade2] at hS
  simp only [Finset.mem_insert, Finset.mem_singleton] at hS
  rcases hS with rfl | rfl | rfl | rfl <;> simp (decide := true) [toG2, ofG2]

/-- A vector of `G2.lean` is a vector of 𝒢ₙ: the converse of `isVector_toG2`. -/
theorem isVector_ofG2 {a : G2} (ha : G2.IsVector a) : IsVector (ofG2 a) := by
  obtain ⟨hs, h12⟩ := ha
  intro S hS
  have hS' := Finset.mem_univ S
  rw [univ_blade2] at hS'
  simp only [Finset.mem_insert, Finset.mem_singleton] at hS'
  rcases hS' with rfl | rfl | rfl | rfl <;>
    first
    | exact absurd (by decide) hS
    | simpa (decide := true) [ofG2] using hs
    | simpa (decide := true) [ofG2] using h12

/-! ### Named facts for the chains at `n = 2`: the basis blades, and a vector in coordinates -/

namespace Dim2

scoped notation "e₁" => e ({0} : Blade 2)
scoped notation "e₂" => e ({1} : Blade 2)
scoped notation "e₁₂" => e ({0, 1} : Blade 2)

/-! The products of the basis vectors. -/

theorem e1_mul_e1 : e₁ * e₁ = 1 := by
  rw [e_mul_e, show sign ({0} : Blade 2) {0} = 1 from by decide,
    show ({0} : Blade 2) ∆ {0} = ∅ from by decide, e_empty]; norm_num
theorem e1_mul_e2 : e₁ * e₂ = e₁₂ := by
  rw [e_mul_e, show sign ({0} : Blade 2) {1} = 1 from by decide,
    show ({0} : Blade 2) ∆ {1} = {0, 1} from by decide]; norm_num
theorem e2_mul_e1 : e₂ * e₁ = -e₁₂ := by
  rw [e_mul_e, show sign ({1} : Blade 2) {0} = -1 from by decide,
    show ({1} : Blade 2) ∆ {0} = {0, 1} from by decide]; norm_num
theorem e2_mul_e2 : e₂ * e₂ = 1 := by
  rw [e_mul_e, show sign ({1} : Blade 2) {1} = 1 from by decide,
    show ({1} : Blade 2) ∆ {1} = ∅ from by decide, e_empty]; norm_num

/-- A vector of 𝒢₂ in coordinates. -/
theorem vector_eq_coords {a : Gn 2} (ha : IsVector a) :
    a = a ({0} : Blade 2) • e₁ + a ({1} : Blade 2) • e₂ := by
  ext S
  have hS := Finset.mem_univ S
  rw [univ_blade2] at hS
  simp only [Finset.mem_insert, Finset.mem_singleton] at hS
  rcases hS with rfl | rfl | rfl | rfl <;>
    simp (decide := true) [e, ha (∅ : Blade 2) (by decide), ha ({0, 1} : Blade 2) (by decide)]

-- chain
/-- **The product of two vectors of 𝒢₂ in coordinates**: a number and a multiple of each `eᵢ*eⱼ`. -/
theorem mul_coords (x₁ x₂ y₁ y₂ : ℝ) :
    (x₁ • e₁ + x₂ • e₂) * (y₁ • e₁ + y₂ • e₂)
      = (x₁ * y₁ + x₂ * y₂) • 1 + (x₁ * y₂ - x₂ * y₁) • e₁₂ := by
  calc (x₁ • e₁ + x₂ • e₂) * (y₁ • e₁ + y₂ • e₂)
    -- the product distributes over the sums
    _ = (x₁ • e₁ * (y₁ • e₁) + x₁ • e₁ * (y₂ • e₂))
          + (x₂ • e₂ * (y₁ • e₁) + x₂ • e₂ * (y₂ • e₂)) := by
        rw [add_mul, mul_add, mul_add]
    -- numbers move to the front
    _ = ((x₁ * y₁) • (e₁ * e₁) + (x₁ * y₂) • (e₁ * e₂))
          + ((x₂ * y₁) • (e₂ * e₁) + (x₂ * y₂) • (e₂ * e₂)) := by
        simp only [smul_mul_smul_comm]
    -- the products of the basis vectors
    _ = ((x₁ * y₁) • 1 + (x₁ * y₂) • e₁₂)
          + ((x₂ * y₁) • -e₁₂ + (x₂ * y₂) • 1) := by
        simp only [e1_mul_e1, e1_mul_e2, e2_mul_e1, e2_mul_e2]
    -- collect the terms on each blade (module: the vector-space laws)
    _ = (x₁ * y₁ + x₂ * y₂) • 1 + (x₁ * y₂ - x₂ * y₁) • e₁₂ := by module

-- chain
/-- The grade-2 part of that product. -/
theorem rVectorPart_two_mul_coords (x₁ x₂ y₁ y₂ : ℝ) :
    rVectorPart 2 ((x₁ • e₁ + x₂ • e₂) * (y₁ • e₁ + y₂ • e₂))
      = (x₁ * y₂ - x₂ * y₁) • e₁₂ := by
  calc rVectorPart 2 ((x₁ • e₁ + x₂ • e₂) * (y₁ • e₁ + y₂ • e₂))
    -- the product in coordinates
    _ = rVectorPart 2 ((x₁ * y₁ + x₂ * y₂) • 1 + (x₁ * y₂ - x₂ * y₁) • e₁₂) := by rw [mul_coords]
    -- the grade part of a sum, term by term
    _ = (x₁ * y₁ + x₂ * y₂) • rVectorPart 2 1
          + (x₁ * y₂ - x₂ * y₁) • rVectorPart 2 e₁₂ := by
        simp only [rVectorPart_add, rVectorPart_smul]
    -- keep grade 2: `1` has grade 0, `eᵢ*eⱼ` has grade 2
    _ = (x₁ * y₁ + x₂ * y₂) • 0
          + (x₁ * y₂ - x₂ * y₁) • e₁₂ := by
        rw [← e_empty, rVectorPart_e_of_card_ne (by decide), rVectorPart_e_of_card (by decide)]
    -- a multiple of 0 is 0, and adding 0 changes nothing
    _ = (x₁ * y₂ - x₂ * y₁) • e₁₂ := by
        simp only [smul_zero, zero_add]

-- chain
/-- **The outer product of two vectors, from Hestenes' definition (H&S eq. 1.22) to
    coordinates.** -/
theorem outer_vec_coords {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    outer a b
      = (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) • e₁₂ := by
  have ha0 : rVectorPart 0 a = 0 := rVectorPart_of_isVector_of_ne ha (by decide)
  have ha2 : rVectorPart 2 a = 0 := rVectorPart_of_isVector_of_ne ha (by decide)
  have hb0 : rVectorPart 0 b = 0 := rVectorPart_of_isVector_of_ne hb (by decide)
  have hb2 : rVectorPart 2 b = 0 := rVectorPart_of_isVector_of_ne hb (by decide)
  calc outer a b
    -- the definition of the outer product at `n = 2`
    _ = ∑ r ∈ range 3, ∑ s ∈ range 3, rVectorPart (r + s) (rVectorPart r a * rVectorPart s b) := rfl
    -- the sum written out
    _ = (rVectorPart (0 + 0) (rVectorPart 0 a * rVectorPart 0 b)
            + rVectorPart (0 + 1) (rVectorPart 0 a * rVectorPart 1 b)
            + rVectorPart (0 + 2) (rVectorPart 0 a * rVectorPart 2 b))
          + (rVectorPart (1 + 0) (rVectorPart 1 a * rVectorPart 0 b)
            + rVectorPart (1 + 1) (rVectorPart 1 a * rVectorPart 1 b)
            + rVectorPart (1 + 2) (rVectorPart 1 a * rVectorPart 2 b))
          + (rVectorPart (2 + 0) (rVectorPart 2 a * rVectorPart 0 b)
            + rVectorPart (2 + 1) (rVectorPart 2 a * rVectorPart 1 b)
            + rVectorPart (2 + 2) (rVectorPart 2 a * rVectorPart 2 b)) := by
        rw [sum_range_three, sum_range_three, sum_range_three, sum_range_three]
    -- `a` and `b` are vectors: every grade part but the first is 0
    _ = (rVectorPart (0 + 0) (0 * 0)
            + rVectorPart (0 + 1) (0 * rVectorPart 1 b)
            + rVectorPart (0 + 2) (0 * 0))
          + (rVectorPart (1 + 0) (rVectorPart 1 a * 0)
            + rVectorPart (1 + 1) (rVectorPart 1 a * rVectorPart 1 b)
            + rVectorPart (1 + 2) (rVectorPart 1 a * 0))
          + (rVectorPart (2 + 0) (0 * 0)
            + rVectorPart (2 + 1) (0 * rVectorPart 1 b)
            + rVectorPart (2 + 2) (0 * 0)) := by
        rw [ha0, ha2, hb0, hb2]
    -- a product with 0 is 0, its grade part is 0, and adding 0 changes nothing
    _ = rVectorPart (1 + 1) (rVectorPart 1 a * rVectorPart 1 b) := by
        simp only [zero_mul, mul_zero, rVectorPart_zero, add_zero, zero_add]
    -- a vector is its own grade-1 part
    _ = rVectorPart 2 (a * b) := by
        rw [rVectorPart_one_of_isVector ha, rVectorPart_one_of_isVector hb]
    -- a vector in coordinates
    _ = rVectorPart 2 ((a ({0} : Blade 2) • e₁ + a ({1} : Blade 2) • e₂)
          * (b ({0} : Blade 2) • e₁ + b ({1} : Blade 2) • e₂)) := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- the grade-2 part of the product, above
    _ = (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) • e₁₂ :=
        rVectorPart_two_mul_coords _ _ _ _

-- chain
/-- **The scalar product of two vectors, from its definition `⟨a*b⟩₀` (H&S eq. 1.44) to
    coordinates.** -/
theorem scalarProduct_coords {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    scalarProduct a b = a ({0} : Blade 2) * b ({0} : Blade 2) + a ({1} : Blade 2) * b ({1} : Blade 2) := by
  calc scalarProduct a b
    -- the definition: the coefficient of 1 in the product
    _ = (a * b) ∅ := rfl
    -- a vector in coordinates
    _ = ((a ({0} : Blade 2) • e₁ + a ({1} : Blade 2) • e₂)
          * (b ({0} : Blade 2) • e₁ + b ({1} : Blade 2) • e₂)) ∅ := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- the product in coordinates, above
    _ = ((a ({0} : Blade 2) * b ({0} : Blade 2) + a ({1} : Blade 2) * b ({1} : Blade 2)) • (1 : Gn 2)
          + (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) • e₁₂) ∅ := by
        rw [mul_coords]
    -- the coefficient of a sum, term by term
    _ = (a ({0} : Blade 2) * b ({0} : Blade 2) + a ({1} : Blade 2) * b ({1} : Blade 2)) * (1 : Gn 2) ∅
          + (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) * e₁₂ ∅ := rfl
    -- the coefficient of 1 is 1 in `1` and 0 in every other blade
    _ = (a ({0} : Blade 2) * b ({0} : Blade 2) + a ({1} : Blade 2) * b ({1} : Blade 2)) * 1
          + (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) * 0 := by
        rw [one_apply_empty, e_apply_empty (by decide)]
    -- a number times 1 is itself, a number times 0 is 0, and adding 0 changes nothing
    _ = a ({0} : Blade 2) * b ({0} : Blade 2) + a ({1} : Blade 2) * b ({1} : Blade 2) := by
        simp only [mul_one, mul_zero, add_zero]

-- chain
/-- The inner product of two vectors in coordinates: their scalar product, as a multiple of
    `1`. -/
theorem inner_vec_coords {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    inner a b = (a ({0} : Blade 2) * b ({0} : Blade 2) + a ({1} : Blade 2) * b ({1} : Blade 2)) • 1 := by
  calc inner a b
    -- on two vectors the one term left is the scalar part of `a*b`
    _ = scalarProduct a b • 1 := inner_vec ha hb
    -- the scalar product in coordinates, above
    _ = (a ({0} : Blade 2) * b ({0} : Blade 2) + a ({1} : Blade 2) * b ({1} : Blade 2)) • 1 := by rw [scalarProduct_coords ha hb]

end Dim2

/-! `toG2` of each basis blade, and of a vector given by its coordinates. -/

theorem toG2_e1 : toG2 (e ({0} : Blade 2)) = G2.e_1 := by
  ext <;> simp (decide := true) [toG2, e, G2.e_1]
theorem toG2_e2 : toG2 (e ({1} : Blade 2)) = G2.e_2 := by
  ext <;> simp (decide := true) [toG2, e, G2.e_2]
theorem toG2_e12 : toG2 (e ({0, 1} : Blade 2)) = G2.e_12 := by
  ext <;> simp (decide := true) [toG2, e, G2.e_12]
theorem toG2_vec (x : Fin 2 → ℝ) : toG2 (vec x) = G2.vec (x 0) (x 1) := by
  ext
  · exact isVector_vec x _ (by decide)
  · exact vec_singleton x 0
  · exact vec_singleton x 1
  · exact isVector_vec x _ (by decide)

-- chain
/-- **The wedge of two vectors in `G2.lean`, from Hestenes' definition to coordinates.** -/
theorem toG2_outer_coords {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    toG2 (outer a b) =
      G2.smul (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) G2.e_12 := by
  calc toG2 (outer a b)
    -- the outer product of two vectors in coordinates, above
    _ = toG2 ((a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) • e ({0, 1} : Blade 2)) := by
        rw [Dim2.outer_vec_coords ha hb]
    -- sums and multiples become those of `G2.lean`
    _ = G2.smul (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) (toG2 (e ({0, 1} : Blade 2))) := rfl
    -- and so do the basis blades
    _ = G2.smul (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) G2.e_12 := by
        rw [toG2_e12]

-- chain
/-- **`a*b = a·b + a∧b` crosses to `G2.lean`**: the statement in `Gn` is
    `Gn.mul_eq_dot_add_wedge`. -/
theorem toG2_mul_of_vectors {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    toG2 (a * b) = G2.add (G2.scalar (scalarProduct a b)) (G2.wedge (toG2 a) (toG2 b)) := by
  calc toG2 (a * b)
    -- the product of two vectors is their dot product and their wedge
    _ = toG2 (dot a b + wedge a b) := by rw [mul_eq_dot_add_wedge ha hb]
    -- the dot product of two vectors is their scalar product, as a scalar
    _ = toG2 (scalarProduct a b • 1 + wedge a b) := by rw [dot_vec ha hb]
    -- sums and multiples become those of `G2.lean`
    _ = G2.add (G2.smul (scalarProduct a b) (toG2 1)) (toG2 (wedge a b)) := rfl
    -- and so do `1` and the wedge
    _ = G2.add (G2.smul (scalarProduct a b) G2.one) (G2.wedge (toG2 a) (toG2 b)) := by
        rw [toG2_one, toG2_wedge]
    -- a multiple of `1` is a scalar
    _ = G2.add (G2.scalar (scalarProduct a b)) (G2.wedge (toG2 a) (toG2 b)) := by
        rw [G2.smul_one_eq_scalar]

/-! ### 𝒢₃ -/

/-- The 8 blades of 𝒢₃, listed. -/
theorem univ_blade3 : (univ : Finset (Blade 3)) = {(∅ : Blade 3), ({0} : Blade 3), ({1} : Blade 3), ({2} : Blade 3), ({0, 1} : Blade 3), ({0, 2} : Blade 3), ({1, 2} : Blade 3), ({0, 1, 2} : Blade 3)} := by decide

/-- A sum over the blades of 𝒢₃, written out. -/
theorem sum_blade3 (f : Blade 3 → ℝ) : ∑ S, f S = f (∅ : Blade 3) + f ({0} : Blade 3) + f ({1} : Blade 3) + f ({2} : Blade 3) + f ({0, 1} : Blade 3) + f ({0, 2} : Blade 3) + f ({1, 2} : Blade 3) + f ({0, 1, 2} : Blade 3) := by
  rw [univ_blade3]
  repeat rw [Finset.sum_insert (by decide)]
  rw [Finset.sum_singleton]; ring

/-- Read a `Gn 3` as the hand-written `G3`. -/
def toG3 (A : Gn 3) : GacalcProofs.G3 :=
  ⟨A (∅ : Blade 3), A ({0} : Blade 3), A ({1} : Blade 3), A ({2} : Blade 3), A ({0, 1} : Blade 3), A ({0, 2} : Blade 3), A ({1, 2} : Blade 3), A ({0, 1, 2} : Blade 3)⟩

/-- **The general product at `n = 3` is the product written out in `G3.lean`.** -/
theorem toG3_mul (A B : Gn 3) : toG3 (A * B) = GacalcProofs.G3.mul (toG3 A) (toG3 B) := by
  have h0 : (A * B) (∅ : Blade 3) = (A (∅ : Blade 3) * B (∅ : Blade 3)) + (A ({0} : Blade 3) * B ({0} : Blade 3)) + (A ({1} : Blade 3) * B ({1} : Blade 3)) + (A ({2} : Blade 3) * B ({2} : Blade 3)) + -(A ({0, 1} : Blade 3) * B ({0, 1} : Blade 3)) + -(A ({0, 2} : Blade 3) * B ({0, 2} : Blade 3)) + -(A ({1, 2} : Blade 3) * B ({1, 2} : Blade 3)) + -(A ({0, 1, 2} : Blade 3) * B ({0, 1, 2} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ (∅ : Blade 3) = (∅ : Blade 3) from by decide, show ({0} : Blade 3) ∆ (∅ : Blade 3) = ({0} : Blade 3) from by decide, show ({1} : Blade 3) ∆ (∅ : Blade 3) = ({1} : Blade 3) from by decide, show ({2} : Blade 3) ∆ (∅ : Blade 3) = ({2} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ (∅ : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ (∅ : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ (∅ : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ (∅ : Blade 3) = ({0, 1, 2} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({0} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({1} : Blade 3) = 1 from by decide, show sign ({2} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({0, 1} : Blade 3) ({0, 1} : Blade 3) = -1 from by decide, show sign ({0, 2} : Blade 3) ({0, 2} : Blade 3) = -1 from by decide, show sign ({1, 2} : Blade 3) ({1, 2} : Blade 3) = -1 from by decide, show sign ({0, 1, 2} : Blade 3) ({0, 1, 2} : Blade 3) = -1 from by decide]
    push_cast; ring
  have h1 : (A * B) ({0} : Blade 3) = (A (∅ : Blade 3) * B ({0} : Blade 3)) + (A ({0} : Blade 3) * B (∅ : Blade 3)) + -(A ({1} : Blade 3) * B ({0, 1} : Blade 3)) + -(A ({2} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({0, 1} : Blade 3) * B ({1} : Blade 3)) + (A ({0, 2} : Blade 3) * B ({2} : Blade 3)) + -(A ({1, 2} : Blade 3) * B ({0, 1, 2} : Blade 3)) + -(A ({0, 1, 2} : Blade 3) * B ({1, 2} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({0} : Blade 3) = ({0} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({0} : Blade 3) = (∅ : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({0} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({0} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({0} : Blade 3) = ({1} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({0} : Blade 3) = ({2} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({0} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({0} : Blade 3) = ({1, 2} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({0} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({0, 1} : Blade 3) = -1 from by decide, show sign ({2} : Blade 3) ({0, 2} : Blade 3) = -1 from by decide, show sign ({0, 1} : Blade 3) ({1} : Blade 3) = 1 from by decide, show sign ({0, 2} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({1, 2} : Blade 3) ({0, 1, 2} : Blade 3) = -1 from by decide, show sign ({0, 1, 2} : Blade 3) ({1, 2} : Blade 3) = -1 from by decide]
    push_cast; ring
  have h2 : (A * B) ({1} : Blade 3) = (A (∅ : Blade 3) * B ({1} : Blade 3)) + (A ({0} : Blade 3) * B ({0, 1} : Blade 3)) + (A ({1} : Blade 3) * B (∅ : Blade 3)) + -(A ({2} : Blade 3) * B ({1, 2} : Blade 3)) + -(A ({0, 1} : Blade 3) * B ({0} : Blade 3)) + (A ({0, 2} : Blade 3) * B ({0, 1, 2} : Blade 3)) + (A ({1, 2} : Blade 3) * B ({2} : Blade 3)) + (A ({0, 1, 2} : Blade 3) * B ({0, 2} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({1} : Blade 3) = ({1} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({1} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({1} : Blade 3) = (∅ : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({1} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({1} : Blade 3) = ({0} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({1} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({1} : Blade 3) = ({2} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({1} : Blade 3) = ({0, 2} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({1} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({0, 1} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({2} : Blade 3) ({1, 2} : Blade 3) = -1 from by decide, show sign ({0, 1} : Blade 3) ({0} : Blade 3) = -1 from by decide, show sign ({0, 2} : Blade 3) ({0, 1, 2} : Blade 3) = 1 from by decide, show sign ({1, 2} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({0, 1, 2} : Blade 3) ({0, 2} : Blade 3) = 1 from by decide]
    push_cast; ring
  have h3 : (A * B) ({2} : Blade 3) = (A (∅ : Blade 3) * B ({2} : Blade 3)) + (A ({0} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({1} : Blade 3) * B ({1, 2} : Blade 3)) + (A ({2} : Blade 3) * B (∅ : Blade 3)) + -(A ({0, 1} : Blade 3) * B ({0, 1, 2} : Blade 3)) + -(A ({0, 2} : Blade 3) * B ({0} : Blade 3)) + -(A ({1, 2} : Blade 3) * B ({1} : Blade 3)) + -(A ({0, 1, 2} : Blade 3) * B ({0, 1} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({2} : Blade 3) = ({2} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({2} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({2} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({2} : Blade 3) = (∅ : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({2} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({2} : Blade 3) = ({0} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({2} : Blade 3) = ({1} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({2} : Blade 3) = ({0, 1} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({0, 2} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({1, 2} : Blade 3) = 1 from by decide, show sign ({2} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({0, 1} : Blade 3) ({0, 1, 2} : Blade 3) = -1 from by decide, show sign ({0, 2} : Blade 3) ({0} : Blade 3) = -1 from by decide, show sign ({1, 2} : Blade 3) ({1} : Blade 3) = -1 from by decide, show sign ({0, 1, 2} : Blade 3) ({0, 1} : Blade 3) = -1 from by decide]
    push_cast; ring
  have h4 : (A * B) ({0, 1} : Blade 3) = (A (∅ : Blade 3) * B ({0, 1} : Blade 3)) + (A ({0} : Blade 3) * B ({1} : Blade 3)) + -(A ({1} : Blade 3) * B ({0} : Blade 3)) + (A ({2} : Blade 3) * B ({0, 1, 2} : Blade 3)) + (A ({0, 1} : Blade 3) * B (∅ : Blade 3)) + -(A ({0, 2} : Blade 3) * B ({1, 2} : Blade 3)) + (A ({1, 2} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({0, 1, 2} : Blade 3) * B ({2} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({0, 1} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({0, 1} : Blade 3) = ({1} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({0, 1} : Blade 3) = ({0} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({0, 1} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({0, 1} : Blade 3) = (∅ : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({0, 1} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({0, 1} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({0, 1} : Blade 3) = ({2} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({0, 1} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({1} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({0} : Blade 3) = -1 from by decide, show sign ({2} : Blade 3) ({0, 1, 2} : Blade 3) = 1 from by decide, show sign ({0, 1} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({0, 2} : Blade 3) ({1, 2} : Blade 3) = -1 from by decide, show sign ({1, 2} : Blade 3) ({0, 2} : Blade 3) = 1 from by decide, show sign ({0, 1, 2} : Blade 3) ({2} : Blade 3) = 1 from by decide]
    push_cast; ring
  have h5 : (A * B) ({0, 2} : Blade 3) = (A (∅ : Blade 3) * B ({0, 2} : Blade 3)) + (A ({0} : Blade 3) * B ({2} : Blade 3)) + -(A ({1} : Blade 3) * B ({0, 1, 2} : Blade 3)) + -(A ({2} : Blade 3) * B ({0} : Blade 3)) + (A ({0, 1} : Blade 3) * B ({1, 2} : Blade 3)) + (A ({0, 2} : Blade 3) * B (∅ : Blade 3)) + -(A ({1, 2} : Blade 3) * B ({0, 1} : Blade 3)) + -(A ({0, 1, 2} : Blade 3) * B ({1} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({0, 2} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({0, 2} : Blade 3) = ({2} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({0, 2} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({0, 2} : Blade 3) = ({0} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({0, 2} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({0, 2} : Blade 3) = (∅ : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({0, 2} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({0, 2} : Blade 3) = ({1} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({0, 2} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({0, 1, 2} : Blade 3) = -1 from by decide, show sign ({2} : Blade 3) ({0} : Blade 3) = -1 from by decide, show sign ({0, 1} : Blade 3) ({1, 2} : Blade 3) = 1 from by decide, show sign ({0, 2} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({1, 2} : Blade 3) ({0, 1} : Blade 3) = -1 from by decide, show sign ({0, 1, 2} : Blade 3) ({1} : Blade 3) = -1 from by decide]
    push_cast; ring
  have h6 : (A * B) ({1, 2} : Blade 3) = (A (∅ : Blade 3) * B ({1, 2} : Blade 3)) + (A ({0} : Blade 3) * B ({0, 1, 2} : Blade 3)) + (A ({1} : Blade 3) * B ({2} : Blade 3)) + -(A ({2} : Blade 3) * B ({1} : Blade 3)) + -(A ({0, 1} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({0, 2} : Blade 3) * B ({0, 1} : Blade 3)) + (A ({1, 2} : Blade 3) * B (∅ : Blade 3)) + (A ({0, 1, 2} : Blade 3) * B ({0} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({1, 2} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({1, 2} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({1, 2} : Blade 3) = ({2} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({1, 2} : Blade 3) = ({1} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({1, 2} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({1, 2} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({1, 2} : Blade 3) = (∅ : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({1, 2} : Blade 3) = ({0} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({1, 2} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({0, 1, 2} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({2} : Blade 3) ({1} : Blade 3) = -1 from by decide, show sign ({0, 1} : Blade 3) ({0, 2} : Blade 3) = -1 from by decide, show sign ({0, 2} : Blade 3) ({0, 1} : Blade 3) = 1 from by decide, show sign ({1, 2} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({0, 1, 2} : Blade 3) ({0} : Blade 3) = 1 from by decide]
    push_cast; ring
  have h7 : (A * B) ({0, 1, 2} : Blade 3) = (A (∅ : Blade 3) * B ({0, 1, 2} : Blade 3)) + (A ({0} : Blade 3) * B ({1, 2} : Blade 3)) + -(A ({1} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({2} : Blade 3) * B ({0, 1} : Blade 3)) + (A ({0, 1} : Blade 3) * B ({2} : Blade 3)) + -(A ({0, 2} : Blade 3) * B ({1} : Blade 3)) + (A ({1, 2} : Blade 3) * B ({0} : Blade 3)) + (A ({0, 1, 2} : Blade 3) * B (∅ : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({2} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({1} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({0} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = (∅ : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({0, 1, 2} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({1, 2} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({0, 2} : Blade 3) = -1 from by decide, show sign ({2} : Blade 3) ({0, 1} : Blade 3) = 1 from by decide, show sign ({0, 1} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({0, 2} : Blade 3) ({1} : Blade 3) = -1 from by decide, show sign ({1, 2} : Blade 3) ({0} : Blade 3) = 1 from by decide, show sign ({0, 1, 2} : Blade 3) (∅ : Blade 3) = 1 from by decide]
    push_cast; ring
  ext <;> simp only [toG3, GacalcProofs.G3.mul_table, h0, h1, h2, h3, h4, h5, h6, h7] <;> ring

/-! ### The other operations at `n = 3` -/

theorem toG3_add (A B : Gn 3) : toG3 (A + B) = G3.add (toG3 A) (toG3 B) := rfl
theorem toG3_sub (A B : Gn 3) : toG3 (A - B) = G3.sub (toG3 A) (toG3 B) := rfl
theorem toG3_neg (A : Gn 3) : toG3 (-A) = G3.neg (toG3 A) := rfl
theorem toG3_smul (k : ℝ) (A : Gn 3) : toG3 (k • A) = G3.smul k (toG3 A) := rfl

/-- Zero crosses to `G3.zero`. -/
theorem toG3_zero : toG3 (0 : Gn 3) = G3.zero := by
  ext <;> simp [toG3, G3.zero]

theorem toG3_one : toG3 (1 : Gn 3) = G3.one := by
  ext <;> simp [toG3, G3.one, one_apply]

/-- The grade part: the coefficients on the blades of `r` basis vectors, as `G3.lean` lists them. -/
theorem toG3_rVectorPart (r : ℕ) (A : Gn 3) :
    toG3 (rVectorPart r A) = G3.rVectorPart r (toG3 A) := by
  rcases r with _ | _ | _ | _ | r <;> ext <;> simp [toG3, rVectorPart, G3.rVectorPart,
    show (∅ : Blade 3).card = 0 from by decide,
    show ({0} : Blade 3).card = 1 from by decide,
    show ({1} : Blade 3).card = 1 from by decide,
    show ({2} : Blade 3).card = 1 from by decide,
    show ({0, 1} : Blade 3).card = 2 from by decide,
    show ({0, 2} : Blade 3).card = 2 from by decide,
    show ({1, 2} : Blade 3).card = 2 from by decide,
    show ({0, 1, 2} : Blade 3).card = 3 from by decide]

-- chain
/-- **The reverse** (H&S eq. 1.19): grade `r` takes the sign `(−1)^(r*(r−1)/2)`, and the sum over
    grades, written out, is the definition in `G3.lean`. -/
theorem toG3_reverse (A : Gn 3) : toG3 (reverse A) = G3.reverse (toG3 A) := by
  calc toG3 (reverse A)
    -- the reverse is the signed sum of the grade parts
    _ = toG3 (∑ r ∈ range 4, ((-1 : ℝ) ^ (r * (r - 1) / 2)) • rVectorPart r A) := by
        rw [reverse_eq_sum_rVectorPart]
    -- the sum written out
    _ = toG3 (((-1 : ℝ) ^ (0 * (0 - 1) / 2)) • rVectorPart 0 A
          + ((-1 : ℝ) ^ (1 * (1 - 1) / 2)) • rVectorPart 1 A
          + ((-1 : ℝ) ^ (2 * (2 - 1) / 2)) • rVectorPart 2 A
          + ((-1 : ℝ) ^ (3 * (3 - 1) / 2)) • rVectorPart 3 A) := by
        rw [sum_range_four]
    -- the sign of each grade (the exponent is 0 for grades 0 and 1)
    _ = toG3 ((1 : ℝ) • rVectorPart 0 A + (1 : ℝ) • rVectorPart 1 A + (-1 : ℝ) • rVectorPart 2 A + (-1 : ℝ) • rVectorPart 3 A) := by
        rw [reverse_sign_0, reverse_sign_2, reverse_sign_3]
    -- 1 times a multivector is itself, and −1 times it is its negative
    _ = toG3 (rVectorPart 0 A + rVectorPart 1 A + -rVectorPart 2 A + -rVectorPart 3 A) := by
        simp only [one_smul, neg_one_smul]
    -- sums, negatives and grade parts become those of `G3.lean`
    _ = G3.add (G3.add (G3.add (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 1 (toG3 A))) (G3.neg (G3.rVectorPart 2 (toG3 A)))) (G3.neg (G3.rVectorPart 3 (toG3 A))) := by
        simp only [toG3_add, toG3_neg, toG3_rVectorPart]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G3.sum [
        G3.rVectorPart 0 (toG3 A),
        G3.rVectorPart 1 (toG3 A),
        G3.neg (G3.rVectorPart 2 (toG3 A)),
        G3.neg (G3.rVectorPart 3 (toG3 A))] := by
        simp only [G3.sum_cons, G3.sum_nil, G3.add_assoc, G3.add_zero]
    -- which is the definition of the reverse there
    _ = G3.reverse (toG3 A) := rfl

/-- `G3.lean` takes the plain-number part of `A*A~`, 𝒢ₙ of `A~*A`; they are the same number. -/
theorem toG3_magnitudeSquared (A : Gn 3) : G3.magnitudeSquared (toG3 A) = magnitudeSquared A := by
  rw [magnitudeSquared, scalar_mul_comm, G3.magnitudeSquared, ← toG3_reverse, ← toG3_mul]; rfl

theorem toG3_magnitude (A : Gn 3) : G3.magnitude (toG3 A) = magnitude A := by
  rw [G3.magnitude, toG3_magnitudeSquared]; rfl

theorem toG3_scalarProduct (a b : Gn 3) : G3.scalarProduct (toG3 a) (toG3 b) = scalarProduct a b := by
  rw [G3.scalarProduct, ← toG3_mul]; rfl

theorem isVector_toG3 {a : Gn 3} (ha : IsVector a) : G3.IsVector (toG3 a) :=
  ⟨ha _ (by decide), ha _ (by decide), ha _ (by decide), ha _ (by decide), ha _ (by decide)⟩

-- chain
/-- **The outer product of any two multivectors of 𝒢₃** (H&S eq. 1.22) is `G3.wedge`: the double
    sum over grades, written out, is its definition. -/
theorem toG3_outer (A B : Gn 3) : toG3 (outer A B) = G3.wedge (toG3 A) (toG3 B) := by
  calc toG3 (outer A B)
    -- the definition of the outer product at `n = 3`
    _ = toG3 (∑ r ∈ range 4, ∑ s ∈ range 4, rVectorPart (r + s) (rVectorPart r A * rVectorPart s B)) := rfl
    -- the sum written out, sixteen terms
    _ = toG3 ((rVectorPart (0 + 0) (rVectorPart 0 A * rVectorPart 0 B)
              + rVectorPart (0 + 1) (rVectorPart 0 A * rVectorPart 1 B)
              + rVectorPart (0 + 2) (rVectorPart 0 A * rVectorPart 2 B)
              + rVectorPart (0 + 3) (rVectorPart 0 A * rVectorPart 3 B))
          + (rVectorPart (1 + 0) (rVectorPart 1 A * rVectorPart 0 B)
              + rVectorPart (1 + 1) (rVectorPart 1 A * rVectorPart 1 B)
              + rVectorPart (1 + 2) (rVectorPart 1 A * rVectorPart 2 B)
              + rVectorPart (1 + 3) (rVectorPart 1 A * rVectorPart 3 B))
          + (rVectorPart (2 + 0) (rVectorPart 2 A * rVectorPart 0 B)
              + rVectorPart (2 + 1) (rVectorPart 2 A * rVectorPart 1 B)
              + rVectorPart (2 + 2) (rVectorPart 2 A * rVectorPart 2 B)
              + rVectorPart (2 + 3) (rVectorPart 2 A * rVectorPart 3 B))
          + (rVectorPart (3 + 0) (rVectorPart 3 A * rVectorPart 0 B)
              + rVectorPart (3 + 1) (rVectorPart 3 A * rVectorPart 1 B)
              + rVectorPart (3 + 2) (rVectorPart 3 A * rVectorPart 2 B)
              + rVectorPart (3 + 3) (rVectorPart 3 A * rVectorPart 3 B))) := by
        rw [sum_range_four, sum_range_four, sum_range_four, sum_range_four, sum_range_four]
    -- sums, grade parts and products become those of `G3.lean`
    _ = G3.add (G3.add (G3.add
          (G3.add (G3.add (G3.add (G3.rVectorPart (0 + 0) (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 0 (toG3 B))))
            (G3.rVectorPart (0 + 1) (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 1 (toG3 B)))))
            (G3.rVectorPart (0 + 2) (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart (0 + 3) (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 3 (toG3 B)))))
          (G3.add (G3.add (G3.add (G3.rVectorPart (1 + 0) (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 0 (toG3 B))))
            (G3.rVectorPart (1 + 1) (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 1 (toG3 B)))))
            (G3.rVectorPart (1 + 2) (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart (1 + 3) (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 3 (toG3 B))))))
          (G3.add (G3.add (G3.add (G3.rVectorPart (2 + 0) (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 0 (toG3 B))))
            (G3.rVectorPart (2 + 1) (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 1 (toG3 B)))))
            (G3.rVectorPart (2 + 2) (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart (2 + 3) (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 3 (toG3 B))))))
          (G3.add (G3.add (G3.add (G3.rVectorPart (3 + 0) (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 0 (toG3 B))))
            (G3.rVectorPart (3 + 1) (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 1 (toG3 B)))))
            (G3.rVectorPart (3 + 2) (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart (3 + 3) (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 3 (toG3 B))))) := by
        simp only [toG3_add, toG3_rVectorPart, toG3_mul]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G3.sum [
        G3.rVectorPart (0 + 0) (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 0 (toG3 B))),
        G3.rVectorPart (0 + 1) (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart (0 + 2) (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart (0 + 3) (G3.mul (G3.rVectorPart 0 (toG3 A)) (G3.rVectorPart 3 (toG3 B))),
        G3.rVectorPart (1 + 0) (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 0 (toG3 B))),
        G3.rVectorPart (1 + 1) (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart (1 + 2) (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart (1 + 3) (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 3 (toG3 B))),
        G3.rVectorPart (2 + 0) (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 0 (toG3 B))),
        G3.rVectorPart (2 + 1) (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart (2 + 2) (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart (2 + 3) (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 3 (toG3 B))),
        G3.rVectorPart (3 + 0) (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 0 (toG3 B))),
        G3.rVectorPart (3 + 1) (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart (3 + 2) (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart (3 + 3) (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 3 (toG3 B)))] := by
        simp only [G3.sum_cons, G3.sum_nil, G3.add_assoc, G3.add_zero]
    -- which is the definition of the wedge there
    _ = G3.wedge (toG3 A) (toG3 B) := rfl

-- chain
/-- **The inner product of any two multivectors of 𝒢₃** (H&S eq. 1.21) is `G3.inner`: the double
    sum over grades, written out from grade 1, is its definition. -/
theorem toG3_inner (A B : Gn 3) : toG3 (inner A B) = G3.inner (toG3 A) (toG3 B) := by
  calc toG3 (inner A B)
    -- the definition of the inner product at `n = 3`
    _ = toG3 (∑ r ∈ range 4, ∑ s ∈ range 4, if r = 0 ∨ s = 0 then 0 else
          rVectorPart (max r s - min r s) (rVectorPart r A * rVectorPart s B)) := rfl
    -- the sum written out, sixteen terms
    _ = toG3 (((if 0 = 0 ∨ 0 = 0 then 0 else
              rVectorPart (max 0 0 - min 0 0) (rVectorPart 0 A * rVectorPart 0 B))
              + (if 0 = 0 ∨ 1 = 0 then 0 else
              rVectorPart (max 0 1 - min 0 1) (rVectorPart 0 A * rVectorPart 1 B))
              + (if 0 = 0 ∨ 2 = 0 then 0 else
              rVectorPart (max 0 2 - min 0 2) (rVectorPart 0 A * rVectorPart 2 B))
              + (if 0 = 0 ∨ 3 = 0 then 0 else
              rVectorPart (max 0 3 - min 0 3) (rVectorPart 0 A * rVectorPart 3 B)))
          + ((if 1 = 0 ∨ 0 = 0 then 0 else
              rVectorPart (max 1 0 - min 1 0) (rVectorPart 1 A * rVectorPart 0 B))
              + (if 1 = 0 ∨ 1 = 0 then 0 else
              rVectorPart (max 1 1 - min 1 1) (rVectorPart 1 A * rVectorPart 1 B))
              + (if 1 = 0 ∨ 2 = 0 then 0 else
              rVectorPart (max 1 2 - min 1 2) (rVectorPart 1 A * rVectorPart 2 B))
              + (if 1 = 0 ∨ 3 = 0 then 0 else
              rVectorPart (max 1 3 - min 1 3) (rVectorPart 1 A * rVectorPart 3 B)))
          + ((if 2 = 0 ∨ 0 = 0 then 0 else
              rVectorPart (max 2 0 - min 2 0) (rVectorPart 2 A * rVectorPart 0 B))
              + (if 2 = 0 ∨ 1 = 0 then 0 else
              rVectorPart (max 2 1 - min 2 1) (rVectorPart 2 A * rVectorPart 1 B))
              + (if 2 = 0 ∨ 2 = 0 then 0 else
              rVectorPart (max 2 2 - min 2 2) (rVectorPart 2 A * rVectorPart 2 B))
              + (if 2 = 0 ∨ 3 = 0 then 0 else
              rVectorPart (max 2 3 - min 2 3) (rVectorPart 2 A * rVectorPart 3 B)))
          + ((if 3 = 0 ∨ 0 = 0 then 0 else
              rVectorPart (max 3 0 - min 3 0) (rVectorPart 3 A * rVectorPart 0 B))
              + (if 3 = 0 ∨ 1 = 0 then 0 else
              rVectorPart (max 3 1 - min 3 1) (rVectorPart 3 A * rVectorPart 1 B))
              + (if 3 = 0 ∨ 2 = 0 then 0 else
              rVectorPart (max 3 2 - min 3 2) (rVectorPart 3 A * rVectorPart 2 B))
              + (if 3 = 0 ∨ 3 = 0 then 0 else
              rVectorPart (max 3 3 - min 3 3) (rVectorPart 3 A * rVectorPart 3 B)))) := by
        rw [sum_range_four, sum_range_four, sum_range_four, sum_range_four, sum_range_four]
    -- a term with a grade 0 is 0, and `|r − s|` is a number
    _ = toG3 ((0 + 0 + 0 + 0)
          + (0
              + rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 1 A * rVectorPart 2 B)
              + rVectorPart 2 (rVectorPart 1 A * rVectorPart 3 B))
          + (0
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 1 B)
              + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B)
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 3 B))
          + (0
              + rVectorPart 2 (rVectorPart 3 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 3 A * rVectorPart 2 B)
              + rVectorPart 0 (rVectorPart 3 A * rVectorPart 3 B))) := rfl
    -- adding 0 changes nothing: nine terms are left
    _ = toG3 ((rVectorPart 0 (rVectorPart 1 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 1 A * rVectorPart 2 B)
              + rVectorPart 2 (rVectorPart 1 A * rVectorPart 3 B))
          + (rVectorPart 1 (rVectorPart 2 A * rVectorPart 1 B)
              + rVectorPart 0 (rVectorPart 2 A * rVectorPart 2 B)
              + rVectorPart 1 (rVectorPart 2 A * rVectorPart 3 B))
          + (rVectorPart 2 (rVectorPart 3 A * rVectorPart 1 B)
              + rVectorPart 1 (rVectorPart 3 A * rVectorPart 2 B)
              + rVectorPart 0 (rVectorPart 3 A * rVectorPart 3 B))) := by
        simp only [add_zero, zero_add]
    -- sums, grade parts and products become those of `G3.lean`
    _ = G3.add (G3.add
          (G3.add (G3.add (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 1 (toG3 B))))
            (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart 2 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 3 (toG3 B)))))
          (G3.add (G3.add (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 1 (toG3 B))))
            (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 3 (toG3 B))))))
          (G3.add (G3.add (G3.rVectorPart 2 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 1 (toG3 B))))
            (G3.rVectorPart 1 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 2 (toG3 B)))))
            (G3.rVectorPart 0 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 3 (toG3 B))))) := by
        simp only [toG3_add, toG3_rVectorPart, toG3_mul]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G3.sum [
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart 2 (G3.mul (G3.rVectorPart 1 (toG3 A)) (G3.rVectorPart 3 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 2 (toG3 A)) (G3.rVectorPart 3 (toG3 B))),
        G3.rVectorPart 2 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 1 (toG3 B))),
        G3.rVectorPart 1 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 2 (toG3 B))),
        G3.rVectorPart 0 (G3.mul (G3.rVectorPart 3 (toG3 A)) (G3.rVectorPart 3 (toG3 B)))] := by
        simp only [G3.sum_cons, G3.sum_nil, G3.add_assoc, G3.add_zero]
    -- which is the definition of the inner product there
    _ = G3.inner (toG3 A) (toG3 B) := rfl

theorem toG3_dot (A B : Gn 3) : toG3 (dot A B) = G3.dot (toG3 A) (toG3 B) := toG3_inner A B

/-- The wedge crosses to the wedge written out in `G3.lean`, for all multivectors: on both
    sides it is the outer product. -/
theorem toG3_wedge (a b : Gn 3) :
    toG3 (wedge a b) = G3.wedge (toG3 a) (toG3 b) :=
  toG3_outer a b

/-- **The cosine of `Trig.lean` in `G3` is the cosine of `Gn`**, for any two multivectors. -/
theorem toG3_cosine (A B : Gn 3) : G3.cosine (toG3 A) (toG3 B) = cosine A B := by
  rw [G3.cosine, ← toG3_reverse, toG3_scalarProduct, toG3_magnitude, toG3_magnitude]
  rfl

/-- **`Trig.lean`'s cosine is the cosine of the right triangle's angle**, at `n = 3`. -/
theorem cosine_toG3 {a b : Gn 3} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (h : IsAngleBetween θ a b) : G3.cosine (toG3 a) (toG3 b) = Real.cos θ := by
  have hma := (magnitude_pos ha0).ne'
  have hmb := (magnitude_pos hb0).ne'
  rw [G3.cosine, G3.reverse_of_isVector (isVector_toG3 ha), toG3_scalarProduct, toG3_magnitude, toG3_magnitude,
    scalarProduct_eq_magnitude_mul_cos ha ha0 h]
  field_simp

/-- **`Trig.lean`'s sine is the sine of the right triangle's angle**, at `n = 3`. -/
theorem absSin_toG3 {a b : Gn 3} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (h : IsAngleBetween θ a b) : G3.absSin (toG3 a) (toG3 b) = Real.sin θ := by
  have hma := (magnitude_pos ha0).ne'
  have hmb := (magnitude_pos hb0).ne'
  rw [G3.absSin, ← toG3_wedge, toG3_magnitude, toG3_magnitude,
    toG3_magnitude, magnitude_wedge_eq_magnitude_mul_sin ha h]
  field_simp

/-- Write a hand-written `G3` as a `Gn 3`. -/
noncomputable def ofG3 (a : G3) : Gn 3 := fun S =>
  if S = (∅ : Blade 3) then a.s else if S = ({0} : Blade 3) then a.c1 else if S = ({1} : Blade 3) then a.c2 else if S = ({2} : Blade 3) then a.c3 else if S = ({0, 1} : Blade 3) then a.c12 else if S = ({0, 2} : Blade 3) then a.c13 else if S = ({1, 2} : Blade 3) then a.c23 else a.c123

/-- Every `G3` is a `Gn 3` read by `toG3` … -/
theorem toG3_ofG3 (a : G3) : toG3 (ofG3 a) = a := by
  ext <;> simp (decide := true) [toG3, ofG3]

/-- … and exactly one. -/
theorem ofG3_toG3 (A : Gn 3) : ofG3 (toG3 A) = A := by
  ext S
  have hS := Finset.mem_univ S
  rw [univ_blade3] at hS
  simp only [Finset.mem_insert, Finset.mem_singleton] at hS
  rcases hS with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> simp (decide := true) [toG3, ofG3]

/-- A vector of `G3.lean` is a vector of 𝒢ₙ: the converse of `isVector_toG3`. -/
theorem isVector_ofG3 {a : G3} (ha : G3.IsVector a) : IsVector (ofG3 a) := by
  obtain ⟨hs, h12, h13, h23, h123⟩ := ha
  intro S hS
  have hS' := Finset.mem_univ S
  rw [univ_blade3] at hS'
  simp only [Finset.mem_insert, Finset.mem_singleton] at hS'
  rcases hS' with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    first
    | exact absurd (by decide) hS
    | simpa (decide := true) [ofG3] using hs
    | simpa (decide := true) [ofG3] using h12
    | simpa (decide := true) [ofG3] using h13
    | simpa (decide := true) [ofG3] using h23
    | simpa (decide := true) [ofG3] using h123

/-! ### Named facts for the chains at `n = 3`: the basis blades, and a vector in coordinates -/

namespace Dim3

scoped notation "e₁" => e ({0} : Blade 3)
scoped notation "e₂" => e ({1} : Blade 3)
scoped notation "e₃" => e ({2} : Blade 3)
scoped notation "e₁₂" => e ({0, 1} : Blade 3)
scoped notation "e₁₃" => e ({0, 2} : Blade 3)
scoped notation "e₂₃" => e ({1, 2} : Blade 3)
scoped notation "e₁₂₃" => e ({0, 1, 2} : Blade 3)

/-! The products of the basis vectors. -/

theorem e1_mul_e1 : e₁ * e₁ = 1 := by
  rw [e_mul_e, show sign ({0} : Blade 3) {0} = 1 from by decide,
    show ({0} : Blade 3) ∆ {0} = ∅ from by decide, e_empty]; norm_num
theorem e1_mul_e2 : e₁ * e₂ = e₁₂ := by
  rw [e_mul_e, show sign ({0} : Blade 3) {1} = 1 from by decide,
    show ({0} : Blade 3) ∆ {1} = {0, 1} from by decide]; norm_num
theorem e1_mul_e3 : e₁ * e₃ = e₁₃ := by
  rw [e_mul_e, show sign ({0} : Blade 3) {2} = 1 from by decide,
    show ({0} : Blade 3) ∆ {2} = {0, 2} from by decide]; norm_num
theorem e2_mul_e1 : e₂ * e₁ = -e₁₂ := by
  rw [e_mul_e, show sign ({1} : Blade 3) {0} = -1 from by decide,
    show ({1} : Blade 3) ∆ {0} = {0, 1} from by decide]; norm_num
theorem e2_mul_e2 : e₂ * e₂ = 1 := by
  rw [e_mul_e, show sign ({1} : Blade 3) {1} = 1 from by decide,
    show ({1} : Blade 3) ∆ {1} = ∅ from by decide, e_empty]; norm_num
theorem e2_mul_e3 : e₂ * e₃ = e₂₃ := by
  rw [e_mul_e, show sign ({1} : Blade 3) {2} = 1 from by decide,
    show ({1} : Blade 3) ∆ {2} = {1, 2} from by decide]; norm_num
theorem e3_mul_e1 : e₃ * e₁ = -e₁₃ := by
  rw [e_mul_e, show sign ({2} : Blade 3) {0} = -1 from by decide,
    show ({2} : Blade 3) ∆ {0} = {0, 2} from by decide]; norm_num
theorem e3_mul_e2 : e₃ * e₂ = -e₂₃ := by
  rw [e_mul_e, show sign ({2} : Blade 3) {1} = -1 from by decide,
    show ({2} : Blade 3) ∆ {1} = {1, 2} from by decide]; norm_num
theorem e3_mul_e3 : e₃ * e₃ = 1 := by
  rw [e_mul_e, show sign ({2} : Blade 3) {2} = 1 from by decide,
    show ({2} : Blade 3) ∆ {2} = ∅ from by decide, e_empty]; norm_num

/-- A vector of 𝒢₃ in coordinates. -/
theorem vector_eq_coords {a : Gn 3} (ha : IsVector a) :
    a = a ({0} : Blade 3) • e₁ + a ({1} : Blade 3) • e₂ + a ({2} : Blade 3) • e₃ := by
  ext S
  have hS := Finset.mem_univ S
  rw [univ_blade3] at hS
  simp only [Finset.mem_insert, Finset.mem_singleton] at hS
  rcases hS with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    simp (decide := true) [e, ha (∅ : Blade 3) (by decide), ha ({0, 1} : Blade 3) (by decide), ha ({0, 2} : Blade 3) (by decide), ha ({1, 2} : Blade 3) (by decide), ha ({0, 1, 2} : Blade 3) (by decide)]

-- chain
/-- **The product of two vectors of 𝒢₃ in coordinates**: a number and a multiple of each `eᵢ*eⱼ`. -/
theorem mul_coords (x₁ x₂ x₃ y₁ y₂ y₃ : ℝ) :
    (x₁ • e₁ + x₂ • e₂ + x₃ • e₃) * (y₁ • e₁ + y₂ • e₂ + y₃ • e₃)
      = (x₁ * y₁ + x₂ * y₂ + x₃ * y₃) • 1 + (x₁ * y₂ - x₂ * y₁) • e₁₂ + (x₁ * y₃ - x₃ * y₁) • e₁₃ + (x₂ * y₃ - x₃ * y₂) • e₂₃ := by
  calc (x₁ • e₁ + x₂ • e₂ + x₃ • e₃) * (y₁ • e₁ + y₂ • e₂ + y₃ • e₃)
    -- the product distributes over the sums
    _ = (x₁ • e₁ * (y₁ • e₁) + x₁ • e₁ * (y₂ • e₂) + x₁ • e₁ * (y₃ • e₃))
          + (x₂ • e₂ * (y₁ • e₁) + x₂ • e₂ * (y₂ • e₂) + x₂ • e₂ * (y₃ • e₃))
          + (x₃ • e₃ * (y₁ • e₁) + x₃ • e₃ * (y₂ • e₂) + x₃ • e₃ * (y₃ • e₃)) := by
        rw [add_mul, add_mul, mul_add, mul_add, mul_add, mul_add, mul_add, mul_add]
    -- numbers move to the front
    _ = ((x₁ * y₁) • (e₁ * e₁) + (x₁ * y₂) • (e₁ * e₂) + (x₁ * y₃) • (e₁ * e₃))
          + ((x₂ * y₁) • (e₂ * e₁) + (x₂ * y₂) • (e₂ * e₂) + (x₂ * y₃) • (e₂ * e₃))
          + ((x₃ * y₁) • (e₃ * e₁) + (x₃ * y₂) • (e₃ * e₂) + (x₃ * y₃) • (e₃ * e₃)) := by
        simp only [smul_mul_smul_comm]
    -- the products of the basis vectors
    _ = ((x₁ * y₁) • 1 + (x₁ * y₂) • e₁₂ + (x₁ * y₃) • e₁₃)
          + ((x₂ * y₁) • -e₁₂ + (x₂ * y₂) • 1 + (x₂ * y₃) • e₂₃)
          + ((x₃ * y₁) • -e₁₃ + (x₃ * y₂) • -e₂₃ + (x₃ * y₃) • 1) := by
        simp only [e1_mul_e1, e1_mul_e2, e1_mul_e3, e2_mul_e1, e2_mul_e2, e2_mul_e3, e3_mul_e1, e3_mul_e2, e3_mul_e3]
    -- collect the terms on each blade (module: the vector-space laws)
    _ = (x₁ * y₁ + x₂ * y₂ + x₃ * y₃) • 1 + (x₁ * y₂ - x₂ * y₁) • e₁₂ + (x₁ * y₃ - x₃ * y₁) • e₁₃ + (x₂ * y₃ - x₃ * y₂) • e₂₃ := by module

-- chain
/-- The grade-2 part of that product. -/
theorem rVectorPart_two_mul_coords (x₁ x₂ x₃ y₁ y₂ y₃ : ℝ) :
    rVectorPart 2 ((x₁ • e₁ + x₂ • e₂ + x₃ • e₃) * (y₁ • e₁ + y₂ • e₂ + y₃ • e₃))
      = (x₁ * y₂ - x₂ * y₁) • e₁₂
          + (x₁ * y₃ - x₃ * y₁) • e₁₃
          + (x₂ * y₃ - x₃ * y₂) • e₂₃ := by
  calc rVectorPart 2 ((x₁ • e₁ + x₂ • e₂ + x₃ • e₃) * (y₁ • e₁ + y₂ • e₂ + y₃ • e₃))
    -- the product in coordinates
    _ = rVectorPart 2 ((x₁ * y₁ + x₂ * y₂ + x₃ * y₃) • 1 + (x₁ * y₂ - x₂ * y₁) • e₁₂ + (x₁ * y₃ - x₃ * y₁) • e₁₃ + (x₂ * y₃ - x₃ * y₂) • e₂₃) := by rw [mul_coords]
    -- the grade part of a sum, term by term
    _ = (x₁ * y₁ + x₂ * y₂ + x₃ * y₃) • rVectorPart 2 1
          + (x₁ * y₂ - x₂ * y₁) • rVectorPart 2 e₁₂
          + (x₁ * y₃ - x₃ * y₁) • rVectorPart 2 e₁₃
          + (x₂ * y₃ - x₃ * y₂) • rVectorPart 2 e₂₃ := by
        simp only [rVectorPart_add, rVectorPart_smul]
    -- keep grade 2: `1` has grade 0, `eᵢ*eⱼ` has grade 2
    _ = (x₁ * y₁ + x₂ * y₂ + x₃ * y₃) • 0
          + (x₁ * y₂ - x₂ * y₁) • e₁₂
          + (x₁ * y₃ - x₃ * y₁) • e₁₃
          + (x₂ * y₃ - x₃ * y₂) • e₂₃ := by
        rw [← e_empty, rVectorPart_e_of_card_ne (by decide), rVectorPart_e_of_card (by decide), rVectorPart_e_of_card (by decide), rVectorPart_e_of_card (by decide)]
    -- a multiple of 0 is 0, and adding 0 changes nothing
    _ = (x₁ * y₂ - x₂ * y₁) • e₁₂
          + (x₁ * y₃ - x₃ * y₁) • e₁₃
          + (x₂ * y₃ - x₃ * y₂) • e₂₃ := by
        simp only [smul_zero, zero_add]

-- chain
/-- **The outer product of two vectors, from Hestenes' definition (H&S eq. 1.22) to
    coordinates.** -/
theorem outer_vec_coords {a b : Gn 3} (ha : IsVector a) (hb : IsVector b) :
    outer a b
      = (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • e₁₂
          + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) • e₁₃
          + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • e₂₃ := by
  have ha0 : rVectorPart 0 a = 0 := rVectorPart_of_isVector_of_ne ha (by decide)
  have ha2 : rVectorPart 2 a = 0 := rVectorPart_of_isVector_of_ne ha (by decide)
  have ha3 : rVectorPart 3 a = 0 := rVectorPart_of_isVector_of_ne ha (by decide)
  have hb0 : rVectorPart 0 b = 0 := rVectorPart_of_isVector_of_ne hb (by decide)
  have hb2 : rVectorPart 2 b = 0 := rVectorPart_of_isVector_of_ne hb (by decide)
  have hb3 : rVectorPart 3 b = 0 := rVectorPart_of_isVector_of_ne hb (by decide)
  calc outer a b
    -- the definition of the outer product at `n = 3`
    _ = ∑ r ∈ range 4, ∑ s ∈ range 4, rVectorPart (r + s) (rVectorPart r a * rVectorPart s b) := rfl
    -- the sum written out
    _ = (rVectorPart (0 + 0) (rVectorPart 0 a * rVectorPart 0 b)
            + rVectorPart (0 + 1) (rVectorPart 0 a * rVectorPart 1 b)
            + rVectorPart (0 + 2) (rVectorPart 0 a * rVectorPart 2 b)
            + rVectorPart (0 + 3) (rVectorPart 0 a * rVectorPart 3 b))
          + (rVectorPart (1 + 0) (rVectorPart 1 a * rVectorPart 0 b)
            + rVectorPart (1 + 1) (rVectorPart 1 a * rVectorPart 1 b)
            + rVectorPart (1 + 2) (rVectorPart 1 a * rVectorPart 2 b)
            + rVectorPart (1 + 3) (rVectorPart 1 a * rVectorPart 3 b))
          + (rVectorPart (2 + 0) (rVectorPart 2 a * rVectorPart 0 b)
            + rVectorPart (2 + 1) (rVectorPart 2 a * rVectorPart 1 b)
            + rVectorPart (2 + 2) (rVectorPart 2 a * rVectorPart 2 b)
            + rVectorPart (2 + 3) (rVectorPart 2 a * rVectorPart 3 b))
          + (rVectorPart (3 + 0) (rVectorPart 3 a * rVectorPart 0 b)
            + rVectorPart (3 + 1) (rVectorPart 3 a * rVectorPart 1 b)
            + rVectorPart (3 + 2) (rVectorPart 3 a * rVectorPart 2 b)
            + rVectorPart (3 + 3) (rVectorPart 3 a * rVectorPart 3 b)) := by
        rw [sum_range_four, sum_range_four, sum_range_four, sum_range_four, sum_range_four]
    -- `a` and `b` are vectors: every grade part but the first is 0
    _ = (rVectorPart (0 + 0) (0 * 0)
            + rVectorPart (0 + 1) (0 * rVectorPart 1 b)
            + rVectorPart (0 + 2) (0 * 0)
            + rVectorPart (0 + 3) (0 * 0))
          + (rVectorPart (1 + 0) (rVectorPart 1 a * 0)
            + rVectorPart (1 + 1) (rVectorPart 1 a * rVectorPart 1 b)
            + rVectorPart (1 + 2) (rVectorPart 1 a * 0)
            + rVectorPart (1 + 3) (rVectorPart 1 a * 0))
          + (rVectorPart (2 + 0) (0 * 0)
            + rVectorPart (2 + 1) (0 * rVectorPart 1 b)
            + rVectorPart (2 + 2) (0 * 0)
            + rVectorPart (2 + 3) (0 * 0))
          + (rVectorPart (3 + 0) (0 * 0)
            + rVectorPart (3 + 1) (0 * rVectorPart 1 b)
            + rVectorPart (3 + 2) (0 * 0)
            + rVectorPart (3 + 3) (0 * 0)) := by
        rw [ha0, ha2, ha3, hb0, hb2, hb3]
    -- a product with 0 is 0, its grade part is 0, and adding 0 changes nothing
    _ = rVectorPart (1 + 1) (rVectorPart 1 a * rVectorPart 1 b) := by
        simp only [zero_mul, mul_zero, rVectorPart_zero, add_zero, zero_add]
    -- a vector is its own grade-1 part
    _ = rVectorPart 2 (a * b) := by
        rw [rVectorPart_one_of_isVector ha, rVectorPart_one_of_isVector hb]
    -- a vector in coordinates
    _ = rVectorPart 2 ((a ({0} : Blade 3) • e₁ + a ({1} : Blade 3) • e₂ + a ({2} : Blade 3) • e₃)
          * (b ({0} : Blade 3) • e₁ + b ({1} : Blade 3) • e₂ + b ({2} : Blade 3) • e₃)) := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- the grade-2 part of the product, above
    _ = (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • e₁₂
          + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) • e₁₃
          + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • e₂₃ :=
        rVectorPart_two_mul_coords _ _ _ _ _ _

-- chain
/-- **The scalar product of two vectors, from its definition `⟨a*b⟩₀` (H&S eq. 1.44) to
    coordinates.** -/
theorem scalarProduct_coords {a b : Gn 3} (ha : IsVector a) (hb : IsVector b) :
    scalarProduct a b = a ({0} : Blade 3) * b ({0} : Blade 3) + a ({1} : Blade 3) * b ({1} : Blade 3) + a ({2} : Blade 3) * b ({2} : Blade 3) := by
  calc scalarProduct a b
    -- the definition: the coefficient of 1 in the product
    _ = (a * b) ∅ := rfl
    -- a vector in coordinates
    _ = ((a ({0} : Blade 3) • e₁ + a ({1} : Blade 3) • e₂ + a ({2} : Blade 3) • e₃)
          * (b ({0} : Blade 3) • e₁ + b ({1} : Blade 3) • e₂ + b ({2} : Blade 3) • e₃)) ∅ := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- the product in coordinates, above
    _ = ((a ({0} : Blade 3) * b ({0} : Blade 3) + a ({1} : Blade 3) * b ({1} : Blade 3) + a ({2} : Blade 3) * b ({2} : Blade 3)) • (1 : Gn 3)
          + (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • e₁₂
          + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) • e₁₃
          + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • e₂₃) ∅ := by
        rw [mul_coords]
    -- the coefficient of a sum, term by term
    _ = (a ({0} : Blade 3) * b ({0} : Blade 3) + a ({1} : Blade 3) * b ({1} : Blade 3) + a ({2} : Blade 3) * b ({2} : Blade 3)) * (1 : Gn 3) ∅
          + (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) * e₁₂ ∅
          + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) * e₁₃ ∅
          + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) * e₂₃ ∅ := rfl
    -- the coefficient of 1 is 1 in `1` and 0 in every other blade
    _ = (a ({0} : Blade 3) * b ({0} : Blade 3) + a ({1} : Blade 3) * b ({1} : Blade 3) + a ({2} : Blade 3) * b ({2} : Blade 3)) * 1
          + (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) * 0
          + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) * 0
          + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) * 0 := by
        rw [one_apply_empty, e_apply_empty (by decide), e_apply_empty (by decide), e_apply_empty (by decide)]
    -- a number times 1 is itself, a number times 0 is 0, and adding 0 changes nothing
    _ = a ({0} : Blade 3) * b ({0} : Blade 3) + a ({1} : Blade 3) * b ({1} : Blade 3) + a ({2} : Blade 3) * b ({2} : Blade 3) := by
        simp only [mul_one, mul_zero, add_zero]

-- chain
/-- The inner product of two vectors in coordinates: their scalar product, as a multiple of
    `1`. -/
theorem inner_vec_coords {a b : Gn 3} (ha : IsVector a) (hb : IsVector b) :
    inner a b = (a ({0} : Blade 3) * b ({0} : Blade 3) + a ({1} : Blade 3) * b ({1} : Blade 3) + a ({2} : Blade 3) * b ({2} : Blade 3)) • 1 := by
  calc inner a b
    -- on two vectors the one term left is the scalar part of `a*b`
    _ = scalarProduct a b • 1 := inner_vec ha hb
    -- the scalar product in coordinates, above
    _ = (a ({0} : Blade 3) * b ({0} : Blade 3) + a ({1} : Blade 3) * b ({1} : Blade 3) + a ({2} : Blade 3) * b ({2} : Blade 3)) • 1 := by rw [scalarProduct_coords ha hb]

end Dim3

/-! `toG3` of each basis blade, and of a vector given by its coordinates. -/

theorem toG3_e1 : toG3 (e ({0} : Blade 3)) = G3.e_1 := by
  ext <;> simp (decide := true) [toG3, e, G3.e_1]
theorem toG3_e2 : toG3 (e ({1} : Blade 3)) = G3.e_2 := by
  ext <;> simp (decide := true) [toG3, e, G3.e_2]
theorem toG3_e3 : toG3 (e ({2} : Blade 3)) = G3.e_3 := by
  ext <;> simp (decide := true) [toG3, e, G3.e_3]
theorem toG3_e12 : toG3 (e ({0, 1} : Blade 3)) = G3.e_12 := by
  ext <;> simp (decide := true) [toG3, e, G3.e_12]
theorem toG3_e13 : toG3 (e ({0, 2} : Blade 3)) = G3.e_13 := by
  ext <;> simp (decide := true) [toG3, e, G3.e_13]
theorem toG3_e23 : toG3 (e ({1, 2} : Blade 3)) = G3.e_23 := by
  ext <;> simp (decide := true) [toG3, e, G3.e_23]
theorem toG3_e123 : toG3 (e ({0, 1, 2} : Blade 3)) = G3.e_123 := by
  ext <;> simp (decide := true) [toG3, e, G3.e_123]
theorem toG3_vec (x : Fin 3 → ℝ) : toG3 (vec x) = G3.vec (x 0) (x 1) (x 2) := by
  ext
  · exact isVector_vec x _ (by decide)
  · exact vec_singleton x 0
  · exact vec_singleton x 1
  · exact vec_singleton x 2
  · exact isVector_vec x _ (by decide)
  · exact isVector_vec x _ (by decide)
  · exact isVector_vec x _ (by decide)
  · exact isVector_vec x _ (by decide)

-- chain
/-- **The wedge of two vectors in `G3.lean`, from Hestenes' definition to coordinates.** -/
theorem toG3_outer_coords {a b : Gn 3} (ha : IsVector a) (hb : IsVector b) :
    toG3 (outer a b) =
      G3.add (G3.add (G3.smul (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) G3.e_12)
        (G3.smul (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) G3.e_13))
        (G3.smul (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) G3.e_23) := by
  calc toG3 (outer a b)
    -- the outer product of two vectors in coordinates, above
    _ = toG3 ((a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • e ({0, 1} : Blade 3)
          + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) • e ({0, 2} : Blade 3)
          + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • e ({1, 2} : Blade 3)) := by
        rw [Dim3.outer_vec_coords ha hb]
    -- sums and multiples become those of `G3.lean`
    _ = G3.add (G3.add (G3.smul (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) (toG3 (e ({0, 1} : Blade 3))))
        (G3.smul (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) (toG3 (e ({0, 2} : Blade 3)))))
        (G3.smul (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) (toG3 (e ({1, 2} : Blade 3)))) := rfl
    -- and so do the basis blades
    _ = G3.add (G3.add (G3.smul (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) G3.e_12)
        (G3.smul (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) G3.e_13))
        (G3.smul (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) G3.e_23) := by
        rw [toG3_e12, toG3_e13, toG3_e23]

-- chain
/-- **`a*b = a·b + a∧b` crosses to `G3.lean`**: the statement in `Gn` is
    `Gn.mul_eq_dot_add_wedge`. -/
theorem toG3_mul_of_vectors {a b : Gn 3} (ha : IsVector a) (hb : IsVector b) :
    toG3 (a * b) = G3.add (G3.scalar (scalarProduct a b)) (G3.wedge (toG3 a) (toG3 b)) := by
  calc toG3 (a * b)
    -- the product of two vectors is their dot product and their wedge
    _ = toG3 (dot a b + wedge a b) := by rw [mul_eq_dot_add_wedge ha hb]
    -- the dot product of two vectors is their scalar product, as a scalar
    _ = toG3 (scalarProduct a b • 1 + wedge a b) := by rw [dot_vec ha hb]
    -- sums and multiples become those of `G3.lean`
    _ = G3.add (G3.smul (scalarProduct a b) (toG3 1)) (toG3 (wedge a b)) := rfl
    -- and so do `1` and the wedge
    _ = G3.add (G3.smul (scalarProduct a b) G3.one) (G3.wedge (toG3 a) (toG3 b)) := by
        rw [toG3_one, toG3_wedge]
    -- a multiple of `1` is a scalar
    _ = G3.add (G3.scalar (scalarProduct a b)) (G3.wedge (toG3 a) (toG3 b)) := by
        rw [G3.smul_one_eq_scalar]

end Gn

end GacalcProofs
