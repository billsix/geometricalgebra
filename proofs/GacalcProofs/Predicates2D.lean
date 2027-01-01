import GacalcProofs.Versor2D

/-! # Orthogonality / parallelism predicates (𝒢₂)

    The 2D twin of `Predicates3D.lean`. Parallelism is the wedge test: `a ∧ b = 0 ⟺ b = k*a` for a
    nonzero vector `a` (`wedge_eq_zero_iff_parallel`). It states perpendicularity through the named scalar
    product `scalarProduct` (⟨A B⟩₀, defined in `Versor2D.lean`) over an arbitrary vector (`IsVector`),
    rather than by reading a raw coordinate field. -/
namespace GacalcProofs.G2

-- twin: GacalcProofs.G2.dual_perp_scalarProduct
/-- **The dual of a vector is perpendicular to it** (2D): for any vector `v` (`IsVector`), the dot
    product of its dual with itself is zero, `(v*) · v = 0`. Proved as the book does: regroup
    `v (v I⁻¹)` as `(v v) I⁻¹`, and a number times `I⁻¹` has no plain-number part. -/
theorem dual_perp_scalarProduct {v : G2} (hv : IsVector v) : dot (dual v) v = zero := by
  rw [dot_eq_zero_iff (isVector_dual hv) hv]
  -- the book's proof (`dual.rst`): regroup, a vector times itself is a number, a number times
  -- `I⁻¹` is all area
  rw [scalarProduct_comm, scalarProduct, dual, ← mul_assoc, mul_vec_self hv]
  simp only [scalar, mul_table, I_inv]; ring

/-- **A vector is parallel to its scalar multiples** (2D): `a ∧ (k*a) = 0`, including the
    anti-parallel `k < 0` case. The 2D twin of `G3.wedge_parallel_smul`. -/
theorem wedge_parallel_smul {a : G2} (ha : IsVector a) (k : ℝ) :
    wedge a (smul k a) = (⟨0, 0, 0, 0⟩ : G2) := by
  -- `a ∧ (k*a) = k*(a ∧ a)`, and `a ∧ a = 0`
  rw [wedge_smul_right, wedge_self_vec ha]
  ext <;> simp only [smul, mul_zero]

/-- **Wedge zero ⟹ parallel** (2D): for vectors `a`, `b` with `a ≠ 0`, if `a ∧ b = 0` (that is,
    `a₁*b₂ = a₂*b₁`) then `b = k*a` for some real `k`. The 2D twin of `G3.parallel_of_wedge_eq_zero`. -/
theorem parallel_of_wedge_eq_zero {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (ha0 : a ≠ (⟨0, 0, 0, 0⟩ : G2)) (h : wedge a b = (⟨0, 0, 0, 0⟩ : G2)) :
    ∃ k : ℝ, b = smul k a := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  have h12 : a.c1 * b.c2 - a.c2 * b.c1 = 0 := by
    have hc := congrArg G2.c12 h
    simp only [wedge_table, ha12, hbs, has, hb12] at hc
    linear_combination hc
  by_cases h1 : a.c1 = 0
  · by_cases h2 : a.c2 = 0
    · exact absurd (by ext <;> assumption) ha0
    · have hb1 : b.c1 = 0 := by
        have hp : a.c2 * b.c1 = 0 := by rw [h1] at h12; linear_combination -h12
        exact (mul_eq_zero.mp hp).resolve_left h2
      refine ⟨b.c2 / a.c2, ?_⟩
      ext <;> simp only [smul, has, hbs, ha12, hb12, h1, hb1, mul_zero]
      field_simp
  · refine ⟨b.c1 / a.c1, ?_⟩
    ext <;> simp only [smul, has, hbs, ha12, hb12, mul_zero]
    · field_simp
    · field_simp; linear_combination h12

/-- **`a ∧ b = 0 ⟺ a ∥ b`** (2D) for vectors with `a ≠ 0`. -/
theorem wedge_eq_zero_iff_parallel {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (ha0 : a ≠ (⟨0, 0, 0, 0⟩ : G2)) :
    wedge a b = (⟨0, 0, 0, 0⟩ : G2) ↔ ∃ k : ℝ, b = smul k a :=
  ⟨parallel_of_wedge_eq_zero ha hb ha0, fun ⟨k, hk⟩ => hk ▸ wedge_parallel_smul ha k⟩

end GacalcProofs.G2
