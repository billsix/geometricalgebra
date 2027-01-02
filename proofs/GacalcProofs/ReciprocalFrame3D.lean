import GacalcProofs.Cross
import GacalcProofs.Projection3D

/-! # The reciprocal frame in 𝒢₃, and `Frame`'s two inverses

    The 3D case of the 2026-11-07 frame work (`src/gacalc/frame.py`); the 2D case, with the same
    theorem list, is `ReciprocalFrame2D.lean`.

    * the **reciprocal frame** of `a₁, a₂, a₃` (H&S p. 28 eq 3.7 with `n = 3`):
      `aᵏ = (−1)^(k−1)*face_k*A₃⁻¹`, `A₃ = a₁ ∧ a₂ ∧ a₃`, with `face₁ = a₂ ∧ a₃`, `face₂ = a₁ ∧ a₃`,
      `face₃ = a₁ ∧ a₂` (Python's `all_wedged_except_the_kth`);
    * each `aᵏ` is a vector, `aᵏ·a_j` is the Kronecker delta (eq 3.5), and both reconstructions
      `y = Σ (aᵏ·y)*a_k` and `y = Σ (a_k·y)*aᵏ` (eq 3.4);
    * **similar triangles:** for `m` perpendicular to the other two frame vectors,
      `x_i = (m·y)/(m·a_i)` and `aⁱ = m/(m·a_i)`;
    * the **last reciprocal vector is the last rejection** over its squared length, `a³ = w₃/|w₃|²`,
      with `w₃` the rejection of `a₃` from the plane `a₁ ∧ a₂`;
    * **both inverses** of `Frame.to_invertible_function` undo `f(x) = Σ (x*e_i)*a_i` on both sides and
      agree. The peel is proved structurally: on `y = x₁*a₁ + x₂*a₂ + x₃*a₃` it reads back `x₃`, `x₂`,
      `x₁` in turn, because each rejection is perpendicular to the frame vectors before it;
    * **`Frame`'s orthogonal set** `w₁ = a₁`, `w₂`, `w₃`: pairwise orthogonal, the coefficient table
      triangular with a unit diagonal, the rebuild of `a₂`, `a₃`, and `|w_i|²*|A_{i−1}|² = |A_i|²`;
    * the **Hestenes closed form** `c_k = Ã_{k−1}*A_k = |A_{k−1}|²*w_k` (and `= w_k` with the inverse);
    * **three-vector independence:** for a nondegenerate plane, `a₁ ∧ a₂ ∧ a₃ = 0` exactly when `a₃`
      is in it.

    The frame hypothesis is `magnitudeSquared (a₁ ∧ a₂ ∧ a₃) ≠ 0`. Coordinates appear only inside proofs and in the
    `_vec` leaves; `det3` (the signed volume) and `crossSq` (`|a₁ × a₂|²`) name the two scalars those
    leaves divide by. -/
namespace GacalcProofs.G3

/-! ### Definitions -/

/-- The volume trivector `A₃ = a₁ ∧ a₂ ∧ a₃`. -/
noncomputable def vol3 (a1 a2 a3 : G3) : G3 := wedge (wedge a1 a2) a3

/-- `a¹ = (+1)*(a₂ ∧ a₃)*A₃⁻¹` (eq 3.7, `k = 1`). -/
noncomputable def recip1 (a1 a2 a3 : G3) : G3 := mul (wedge a2 a3) (inverse (vol3 a1 a2 a3))

/-- `a² = (−1)*(a₁ ∧ a₃)*A₃⁻¹` (eq 3.7, `k = 2`). -/
noncomputable def recip2 (a1 a2 a3 : G3) : G3 :=
  smul (-1) (mul (wedge a1 a3) (inverse (vol3 a1 a2 a3)))

/-- `a³ = (+1)*(a₁ ∧ a₂)*A₃⁻¹` (eq 3.7, `k = 3`). -/
noncomputable def recip3 (a1 a2 a3 : G3) : G3 := mul (wedge a1 a2) (inverse (vol3 a1 a2 a3))

/-- `x₁*a₁ + x₂*a₂ + x₃*a₃`. -/
noncomputable def comb (a1 a2 a3 : G3) (x1 x2 x3 : ℝ) : G3 :=
  add (add (smul x1 a1) (smul x2 a2)) (smul x3 a3)

/-- A combination of three vectors is a vector. -/
theorem isVector_comb {a1 a2 a3 : G3} (h1 : IsVector a1) (h2 : IsVector a2) (h3 : IsVector a3)
    (x1 x2 x3 : ℝ) : IsVector (comb a1 a2 a3 x1 x2 x3) :=
  ((h1.smul x1).add (h2.smul x2)).add (h3.smul x3)

/-- The forward map of `Frame.to_invertible_function`: `f(x) = Σ (x*e_i)*a_i`, sending `e_i ↦ a_i`. -/
noncomputable def frameMap (a1 a2 a3 x : G3) : G3 := comb a1 a2 a3 (scalarProduct x e_1) (scalarProduct x e_2) (scalarProduct x e_3)

/-- The `"reciprocal"` inverse: `g(y) = Σ (aⁱ·y)*e_i`. -/
noncomputable def invReciprocal (a1 a2 a3 y : G3) : G3 :=
  comb e_1 e_2 e_3 (scalarProduct (recip1 a1 a2 a3) y) (scalarProduct (recip2 a1 a2 a3) y) (scalarProduct (recip3 a1 a2 a3) y)

/-- The peel's first step: `x₃ = (w₃·y)/|w₃|²`, `w₃` the rejection of `a₃` from the plane `a₁ ∧ a₂`. -/
noncomputable def peelLast (a1 a2 a3 y : G3) : ℝ :=
  scalarProduct (reject (wedge a1 a2) a3) y / magnitudeSquared (reject (wedge a1 a2) a3)

/-- The second step: remove `x₃*a₃`, then `x₂ = (w₂·r)/|w₂|²`, `w₂` the rejection of `a₂` from `a₁`. -/
noncomputable def peelMid (a1 a2 a3 y : G3) : ℝ :=
  scalarProduct (reject a1 a2) (sub y (smul (peelLast a1 a2 a3 y) a3)) / magnitudeSquared (reject a1 a2)

/-- The last step: remove `x₂*a₂` too, then `x₁ = (w₁·r)/|w₁|²` with `w₁ = a₁`. -/
noncomputable def peelFirst (a1 a2 a3 y : G3) : ℝ :=
  scalarProduct a1 (sub (sub y (smul (peelLast a1 a2 a3 y) a3)) (smul (peelMid a1 a2 a3 y) a2)) / magnitudeSquared a1

/-- The `"peel"` inverse: back-substitution from the last frame vector. -/
noncomputable def invPeel (a1 a2 a3 y : G3) : G3 :=
  comb e_1 e_2 e_3 (peelFirst a1 a2 a3 y) (peelMid a1 a2 a3 y) (peelLast a1 a2 a3 y)

/-! ### Coordinate leaves -/

/-- The signed volume of three coordinate vectors, `a₁·(a₂ × a₃)`. -/
noncomputable def det3 (p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ) : ℝ :=
  p1 * (r2 * t3 - r3 * t2) - p2 * (r1 * t3 - r3 * t1) + p3 * (r1 * t2 - r2 * t1)

/-- `|a₁ × a₂|²` of two coordinate vectors (equal to `|a₁ ∧ a₂|²`). -/
noncomputable def crossSq (p1 p2 p3 r1 r2 r3 : ℝ) : ℝ :=
  (p2 * r3 - p3 * r2) ^ 2 + (p1 * r3 - p3 * r1) ^ 2 + (p1 * r2 - p2 * r1) ^ 2

theorem magnitudeSquared_vol3_vec (p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ) :
    magnitudeSquared (vol3 (vec p1 p2 p3) (vec r1 r2 r3) (vec t1 t2 t3))
      = det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 ^ 2 := by
  simp only [vol3, magnitudeSquared, mul_table, reverse_table, wedge_table, vec, det3]; ring

theorem det3_ne_zero_vec {p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ}
    (hA : magnitudeSquared (vol3 (vec p1 p2 p3) (vec r1 r2 r3) (vec t1 t2 t3)) ≠ 0) :
    det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 ≠ 0 :=
  fun h => hA (by rw [magnitudeSquared_vol3_vec, h]; ring)

theorem magnitudeSquared_wedge_vec3 (p1 p2 p3 r1 r2 r3 : ℝ) :
    magnitudeSquared (wedge (vec p1 p2 p3) (vec r1 r2 r3)) = crossSq p1 p2 p3 r1 r2 r3 := by
  rw [magnitudeSquared_wedge_vec, crossSq]; ring

/-- A nonzero volume makes the plane of the first two vectors nondegenerate. -/
theorem crossSq_ne_zero_of_det3 {p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ}
    (hD : det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 ≠ 0) : crossSq p1 p2 p3 r1 r2 r3 ≠ 0 := by
  intro h
  simp only [crossSq] at h
  have e1 : p2 * r3 - p3 * r2 = 0 := pow_eq_zero_iff two_ne_zero |>.mp (by
    nlinarith [sq_nonneg (p2 * r3 - p3 * r2), sq_nonneg (p1 * r3 - p3 * r1),
      sq_nonneg (p1 * r2 - p2 * r1)])
  have e2 : p1 * r3 - p3 * r1 = 0 := pow_eq_zero_iff two_ne_zero |>.mp (by
    nlinarith [sq_nonneg (p2 * r3 - p3 * r2), sq_nonneg (p1 * r3 - p3 * r1),
      sq_nonneg (p1 * r2 - p2 * r1)])
  have e3 : p1 * r2 - p2 * r1 = 0 := pow_eq_zero_iff two_ne_zero |>.mp (by
    nlinarith [sq_nonneg (p2 * r3 - p3 * r2), sq_nonneg (p1 * r3 - p3 * r1),
      sq_nonneg (p1 * r2 - p2 * r1)])
  exact hD (by simp only [det3]; linear_combination t1 * e1 - t2 * e2 + t3 * e3)

/-- A nonzero plane makes its first vector nonzero. -/
theorem sumSq_ne_zero_of_crossSq {p1 p2 p3 r1 r2 r3 : ℝ}
    (hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0) : p1 ^ 2 + p2 ^ 2 + p3 ^ 2 ≠ 0 := by
  intro h
  have hp1 : p1 = 0 := pow_eq_zero_iff two_ne_zero |>.mp (by
    nlinarith [sq_nonneg p1, sq_nonneg p2, sq_nonneg p3])
  have hp2 : p2 = 0 := pow_eq_zero_iff two_ne_zero |>.mp (by
    nlinarith [sq_nonneg p1, sq_nonneg p2, sq_nonneg p3])
  have hp3 : p3 = 0 := pow_eq_zero_iff two_ne_zero |>.mp (by
    nlinarith [sq_nonneg p1, sq_nonneg p2, sq_nonneg p3])
  exact hC (by simp only [crossSq, hp1, hp2, hp3]; ring)

theorem recip1_vec {p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ} (hD : det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 ≠ 0) :
    recip1 (vec p1 p2 p3) (vec r1 r2 r3) (vec t1 t2 t3)
      = vec ((r2 * t3 - r3 * t2) / det3 p1 p2 p3 r1 r2 r3 t1 t2 t3)
          ((r3 * t1 - r1 * t3) / det3 p1 p2 p3 r1 r2 r3 t1 t2 t3)
          ((r1 * t2 - r2 * t1) / det3 p1 p2 p3 r1 r2 r3 t1 t2 t3) := by
  simp only [recip1, inverse, magnitudeSquared_vol3_vec]
  ext <;> simp only [vol3, mul_table, smul, reverse_table, wedge_table, vec] <;> field_simp <;>
    (try simp only [det3]) <;> ring

-- twin: GacalcProofs.G3.recip1_eq_smul_cross
/-- **The first reciprocal vector is a cross product over the signed volume:**
    `a¹ = (a₂ × a₃) / signedVolume a₁ a₂ a₃`, for three vectors whose signed volume is not zero. -/
theorem recip1_eq_smul_cross {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hV : signedVolume a1 a2 a3 ≠ 0) :
    recip1 a1 a2 a3 = smul (1 / signedVolume a1 a2 a3) (cross a2 a3) := by
  rw [eq_vec_of_isVector ha1, eq_vec_of_isVector ha2, eq_vec_of_isVector ha3] at hV ⊢
  have hdet : signedVolume (vec a1.c1 a1.c2 a1.c3) (vec a2.c1 a2.c2 a2.c3) (vec a3.c1 a3.c2 a3.c3)
      = det3 a1.c1 a1.c2 a1.c3 a2.c1 a2.c2 a2.c3 a3.c1 a3.c2 a3.c3 := by
    simp only [signedVolume, wedge_table, vec, det3]; ring
  rw [hdet] at hV ⊢
  rw [recip1_vec hV, cross_vec]
  ext <;> simp only [smul, vec] <;> ring

theorem recip2_vec {p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ} (hD : det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 ≠ 0) :
    recip2 (vec p1 p2 p3) (vec r1 r2 r3) (vec t1 t2 t3)
      = vec ((t2 * p3 - t3 * p2) / det3 p1 p2 p3 r1 r2 r3 t1 t2 t3)
          ((t3 * p1 - t1 * p3) / det3 p1 p2 p3 r1 r2 r3 t1 t2 t3)
          ((t1 * p2 - t2 * p1) / det3 p1 p2 p3 r1 r2 r3 t1 t2 t3) := by
  simp only [recip2, inverse, magnitudeSquared_vol3_vec]
  ext <;> simp only [vol3, mul_table, smul, reverse_table, wedge_table, vec] <;> field_simp <;>
    (try simp only [det3]) <;> ring

theorem recip3_vec {p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ} (hD : det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 ≠ 0) :
    recip3 (vec p1 p2 p3) (vec r1 r2 r3) (vec t1 t2 t3)
      = vec ((p2 * r3 - p3 * r2) / det3 p1 p2 p3 r1 r2 r3 t1 t2 t3)
          ((p3 * r1 - p1 * r3) / det3 p1 p2 p3 r1 r2 r3 t1 t2 t3)
          ((p1 * r2 - p2 * r1) / det3 p1 p2 p3 r1 r2 r3 t1 t2 t3) := by
  simp only [recip3, inverse, magnitudeSquared_vol3_vec]
  ext <;> simp only [vol3, mul_table, smul, reverse_table, wedge_table, vec] <;> field_simp <;>
    (try simp only [det3]) <;> ring

/-- The rejection of `a₃` from the plane `a₁ ∧ a₂`: `(det/|c|²)*c`, with `c = a₁ × a₂`. -/
theorem reject_plane_vec {p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ} (hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0) :
    reject (wedge (vec p1 p2 p3) (vec r1 r2 r3)) (vec t1 t2 t3)
      = vec (det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 * (p2 * r3 - p3 * r2) / crossSq p1 p2 p3 r1 r2 r3)
          (det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 * (p3 * r1 - p1 * r3) / crossSq p1 p2 p3 r1 r2 r3)
          (det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 * (p1 * r2 - p2 * r1) / crossSq p1 p2 p3 r1 r2 r3) := by
  simp only [reject, inverse, magnitudeSquared_wedge_vec3]
  ext <;> simp only [mul_table, smul, reverse_table, wedge_table, vec] <;> field_simp <;>
    (try simp only [det3, crossSq]) <;> ring

/-- The rejection of `a₂` from `a₁`: `a₂ − ((a₁·a₂)/|a₁|²)*a₁`. -/
theorem reject_line_vec {p1 p2 p3 r1 r2 r3 : ℝ} (hn : p1 ^ 2 + p2 ^ 2 + p3 ^ 2 ≠ 0) :
    reject (vec p1 p2 p3) (vec r1 r2 r3)
      = vec (r1 - (p1 * r1 + p2 * r2 + p3 * r3) / (p1 ^ 2 + p2 ^ 2 + p3 ^ 2) * p1)
          (r2 - (p1 * r1 + p2 * r2 + p3 * r3) / (p1 ^ 2 + p2 ^ 2 + p3 ^ 2) * p2)
          (r3 - (p1 * r1 + p2 * r2 + p3 * r3) / (p1 ^ 2 + p2 ^ 2 + p3 ^ 2) * p3) := by
  simp only [reject, inverse, magnitudeSquared_vec]
  ext <;> simp only [mul_table, smul, reverse_table, wedge_table, vec] <;> field_simp <;> ring

theorem magnitudeSquared_reject_plane_vec {p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ}
    (hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0) :
    magnitudeSquared (reject (wedge (vec p1 p2 p3) (vec r1 r2 r3)) (vec t1 t2 t3))
      = det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 ^ 2 / crossSq p1 p2 p3 r1 r2 r3 := by
  rw [reject_plane_vec hC, magnitudeSquared_vec]
  field_simp
  simp only [crossSq]
  ring

theorem magnitudeSquared_reject_line_vec {p1 p2 p3 r1 r2 r3 : ℝ} (hn : p1 ^ 2 + p2 ^ 2 + p3 ^ 2 ≠ 0) :
    magnitudeSquared (reject (vec p1 p2 p3) (vec r1 r2 r3))
      = crossSq p1 p2 p3 r1 r2 r3 / (p1 ^ 2 + p2 ^ 2 + p3 ^ 2) := by
  rw [reject_line_vec hn, magnitudeSquared_vec]
  field_simp
  simp only [crossSq]
  ring

/-! ### Object-level facts about the frame -/

/-- The frame hypothesis, unpacked: the volume and the plane `a₁ ∧ a₂` are nonzero, and so is `a₁`. -/
theorem frame_nonzero {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2) (ha3 : IsVector a3)
    (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    magnitudeSquared (wedge a1 a2) ≠ 0 ∧ magnitudeSquared a1 ≠ 0 := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC := crossSq_ne_zero_of_det3 (det3_ne_zero_vec hA)
  rw [magnitudeSquared_wedge_vec3, magnitudeSquared_vec]
  exact ⟨hC, sumSq_ne_zero_of_crossSq hC⟩

/-! ### The reciprocal frame (eqs 3.5, 3.4) -/

theorem isVector_recip {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2) (ha3 : IsVector a3)
    (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    IsVector (recip1 a1 a2 a3) ∧ IsVector (recip2 a1 a2 a3) ∧ IsVector (recip3 a1 a2 a3) := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hD := det3_ne_zero_vec hA
  rw [recip1_vec hD, recip2_vec hD, recip3_vec hD]
  exact ⟨isVector_vec _ _ _, isVector_vec _ _ _, isVector_vec _ _ _⟩

-- twin: GacalcProofs.G3.dot_recip_kronecker
/-- **Eq 3.5, the Kronecker delta:** `aᵏ·a_j = 1` when `j = k` and `0` otherwise, all nine cases. -/
theorem dot_recip_kronecker {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    ((dot (recip1 a1 a2 a3) a1).s = 1 ∧ dot (recip1 a1 a2 a3) a2 = zero ∧ dot (recip1 a1 a2 a3) a3 = zero) ∧
    (dot (recip2 a1 a2 a3) a1 = zero ∧ (dot (recip2 a1 a2 a3) a2).s = 1 ∧ dot (recip2 a1 a2 a3) a3 = zero) ∧
    (dot (recip3 a1 a2 a3) a1 = zero ∧ dot (recip3 a1 a2 a3) a2 = zero ∧ (dot (recip3 a1 a2 a3) a3).s = 1) := by
  rw [dot_s_vec (isVector_recip ha1 ha2 ha3 hA).1 ha1, dot_eq_zero_iff (isVector_recip ha1 ha2 ha3 hA).1 ha2, dot_eq_zero_iff (isVector_recip ha1 ha2 ha3 hA).1 ha3, dot_eq_zero_iff (isVector_recip ha1 ha2 ha3 hA).2.1 ha1, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.1 ha2, dot_eq_zero_iff (isVector_recip ha1 ha2 ha3 hA).2.1 ha3, dot_eq_zero_iff (isVector_recip ha1 ha2 ha3 hA).2.2 ha1, dot_eq_zero_iff (isVector_recip ha1 ha2 ha3 hA).2.2 ha2, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.2 ha3]
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hD := det3_ne_zero_vec hA
  rw [recip1_vec hD, recip2_vec hD, recip3_vec hD]
  refine ⟨⟨?_, ?_, ?_⟩, ⟨?_, ?_, ?_⟩, ⟨?_, ?_, ?_⟩⟩ <;> simp only [scalarProduct_vec] <;> field_simp <;>
    (try simp only [det3]) <;> ring

-- twin: GacalcProofs.G3.reconstruct
/-- **Eq 3.4, reconstruction:** `y = (a¹·y)*a₁ + (a²·y)*a₂ + (a³·y)*a₃`. -/
theorem reconstruct {a1 a2 a3 y : G3} (ha1 : IsVector a1) (ha2 : IsVector a2) (ha3 : IsVector a3)
    (hy : IsVector y) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    comb a1 a2 a3 ((dot (recip1 a1 a2 a3) y).s) ((dot (recip2 a1 a2 a3) y).s) ((dot (recip3 a1 a2 a3) y).s)
      = y := by
  rw [dot_s_vec (isVector_recip ha1 ha2 ha3 hA).1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.2 hy]
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  obtain ⟨y1, y2, y3, rfl⟩ : ∃ u v w, y = vec u v w := ⟨_, _, _, eq_vec_of_isVector hy⟩
  have hD := det3_ne_zero_vec hA
  rw [recip1_vec hD, recip2_vec hD, recip3_vec hD]
  simp only [scalarProduct_vec]
  ext <;> simp only [comb, add, smul, vec] <;> field_simp <;> (try simp only [det3]) <;> ring

/-- **Eq 3.4 with the roles swapped:** `y = (a₁·y)*a¹ + (a₂·y)*a² + (a₃·y)*a³`. -/
theorem reconstruct_dual {a1 a2 a3 y : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hy : IsVector y) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    comb (recip1 a1 a2 a3) (recip2 a1 a2 a3) (recip3 a1 a2 a3) ((dot a1 y).s) ((dot a2 y).s) ((dot a3 y).s)
      = y := by
  rw [dot_s_vec ha1 hy, dot_s_vec ha2 hy, dot_s_vec ha3 hy]
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  obtain ⟨y1, y2, y3, rfl⟩ : ∃ u v w, y = vec u v w := ⟨_, _, _, eq_vec_of_isVector hy⟩
  have hD := det3_ne_zero_vec hA
  rw [recip1_vec hD, recip2_vec hD, recip3_vec hD]
  simp only [scalarProduct_vec]
  ext <;> simp only [comb, add, smul, vec] <;> field_simp <;> (try simp only [det3]) <;> ring

/-! ### Similar triangles -/

/-- **One dot product reads off an oblique coordinate:** if `m` is perpendicular to `a₂` and `a₃` and
    not to `a₁`, the coordinate on `a₁` of `y = x₁*a₁ + x₂*a₂ + x₃*a₃` is `(m·y)/(m·a₁)`. -/
theorem coord1_of_perp {a1 a2 a3 m : G3} (hm : IsVector m) (ha1 : IsVector a1)
    (ha2 : IsVector a2) (ha3 : IsVector a3) (x1 x2 x3 : ℝ) (hm2 : dot m a2 = zero) (hm3 : dot m a3 = zero)
    (hm1 : dot m a1 ≠ zero) : (dot m (comb a1 a2 a3 x1 x2 x3)).s / (dot m a1).s = x1 := by
  rw [dot_eq_zero_iff hm ha2] at hm2
  rw [dot_eq_zero_iff hm ha3] at hm3
  rw [dot_ne_zero_iff hm ha1] at hm1
  rw [dot_s_vec hm (isVector_comb ha1 ha2 ha3 _ _ _), dot_s_vec hm ha1]
  simp only [comb, scalarProduct_add_right, scalarProduct_smul_right, hm2, hm3]
  field_simp
  ring

theorem coord2_of_perp {a1 a2 a3 m : G3} (hm : IsVector m) (ha1 : IsVector a1)
    (ha2 : IsVector a2) (ha3 : IsVector a3) (x1 x2 x3 : ℝ) (hm1 : dot m a1 = zero) (hm3 : dot m a3 = zero)
    (hm2 : dot m a2 ≠ zero) : (dot m (comb a1 a2 a3 x1 x2 x3)).s / (dot m a2).s = x2 := by
  rw [dot_eq_zero_iff hm ha1] at hm1
  rw [dot_eq_zero_iff hm ha3] at hm3
  rw [dot_ne_zero_iff hm ha2] at hm2
  rw [dot_s_vec hm (isVector_comb ha1 ha2 ha3 _ _ _), dot_s_vec hm ha2]
  simp only [comb, scalarProduct_add_right, scalarProduct_smul_right, hm1, hm3]
  field_simp
  ring

theorem coord3_of_perp {a1 a2 a3 m : G3} (hm : IsVector m) (ha1 : IsVector a1)
    (ha2 : IsVector a2) (ha3 : IsVector a3) (x1 x2 x3 : ℝ) (hm1 : dot m a1 = zero) (hm2 : dot m a2 = zero)
    (hm3 : dot m a3 ≠ zero) : (dot m (comb a1 a2 a3 x1 x2 x3)).s / (dot m a3).s = x3 := by
  rw [dot_eq_zero_iff hm ha1] at hm1
  rw [dot_eq_zero_iff hm ha2] at hm2
  rw [dot_ne_zero_iff hm ha3] at hm3
  rw [dot_s_vec hm (isVector_comb ha1 ha2 ha3 _ _ _), dot_s_vec hm ha3]
  simp only [comb, scalarProduct_add_right, scalarProduct_smul_right, hm1, hm2]
  field_simp
  ring

/-- **The reciprocal vector is that normal, folded with its height:** for any vector `m` perpendicular
    to `a₂` and `a₃` with `m·a₁ ≠ 0`, `a¹ = m/(m·a₁)`. Structural: `m = Σ (a_k·m)*aᵏ`
    (`reconstruct_dual`), and only the first term survives. -/
theorem recip1_eq_normal_div {a1 a2 a3 m : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hm : IsVector m) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0)
    (hm2 : dot m a2 = zero) (hm3 : dot m a3 = zero) (hm1 : dot m a1 ≠ zero) :
    recip1 a1 a2 a3 = smul (1 / (dot m a1).s) m := by
  rw [dot_eq_zero_iff hm ha2] at hm2
  rw [dot_eq_zero_iff hm ha3] at hm3
  rw [dot_ne_zero_iff hm ha1] at hm1
  rw [dot_s_vec hm ha1]
  have h := reconstruct_dual ha1 ha2 ha3 hm hA
  rw [dot_s_vec ha1 hm, dot_s_vec ha2 hm, dot_s_vec ha3 hm] at h
  rw [scalarProduct_comm a1 m, scalarProduct_comm a2 m, scalarProduct_comm a3 m, hm2, hm3] at h
  generalize hc : scalarProduct m a1 = c at hm1 h ⊢
  rw [← h]
  ext <;> simp only [comb, add, smul] <;> field_simp <;> ring

theorem recip2_eq_normal_div {a1 a2 a3 m : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hm : IsVector m) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0)
    (hm1 : dot m a1 = zero) (hm3 : dot m a3 = zero) (hm2 : dot m a2 ≠ zero) :
    recip2 a1 a2 a3 = smul (1 / (dot m a2).s) m := by
  rw [dot_eq_zero_iff hm ha1] at hm1
  rw [dot_eq_zero_iff hm ha3] at hm3
  rw [dot_ne_zero_iff hm ha2] at hm2
  rw [dot_s_vec hm ha2]
  have h := reconstruct_dual ha1 ha2 ha3 hm hA
  rw [dot_s_vec ha1 hm, dot_s_vec ha2 hm, dot_s_vec ha3 hm] at h
  rw [scalarProduct_comm a1 m, scalarProduct_comm a2 m, scalarProduct_comm a3 m, hm1, hm3] at h
  generalize hc : scalarProduct m a2 = c at hm2 h ⊢
  rw [← h]
  ext <;> simp only [comb, add, smul] <;> field_simp <;> ring

theorem recip3_eq_normal_div {a1 a2 a3 m : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hm : IsVector m) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0)
    (hm1 : dot m a1 = zero) (hm2 : dot m a2 = zero) (hm3 : dot m a3 ≠ zero) :
    recip3 a1 a2 a3 = smul (1 / (dot m a3).s) m := by
  rw [dot_eq_zero_iff hm ha1] at hm1
  rw [dot_eq_zero_iff hm ha2] at hm2
  rw [dot_ne_zero_iff hm ha3] at hm3
  rw [dot_s_vec hm ha3]
  have h := reconstruct_dual ha1 ha2 ha3 hm hA
  rw [dot_s_vec ha1 hm, dot_s_vec ha2 hm, dot_s_vec ha3 hm] at h
  rw [scalarProduct_comm a1 m, scalarProduct_comm a2 m, scalarProduct_comm a3 m, hm1, hm2] at h
  generalize hc : scalarProduct m a3 = c at hm3 h ⊢
  rw [← h]
  ext <;> simp only [comb, add, smul] <;> field_simp <;> ring

/-! ### The peel: the rejections, and the last reciprocal vector -/

/-- **The rejection from a plane is perpendicular to the plane and has dot `|w|²` with the rejected
    vector, with no volume hypothesis:** for any vector `a₃` and a nondegenerate plane `a₁ ∧ a₂`
    (`|a₁∧a₂|² ≠ 0`), `w = reject (a₁∧a₂) a₃` satisfies `w·a₁ = 0`, `w·a₂ = 0` and `w·a₃ = |w|²`.
    (`reject_plane_facts` adds `w ≠ 0`, which needs `a₃` off the plane, hence the volume.) -/
theorem isVector_reject_plane {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hP : magnitudeSquared (wedge a1 a2) ≠ 0) :
    IsVector (reject (wedge a1 a2) a3) := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0 := by rwa [magnitudeSquared_wedge_vec3] at hP
  rw [reject_plane_vec hC]
  exact isVector_vec _ _ _

theorem reject_plane_perp {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hP : magnitudeSquared (wedge a1 a2) ≠ 0) :
    dot (reject (wedge a1 a2) a3) a1 = zero ∧ dot (reject (wedge a1 a2) a3) a2 = zero ∧
      (dot (reject (wedge a1 a2) a3) a3).s = magnitudeSquared (reject (wedge a1 a2) a3) := by
  rw [dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 hP) ha1, dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 hP) ha2, dot_s_vec (isVector_reject_plane ha1 ha2 ha3 hP) ha3]
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0 := by rwa [magnitudeSquared_wedge_vec3] at hP
  rw [magnitudeSquared_reject_plane_vec hC, reject_plane_vec hC]
  refine ⟨?_, ?_, ?_⟩
  · rw [scalarProduct_vec]; field_simp; ring
  · rw [scalarProduct_vec]; field_simp; ring
  · rw [scalarProduct_vec]; field_simp; simp only [det3]; ring

