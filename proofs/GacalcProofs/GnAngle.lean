import GacalcProofs.Gn

/-! # The angle between two vectors of 𝒢ₙ, and the two formulas

    `a·b = |a|*|b|*cos(θ)` and `|a∧b| = |a|*|b|*sin(θ)`, in every dimension. `Trig.lean` DEFINES the
    cosine and sine between two vectors by these formulas, following Hestenes; here the angle has a
    meaning of its own first, the right triangle of a geometry class (`IsAngleBetween`), which
    mentions neither the dot nor the wedge, and both formulas are theorems. Every two nonzero
    vectors have exactly one such angle (`existsUnique_angle`).

    Both proofs are the arguments `book/docs/product-from-projection.rst` makes in the plane. -/

open Finset
open scoped symmDiff

namespace GacalcProofs

namespace Gn

variable {n : ℕ}

/-- **Perpendicular, said without the dot product**: `u` and `w` are the legs of a right triangle, so
    Pythagoras holds, `|u + w|² = |u|² + |w|²`. -/
def Perp (u w : Gn n) : Prop := magnitudeSquared (u + w) = magnitudeSquared u + magnitudeSquared w

/-- Perpendicular in that sense is `u·w = 0`. -/
theorem perp_iff_dot_eq_zero {u w : Gn n} (hu : IsVector u) (hw : IsVector w) :
    Perp u w ↔ dot u w = 0 := by
  rw [dot_eq_zero_iff hu hw]
  have h : magnitudeSquared (u + w) = magnitudeSquared u + 2 * scalarProduct u w + magnitudeSquared w := by
    have h1 : (u + w) * (u + w) = u * u + (u * w + w * u) + w * w := by noncomm_ring
    have h2 : scalarProduct (u + w) (u + w) = scalarProduct u u + (scalarProduct u w + scalarProduct w u) + scalarProduct w w := by
      simp only [scalarProduct, h1, add_apply]
    rw [← scalarProduct_self (hu.add hw), h2, scalarProduct_comm w u, scalarProduct_self hu, scalarProduct_self hw]; ring
  rw [Perp, h]; constructor <;> intro h' <;> linarith

/-- **`θ` is the angle between `a` and `b`**, as a geometry class says it: drop the perpendicular `r`
    from the tip of `b` to the line of `a`. In that right triangle `b` is the hypotenuse, the leg along
    `a` reaches `|b|*cos(θ)` and the leg across has length `|b|*sin(θ)`. Neither the dot nor the wedge
    appears. -/
structure IsAngleBetween (θ : ℝ) (a b : Gn n) : Prop where
  nonneg : 0 ≤ θ
  le_pi : θ ≤ Real.pi
  triangle : ∃ r : Gn n, IsVector r ∧ Perp a r ∧
    b = (magnitude b * Real.cos θ / magnitude a) • a + r ∧ magnitude r = magnitude b * Real.sin θ

/-- The second vector of an angle is a vector: a multiple of the first, plus the leg across. -/
theorem IsAngleBetween.isVector_right {a b : Gn n} {θ : ℝ} (ha : IsVector a)
    (h : IsAngleBetween θ a b) : IsVector b := by
  obtain ⟨r, hr, -, hsplit, -⟩ := h.triangle
  rw [hsplit]; exact (ha.smul _).add hr

-- twin: GacalcProofs.Gn.scalarProduct_eq_magnitude_mul_cos
/-- `cos` of the angle between two multivectors, from the scalar product with the reverse:
    `⟨Ã B⟩/(|A|*|B|)` (Hestenes and Sobczyk p. 14, eq. 1.53b; gacalc `cosine`). Its coordinate
    forms are `G2.cosine` and `G3.cosine` (`toG2_cosine`, `toG3_cosine`). -/
noncomputable def cosine (A B : Gn n) : ℝ :=
  scalarProduct (reverse A) B / (magnitude A * magnitude B)

/-- **For a vector `a` the cosine is `(a·b)/(|a|*|b|)`:** a vector is its own reverse. -/
theorem cosine_vec {a : Gn n} (ha : IsVector a) (b : Gn n) :
    cosine a b = scalarProduct a b / (magnitude a * magnitude b) := by
  rw [cosine, reverse_vec ha]

/-- The unsigned sine of the angle between two multivectors, from the outer product:
    `|A∧B|/(|A|*|B|)`. gacalc's `abs_sin`; its coordinate forms are `G2.absSin` and
    `G3.absSin` (`toG2_absSin`, `toG3_absSin`). -/
noncomputable def absSin (A B : Gn n) : ℝ :=
  magnitude (outer A B) / (magnitude A * magnitude B)

/-- **`a·b = |a|*|b|*cos(θ)`, in every dimension.** Dot both sides of `b = (|b|*cos(θ)/|a|)*a + r` with
    `a`: the part across contributes nothing. -/
theorem scalarProduct_eq_magnitude_mul_cos {a b : Gn n} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0)
    (h : IsAngleBetween θ a b) : scalarProduct a b = magnitude a * magnitude b * Real.cos θ := by
  obtain ⟨r, hr, hperp, hsplit, -⟩ := h.triangle
  have hm := (magnitude_pos ha0).ne'
  have hd : scalarProduct a b = magnitude b * Real.cos θ / magnitude a * magnitude a ^ 2 := by
    nth_rewrite 1 [hsplit]
    rw [scalarProduct_add_right, scalarProduct_smul_right, (dot_eq_zero_iff ha hr).mp ((perp_iff_dot_eq_zero ha hr).mp hperp), scalarProduct_self ha,
      magnitude_sq, add_zero]
  rw [hd]; field_simp

