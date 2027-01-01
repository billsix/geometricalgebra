import GacalcProofs.RightTriangle

/-! # The halfway vector, at length 1

    `halfwayVector a b = |b|*a + |a|*b` (`Versor2D.lean`, `Rotation3D.lean`) is gacalc's
    `halfway_vector`: it makes equal angles with `a` and `b` (`cosine_halfwayVector`,
    `RightTriangle.lean`), and its length is `2*|a|*|b|*cos(θ/2)`. Lighting wants the same
    direction at length 1, gacalc's `halfway_vector_normalized`: with `L` toward the light
    and `V` toward the eye, Blinn-Phong's `H`. This file defines it and proves, in 𝒢₂ and 𝒢₃:

    * `magnitude_halfwayVectorNormalized`: its length is 1;
    * `cosine_halfwayVectorNormalized`: it makes equal angles with `a` and `b`;
    * `halfwayVectorNormalized_eq_normalize_add`: it is `â + b̂` normalized, the form a
      shader writes, `normalize(L + V)`.

    Each needs a halfway direction to exist: `a` and `b` nonzero and not opposite, stated
    as the vector being normalized having nonzero `magnitudeSquared`. -/

namespace GacalcProofs.G2

/-- The **unit halfway vector** of `a` and `b`: `halfwayVector a b` rescaled to length 1
    (`base.py` `halfway_vector_normalized`). -/
noncomputable def halfwayVectorNormalized (a b : G2) : G2 := normalize (halfwayVector a b)

/-- A normalized vector has length 1. -/
theorem magnitude_normalize {v : G2} (h : magnitudeSquared v ≠ 0) : magnitude (normalize v) = 1 := by
  have hm := magnitude_ne_zero_of_magnitudeSquared_ne_zero h
  have hnn : 0 ≤ 1 / magnitude v := by unfold magnitude; positivity
  rw [normalize, magnitude_smul_of_nonneg hnn]
  exact one_div_mul_cancel hm

/-- A nonzero vector has positive length. -/
theorem magnitude_pos_of_magnitudeSquared_ne_zero {v : G2} (h : magnitudeSquared v ≠ 0) : 0 < magnitude v := by
  have hnn : 0 ≤ magnitude v := by unfold magnitude; exact Real.sqrt_nonneg _
  exact lt_of_le_of_ne hnn (Ne.symm (magnitude_ne_zero_of_magnitudeSquared_ne_zero h))

/-- Rescaling the second vector by a positive number does not change the cosine. -/
theorem cosine_smul_right_of_pos {k : ℝ} (hk : 0 < k) (a v : G2) :
    cosine a (smul k v) = cosine a v := by
  rw [cosine, cosine, scalarProduct_smul_right, magnitude_smul_of_nonneg hk.le,
    show magnitude a * (k * magnitude v) = k * (magnitude a * magnitude v) by ring]
  exact mul_div_mul_left _ _ hk.ne'

-- twin: GacalcProofs.G2.magnitude_halfwayVectorNormalized
/-- **The unit halfway vector has length 1.** -/
theorem magnitude_halfwayVectorNormalized {a b : G2} (h : magnitudeSquared (halfwayVector a b) ≠ 0) :
    magnitude (halfwayVectorNormalized a b) = 1 :=
  magnitude_normalize h

-- twin: GacalcProofs.G2.cosine_halfwayVectorNormalized
/-- **The unit halfway vector is halfway:** it makes the same angle with `a` as with `b`,
    since rescaling `halfwayVector a b` by the positive `1/|h|` changes neither cosine. -/