/-- **The rejection from the plane is perpendicular to the plane's vectors**, and its dot with `a₃` is
    its squared length: `w₃·a₁ = 0`, `w₃·a₂ = 0`, `w₃·a₃ = |w₃|²`. -/
theorem reject_plane_facts {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    dot (reject (wedge a1 a2) a3) a1 = zero ∧ dot (reject (wedge a1 a2) a3) a2 = zero ∧
      (dot (reject (wedge a1 a2) a3) a3).s = magnitudeSquared (reject (wedge a1 a2) a3) ∧
      magnitudeSquared (reject (wedge a1 a2) a3) ≠ 0 := by
  rw [dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha1, dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha2, dot_s_vec (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha3]
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hD := det3_ne_zero_vec hA
  have hC := crossSq_ne_zero_of_det3 hD
  rw [magnitudeSquared_reject_plane_vec hC, reject_plane_vec hC]
  refine ⟨?_, ?_, ?_, div_ne_zero (pow_ne_zero 2 hD) hC⟩
  · rw [scalarProduct_vec]; field_simp; ring
  · rw [scalarProduct_vec]; field_simp; ring
  · rw [scalarProduct_vec]; field_simp; simp only [det3]; ring

/-- **The rejection of `a₂` from `a₁`** is perpendicular to `a₁`, its dot with `a₂` is its squared
    length, and it is nonzero. -/
theorem reject_line_facts {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    dot (reject a1 a2) a1 = zero ∧ (dot (reject a1 a2) a2).s = magnitudeSquared (reject a1 a2) ∧
      magnitudeSquared (reject a1 a2) ≠ 0 := by
  rw [dot_eq_zero_iff (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha1, dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha2]
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC := crossSq_ne_zero_of_det3 (det3_ne_zero_vec hA)
  have hn := sumSq_ne_zero_of_crossSq hC
  rw [magnitudeSquared_reject_line_vec hn, reject_line_vec hn]
  refine ⟨?_, ?_, div_ne_zero hC hn⟩
  · rw [scalarProduct_vec]; field_simp; ring
  · rw [scalarProduct_vec]; field_simp; simp only [crossSq]; ring

set_option maxHeartbeats 8000000 in
set_option maxRecDepth 8000 in
/-- **The plane rejection is the iterated vector rejection.** `frame.py` builds `w₃` by rejecting `a₃`
    from the earlier orthogonal vectors one at a time, `w₃ = a₃ − proj_{w₁} a₃ − proj_{w₂} a₃` with `w₁ = a₁`
    and `w₂ = reject a₁ a₂`; the proofs use the Hestenes rejection from the plane `a₁ ∧ a₂`. They are the
    same vector. -/
theorem reject_plane_eq_iterated {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    reject (wedge a1 a2) a3 = sub (sub a3 (project a1 a3)) (project (reject a1 a2) a3) := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC := crossSq_ne_zero_of_det3 (det3_ne_zero_vec hA)
  have hn := sumSq_ne_zero_of_crossSq hC
  have hw := magnitudeSquared_reject_line_vec (r1 := r1) (r2 := r2) (r3 := r3) hn
  have hwv : IsVector (reject (vec p1 p2 p3) (vec r1 r2 r3)) := by
    rw [reject_line_vec hn]; exact isVector_vec _ _ _
  have hww : scalarProduct (reject (vec p1 p2 p3) (vec r1 r2 r3)) (reject (vec p1 p2 p3) (vec r1 r2 r3))
      = crossSq p1 p2 p3 r1 r2 r3 / (p1 ^ 2 + p2 ^ 2 + p3 ^ 2) := by
    rw [← dot_s_vec hwv hwv, dot_self_vec_eq_magnitudeSquared hwv, hw]
  rw [reject_plane_vec hC, project_vec_eq (isVector_vec p1 p2 p3) (isVector_vec t1 t2 t3), dot_s_vec (isVector_vec t1 t2 t3) (isVector_vec p1 p2 p3), dot_s_vec (isVector_vec p1 p2 p3) (isVector_vec p1 p2 p3),
    project_vec_eq hwv (isVector_vec t1 t2 t3), dot_s_vec (isVector_vec t1 t2 t3) hwv, dot_s_vec hwv hwv]
  rw [hww, reject_line_vec hn]
  simp only [scalarProduct_vec]
  simp only [sub, smul, vec]
  ext <;> simp only <;> field_simp <;> simp only [det3, crossSq] <;> ring

/-- **Rejecting one vector at a time is rejecting the plane:** `a₃` with `a₁` rejected, and then
    `w₂ = reject a₁ a₂` rejected from what is left, is `a₃` with the plane `a₁ ∧ a₂` rejected. The left
    side is the third vector of `Gn.orthogonalFrame` (`Gn.toG3_orthogonalFrame`), the right side that
    of `Gn.orthogonalVector` (`Gn.toG3_orthogonalVector_two`). -/
theorem reject_reject_eq_reject_wedge {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    reject (reject a1 a2) (reject a1 a3) = reject (wedge a1 a2) a3 := by
  have hn := (frame_nonzero ha1 ha2 ha3 hA).2
  have hw := isVector_reject ha1 ha2 hn
  have h3 := isVector_reject ha1 ha3 hn
  obtain ⟨hperp, -, hwn⟩ := reject_line_facts ha1 ha2 ha3 hA
  rw [dot_eq_zero_iff hw ha1] at hperp
  -- the part of `a₃` along `a₁` is perpendicular to `w₂`, so `w₂` sees only `a₃`
  have hsame : scalarProduct (reject a1 a3) (reject a1 a2) = scalarProduct a3 (reject a1 a2) := by
    rw [reject_vec_eq ha1 ha3 hn, scalarProduct_sub_left, project_vec_eq ha1 ha3, scalarProduct_smul_left,
      scalarProduct_comm a1 (reject a1 a2), hperp]
    ring
  rw [reject_vec_eq hw h3 hwn, reject_plane_eq_iterated ha1 ha2 ha3 hA, project_vec_eq hw h3,
    project_vec_eq hw ha3, dot_s_vec h3 hw, dot_s_vec ha3 hw, hsame, reject_vec_eq ha1 ha3 hn]

/-- **The peel reads each coordinate the way `frame.py` does** (3D). `peel` computes `x_last` as
    `coordinate(y, v=a₃, m=w₃) = (w₃·y)/(w₃·a₃)`; the proofs' `peelLast` divides by `|w₃|²`. They agree
    because `w₃·a₃ = |w₃|²` (`reject_plane_facts`). -/
theorem peelLast_eq_coordinate {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) {y : G3} (hy : IsVector y) :
    peelLast a1 a2 a3 y
      = (dot (reject (wedge a1 a2) a3) y).s / (dot (reject (wedge a1 a2) a3) a3).s := by
  rw [dot_s_vec (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) hy, dot_s_vec (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha3]
  rw [peelLast, ← dot_s_vec (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha3, (reject_plane_facts ha1 ha2 ha3 hA).2.2.1]

/-- The middle coordinate: `x₂ = (w₂·r)/(w₂·a₂)`, `w₂ = reject a₁ a₂`, `r = y − x₃*a₃`. -/
theorem peelMid_eq_coordinate {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) {y : G3} (hy : IsVector y) :
    peelMid a1 a2 a3 y
      = (dot (reject a1 a2) (sub y (smul (peelLast a1 a2 a3 y) a3))).s / (dot (reject a1 a2) a2).s := by
  rw [dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) (hy.sub (ha3.smul _)), dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha2]
  rw [peelMid, ← dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha2, (reject_line_facts ha1 ha2 ha3 hA).2.1]

/-- The first coordinate: `x₁ = (a₁·r)/(a₁·a₁)`, `w₁ = a₁`. -/
theorem peelFirst_eq_coordinate {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) {y : G3} (hy : IsVector y) :
    peelFirst a1 a2 a3 y
      = (dot a1 (sub (sub y (smul (peelLast a1 a2 a3 y) a3)) (smul (peelMid a1 a2 a3 y) a2))).s
          / (dot a1 a1).s := by
  rw [dot_s_vec ha1 ((hy.sub (ha3.smul _)).sub (ha2.smul _)), dot_s_vec ha1 ha1]
  rw [peelFirst, ← dot_s_vec ha1 ha1, dot_self_vec_eq_magnitudeSquared ha1]

-- twin: GacalcProofs.G3.recip3_eq_reject_div
/-- **The last reciprocal vector is the last rejection over its squared length:** `a³ = w₃/|w₃|²`. -/
theorem recip3_eq_reject_div {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    recip3 a1 a2 a3
      = smul (1 / magnitudeSquared (reject (wedge a1 a2) a3)) (reject (wedge a1 a2) a3) := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hD := det3_ne_zero_vec hA
  have hC := crossSq_ne_zero_of_det3 hD
  rw [magnitudeSquared_reject_plane_vec hC, reject_plane_vec hC, recip3_vec hD]
  ext <;> simp only [smul, vec] <;> field_simp <;> ring

/-! ### Both inverses undo the forward map, and agree -/

/-- **The peel reads back the coordinates of any combination of the frame.** Structural: `w₃` sees only
    `a₃`'s term, then `w₂` sees only `a₂`'s, then `a₁` sees only its own. -/
theorem invPeel_comb {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2) (ha3 : IsVector a3)
    (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) (x1 x2 x3 : ℝ) :
    invPeel a1 a2 a3 (comb a1 a2 a3 x1 x2 x3) = comb e_1 e_2 e_3 x1 x2 x3 := by
  obtain ⟨h31, h32, h33, h3n⟩ := reject_plane_facts ha1 ha2 ha3 hA
  rw [dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha1] at h31
  rw [dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha2] at h32
  rw [dot_s_vec (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha3] at h33
  obtain ⟨h21, h22, h2n⟩ := reject_line_facts ha1 ha2 ha3 hA
  rw [dot_eq_zero_iff (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha1] at h21
  rw [dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha2] at h22
  have h1n : magnitudeSquared a1 ≠ 0 := (frame_nonzero ha1 ha2 ha3 hA).2
  have h11 : scalarProduct a1 a1 = magnitudeSquared a1 := (dot_s_vec ha1 ha1).symm.trans (dot_self_vec_eq_magnitudeSquared ha1)
  have hl : peelLast a1 a2 a3 (comb a1 a2 a3 x1 x2 x3) = x3 := by
    simp only [peelLast, comb, scalarProduct_add_right, scalarProduct_smul_right, h31, h32, h33]
    field_simp
    ring
  have hm : peelMid a1 a2 a3 (comb a1 a2 a3 x1 x2 x3) = x2 := by
    rw [peelMid, hl]
    simp only [comb, scalarProduct_sub_right, scalarProduct_add_right, scalarProduct_smul_right, h21, h22]
    field_simp
    ring
  have hf : peelFirst a1 a2 a3 (comb a1 a2 a3 x1 x2 x3) = x1 := by
    rw [peelFirst, hl, hm]
    simp only [comb, scalarProduct_sub_right, scalarProduct_add_right, scalarProduct_smul_right, h11]
    field_simp
    ring
  simp only [invPeel, hf, hm, hl]

/-- `Σ (x*e_i)*e_i = x` for a vector. -/
theorem comb_basis_dot {x : G3} (hx : IsVector x) :
    comb e_1 e_2 e_3 ((dot x e_1).s) ((dot x e_2).s) ((dot x e_3).s) = x := by
  rw [dot_s_vec hx isVector_e_1, dot_s_vec hx isVector_e_2, dot_s_vec hx isVector_e_3]
  obtain ⟨x1, x2, x3, rfl⟩ : ∃ a b c, x = vec a b c := ⟨_, _, _, eq_vec_of_isVector hx⟩
  ext <;> simp only [comb, add, smul, scalarProduct, mul_table, vec, e_1, e_2, e_3] <;> ring

/-- The coordinates of `Σ x_i*e_i` are the `x_i`. -/
theorem dot_comb_basis (x1 x2 x3 : ℝ) :
    (dot (comb e_1 e_2 e_3 x1 x2 x3) e_1).s = x1 ∧ (dot (comb e_1 e_2 e_3 x1 x2 x3) e_2).s = x2 ∧
      (dot (comb e_1 e_2 e_3 x1 x2 x3) e_3).s = x3 := by
  rw [dot_s_vec (isVector_comb isVector_e_1 isVector_e_2 isVector_e_3 _ _ _) isVector_e_1, dot_s_vec (isVector_comb isVector_e_1 isVector_e_2 isVector_e_3 _ _ _) isVector_e_2, dot_s_vec (isVector_comb isVector_e_1 isVector_e_2 isVector_e_3 _ _ _) isVector_e_3]
  refine ⟨?_, ?_, ?_⟩ <;> simp only [comb, add, smul, scalarProduct, mul_table, e_1, e_2, e_3] <;> ring

-- twin: GacalcProofs.G3.invPeel_frameMap
theorem invPeel_frameMap {a1 a2 a3 x : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hx : IsVector x) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    invPeel a1 a2 a3 (frameMap a1 a2 a3 x) = x := by
  rw [frameMap, invPeel_comb ha1 ha2 ha3 hA, ← dot_s_vec hx isVector_e_1, ← dot_s_vec hx isVector_e_2, ← dot_s_vec hx isVector_e_3, comb_basis_dot hx]

/-- On any vector, the peel returns the reciprocal-frame coordinates. -/
theorem invPeel_eq_reciprocal_coords {a1 a2 a3 y : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hy : IsVector y) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    invPeel a1 a2 a3 y
      = comb e_1 e_2 e_3 ((dot (recip1 a1 a2 a3) y).s) ((dot (recip2 a1 a2 a3) y).s)
          ((dot (recip3 a1 a2 a3) y).s) := by
  rw [dot_s_vec (isVector_recip ha1 ha2 ha3 hA).1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.2 hy]
  have key := invPeel_comb ha1 ha2 ha3 hA (scalarProduct (recip1 a1 a2 a3) y) (scalarProduct (recip2 a1 a2 a3) y)
    (scalarProduct (recip3 a1 a2 a3) y)
  have hr := reconstruct ha1 ha2 ha3 hy hA
  rw [dot_s_vec (isVector_recip ha1 ha2 ha3 hA).1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.2 hy] at hr
  rwa [hr] at key

-- twin: GacalcProofs.G3.frameMap_invPeel
theorem frameMap_invPeel {a1 a2 a3 y : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hy : IsVector y) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    frameMap a1 a2 a3 (invPeel a1 a2 a3 y) = y := by
  obtain ⟨d1, d2, d3⟩ := dot_comb_basis (scalarProduct (recip1 a1 a2 a3) y) (scalarProduct (recip2 a1 a2 a3) y)
    (scalarProduct (recip3 a1 a2 a3) y)
  rw [dot_s_vec (isVector_comb isVector_e_1 isVector_e_2 isVector_e_3 _ _ _) isVector_e_1] at d1
  rw [dot_s_vec (isVector_comb isVector_e_1 isVector_e_2 isVector_e_3 _ _ _) isVector_e_2] at d2
  rw [dot_s_vec (isVector_comb isVector_e_1 isVector_e_2 isVector_e_3 _ _ _) isVector_e_3] at d3
  rw [invPeel_eq_reciprocal_coords ha1 ha2 ha3 hy hA, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.2 hy, frameMap, d1, d2, d3]
  have hr := reconstruct ha1 ha2 ha3 hy hA
  rw [dot_s_vec (isVector_recip ha1 ha2 ha3 hA).1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.2 hy] at hr
  exact hr

-- twin: GacalcProofs.G3.frameMap_invReciprocal
theorem frameMap_invReciprocal {a1 a2 a3 y : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hy : IsVector y) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    frameMap a1 a2 a3 (invReciprocal a1 a2 a3 y) = y := by
  obtain ⟨d1, d2, d3⟩ := dot_comb_basis (scalarProduct (recip1 a1 a2 a3) y) (scalarProduct (recip2 a1 a2 a3) y)
    (scalarProduct (recip3 a1 a2 a3) y)
  rw [dot_s_vec (isVector_comb isVector_e_1 isVector_e_2 isVector_e_3 _ _ _) isVector_e_1] at d1
  rw [dot_s_vec (isVector_comb isVector_e_1 isVector_e_2 isVector_e_3 _ _ _) isVector_e_2] at d2
  rw [dot_s_vec (isVector_comb isVector_e_1 isVector_e_2 isVector_e_3 _ _ _) isVector_e_3] at d3
  rw [invReciprocal, frameMap, d1, d2, d3]
  have hr := reconstruct ha1 ha2 ha3 hy hA
  rw [dot_s_vec (isVector_recip ha1 ha2 ha3 hA).1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.2 hy] at hr
  exact hr

-- twin: GacalcProofs.G3.invReciprocal_frameMap
theorem invReciprocal_frameMap {a1 a2 a3 x : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hx : IsVector x) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    invReciprocal a1 a2 a3 (frameMap a1 a2 a3 x) = x := by
  obtain ⟨⟨k11, k12, k13⟩, ⟨k21, k22, k23⟩, ⟨k31, k32, k33⟩⟩ :=
    dot_recip_kronecker ha1 ha2 ha3 hA
  have hr := isVector_recip ha1 ha2 ha3 hA
  rw [dot_s_vec hr.1 ha1] at k11
  rw [dot_eq_zero_iff hr.1 ha2] at k12
  rw [dot_eq_zero_iff hr.1 ha3] at k13
  rw [dot_eq_zero_iff hr.2.1 ha1] at k21
  rw [dot_s_vec hr.2.1 ha2] at k22
  rw [dot_eq_zero_iff hr.2.1 ha3] at k23
  rw [dot_eq_zero_iff hr.2.2 ha1] at k31
  rw [dot_eq_zero_iff hr.2.2 ha2] at k32
  rw [dot_s_vec hr.2.2 ha3] at k33
  conv_rhs => rw [← comb_basis_dot hx, dot_s_vec hx isVector_e_1, dot_s_vec hx isVector_e_2, dot_s_vec hx isVector_e_3]
  rw [invReciprocal, frameMap]
  simp only [comb, scalarProduct_add_right, scalarProduct_smul_right]
  rw [k11, k12, k13, k21, k22, k23, k31, k32, k33]
  ring_nf

-- twin: GacalcProofs.G3.invReciprocal_eq_invPeel
/-- **The two inverses agree** on every vector. -/
theorem invReciprocal_eq_invPeel {a1 a2 a3 y : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hy : IsVector y) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    invReciprocal a1 a2 a3 y = invPeel a1 a2 a3 y := by
  rw [invPeel_eq_reciprocal_coords ha1 ha2 ha3 hy hA, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.1 hy, dot_s_vec (isVector_recip ha1 ha2 ha3 hA).2.2 hy, invReciprocal]

/-! ### `Frame`'s orthogonal set: orthogonality, the triangular table, the rebuild, the volumes

    `Frame.orthogonal_vectors()` (`make_orthogonal_frame`) builds `w₁ = a₁`, `w₂ = reject a₁ a₂` and
    `w₃` by rejecting `a₃` from `w₁` and `w₂` in turn, which `reject_plane_eq_iterated` shows is the
    rejection from the plane `a₁ ∧ a₂` used below. -/

-- twin: GacalcProofs.G3.scalarProduct_reject_plane_reject_line
/-- **The last two orthogonal vectors are perpendicular:** `w₃·w₂ = 0`. With `w₃·w₁ = 0` and
    `w₂·w₁ = 0` (`reject_plane_perp`, `reject_line_facts`) the set `w₁, w₂, w₃` is pairwise
    orthogonal. `w₃` is a multiple of `a₁ × a₂` and `w₂` lies in the plane of `a₁, a₂`. -/
theorem scalarProduct_reject_plane_reject_line {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hP : magnitudeSquared (wedge a1 a2) ≠ 0) :
    scalarProduct (reject (wedge a1 a2) a3) (reject a1 a2) = 0 := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0 := by rwa [magnitudeSquared_wedge_vec3] at hP
  have hn := sumSq_ne_zero_of_crossSq hC
  rw [reject_plane_vec hC, reject_line_vec hn, scalarProduct_vec]
  field_simp
  ring

-- twin: GacalcProofs.G3.frame_coefficients_triangular
/-- **The coefficient table is triangular with a unit diagonal** (`Frame.coefficients()`): the
    entries `(w_j·a_i)/|w_j|²` with `j > i` are zero, and the diagonal ones are `1`, because
    `w_i·a_i = |w_i|²`. -/
theorem frame_coefficients_triangular {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    dot (reject a1 a2) a1 = zero ∧ dot (reject (wedge a1 a2) a3) a1 = zero ∧
      dot (reject (wedge a1 a2) a3) a2 = zero ∧ (dot a1 a1).s = magnitudeSquared a1 ∧
      (dot (reject a1 a2) a2).s = magnitudeSquared (reject a1 a2) ∧
      (dot (reject (wedge a1 a2) a3) a3).s = magnitudeSquared (reject (wedge a1 a2) a3) := by
  rw [dot_eq_zero_iff (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha1, dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha1, dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha2, dot_s_vec ha1 ha1, dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha2, dot_s_vec (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha3]
  obtain ⟨h21, h22, _⟩ := reject_line_facts ha1 ha2 ha3 hA
  rw [dot_eq_zero_iff (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha1] at h21
  rw [dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha2] at h22
  obtain ⟨h31, h32, h33, _⟩ := reject_plane_facts ha1 ha2 ha3 hA
  rw [dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha1] at h31
  rw [dot_eq_zero_iff (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha2] at h32
  rw [dot_s_vec (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha3] at h33
  exact ⟨h21, h31, h32, (dot_s_vec ha1 ha1).symm.trans (dot_self_vec_eq_magnitudeSquared ha1), h22, h33⟩

-- twin: GacalcProofs.G3.rebuild_second
/-- **The coefficients rebuild `a₂`** (what `iter(frame)` computes):
    `a₂ = ((w₁·a₂)/|w₁|²)*w₁ + ((w₂·a₂)/|w₂|²)*w₂`, with `w₁ = a₁`. The `w₃` term has coefficient
    `0` (`frame_coefficients_triangular`). -/
theorem rebuild_second {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    a2 = add (smul ((dot a1 a2).s / magnitudeSquared a1) a1)
      (smul ((dot (reject a1 a2) a2).s / magnitudeSquared (reject a1 a2)) (reject a1 a2)) := by
  rw [dot_s_vec ha1 ha2, dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha2]
  obtain ⟨_, h22, hw2⟩ := reject_line_facts ha1 ha2 ha3 hA
  rw [dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha2] at h22
  rw [h22, div_self hw2]
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hn := sumSq_ne_zero_of_crossSq (crossSq_ne_zero_of_det3 (det3_ne_zero_vec hA))
  rw [reject_line_vec hn, magnitudeSquared_vec, scalarProduct_vec]
  ext <;> simp only [add, smul, vec] <;> field_simp <;> ring

-- twin: GacalcProofs.G3.rebuild_third
/-- **The coefficients rebuild `a₃`:**
    `a₃ = ((w₁·a₃)/|w₁|²)*w₁ + ((w₂·a₃)/|w₂|²)*w₂ + ((w₃·a₃)/|w₃|²)*w₃`. This is
    `reject_plane_eq_iterated` solved for `a₃`, with the last coefficient `1`. -/
theorem rebuild_third {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    a3 = add (add (smul ((dot a1 a3).s / magnitudeSquared a1) a1)
        (smul ((dot (reject a1 a2) a3).s / magnitudeSquared (reject a1 a2)) (reject a1 a2)))
      (smul ((dot (reject (wedge a1 a2) a3) a3).s / magnitudeSquared (reject (wedge a1 a2) a3))
        (reject (wedge a1 a2) a3)) := by
  rw [dot_s_vec ha1 ha3, dot_s_vec (isVector_reject ha1 ha2 (frame_nonzero ha1 ha2 ha3 hA).2) ha3, dot_s_vec (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha3]
  obtain ⟨_, _, h33, hw3⟩ := reject_plane_facts ha1 ha2 ha3 hA
  rw [dot_s_vec (isVector_reject_plane ha1 ha2 ha3 (frame_nonzero ha1 ha2 ha3 hA).1) ha3] at h33
  have hw2v : IsVector (reject a1 a2) := by
    obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
    obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
    obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
    have hn := sumSq_ne_zero_of_crossSq (crossSq_ne_zero_of_det3 (det3_ne_zero_vec hA))
    rw [reject_line_vec hn]; exact isVector_vec _ _ _
  rw [h33, div_self hw3, reject_plane_eq_iterated ha1 ha2 ha3 hA,
    ← dot_self_vec_eq_magnitudeSquared ha1, dot_s_vec ha1 ha1, ← dot_self_vec_eq_magnitudeSquared hw2v, dot_s_vec hw2v hw2v, scalarProduct_comm a1 a3,
    scalarProduct_comm (reject a1 a2) a3]
  rw [project_vec_eq ha1 ha3, dot_s_vec ha3 ha1, dot_s_vec ha1 ha1, project_vec_eq hw2v ha3, dot_s_vec ha3 hw2v, dot_s_vec hw2v hw2v]
  ext <;> simp only [add, sub, smul] <;> ring

-- twin: GacalcProofs.G3.magnitudeSquared_reject_line_mul
/-- **The second squared length is a ratio of areas:** `|w₂|²*|a₁|² = |a₁ ∧ a₂|²`. -/
theorem magnitudeSquared_reject_line_mul {a1 a2 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha1n : magnitudeSquared a1 ≠ 0) : magnitudeSquared (reject a1 a2) * magnitudeSquared a1 = magnitudeSquared (wedge a1 a2) := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  have hn : p1 ^ 2 + p2 ^ 2 + p3 ^ 2 ≠ 0 := by rwa [magnitudeSquared_vec] at ha1n
  rw [magnitudeSquared_reject_line_vec hn, magnitudeSquared_vec, magnitudeSquared_wedge_vec3]
  field_simp

-- twin: GacalcProofs.G3.magnitudeSquared_reject_plane_mul
/-- **The third squared length is a ratio of volume to area:**
    `|w₃|²*|a₁ ∧ a₂|² = |a₁ ∧ a₂ ∧ a₃|²`. -/
theorem magnitudeSquared_reject_plane_mul {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hP : magnitudeSquared (wedge a1 a2) ≠ 0) :
    magnitudeSquared (reject (wedge a1 a2) a3) * magnitudeSquared (wedge a1 a2) = magnitudeSquared (vol3 a1 a2 a3) := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0 := by rwa [magnitudeSquared_wedge_vec3] at hP
  rw [magnitudeSquared_reject_plane_vec hC, magnitudeSquared_wedge_vec3, magnitudeSquared_vol3_vec]
  field_simp

-- twin: GacalcProofs.G3.prod_magnitudeSquared_orthogonal
/-- **The squared lengths multiply to the squared volume:** `|w₁|²*|w₂|²*|w₃|² = |a₁ ∧ a₂ ∧ a₃|²`. -/
theorem prod_magnitudeSquared_orthogonal {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hA : magnitudeSquared (vol3 a1 a2 a3) ≠ 0) :
    magnitudeSquared a1 * magnitudeSquared (reject a1 a2) * magnitudeSquared (reject (wedge a1 a2) a3)
      = magnitudeSquared (vol3 a1 a2 a3) := by
  obtain ⟨hP, h1⟩ := frame_nonzero ha1 ha2 ha3 hA
  rw [← magnitudeSquared_reject_plane_mul ha1 ha2 ha3 hP, ← magnitudeSquared_reject_line_mul ha1 ha2 h1]
  ring

/-! ### The Hestenes closed form (`make_orthogonal_frame_hestenes`, H&S p. 27 eqs 3.1–3.2)

    `c_k = Ã_{k−1}*A_k` with `A_0 = 1`, `A_k = a₁ ∧ … ∧ a_k`. It equals the rejection `w_k` times
    `|A_{k−1}|²`; with `inverse` in place of the reverse (`make_orthogonal_frame_hestenes_inverse`)
    the scalar cancels and it equals `w_k` exactly. `c₁ = a₁` needs no theorem. -/

-- twin: GacalcProofs.G3.hestenes_second
/-- **`c₂ = ã₁*(a₁ ∧ a₂) = |a₁|²*w₂`.** -/
theorem hestenes_second {a1 a2 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha1n : magnitudeSquared a1 ≠ 0) :
    mul (reverse a1) (wedge a1 a2) = smul (magnitudeSquared a1) (reject a1 a2) := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  have hn : p1 ^ 2 + p2 ^ 2 + p3 ^ 2 ≠ 0 := by rwa [magnitudeSquared_vec] at ha1n
  rw [reject_line_vec hn, magnitudeSquared_vec]
  ext <;> simp only [mul_table, reverse_table, wedge_table, smul, vec] <;> field_simp <;> ring

-- twin: GacalcProofs.G3.hestenes_inverse_second
/-- **`a₁⁻¹*(a₁ ∧ a₂) = w₂`**, exactly. -/
theorem hestenes_inverse_second {a1 a2 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha1n : magnitudeSquared a1 ≠ 0) : mul (inverse a1) (wedge a1 a2) = reject a1 a2 := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  have hn : p1 ^ 2 + p2 ^ 2 + p3 ^ 2 ≠ 0 := by rwa [magnitudeSquared_vec] at ha1n
  rw [reject_line_vec hn, inverse, magnitudeSquared_vec]
  ext <;> simp only [mul_table, reverse_table, wedge_table, smul, vec] <;> field_simp <;> ring

-- twin: GacalcProofs.G3.hestenes_third
/-- **`c₃ = (a₁ ∧ a₂)˜*(a₁ ∧ a₂ ∧ a₃) = |a₁ ∧ a₂|²*w₃`.** -/
theorem hestenes_third {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hP : magnitudeSquared (wedge a1 a2) ≠ 0) :
    mul (reverse (wedge a1 a2)) (vol3 a1 a2 a3)
      = smul (magnitudeSquared (wedge a1 a2)) (reject (wedge a1 a2) a3) := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0 := by rwa [magnitudeSquared_wedge_vec3] at hP
  rw [reject_plane_vec hC, magnitudeSquared_wedge_vec3]
  ext <;> simp only [vol3, mul_table, reverse_table, wedge_table, smul, vec] <;> field_simp <;>
    (try simp only [det3, crossSq]) <;> ring

-- twin: GacalcProofs.G3.hestenes_inverse_third
/-- **`(a₁ ∧ a₂)⁻¹*(a₁ ∧ a₂ ∧ a₃) = w₃`**, exactly. -/
theorem hestenes_inverse_third {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hP : magnitudeSquared (wedge a1 a2) ≠ 0) :
    mul (inverse (wedge a1 a2)) (vol3 a1 a2 a3) = reject (wedge a1 a2) a3 := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0 := by rwa [magnitudeSquared_wedge_vec3] at hP
  rw [reject_plane_vec hC, inverse, magnitudeSquared_wedge_vec3]
  ext <;> simp only [vol3, mul_table, reverse_table, wedge_table, smul, vec] <;> field_simp <;>
    (try simp only [det3, crossSq]) <;> ring

/-! ### Linear independence of three vectors (`are_linearly_independent`, `is_frame`) -/

/-- The volume trivector of three coordinate vectors is the signed volume times `e₁₂₃`. -/
theorem vol3_c123_vec (p1 p2 p3 r1 r2 r3 t1 t2 t3 : ℝ) :
    (vol3 (vec p1 p2 p3) (vec r1 r2 r3) (vec t1 t2 t3)).c123 = det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 := by
  simp only [vol3, wedge_table, vec, det3]; ring

-- twin: GacalcProofs.G3.vol3_eq_zero_of_inPlane
/-- **A vector in the plane of `a₁, a₂` has zero volume with them:**
    `a₁ ∧ a₂ ∧ (x*a₁ + y*a₂) = 0`. -/
theorem vol3_eq_zero_of_inPlane {a1 a2 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2) (x y : ℝ) :
    vol3 a1 a2 (add (smul x a1) (smul y a2)) = zero := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  ext <;> simp only [vol3, wedge_table, add, smul, vec, zero] <;> ring

-- twin: GacalcProofs.G3.inPlane_of_vol3_eq_zero
/-- **Zero volume puts `a₃` in the plane** (the converse, for a nondegenerate plane): if
    `a₁ ∧ a₂ ≠ 0` and `a₁ ∧ a₂ ∧ a₃ = 0`, then `a₃ = x*a₁ + y*a₂`. The witnesses are the plane
    projection's coordinates, `x = ((a₁·a₃)*|a₂|² − (a₂·a₃)*(a₁·a₂))/|a₁ ∧ a₂|²` and
    `y = ((a₂·a₃)*|a₁|² − (a₁·a₃)*(a₁·a₂))/|a₁ ∧ a₂|²`; what is left over is the rejection, a
    multiple of the signed volume, which is zero. -/
theorem inPlane_of_vol3_eq_zero {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hP : magnitudeSquared (wedge a1 a2) ≠ 0) (h : vol3 a1 a2 a3 = zero) :
    ∃ x y : ℝ, a3 = add (smul x a1) (smul y a2) := by
  obtain ⟨p1, p2, p3, rfl⟩ : ∃ x y z, a1 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r1, r2, r3, rfl⟩ : ∃ x y z, a2 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha2⟩
  obtain ⟨t1, t2, t3, rfl⟩ : ∃ x y z, a3 = vec x y z := ⟨_, _, _, eq_vec_of_isVector ha3⟩
  have hC : crossSq p1 p2 p3 r1 r2 r3 ≠ 0 := by rwa [magnitudeSquared_wedge_vec3] at hP
  have hd : det3 p1 p2 p3 r1 r2 r3 t1 t2 t3 = 0 := by
    rw [← vol3_c123_vec, h]; rfl
  refine ⟨((p1 * t1 + p2 * t2 + p3 * t3) * (r1 ^ 2 + r2 ^ 2 + r3 ^ 2)
        - (r1 * t1 + r2 * t2 + r3 * t3) * (p1 * r1 + p2 * r2 + p3 * r3)) / crossSq p1 p2 p3 r1 r2 r3,
      ((r1 * t1 + r2 * t2 + r3 * t3) * (p1 ^ 2 + p2 ^ 2 + p3 ^ 2)
        - (p1 * t1 + p2 * t2 + p3 * t3) * (p1 * r1 + p2 * r2 + p3 * r3)) / crossSq p1 p2 p3 r1 r2 r3,
      ?_⟩
  ext
  · simp only [add, smul, vec]; try ring
  · simp only [add, smul, vec]; field_simp; simp only [det3, crossSq] at hd ⊢
    linear_combination (p2 * r3 - p3 * r2) * hd
  · simp only [add, smul, vec]; field_simp; simp only [det3, crossSq] at hd ⊢
    linear_combination (p3 * r1 - p1 * r3) * hd
  · simp only [add, smul, vec]; field_simp; simp only [det3, crossSq] at hd ⊢
    linear_combination (p1 * r2 - p2 * r1) * hd
  all_goals (simp only [add, smul, vec]; try ring)

-- twin: GacalcProofs.G3.vol3_eq_zero_iff_inPlane
/-- **Three vectors are dependent exactly when their volume is zero** (`is_frame`'s test
    `a₁ ∧ a₂ ∧ a₃ ≠ 0`), for a nondegenerate plane `a₁ ∧ a₂`. The two-vector case is
    `wedge_eq_zero_iff_parallel`. -/
theorem vol3_eq_zero_iff_inPlane {a1 a2 a3 : G3} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha3 : IsVector a3) (hP : magnitudeSquared (wedge a1 a2) ≠ 0) :
    vol3 a1 a2 a3 = zero ↔ ∃ x y : ℝ, a3 = add (smul x a1) (smul y a2) := by
  refine ⟨inPlane_of_vol3_eq_zero ha1 ha2 ha3 hP, ?_⟩
  rintro ⟨x, y, rfl⟩
  exact vol3_eq_zero_of_inPlane ha1 ha2 x y

end GacalcProofs.G3
