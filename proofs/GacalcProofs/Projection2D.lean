import GacalcProofs.G2
import GacalcProofs.Versor2D
import GacalcProofs.Sandwich

/-! # Projection / rejection in 𝒢₂ — the 2D warm-up

    The 2D counterpart of `Projection3D.lean`: vector-onto-vector projection with the rejection ⊥ the
    vector, and the onto-the-pseudoscalar-plane case — where a 2D vector has **no** perpendicular
    component (the plane is the whole space), so its rejection from `I₂` is `0` and projecting it onto
    `I₂` recovers the vector. Uses the same Hestenes forms as 3D (`project` = `(A·B)B⁻¹` for a vector `A`,
    `reject` = `(A∧B)B⁻¹`). -/
namespace GacalcProofs.G2

/-- The highest grade present in `a`, and 0 for `a = 0`: `Gn.maxGrade` in coordinates
    (`Gn.toG2_maxGrade`). -/
noncomputable def maxGrade (a : G2) : ℕ :=
  if a.c12 ≠ 0 then 2 else if a.c1 ≠ 0 ∨ a.c2 ≠ 0 then 1 else 0

/-- **The projection of `b` onto the blade `a`** (H&S p. 18), grade by grade: the scalar part is kept
    (eq. 2.9b), a part of grade `r` goes to `(⟨b⟩_r·a)*a⁻¹` when `r` is at most the grade of `a`
    (eq. 2.9c), and to 0 when it is higher. It is `Gn.project` with the grades filled in
    (`Gn.toG2_project`), and Python's `project`. For a vector `b` it is `(b·a)*a⁻¹`
    (`project_of_isVector`), and for two vectors the number `b·a / a·a` times `a`
    (`project_vec_eq`). -/
noncomputable def project (a b : G2) : G2 :=
  add (rVectorPart 0 b)
    (add (if 1 ≤ maxGrade a then mul (inner (rVectorPart 1 b) a) (inverse a) else zero)
      (if 2 ≤ maxGrade a then mul (inner (rVectorPart 2 b) a) (inverse a) else zero))

/-- **The projection of a vector is `(b·a)*a⁻¹`** (H&S eq. 2.9c): only its grade-1 part is not zero.
    `a` may be anything: when it has no part above grade 0 both sides are 0. -/
theorem project_of_isVector {b : G2} (hb : IsVector b) (a : G2) :
    project a b = mul (inner b a) (inverse a) := by
  obtain ⟨hs, h12⟩ := hb
  have h0 : rVectorPart 0 b = zero := by rw [rVectorPart_0, hs]; rfl
  have h1 : rVectorPart 1 b = b := by rw [rVectorPart_1]; ext <;> simp only [hs, h12]
  have h2 : rVectorPart 2 b = zero := by rw [rVectorPart_2, h12]; rfl
  have hz : mul (inner zero a) (inverse a) = zero := by
    rw [show inner zero a = zero by rw [inner_table]; ext <;> simp [zero], zero_mul]
  rw [project, h0, h1, h2, hz, ite_self, add_zero, zero_add]
  by_cases h : 1 ≤ maxGrade a
  · rw [ite_eq_left h]
  · rw [ite_eq_right h]
    have ha : a.c12 = 0 ∧ a.c1 = 0 ∧ a.c2 = 0 := by
      rw [maxGrade] at h
      split_ifs at h <;> first | omega | simp_all
    obtain ⟨ha12, ha1, ha2⟩ := ha
    rw [show inner b a = zero by rw [inner_table]; ext <;> simp [zero, ha12, ha1, ha2], zero_mul]

/-- **The projection of a vector onto a vector is `(b·a / a·a)*a`:** the inner product of two
    vectors is a number (`inner_vec`), the inverse of a vector is `a / |a|²`, and `|a|² = a·a`.
    Both sides divide by `a·a`, so no nonzero hypothesis is needed.

    The divisor is written `scalarProduct a a`, the form the proofs that use this theorem
    rewrite with; for a vector it is `magnitudeSquared a` (`dot_self_vec_eq_magnitudeSquared`). -/
theorem project_vec_eq {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    project a b = smul ((dot b a).s / (dot a a).s) a := by
  rw [dot_s_vec hb ha, dot_s_vec ha ha]
  rw [project_of_isVector hb, inner_vec hb ha, scalar_mul, inverse, reverse_of_isVector ha, smul_smul,
    ← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha]
  congr 1
  ring

/-- The projection of a vector onto a vector is a vector: a number times `a`. -/
theorem isVector_project {a b : G2} (ha : IsVector a) (hb : IsVector b) : IsVector (project a b) := by
  rw [project_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha]; exact ha.smul _

/-- Hestenes rejection `reject_B A = (A ∧ B) B⁻¹`. -/
noncomputable def reject (awayFrom a : G2) : G2 := mul (wedge a awayFrom) (inverse awayFrom)

/-- **The rejection is ⊥ the vector** (2D): `(b − proj_a b) · a = 0` for vectors with `a·a ≠ 0`.
    Structural, via the `scalarProduct` bilinearity lemmas: the exact shape of the 3D
    `reject_perp_dot`. -/
theorem reject_perp_dot {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (haa : dot a a ≠ zero) : dot (sub b (project a b)) a = zero := by
  rw [dot_ne_zero_iff ha ha] at haa
  rw [dot_eq_zero_iff (hb.sub (isVector_project ha hb)) ha]
  rw [scalarProduct_sub_left, project_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha, scalarProduct_smul_left]
  field_simp
  ring

/-- **A 2D vector wedged with the pseudoscalar is zero**: `v ∧ I₂ = 0` (grade 1 + 2 = 3 exceeds the
    dimension). So a vector has no part outside the plane. A corollary of the object-form
    `wedge_isVector_isBivector_eq_zero`, with `isBivector_I` discharging the bivector side. -/
theorem wedge_I_eq_zero {a : G2} (ha : IsVector a) : wedge a I = (⟨0, 0, 0, 0⟩ : G2) :=
  wedge_isVector_isBivector_eq_zero ha isBivector_I

/-- **The rejection of a vector from the pseudoscalar plane is zero** — a 2D vector lies entirely in
    the plane, so nothing is rejected. `reject I₂ v = (v ∧ I₂) I₂⁻¹ = 0`. -/
theorem reject_from_I_eq_zero {a : G2} (ha : IsVector a) : reject I a = (⟨0, 0, 0, 0⟩ : G2) := by
  rw [reject, wedge_I_eq_zero ha]
  ext <;> simp only [mul_table, inverse, smul, reverse_table, magnitudeSquared, I, e_12] <;> ring

end GacalcProofs.G2
