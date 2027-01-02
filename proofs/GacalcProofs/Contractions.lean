import GacalcProofs.G2
import GacalcProofs.G3
import GacalcProofs.GradeProjection

/-! # Left and right contraction (Taylor 2021, p. 103)

    `A ⌋ B` is `⟨⟨A⟩_r*⟨B⟩_s⟩_(s−r)` summed over the grades with `r ≤ s`, and `A ⌊ B` is
    `⟨⟨A⟩_r*⟨B⟩_s⟩_(r−s)` summed over the grades with `s ≤ r` (gacalc `left_contraction` and
    `right_contraction`, base.py). Each is defined for every multivector, as the sum written out;
    `Gn.leftContraction` and `Gn.rightContraction` are the same sums in any dimension
    (`Gn.toG2_leftContraction` and its three companions, `GnOperationTies.lean`). For a grade-`k`
    `A` and a grade-`m` `B` one term is left, `⟨A*B⟩_(m−k)` or `⟨A*B⟩_(k−m)`
    (`leftContraction_of_grades`, `rightContraction_of_grades`). Unlike Hestenes' inner product
    (`inner`), the contractions keep the terms with a grade 0: see
    `tasks/reference/contraction-and-dot-definitions.md`, and `leftContraction_scalar_vec` below. -/
namespace GacalcProofs

namespace G2

/-- The left contraction `A ⌋ B` of any two multivectors of 𝒢₂ (Taylor 2021 p. 103):
    `⟨⟨a⟩_r * ⟨b⟩_s⟩_(s−r)` summed over the grades with `r ≤ s`, written out (six terms).
    Unlike Hestenes' inner product it keeps the terms with a grade 0. This is `Gn.leftContraction` with
    the dimension fixed (`Gn.toG2_leftContraction`), and Python's `left_contraction`. -/
noncomputable def leftContraction (a b : G2) : G2 :=
  sum [
    rVectorPart 0 (mul (rVectorPart 0 a) (rVectorPart 0 b)),
    rVectorPart 1 (mul (rVectorPart 0 a) (rVectorPart 1 b)),
    rVectorPart 2 (mul (rVectorPart 0 a) (rVectorPart 2 b)),
    rVectorPart 0 (mul (rVectorPart 1 a) (rVectorPart 1 b)),
    rVectorPart 1 (mul (rVectorPart 1 a) (rVectorPart 2 b)),
    rVectorPart 0 (mul (rVectorPart 2 a) (rVectorPart 2 b))]

/-- The right contraction `A ⌊ B` of any two multivectors of 𝒢₂ (Taylor 2021 p. 103):
    `⟨⟨a⟩_r * ⟨b⟩_s⟩_(r−s)` summed over the grades with `s ≤ r`, written out (six terms).
    Unlike Hestenes' inner product it keeps the terms with a grade 0. This is `Gn.rightContraction` with
    the dimension fixed (`Gn.toG2_rightContraction`), and Python's `right_contraction`. -/
noncomputable def rightContraction (a b : G2) : G2 :=
  sum [
    rVectorPart 0 (mul (rVectorPart 0 a) (rVectorPart 0 b)),
    rVectorPart 1 (mul (rVectorPart 1 a) (rVectorPart 0 b)),
    rVectorPart 0 (mul (rVectorPart 1 a) (rVectorPart 1 b)),
    rVectorPart 2 (mul (rVectorPart 2 a) (rVectorPart 0 b)),
    rVectorPart 1 (mul (rVectorPart 2 a) (rVectorPart 1 b)),
    rVectorPart 0 (mul (rVectorPart 2 a) (rVectorPart 2 b))]

-- twin: GacalcProofs.G2.leftContraction_vec_bivector
/-- **A vector contracted into a bivector is their dot product** (𝒢₂): `a ⌋ B = a · B`. Both keep
    the grade-1 part of `a*B`; they differ only where a grade is 0. -/