theorem cosine_halfwayVectorNormalized {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) (hbn : magnitudeSquared b ≠ 0) (h : magnitudeSquared (halfwayVector a b) ≠ 0) :
    cosine a (halfwayVectorNormalized a b) = cosine b (halfwayVectorNormalized a b) := by
  have hk : 0 < 1 / magnitude (halfwayVector a b) := by
    have := magnitude_pos_of_magnitudeSquared_ne_zero h
    positivity
  rw [halfwayVectorNormalized, normalize, cosine_smul_right_of_pos hk,
    cosine_smul_right_of_pos hk]
  exact cosine_halfwayVector ha hb han hbn

/-- The halfway vector is `|a|*|b|` times the sum of the two unit vectors. -/
theorem halfwayVector_eq_smul_add_normalize {a b : G2} (han : magnitudeSquared a ≠ 0) (hbn : magnitudeSquared b ≠ 0) :
    halfwayVector a b = smul (magnitude a * magnitude b) (add (normalize a) (normalize b)) := by
  have hma := magnitude_ne_zero_of_magnitudeSquared_ne_zero han
  have hmb := magnitude_ne_zero_of_magnitudeSquared_ne_zero hbn
  simp only [halfwayVector, normalize, smul, add]
  ext <;> simp only <;> field_simp

-- twin: GacalcProofs.G2.halfwayVectorNormalized_eq_normalize_add
/-- **The shader's form:** the unit halfway vector is `â + b̂` normalized, `normalize(L + V)`
    for unit `L` and `V`. -/
theorem halfwayVectorNormalized_eq_normalize_add {a b : G2} (han : magnitudeSquared a ≠ 0)
    (hbn : magnitudeSquared b ≠ 0) (h : magnitudeSquared (add (normalize a) (normalize b)) ≠ 0) :
    halfwayVectorNormalized a b = normalize (add (normalize a) (normalize b)) := by
  have hk : 0 < magnitude a * magnitude b :=
    mul_pos (magnitude_pos_of_magnitudeSquared_ne_zero han) (magnitude_pos_of_magnitudeSquared_ne_zero hbn)
  rw [halfwayVectorNormalized, halfwayVector_eq_smul_add_normalize han hbn]
  exact normalize_smul_of_pos hk (magnitude_ne_zero_of_magnitudeSquared_ne_zero h)

end GacalcProofs.G2

namespace GacalcProofs.G3

