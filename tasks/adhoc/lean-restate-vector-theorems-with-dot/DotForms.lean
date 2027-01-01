import GacalcProofs.ReciprocalFrame3D
import GacalcProofs.Cross

/-! # A sample of theorems restated with `dot`, in the two candidate forms

    For tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md, milestone 3. Not part of the
    `GacalcProofs` library: check it from `proofs/` with
    `lake env lean ../tasks/adhoc/lean-restate-vector-theorems-with-dot/DotForms.lean`.

    Form (i) is the statement as it is, with `scalarProduct a b`, a real number.
    Form (ii) writes `dot a b`, a multivector: `dot a b = zero`, `add (dot a b) (wedge a b)`.
    Form (iii) reads the number out of it: `(dot a b).s`, as Python's `a.dot(b).scalar_part()`.

    Each theorem here is proved from its form-(i) original, so its proof is what the restatement
    costs on top of the proof that exists. -/
namespace GacalcProofs.G3

/-! ### The three links every restatement goes through -/

/-- For two vectors the dot product is their scalar product, as a scalar. `inner_vec`, under the
    name `dot`. -/
theorem dot_vec {a b : G3} (ha : IsVector a) (hb : IsVector b) : dot a b = scalar (scalarProduct a b) :=
  inner_vec ha hb

/-- The number read out of the dot product of two vectors is their scalar product. -/
theorem dot_s_vec {a b : G3} (ha : IsVector a) (hb : IsVector b) : (dot a b).s = scalarProduct a b := by
  rw [dot_vec ha hb]; rfl

/-- The dot product of two vectors is the zero multivector exactly when their scalar product is
    the number zero. -/