theorem leftContraction_vec_bivector {a B : G2} (ha : IsVector a) (hB : IsBivector B) :
    leftContraction a B = dot a B := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hBs, hB1, hB2⟩ := hB
  ext <;> simp [leftContraction, dot, inner, sum, rVectorPart, mul_table, add, zero, smul, one, e_1, e_2, e_12,
    has, ha12, hBs, hB1, hB2]

end G2

namespace G3

/-- The left contraction `A ⌋ B` of any two multivectors of 𝒢₃ (Taylor 2021 p. 103):
    `⟨⟨a⟩_r * ⟨b⟩_s⟩_(s−r)` summed over the grades with `r ≤ s`, written out (ten terms).
    Unlike Hestenes' inner product it keeps the terms with a grade 0. This is `Gn.leftContraction` with
    the dimension fixed (`Gn.toG3_leftContraction`), and Python's `left_contraction`. -/
noncomputable def leftContraction (a b : G3) : G3 :=
  sum [
    rVectorPart 0 (mul (rVectorPart 0 a) (rVectorPart 0 b)),
    rVectorPart 1 (mul (rVectorPart 0 a) (rVectorPart 1 b)),
    rVectorPart 2 (mul (rVectorPart 0 a) (rVectorPart 2 b)),
    rVectorPart 3 (mul (rVectorPart 0 a) (rVectorPart 3 b)),
    rVectorPart 0 (mul (rVectorPart 1 a) (rVectorPart 1 b)),
    rVectorPart 1 (mul (rVectorPart 1 a) (rVectorPart 2 b)),
    rVectorPart 2 (mul (rVectorPart 1 a) (rVectorPart 3 b)),
    rVectorPart 0 (mul (rVectorPart 2 a) (rVectorPart 2 b)),
    rVectorPart 1 (mul (rVectorPart 2 a) (rVectorPart 3 b)),
    rVectorPart 0 (mul (rVectorPart 3 a) (rVectorPart 3 b))]

/-- The right contraction `A ⌊ B` of any two multivectors of 𝒢₃ (Taylor 2021 p. 103):
    `⟨⟨a⟩_r * ⟨b⟩_s⟩_(r−s)` summed over the grades with `s ≤ r`, written out (ten terms).
    Unlike Hestenes' inner product it keeps the terms with a grade 0. This is `Gn.rightContraction` with
    the dimension fixed (`Gn.toG3_rightContraction`), and Python's `right_contraction`. -/
noncomputable def rightContraction (a b : G3) : G3 :=
  sum [
    rVectorPart 0 (mul (rVectorPart 0 a) (rVectorPart 0 b)),
    rVectorPart 1 (mul (rVectorPart 1 a) (rVectorPart 0 b)),
    rVectorPart 0 (mul (rVectorPart 1 a) (rVectorPart 1 b)),
    rVectorPart 2 (mul (rVectorPart 2 a) (rVectorPart 0 b)),
    rVectorPart 1 (mul (rVectorPart 2 a) (rVectorPart 1 b)),
    rVectorPart 0 (mul (rVectorPart 2 a) (rVectorPart 2 b)),
    rVectorPart 3 (mul (rVectorPart 3 a) (rVectorPart 0 b)),
    rVectorPart 2 (mul (rVectorPart 3 a) (rVectorPart 1 b)),
    rVectorPart 1 (mul (rVectorPart 3 a) (rVectorPart 2 b)),
    rVectorPart 0 (mul (rVectorPart 3 a) (rVectorPart 3 b))]

/-- **For a grade-`k` `a` and a grade-`m` `b` the left contraction is one grade part of the product:**
    `⟨a*b⟩_(m - k)`, and zero when that grade would be negative. Every other term of the sum
    over grades is a part of `a` or of `b` that is zero. This is the form Python computes each
    pair of grade parts with. -/
