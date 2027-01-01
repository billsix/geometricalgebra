import GacalcProofs.Trig
import GacalcProofs.Measures
import GacalcProofs.Projection3D
import GacalcProofs.NaturalBasis2D
import GacalcProofs.Bootstrap2D
import GacalcProofs.ProjectionRotation3D
import GacalcProofs.ReciprocalFrame2D
import GacalcProofs.ReciprocalFrame3D

/-! # The right triangle behind the cosine, the sine and the area

    `Trig.lean` *defines* `cosine a b = ⟨ã b⟩/(|a|*|b|)`, which is `(a·b)/(|a|*|b|)` for vectors, and `absSin a b = |a∧b|/(|a|*|b|)`.
    This file shows that those numbers are what a student means by cosine and sine. Drop the
    perpendicular from the tip of `b` to the line of `a`: a right triangle with hypotenuse `b`, one leg
    `proj_a b` along `a` and one leg `reject_a b` across it. Then (the book's
    `product-from-projection.rst`, `eq-angle-measure`):

    * `project_eq_magnitude_mul_cos` — the leg along `a` is `|b|*cos(θ)` times `a`'s unit vector;
    * `absSin_eq_reject_div` — `sin(θ)` is the other leg over the hypotenuse;
    * `area_eq_base_mul_height`, `volume_eq_base_mul_height` — `|a∧b|` is the base `|a|` times the height
      `|reject_a b|`, and the same one dimension up;
    * `cosine_halfwayVector` — `|b|*a + |a|*b` makes equal angles with `a` and `b`;
    * `eq_add_project_of_perp` (𝒢₂) — in an orthogonal frame the coordinates are projections. -/

namespace GacalcProofs.G2

-- twin: GacalcProofs.G2.project_eq_magnitude_mul_cos
/-- **The projection reaches `|b|*cos(θ)` along `a`** (𝒢₂): `proj_a b = (|b|*cos(θ))*â`, with `â` the
    unit vector along `a` — the adjacent leg of the right triangle. -/
theorem project_eq_magnitude_mul_cos {a b : G2} (ha : IsVector a) (hb : IsVector b) (han : magnitudeSquared a ≠ 0)
    (hbn : magnitudeSquared b ≠ 0) :
    project a b = smul (magnitude b * cosine a b) (normalize a) := by
  have hma := magnitude_ne_zero_of_magnitudeSquared_ne_zero han
  have hmb := magnitude_ne_zero_of_magnitudeSquared_ne_zero hbn
  rw [project_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha, normalize, smul_smul, ← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha, ← magnitude_sq_eq_magnitudeSquared a,
    cosine_vec ha hb, dot_s_vec ha hb, scalarProduct_comm b a]
  congr 1; field_simp

-- twin: GacalcProofs.G2.area_eq_base_mul_height
/-- **Area is base times height** (𝒢₂): `|a∧b| = |a|*|reject_a b|`. The wedge is `a` times the
    rejection (`mul_reject_eq_wedge`), and the length of a product of vectors is the product of their
    lengths. -/
theorem area_eq_base_mul_height {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) : area a b = magnitude a * magnitude (reject a b) := by
  rw [area, magnitude, ← magnitudeSquared_reject_mul ha hb han, Real.sqrt_mul (magnitudeSquared_nonneg _), mul_comm]
  rfl

-- twin: GacalcProofs.G2.absSin_eq_reject_div
/-- **The sine is the opposite leg over the hypotenuse** (𝒢₂): `sin(θ) = |reject_a b|/|b|`. Area is base
    times height, and the base cancels. -/
theorem absSin_eq_reject_div {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) : absSin a b = magnitude (reject a b) / magnitude b := by
  have h := area_eq_base_mul_height ha hb han
  rw [area] at h
  rw [absSin, h]
  exact mul_div_mul_left _ _ (magnitude_ne_zero_of_magnitudeSquared_ne_zero han)

-- twin: GacalcProofs.G2.cosine_halfwayVector
/-- **The bisector bisects** (𝒢₂; `bootstrap-rotation-from-product.rst`): `h = |b|*a + |a|*b` makes the
    same angle with `a` as with `b`. Both `a·h` and `b·h` are the vector's own length times
    `|a|*|b| + a·b`, and dividing by that length leaves the same number. -/
