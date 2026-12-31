import GacalcProofs.GnAngle
import GacalcProofs.Trig

/-! # The hand-written 𝒢₂ and 𝒢₃ are 𝒢ₙ at `n = 2` and `n = 3`

    `toG2` and `toG3` read a `Gn 2` or `Gn 3` as the coefficient structures of `G2.lean` and
    `G3.lean`, and `ofG2` and `ofG3` go back. Each operation of 𝒢ₙ becomes the one written out there:

    * the product (`toG2_mul`, `toG3_mul`; the two proofs are tables, each coefficient of the
      product, one line per blade);
    * the sum, difference, negative and scalar multiple, `1`, and the reverse;
    * `|A|²`, the magnitude, and the dot product;
    * the wedge of two vectors (`toG2_wedge`, `toG3_wedge`).

    So `Trig.lean`'s `cos_between` and `sin_between`, which are defined as `a·b / (|a|*|b|)` and
    `|a∧b| / (|a|*|b|)`, are the cosine and sine of the right triangle's angle of `GnAngle.lean`
    (`cos_between_toG2`, `sin_between_toG2`, and the same for `G3`). -/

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

theorem toG2_one : toG2 (1 : Gn 2) = G2.one := by
  ext <;> simp [toG2, G2.one, one_apply]

/-- The reverse: `(−1)^(r*(r−1)/2)` on grade `r` is the sign pattern written out in `G2.lean`. -/
theorem toG2_reverse (A : Gn 2) : toG2 (reverse A) = G2.reverse (toG2 A) := by
  ext <;> simp [toG2, G2.reverse_table, reverse, show sign (∅ : Blade 2) (∅ : Blade 2) = 1 from by decide, show sign ({0} : Blade 2) ({0} : Blade 2) = 1 from by decide, show sign ({1} : Blade 2) ({1} : Blade 2) = 1 from by decide, show sign ({0, 1} : Blade 2) ({0, 1} : Blade 2) = -1 from by decide]

/-- `G2.lean` takes the plain-number part of `A*A~`, 𝒢ₙ of `A~*A`; they are the same number. -/
theorem toG2_normSq (A : Gn 2) : G2.normSq (toG2 A) = normSq A := by
  rw [normSq, scalar_mul_comm, G2.normSq, ← toG2_reverse, ← toG2_mul]; rfl

theorem toG2_magnitude (A : Gn 2) : G2.magnitude (toG2 A) = magnitude A := by
  rw [G2.magnitude, toG2_normSq]; rfl

theorem toG2_scalarProduct (a b : Gn 2) : G2.scalarProduct (toG2 a) (toG2 b) = scalarProduct a b := by
  rw [G2.scalarProduct, ← toG2_mul]; rfl

theorem isVector_toG2 {a : Gn 2} (ha : IsVector a) : G2.IsVector (toG2 a) :=
  ⟨ha _ (by decide), ha _ (by decide)⟩