theorem leftContraction_of_grades {k m : ℕ} {a b : G3} (ha : rVectorPart k a = a)
    (hb : rVectorPart m b = b) :
    leftContraction a b = if k ≤ m then rVectorPart (m - k) (mul a b) else zero := by
  have hA : ∀ j, j ≠ k → rVectorPart j a = zero := fun j hj => by
    rw [← ha]
    exact rVectorPart_of_ne hj a
  have hB : ∀ j, j ≠ m → rVectorPart j b = zero := fun j hj => by
    rw [← hb]
    exact rVectorPart_of_ne hj b
  by_cases hk : 3 < k
  · have h := eq_zero_of_rVectorPart_above hk ha
    subst h
    simp only [leftContraction, rVectorPart_zero, zero_mul, sum_cons, sum_nil, add_zero, ite_self]
  by_cases hm : 3 < m
  · have h := eq_zero_of_rVectorPart_above hm hb
    subst h
    simp only [leftContraction, rVectorPart_zero, mul_zero_right, sum_cons, sum_nil, add_zero, ite_self]
  have hk' : k ≤ 3 := Nat.le_of_not_lt hk
  have hm' : m ≤ 3 := Nat.le_of_not_lt hm
  interval_cases k <;> interval_cases m <;>
    simp [leftContraction, hA, hB, ha, hb, rVectorPart_zero, zero_mul, mul_zero_right, sum_cons, sum_nil,
      add_zero, zero_add]

/-- **For a grade-`k` `a` and a grade-`m` `b` the right contraction is one grade part of the product:**
    `⟨a*b⟩_(k - m)`, and zero when that grade would be negative. Every other term of the sum
    over grades is a part of `a` or of `b` that is zero. This is the form Python computes each
    pair of grade parts with. -/
theorem rightContraction_of_grades {k m : ℕ} {a b : G3} (ha : rVectorPart k a = a)
    (hb : rVectorPart m b = b) :
    rightContraction a b = if m ≤ k then rVectorPart (k - m) (mul a b) else zero := by
  have hA : ∀ j, j ≠ k → rVectorPart j a = zero := fun j hj => by
    rw [← ha]
    exact rVectorPart_of_ne hj a
  have hB : ∀ j, j ≠ m → rVectorPart j b = zero := fun j hj => by
    rw [← hb]
    exact rVectorPart_of_ne hj b
  by_cases hk : 3 < k
  · have h := eq_zero_of_rVectorPart_above hk ha
    subst h
    simp only [rightContraction, rVectorPart_zero, zero_mul, sum_cons, sum_nil, add_zero, ite_self]
  by_cases hm : 3 < m
  · have h := eq_zero_of_rVectorPart_above hm hb
    subst h
    simp only [rightContraction, rVectorPart_zero, mul_zero_right, sum_cons, sum_nil, add_zero, ite_self]
  have hk' : k ≤ 3 := Nat.le_of_not_lt hk
  have hm' : m ≤ 3 := Nat.le_of_not_lt hm
  interval_cases k <;> interval_cases m <;>
    simp [rightContraction, hA, hB, ha, hb, rVectorPart_zero, zero_mul, mul_zero_right, sum_cons, sum_nil,
      add_zero, zero_add]