theorem cosine_halfwayVector {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) (hbn : magnitudeSquared b ≠ 0) :
    cosine a (halfwayVector a b) = cosine b (halfwayVector a b) := by
  have hma := magnitude_ne_zero_of_magnitudeSquared_ne_zero han
  have hmb := magnitude_ne_zero_of_magnitudeSquared_ne_zero hbn
  have e1 : scalarProduct a (halfwayVector a b) = magnitude a * (magnitude a * magnitude b + scalarProduct a b) := by
    rw [halfwayVector, scalarProduct_add_right, scalarProduct_smul_right, scalarProduct_smul_right, ← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha,
      ← magnitude_sq_eq_magnitudeSquared a]; ring
  have e2 : scalarProduct b (halfwayVector a b) = magnitude b * (magnitude a * magnitude b + scalarProduct a b) := by
    rw [halfwayVector, scalarProduct_add_right, scalarProduct_smul_right, scalarProduct_smul_right, ← dot_s_vec hb hb, dot_self_vec_eq_magnitudeSquared hb,
      ← magnitude_sq_eq_magnitudeSquared b, scalarProduct_comm b a]; ring
  rw [cosine, cosine, reverse_of_isVector ha, reverse_of_isVector hb, e1, e2, mul_div_mul_left _ _ hma, mul_div_mul_left _ _ hmb]

-- twin: GacalcProofs.G2.eq_add_project_of_perp
/-- **In an orthogonal frame the coordinates are projections** (the book's
    `eq-orthogonal-coordinates`): for nonzero orthogonal vectors `u`, `v` of the plane,
    `x = proj_u x + proj_v x`. They make a frame, so `x = p*u + q*v` for some numbers (`reconstruct`);
    dotting with `u` leaves only `p*(u·u)`, so `p*u` is the projection onto `u`, and likewise for `v`. -/
theorem eq_add_project_of_perp {u v x : G2} (hu : IsVector u) (hv : IsVector v) (hx : IsVector x)
    (hun : magnitudeSquared u ≠ 0) (hvn : magnitudeSquared v ≠ 0) (h : dot u v = zero) :
    x = add (project u x) (project v x) := by
  rw [dot_eq_zero_iff hu hv] at h
  -- orthogonal and nonzero, so the area they span is not zero: `|u∧v|² = |u|²*|v|²`
  have hframe : magnitudeSquared (wedge u v) ≠ 0 := by
    have hl := lagrange_property hu hv
    rw [dot_s_vec hu hv, h] at hl
    have : magnitudeSquared (wedge u v) = magnitudeSquared u * magnitudeSquared v := by linear_combination hl
    rw [this]; exact mul_ne_zero hun hvn
  obtain ⟨p, q, rfl⟩ : ∃ p q : ℝ, x = add (smul p u) (smul q v) :=
    ⟨_, _, (reconstruct hu hv hx hframe).symm⟩
  have hp : scalarProduct (add (smul p u) (smul q v)) u / scalarProduct u u = p := by
    rw [scalarProduct_add_left, scalarProduct_smul_left, scalarProduct_smul_left, scalarProduct_comm v u, h, ← dot_s_vec hu hu, dot_self_vec_eq_magnitudeSquared hu]
    field_simp; ring
  have hq : scalarProduct (add (smul p u) (smul q v)) v / scalarProduct v v = q := by
    rw [scalarProduct_add_left, scalarProduct_smul_left, scalarProduct_smul_left, h, ← dot_s_vec hv hv, dot_self_vec_eq_magnitudeSquared hv]
    field_simp; ring
  rw [project_vec_eq hu hx, dot_s_vec hx hu, dot_s_vec hu hu, project_vec_eq hv hx, dot_s_vec hx hv, dot_s_vec hv hv, hp, hq]

end GacalcProofs.G2

namespace GacalcProofs.G3