/-- `|k*a| = k*|a|` for `k ≥ 0` (the 𝒢₃ twin of `Bootstrap2D`'s). -/
theorem magnitude_smul_of_nonneg {k : ℝ} (hk : 0 ≤ k) (a : G3) :
    magnitude (smul k a) = k * magnitude a := by
  unfold magnitude
  rw [magnitudeSquared_smul, Real.sqrt_mul (sq_nonneg k), Real.sqrt_sq hk]

/-- Rescaling by a positive number does not change the direction: `normalize (k*a) = â`. -/
theorem normalize_smul_of_pos {k : ℝ} (hk : 0 < k) {a : G3} (hma : magnitude a ≠ 0) :
    normalize (smul k a) = normalize a := by
  have hk' : k ≠ 0 := hk.ne'
  unfold normalize
  rw [magnitude_smul_of_nonneg hk.le]
  simp only [smul]
  ext <;> simp only <;> field_simp

/-- The **unit halfway vector** of `a` and `b`: `halfwayVector a b` rescaled to length 1
    (`base.py` `halfway_vector_normalized`); Blinn-Phong's `H` for `L` and `V`. -/
noncomputable def halfwayVectorNormalized (a b : G3) : G3 := normalize (halfwayVector a b)

/-- A normalized vector has length 1. -/
theorem magnitude_normalize {v : G3} (h : magnitudeSquared v ≠ 0) : magnitude (normalize v) = 1 := by
  have hm := magnitude_ne_zero_of_magnitudeSquared_ne_zero h
  have hnn : 0 ≤ 1 / magnitude v := by unfold magnitude; positivity
  rw [normalize, magnitude_smul_of_nonneg hnn]
  exact one_div_mul_cancel hm

/-- A nonzero vector has positive length. -/
theorem magnitude_pos_of_magnitudeSquared_ne_zero {v : G3} (h : magnitudeSquared v ≠ 0) : 0 < magnitude v := by
  have hnn : 0 ≤ magnitude v := by unfold magnitude; exact Real.sqrt_nonneg _
  exact lt_of_le_of_ne hnn (Ne.symm (magnitude_ne_zero_of_magnitudeSquared_ne_zero h))

/-- Rescaling the second vector by a positive number does not change the cosine. -/
theorem cosine_smul_right_of_pos {k : ℝ} (hk : 0 < k) (a v : G3) :
    cosine a (smul k v) = cosine a v := by
  rw [cosine, cosine, scalarProduct_smul_right, magnitude_smul_of_nonneg hk.le,
    show magnitude a * (k * magnitude v) = k * (magnitude a * magnitude v) by ring]
  exact mul_div_mul_left _ _ hk.ne'

-- twin: GacalcProofs.G3.magnitude_halfwayVectorNormalized
/-- **The unit halfway vector has length 1.** -/
theorem magnitude_halfwayVectorNormalized {a b : G3} (h : magnitudeSquared (halfwayVector a b) ≠ 0) :
    magnitude (halfwayVectorNormalized a b) = 1 :=
  magnitude_normalize h

-- twin: GacalcProofs.G3.cosine_halfwayVectorNormalized
/-- **The unit halfway vector is halfway:** it makes the same angle with `a` as with `b`,
    since rescaling `halfwayVector a b` by the positive `1/|h|` changes neither cosine. -/
theorem cosine_halfwayVectorNormalized {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) (hbn : magnitudeSquared b ≠ 0) (h : magnitudeSquared (halfwayVector a b) ≠ 0) :
    cosine a (halfwayVectorNormalized a b) = cosine b (halfwayVectorNormalized a b) := by
  have hk : 0 < 1 / magnitude (halfwayVector a b) := by
    have := magnitude_pos_of_magnitudeSquared_ne_zero h
    positivity
  rw [halfwayVectorNormalized, normalize, cosine_smul_right_of_pos hk,
    cosine_smul_right_of_pos hk]
  exact cosine_halfwayVector ha hb han hbn

/-- The halfway vector is `|a|*|b|` times the sum of the two unit vectors. -/
theorem halfwayVector_eq_smul_add_normalize {a b : G3} (han : magnitudeSquared a ≠ 0) (hbn : magnitudeSquared b ≠ 0) :
    halfwayVector a b = smul (magnitude a * magnitude b) (add (normalize a) (normalize b)) := by
  have hma := magnitude_ne_zero_of_magnitudeSquared_ne_zero han
  have hmb := magnitude_ne_zero_of_magnitudeSquared_ne_zero hbn
  simp only [halfwayVector, normalize, smul, add]
  ext <;> simp only <;> field_simp

-- twin: GacalcProofs.G3.halfwayVectorNormalized_eq_normalize_add
/-- **The shader's form:** the unit halfway vector is `â + b̂` normalized, `normalize(L + V)`
    for unit `L` and `V`. -/
theorem halfwayVectorNormalized_eq_normalize_add {a b : G3} (han : magnitudeSquared a ≠ 0)
    (hbn : magnitudeSquared b ≠ 0) (h : magnitudeSquared (add (normalize a) (normalize b)) ≠ 0) :
    halfwayVectorNormalized a b = normalize (add (normalize a) (normalize b)) := by
  have hk : 0 < magnitude a * magnitude b :=
    mul_pos (magnitude_pos_of_magnitudeSquared_ne_zero han) (magnitude_pos_of_magnitudeSquared_ne_zero hbn)
  rw [halfwayVectorNormalized, halfwayVector_eq_smul_add_normalize han hbn]
  exact normalize_smul_of_pos hk (magnitude_ne_zero_of_magnitudeSquared_ne_zero h)

end GacalcProofs.G3