/-- **A bigger blade cannot be contracted out of a smaller one:** if the grade `k` of `a` exceeds the
    grade `m` of `b`, the left contraction is zero (gacalc's `(e_1*e_2) ⌋ e_1 = 0`). -/
theorem leftContraction_eq_zero_of_lt {k m : ℕ} (h : m < k) {a b : G3} (ha : rVectorPart k a = a)
    (hb : rVectorPart m b = b) : leftContraction a b = zero := by
  simp only [leftContraction_of_grades ha hb, Nat.not_le.mpr h, ↓reduceIte]

/-- The mirror: if the grade `m` of `b` exceeds the grade `k` of `a`, the right contraction is zero. -/
theorem rightContraction_eq_zero_of_lt {k m : ℕ} (h : k < m) {a b : G3} (ha : rVectorPart k a = a)
    (hb : rVectorPart m b = b) : rightContraction a b = zero := by
  simp only [rightContraction_of_grades ha hb, Nat.not_le.mpr h, ↓reduceIte]

/-- **Equal grades** contract to the grade-0 part, the scalar `⟨a*b⟩₀`, from either side. -/
theorem leftContraction_same_grade {k : ℕ} {a b : G3} (ha : rVectorPart k a = a)
    (hb : rVectorPart k b = b) : leftContraction a b = rVectorPart 0 (mul a b) := by
  simp only [leftContraction_of_grades ha hb, Nat.le_refl, ↓reduceIte, Nat.sub_self]

/-- Likewise for the right contraction. -/
theorem rightContraction_same_grade {k : ℕ} {a b : G3} (ha : rVectorPart k a = a)
    (hb : rVectorPart k b = b) : rightContraction a b = rVectorPart 0 (mul a b) := by
  simp only [rightContraction_of_grades ha hb, Nat.le_refl, ↓reduceIte, Nat.sub_self]

/-- For two vectors the **left** contraction is the dot product. -/
theorem leftContraction_vec_vec {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    leftContraction a b = dot a b := by
  rw [dot_vec ha hb]
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hbs, hb12, hb13, hb23, hb123⟩ := hb
  ext <;> simp [leftContraction, sum, rVectorPart, mul_table, add, zero, scalar, scalarProduct,
    has, ha12, ha13, ha23, ha123, hbs, hb12, hb13, hb23, hb123]

/-- For two vectors the **right** contraction is likewise the dot product. -/
theorem rightContraction_vec_vec {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    rightContraction a b = dot a b := by
  rw [dot_vec ha hb]
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hbs, hb12, hb13, hb23, hb123⟩ := hb
  ext <;> simp [rightContraction, sum, rVectorPart, mul_table, add, zero, scalar, scalarProduct,
    has, ha12, ha13, ha23, ha123, hbs, hb12, hb13, hb23, hb123]

/-- **The terms with a grade 0 are kept: where Taylor's contraction and Hestenes' inner product
    differ.** A scalar `α` left-contracted with a vector `b` is the vector `α*b` (grade `1−0 = 1`);
    Hestenes' inner product with a scalar is `0`. -/
theorem leftContraction_scalar_vec (α : ℝ) {b : G3} (hb : IsVector b) :
    leftContraction (scalar α) b = smul α b := by
  obtain ⟨hbs, hb12, hb13, hb23, hb123⟩ := hb
  ext <;> simp [leftContraction, sum, rVectorPart, mul_table, add, zero, scalar, smul,
    hbs, hb12, hb13, hb23, hb123]

-- twin: GacalcProofs.G3.leftContraction_vec_bivector
/-- **A vector contracted into a bivector is their dot product** (𝒢₃): `a ⌋ B = a · B`. Both keep
    the grade-1 part of `a*B`; they differ only where a grade is 0. -/
theorem leftContraction_vec_bivector {a B : G3} (ha : IsVector a) (hB : IsBivector B) :
    leftContraction a B = dot a B := by
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
  ext <;> simp [leftContraction, dot, inner, sum, rVectorPart, mul_table, add, zero,
    has, ha12, ha13, ha23, ha123, hBs, hB1, hB2, hB3, hB123]

-- twin: GacalcProofs.G3.dot_wedge_eq_sub
/-- **A vector dotted with a plane** (𝒢₃): `w · (p ∧ q) = (w·p)*q − (w·q)*p`, for three vectors. -/
theorem dot_wedge_eq_sub {w p q : G3} (hw : IsVector w) (hp : IsVector p) (hq : IsVector q) :
    dot w (wedge p q) = sub (smul (scalarProduct w p) q) (smul (scalarProduct w q) p) := by
  obtain ⟨hws, hw12, hw13, hw23, hw123⟩ := hw
  obtain ⟨hps, hp12, hp13, hp23, hp123⟩ := hp
  obtain ⟨hqs, hq12, hq13, hq23, hq123⟩ := hq
  ext <;> simp [dot, inner, sum, rVectorPart, wedge_table, mul_table, add, sub, zero, smul, scalarProduct,
    hws, hw12, hw13, hw23, hw123, hps, hp12, hp13, hp23, hp123, hqs, hq12, hq13, hq23, hq123] <;> ring

end G3

end GacalcProofs