/-- The wedge of two vectors, the grade-2 part of `a*b`, is the wedge written out in `G2.lean`. -/
theorem toG2_wedge {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    toG2 (wedge a b) = G2.wedge (toG2 a) (toG2 b) := by
  have has : a (∅ : Blade 2) = 0 := ha _ (by decide)
  have hac12 : a ({0, 1} : Blade 2) = 0 := ha _ (by decide)
  have hbs : b (∅ : Blade 2) = 0 := hb _ (by decide)
  have hbc12 : b ({0, 1} : Blade 2) = 0 := hb _ (by decide)
  have hc12 := congrArg G2.c12 (toG2_mul a b)
  simp only [toG2, G2.mul_table, has, hac12, hbs, hbc12] at hc12
  ext <;> simp [toG2, G2.wedge_table, wedge, gradePart, has, hac12, hbs, hbc12, hc12,
    show (∅ : Blade 2).card = 0 from by decide, show ({0} : Blade 2).card = 1 from by decide, show ({1} : Blade 2).card = 1 from by decide, show ({0, 1} : Blade 2).card = 2 from by decide]

/-- **`Trig.lean`'s cosine is the cosine of the right triangle's angle**, at `n = 2`. -/
theorem cos_between_toG2 {a b : Gn 2} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (h : IsAngleBetween θ a b) : G2.cos_between (toG2 a) (toG2 b) = Real.cos θ := by
  have hma := (magnitude_pos ha0).ne'
  have hmb := (magnitude_pos hb0).ne'
  rw [G2.cos_between, toG2_scalarProduct, toG2_magnitude, toG2_magnitude,
    scalarProduct_eq_magnitude_mul_cos ha ha0 h]
  field_simp

/-- **`Trig.lean`'s sine is the sine of the right triangle's angle**, at `n = 2`. -/
theorem sin_between_toG2 {a b : Gn 2} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (h : IsAngleBetween θ a b) : G2.sin_between (toG2 a) (toG2 b) = Real.sin θ := by
  have hma := (magnitude_pos ha0).ne'
  have hmb := (magnitude_pos hb0).ne'
  rw [G2.sin_between, ← toG2_wedge ha (h.isVector_right ha), toG2_magnitude, toG2_magnitude,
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

theorem toG3_one : toG3 (1 : Gn 3) = G3.one := by
  ext <;> simp [toG3, G3.one, one_apply]

/-- The reverse: `(−1)^(r*(r−1)/2)` on grade `r` is the sign pattern written out in `G3.lean`. -/
theorem toG3_reverse (A : Gn 3) : toG3 (reverse A) = G3.reverse (toG3 A) := by
  ext <;> simp [toG3, G3.reverse_table, reverse, show sign (∅ : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({0} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({1} : Blade 3) = 1 from by decide, show sign ({2} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({0, 1} : Blade 3) ({0, 1} : Blade 3) = -1 from by decide, show sign ({0, 2} : Blade 3) ({0, 2} : Blade 3) = -1 from by decide, show sign ({1, 2} : Blade 3) ({1, 2} : Blade 3) = -1 from by decide, show sign ({0, 1, 2} : Blade 3) ({0, 1, 2} : Blade 3) = -1 from by decide]

/-- `G3.lean` takes the plain-number part of `A*A~`, 𝒢ₙ of `A~*A`; they are the same number. -/
theorem toG3_normSq (A : Gn 3) : G3.normSq (toG3 A) = normSq A := by
  rw [normSq, scalar_mul_comm, G3.normSq, ← toG3_reverse, ← toG3_mul]; rfl

theorem toG3_magnitude (A : Gn 3) : G3.magnitude (toG3 A) = magnitude A := by
  rw [G3.magnitude, toG3_normSq]; rfl

theorem toG3_scalarProduct (a b : Gn 3) : G3.scalarProduct (toG3 a) (toG3 b) = scalarProduct a b := by
  rw [G3.scalarProduct, ← toG3_mul]; rfl

theorem isVector_toG3 {a : Gn 3} (ha : IsVector a) : G3.IsVector (toG3 a) :=
  ⟨ha _ (by decide), ha _ (by decide), ha _ (by decide), ha _ (by decide), ha _ (by decide)⟩

/-- The wedge of two vectors, the grade-2 part of `a*b`, is the wedge written out in `G3.lean`. -/
theorem toG3_wedge {a b : Gn 3} (ha : IsVector a) (hb : IsVector b) :
    toG3 (wedge a b) = G3.wedge (toG3 a) (toG3 b) := by
  have has : a (∅ : Blade 3) = 0 := ha _ (by decide)
  have hac12 : a ({0, 1} : Blade 3) = 0 := ha _ (by decide)
  have hac13 : a ({0, 2} : Blade 3) = 0 := ha _ (by decide)
  have hac23 : a ({1, 2} : Blade 3) = 0 := ha _ (by decide)
  have hac123 : a ({0, 1, 2} : Blade 3) = 0 := ha _ (by decide)
  have hbs : b (∅ : Blade 3) = 0 := hb _ (by decide)
  have hbc12 : b ({0, 1} : Blade 3) = 0 := hb _ (by decide)
  have hbc13 : b ({0, 2} : Blade 3) = 0 := hb _ (by decide)
  have hbc23 : b ({1, 2} : Blade 3) = 0 := hb _ (by decide)
  have hbc123 : b ({0, 1, 2} : Blade 3) = 0 := hb _ (by decide)
  have hc12 := congrArg G3.c12 (toG3_mul a b)
  have hc13 := congrArg G3.c13 (toG3_mul a b)
  have hc23 := congrArg G3.c23 (toG3_mul a b)
  simp only [toG3, G3.mul_table, has, hac12, hac13, hac23, hac123, hbs, hbc12, hbc13, hbc23, hbc123] at hc12 hc13 hc23
  ext <;> simp [toG3, G3.wedge_table, wedge, gradePart, has, hac12, hac13, hac23, hac123, hbs, hbc12, hbc13, hbc23, hbc123, hc12, hc13, hc23,
    show (∅ : Blade 3).card = 0 from by decide, show ({0} : Blade 3).card = 1 from by decide, show ({1} : Blade 3).card = 1 from by decide, show ({2} : Blade 3).card = 1 from by decide, show ({0, 1} : Blade 3).card = 2 from by decide, show ({0, 2} : Blade 3).card = 2 from by decide, show ({1, 2} : Blade 3).card = 2 from by decide, show ({0, 1, 2} : Blade 3).card = 3 from by decide]

/-- **`Trig.lean`'s cosine is the cosine of the right triangle's angle**, at `n = 3`. -/
theorem cos_between_toG3 {a b : Gn 3} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (h : IsAngleBetween θ a b) : G3.cos_between (toG3 a) (toG3 b) = Real.cos θ := by
  have hma := (magnitude_pos ha0).ne'
  have hmb := (magnitude_pos hb0).ne'
  rw [G3.cos_between, toG3_scalarProduct, toG3_magnitude, toG3_magnitude,
    scalarProduct_eq_magnitude_mul_cos ha ha0 h]
  field_simp

/-- **`Trig.lean`'s sine is the sine of the right triangle's angle**, at `n = 3`. -/
theorem sin_between_toG3 {a b : Gn 3} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0) (hb0 : b ≠ 0)
    (h : IsAngleBetween θ a b) : G3.sin_between (toG3 a) (toG3 b) = Real.sin θ := by
  have hma := (magnitude_pos ha0).ne'
  have hmb := (magnitude_pos hb0).ne'
  rw [G3.sin_between, ← toG3_wedge ha (h.isVector_right ha), toG3_magnitude, toG3_magnitude,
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

end Gn

end GacalcProofs