theorem dot_eq_zero_iff {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    dot a b = zero ↔ scalarProduct a b = 0 := by
  rw [dot_vec ha hb]
  constructor
  · intro h
    exact congrArg G3.s h
  · intro h
    rw [h]; rfl

/-! ### The split `a*b = a·b + a∧b`: the number is made a multivector again -/

/-- Form (ii) of `mul_eq_scalarProduct_add_wedge`. It reads as the page does, and as Hestenes'
    eq. 1.8: no `scalar (…)` around the first term. -/
theorem mul_eq_dot_add_wedge {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    mul a b = add (dot a b) (wedge a b) := by
  rw [dot_vec ha hb]; exact mul_eq_scalarProduct_add_wedge ha hb

/-- Form (iii) of the same has to wrap the number again, so it is no gain over form (i). -/
theorem mul_eq_dot_s_add_wedge {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    mul a b = add (scalar (dot a b).s) (wedge a b) := by
  rw [dot_s_vec ha hb]; exact mul_eq_scalarProduct_add_wedge ha hb

/-! ### Perpendicular, as a hypothesis -/

/-- Form (ii) of `mul_eq_wedge_of_perp`. -/
theorem mul_eq_wedge_of_perp_ii {a b : G3} (ha : IsVector a) (hb : IsVector b) (h : dot a b = zero) :
    mul a b = wedge a b :=
  mul_eq_wedge_of_perp ha hb ((dot_eq_zero_iff ha hb).mp h)

/-- Form (iii) of `mul_eq_wedge_of_perp`. -/
theorem mul_eq_wedge_of_perp_iii {a b : G3} (ha : IsVector a) (hb : IsVector b) (h : (dot a b).s = 0) :
    mul a b = wedge a b := by
  rw [dot_s_vec ha hb] at h
  exact mul_eq_wedge_of_perp ha hb h

/-- Form (ii) of Pythagoras, `normSq_add_of_perp`. -/
theorem normSq_add_of_perp_ii {u v : G3} (hu : IsVector u) (hv : IsVector v) (h : dot u v = zero) :
    normSq (add u v) = normSq u + normSq v :=
  normSq_add_of_perp hu hv ((dot_eq_zero_iff hu hv).mp h)

/-! ### Perpendicular, as a conclusion -/

/-- Form (ii) of `cross_perp_left_scalarProduct`. -/
theorem cross_perp_left_ii {a b : G3} (ha : IsVector a) (hb : IsVector b) : dot (cross a b) a = zero :=
  (dot_eq_zero_iff (isVector_cross ha hb) ha).mpr (cross_perp_left_scalarProduct ha hb)

/-- Form (iii) of `cross_perp_left_scalarProduct`. -/
theorem cross_perp_left_iii {a b : G3} (ha : IsVector a) (hb : IsVector b) : (dot (cross a b) a).s = 0 := by
  rw [dot_s_vec (isVector_cross ha hb) ha]
  exact cross_perp_left_scalarProduct ha hb

/-! ### A norm -/

/-- Form (ii) of `scalarProduct_self_vec_eq_normSq`: `a·a = |a|²`, both sides multivectors. -/
theorem dot_self_ii {a : G3} (ha : IsVector a) : dot a a = scalar (normSq a) := by
  rw [dot_vec ha ha, scalarProduct_self_vec_eq_normSq ha]

/-- Form (iii) of `scalarProduct_self_vec_eq_normSq`: `a·a = |a|²`, both sides numbers. -/
theorem dot_self_iii {a : G3} (ha : IsVector a) : (dot a a).s = normSq a := by
  rw [dot_s_vec ha ha]
  exact scalarProduct_self_vec_eq_normSq ha

/-! ### The reciprocal frame (`ReciprocalFrame3D.lean`, the file with the most uses) -/

/-- Form (ii) of the first row of `scalarProduct_recip_kronecker`: `a¹·a₁ = 1`, `a¹·a₂ = 0`,
    `a¹·a₃ = 0`, each side a multivector. -/
theorem dot_recip1_kronecker_ii {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : normSq (vol3 a1 a2 a3) ≠ 0) :
    dot (recip1 a1 a2 a3) a1 = one ∧ dot (recip1 a1 a2 a3) a2 = zero ∧ dot (recip1 a1 a2 a3) a3 = zero := by
  have hr := (isVector_recip ha1 ha2 ha3 hA).1
  obtain ⟨⟨h1, h2, h3⟩, _⟩ := scalarProduct_recip_kronecker ha1 ha2 ha3 hA
  rw [dot_vec hr ha1, dot_vec hr ha2, dot_vec hr ha3, h1, h2, h3]
  exact ⟨rfl, rfl, rfl⟩

/-- Form (iii) of the same row: each side a number. -/
theorem dot_recip1_kronecker_iii {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : normSq (vol3 a1 a2 a3) ≠ 0) :
    (dot (recip1 a1 a2 a3) a1).s = 1 ∧ (dot (recip1 a1 a2 a3) a2).s = 0 ∧ (dot (recip1 a1 a2 a3) a3).s = 0 := by
  have hr := (isVector_recip ha1 ha2 ha3 hA).1
  rw [dot_s_vec hr ha1, dot_s_vec hr ha2, dot_s_vec hr ha3]
  exact (scalarProduct_recip_kronecker ha1 ha2 ha3 hA).1

/-- Form (iii) of `reconstruct`, eq. 3.4: the three coordinates are numbers, so each is read
    out. Form (ii) cannot state it: `comb` takes numbers. -/
theorem reconstruct_iii {a1 a2 a3 y : G3} (ha1 : IsVector a1) (ha2 : IsVector a2) (ha3 : IsVector a3)
    (hy : IsVector y) (hA : normSq (vol3 a1 a2 a3) ≠ 0) :
    comb a1 a2 a3 (dot (recip1 a1 a2 a3) y).s (dot (recip2 a1 a2 a3) y).s (dot (recip3 a1 a2 a3) y).s
      = y := by
  obtain ⟨hr1, hr2, hr3⟩ := isVector_recip ha1 ha2 ha3 hA
  rw [dot_s_vec hr1 hy, dot_s_vec hr2 hy, dot_s_vec hr3 hy]
  exact reconstruct ha1 ha2 ha3 hy hA

/-- Form (iii) of `recip1_eq_normal_div`: three hypotheses about a dot product and a division by
    one. -/
theorem recip1_eq_normal_div_iii {a1 a2 a3 m : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hm : IsVector m) (hA : normSq (vol3 a1 a2 a3) ≠ 0)
    (hm2 : (dot m a2).s = 0) (hm3 : (dot m a3).s = 0) (hm1 : (dot m a1).s ≠ 0) :
    recip1 a1 a2 a3 = smul (1 / (dot m a1).s) m := by
  rw [dot_s_vec hm ha2] at hm2
  rw [dot_s_vec hm ha3] at hm3
  rw [dot_s_vec hm ha1] at hm1 ⊢
  exact recip1_eq_normal_div ha1 ha2 ha3 hm hA hm2 hm3 hm1

/-- The same with the hypotheses in form (ii). The division still needs the number, so the
    conclusion is in form (iii): one statement, two forms. -/
theorem recip1_eq_normal_div_ii {a1 a2 a3 m : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hm : IsVector m) (hA : normSq (vol3 a1 a2 a3) ≠ 0)
    (hm2 : dot m a2 = zero) (hm3 : dot m a3 = zero) (hm1 : dot m a1 ≠ zero) :
    recip1 a1 a2 a3 = smul (1 / (dot m a1).s) m := by
  rw [dot_s_vec hm ha1]
  exact recip1_eq_normal_div ha1 ha2 ha3 hm hA ((dot_eq_zero_iff hm ha2).mp hm2)
    ((dot_eq_zero_iff hm ha3).mp hm3) (fun h => hm1 ((dot_eq_zero_iff hm ha1).mpr h))

end GacalcProofs.G3