-- twin: GacalcProofs.Gn.magnitude_wedge_eq_magnitude_mul_sin
/-- **`|a∧b| = |a|*|b|*sin(θ)`, in every dimension**: base times height. The wedge ignores the part of
    `b` along `a`, so `a∧b = a∧r`; `r` is across `a`, so `a∧r` is the whole product `a*r`, whose length
    is `|a|*|r|`. -/
theorem magnitude_wedge_eq_magnitude_mul_sin {a b : Gn n} {θ : ℝ} (ha : IsVector a)
    (h : IsAngleBetween θ a b) :
    magnitude (wedge a b) = magnitude a * magnitude b * Real.sin θ := by
  obtain ⟨r, hr, hperp, hsplit, hlen⟩ := h.triangle
  have hw : wedge a b = a * r := by
    rw [mul_eq_dot_add_wedge ha hr, (perp_iff_dot_eq_zero ha hr).mp hperp, zero_add]
    nth_rewrite 1 [hsplit]
    rw [wedge_add_right, wedge_smul_right, wedge_self ha, smul_zero, zero_add]
  rw [hw, magnitude_mul_vec a hr, hlen]; ring

-- twin: GacalcProofs.Gn.existsUnique_angle
/-- **Every two nonzero vectors have exactly one angle**, so the two formulas are about something. -/
theorem existsUnique_angle {a b : Gn n} (ha : IsVector a) (hb : IsVector b) (ha0 : a ≠ 0)
    (hb0 : b ≠ 0) : ∃! θ, IsAngleBetween θ a b := by
  have hma := magnitude_pos ha0
  have hmb := magnitude_pos hb0
  have hab := mul_pos hma hmb
  have hcs := abs_le.mp (abs_scalarProduct_le ha hb)
  set c : ℝ := scalarProduct a b / (magnitude a * magnitude b) with hc
  have hc1 : -1 ≤ c := by rw [hc, le_div_iff₀ hab]; linarith
  have hc2 : c ≤ 1 := by rw [hc, div_le_iff₀ hab]; linarith
  have hcos : Real.cos (Real.arccos c) = c := Real.cos_arccos hc1 hc2
  have hd : scalarProduct a b = magnitude a * magnitude b * c := by rw [hc]; field_simp
  refine ⟨Real.arccos c, ⟨Real.arccos_nonneg c, Real.arccos_le_pi c, ?_⟩, ?_⟩
  · set k : ℝ := magnitude b * c / magnitude a with hk
    have hr : IsVector (b - k • a) := hb.sub (ha.smul k)
    have hkd : k * magnitudeSquared a = scalarProduct a b := by rw [hd, hk, ← magnitude_sq]; field_simp
    refine ⟨b - k • a, hr, ?_, ?_, ?_⟩
    · rw [perp_iff_dot_eq_zero ha hr, dot_eq_zero_iff ha hr, scalarProduct_sub_right, scalarProduct_smul_right, scalarProduct_self ha, hkd, sub_self]
    · rw [hcos, ← hk]; abel
    · have hs : 0 ≤ Real.sin (Real.arccos c) :=
        Real.sin_nonneg_of_nonneg_of_le_pi (Real.arccos_nonneg c) (Real.arccos_le_pi c)
      have hperp : Perp (k • a) (b - k • a) := by
        rw [perp_iff_dot_eq_zero (ha.smul k) hr, dot_eq_zero_iff (ha.smul k) hr, scalarProduct_comm (k • a) (b - k • a), scalarProduct_smul_right,
          scalarProduct_comm (b - k • a) a, scalarProduct_sub_right, scalarProduct_smul_right, scalarProduct_self ha, hkd, sub_self, mul_zero]
      have hpyth : magnitudeSquared b = magnitudeSquared (k • a) + magnitudeSquared (b - k • a) := by
        rw [← hperp]; congr 1; abel
      have hka : magnitudeSquared (k • a) = (magnitude b * c) ^ 2 := by
        have : magnitudeSquared (k • a) = k ^ 2 * magnitudeSquared a := by
          rw [← scalarProduct_self (ha.smul k), scalarProduct_smul_right, scalarProduct_comm (k • a) a, scalarProduct_smul_right,
            scalarProduct_self ha]; ring
        rw [this, hk, ← magnitude_sq a]; field_simp
      rw [← sq_eq_sq₀ (magnitude_nonneg _) (mul_nonneg hmb.le hs), mul_pow, Real.sin_sq, hcos,
        magnitude_sq, magnitude_sq]
      rw [hka, mul_pow, magnitude_sq] at hpyth
      linarith
  · intro φ hφ
    have h1 := scalarProduct_eq_magnitude_mul_cos ha ha0 hφ
    have h2 : Real.cos φ = Real.cos (Real.arccos c) := by
      rw [hcos]; rw [hd] at h1; exact (mul_left_cancel₀ hab.ne' h1).symm
    exact Real.injOn_cos ⟨hφ.nonneg, hφ.le_pi⟩ ⟨Real.arccos_nonneg c, Real.arccos_le_pi c⟩ h2

end Gn

end GacalcProofs