-- twin: GacalcProofs.G3.project_eq_magnitude_mul_cos
/-- **The projection reaches `|b|*cos(θ)` along `a`** (𝒢₃): `proj_a b = (|b|*cos(θ))*â`, as in 𝒢₂. -/
theorem project_eq_magnitude_mul_cos {a b : G3} (ha : IsVector a) (hb : IsVector b) (han : magnitudeSquared a ≠ 0)
    (hbn : magnitudeSquared b ≠ 0) :
    project a b = smul (magnitude b * cosine a b) (normalize a) := by
  have hma := magnitude_ne_zero_of_magnitudeSquared_ne_zero han
  have hmb := magnitude_ne_zero_of_magnitudeSquared_ne_zero hbn
  rw [project_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha, normalize, smul_smul, ← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha, ← magnitude_sq_eq_magnitudeSquared a,
    cosine_vec ha hb, dot_s_vec ha hb, scalarProduct_comm b a]
  congr 1; field_simp

-- twin: GacalcProofs.G3.area_eq_base_mul_height
/-- **Area is base times height** (𝒢₃): `|a∧b| = |a|*|reject_a b|`. The wedge is `a` times the
    rejection, and the length of that product is the product of the lengths. -/
theorem area_eq_base_mul_height {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) : area a b = magnitude a * magnitude (reject a b) := by
  have hr : IsVector (reject a b) := isVector_reject ha hb han
  have hw : wedge a b = mul a (reject a b) := by
    rw [reject_vec_eq ha hb han, mul_reject_eq_wedge ha hb han]
  rw [area, hw, magnitude, magnitudeSquared_mul_vec hr, Real.sqrt_mul (magnitudeSquared_nonneg _), mul_comm]
  rfl

-- twin: GacalcProofs.G3.absSin_eq_reject_div
/-- **The sine is the opposite leg over the hypotenuse** (𝒢₃): `sin(θ) = |reject_a b|/|b|`. -/
theorem absSin_eq_reject_div {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) : absSin a b = magnitude (reject a b) / magnitude b := by
  have h := area_eq_base_mul_height ha hb han
  rw [area] at h
  rw [absSin, h]
  exact mul_div_mul_left _ _ (magnitude_ne_zero_of_magnitudeSquared_ne_zero han)

-- twin: GacalcProofs.G3.volume_eq_base_mul_height
/-- **Volume is base area times height** (𝒢₃): `|a∧b∧c| = |a∧b|*|reject_{a∧b} c|`, where the height is
    the part of `c` sticking out of the plane of `a` and `b`. -/
theorem volume_eq_base_mul_height {a b c : G3} (ha : IsVector a) (hb : IsVector b) (hc : IsVector c)
    (hab : magnitudeSquared (wedge a b) ≠ 0) :
    volume a b c = area a b * magnitude (reject (wedge a b) c) := by
  have h := magnitudeSquared_reject_plane_mul ha hb hc hab
  rw [vol3] at h
  rw [volume, magnitude, ← h, Real.sqrt_mul (magnitudeSquared_nonneg _), mul_comm]
  rfl

-- twin: GacalcProofs.G3.cosine_halfwayVector
/-- **The bisector bisects** (𝒢₃): `h = |b|*a + |a|*b` makes the same angle with `a` as with `b`, by the
    same computation as in 𝒢₂. -/
theorem cosine_halfwayVector {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) (hbn : magnitudeSquared b ≠ 0) :
    cosine a (halfwayVector a b) = cosine b (halfwayVector a b) := by
  have hma := magnitude_ne_zero_of_magnitudeSquared_ne_zero han
  have hmb := magnitude_ne_zero_of_magnitudeSquared_ne_zero hbn
  have e1 : scalarProduct a (halfwayVector a b) = magnitude a * (magnitude a * magnitude b + scalarProduct a b) := by
    rw [halfwayVector, scalarProduct_add_right, scalarProduct_smul_right, scalarProduct_smul_right, ← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha,
      ← magnitude_sq_eq_magnitudeSquared a]; ring
  have e2 : scalarProduct b (halfwayVector a b) = magnitude b * (magnitude a * magnitude b + scalarProduct a b) := by
    rw [halfwayVector, scalarProduct_add_right, scalarProduct_smul_right, scalarProduct_smul_right, ← dot_s_vec hb hb, dot_self_vec_eq_magnitudeSquared hb,
      ← magnitude_sq_eq_magnitudeSquared b, scalarProduct_comm b a]; ring
  rw [cosine, cosine, reverse_of_isVector ha, reverse_of_isVector hb, e1, e2, mul_div_mul_left _ _ hma, mul_div_mul_left _ _ hmb]

end GacalcProofs.G3
