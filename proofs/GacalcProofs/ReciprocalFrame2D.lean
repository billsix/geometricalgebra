import GacalcProofs.Projection2D

/-! # The reciprocal frame in 𝒢₂, and `Frame`'s two inverses

    Machine-checks the 2D case of the 2026-11-07 frame work (`src/gacalc/frame.py`):

    * the **reciprocal frame** of a frame `a₁, a₂` (H&S p. 28 eq 3.7 with `n = 2`):
      `aᵏ = (−1)^(k−1)*face_k*A₂⁻¹`, with `A₂ = a₁ ∧ a₂` and `face_k` the wedge of every frame vector
      but `a_k` (Python's `all_wedged_except_the_kth`), so `face₁ = a₂` and `face₂ = a₁`;
    * that each `aᵏ` is a vector, that `aᵏ·a_j` is the Kronecker delta (eq 3.5), and that
      `y = (a¹·y)*a₁ + (a²·y)*a₂` (eq 3.4);
    * the **similar-triangles** reading of a coordinate
      (`tasks/reference/frames-qr-and-reciprocal-frames.md`): for any `m` perpendicular to the other
      frame vector, `x_i = (m·y)/(m·a_i)`, and `aⁱ = m/(m·a_i)`;
    * that the **last reciprocal vector is the last rejection** divided by its squared length, and that
      the rejection is perpendicular to `a₁`;
    * that **both inverses** of `Frame.to_invertible_function` (`"reciprocal"` and `"peel"`) undo the
      forward map `f(x) = (x*e₁)*a₁ + (x*e₂)*a₂` on both sides, and agree;
    * **`Frame`'s orthogonal set** `w₁ = a₁`, `w₂`: the coefficient table triangular with a unit
      diagonal, the rebuild of `a₂`, `|w₂|²*|a₁|² = |a₁ ∧ a₂|²`, and the **Hestenes closed form**
      `c₂ = ã₁*(a₁ ∧ a₂) = |a₁|²*w₂` (and `= w₂` with the inverse).

    The frame hypothesis is "the wedge of all frame vectors is nonzero", written `magnitudeSquared (a₁ ∧ a₂) ≠ 0`.
    Statements take vectors with `IsVector` hypotheses; coordinates appear only inside proofs and in the
    `_vec` leaves, which unfold a definition on `vec` literals (CLAUDE.md, "Coordinates only when
    needed"). -/
namespace GacalcProofs.G2

/-! ### Definitions -/

/-- The first reciprocal vector, eq 3.7 with `k = 1`: `a¹ = (+1)*a₂*(a₁ ∧ a₂)⁻¹` (the face of `a₁` is
    `a₂`). -/
noncomputable def recip1 (a1 a2 : G2) : G2 := mul a2 (inverse (wedge a1 a2))

/-- The second reciprocal vector, eq 3.7 with `k = 2`: `a² = (−1)*a₁*(a₁ ∧ a₂)⁻¹` (the face of `a₂` is
    `a₁`). -/
noncomputable def recip2 (a1 a2 : G2) : G2 := smul (-1) (mul a1 (inverse (wedge a1 a2)))

/-- The forward map of `Frame.to_invertible_function`: `f(x) = (x*e₁)*a₁ + (x*e₂)*a₂`, sending
    `e_i ↦ a_i`. -/
noncomputable def frameMap (a1 a2 x : G2) : G2 :=
  add (smul (scalarProduct x e_1) a1) (smul (scalarProduct x e_2) a2)

/-- The `"reciprocal"` inverse: `g(y) = (a¹·y)*e₁ + (a²·y)*e₂`. -/
noncomputable def invReciprocal (a1 a2 y : G2) : G2 :=
  add (smul (scalarProduct (recip1 a1 a2) y) e_1) (smul (scalarProduct (recip2 a1 a2) y) e_2)

/-- The peel's first step: the last coordinate, `x₂ = (w₂·y)/|w₂|²`, with `w₂` the rejection of `a₂`
    from `a₁`. -/
noncomputable def peelLast (a1 a2 y : G2) : ℝ := scalarProduct (reject a1 a2) y / magnitudeSquared (reject a1 a2)

/-- The peel's second step: remove `x₂*a₂`, then read `x₁ = (w₁·r)/|w₁|²` with `w₁ = a₁`. -/
noncomputable def peelFirst (a1 a2 y : G2) : ℝ :=
  scalarProduct a1 (sub y (smul (peelLast a1 a2 y) a2)) / magnitudeSquared a1

/-- The `"peel"` inverse: back-substitution from the last frame vector. -/
noncomputable def invPeel (a1 a2 y : G2) : G2 :=
  add (smul (peelFirst a1 a2 y) e_1) (smul (peelLast a1 a2 y) e_2)

/-! ### Coordinate leaves (each unfolds one definition on `vec` literals) -/

/-- `|a ∧ b|²` of two coordinate vectors is the squared signed area. -/
theorem magnitudeSquared_wedge_vec (p q r t : ℝ) :
    magnitudeSquared (wedge (vec p q) (vec r t)) = (p * t - q * r) ^ 2 := by
  simp only [magnitudeSquared, mul_table, reverse_table, wedge_table, vec]; ring

/-- A nonzero signed area makes the first vector nonzero. -/
theorem sumSq_ne_zero_of_area {p q r t : ℝ} (hd : p * t - q * r ≠ 0) : p ^ 2 + q ^ 2 ≠ 0 := by
  intro h
  have hp : p = 0 := pow_eq_zero_iff two_ne_zero |>.mp (by nlinarith [sq_nonneg p, sq_nonneg q])
  have hq : q = 0 := pow_eq_zero_iff two_ne_zero |>.mp (by nlinarith [sq_nonneg p, sq_nonneg q])
  exact hd (by rw [hp, hq]; ring)

theorem recip1_vec {p q r t : ℝ} (hd : p * t - q * r ≠ 0) :
    recip1 (vec p q) (vec r t) = vec (t / (p * t - q * r)) (-r / (p * t - q * r)) := by
  simp only [recip1, inverse, magnitudeSquared_wedge_vec]
  ext <;> simp only [mul_table, smul, reverse_table, wedge_table, vec] <;> field_simp <;> ring

theorem recip2_vec {p q r t : ℝ} (hd : p * t - q * r ≠ 0) :
    recip2 (vec p q) (vec r t) = vec (-q / (p * t - q * r)) (p / (p * t - q * r)) := by
  simp only [recip2, inverse, magnitudeSquared_wedge_vec]
  ext <;> simp only [mul_table, smul, reverse_table, wedge_table, vec] <;> field_simp <;> ring

theorem reject_vec {p q r t : ℝ} (hn : p ^ 2 + q ^ 2 ≠ 0) :
    reject (vec p q) (vec r t)
      = vec (-(q * (p * t - q * r)) / (p ^ 2 + q ^ 2)) (p * (p * t - q * r) / (p ^ 2 + q ^ 2)) := by
  simp only [reject, inverse, magnitudeSquared_vec]
  ext <;> simp only [mul_table, smul, reverse_table, wedge_table, vec] <;> field_simp <;> ring

theorem magnitudeSquared_reject_vec {p q r t : ℝ} (hn : p ^ 2 + q ^ 2 ≠ 0) :
    magnitudeSquared (reject (vec p q) (vec r t)) = (p * t - q * r) ^ 2 / (p ^ 2 + q ^ 2) := by
  rw [reject_vec hn, magnitudeSquared_vec]
  field_simp
  ring

/-- The frame hypothesis on two coordinate vectors, as a nonzero signed area. -/
theorem area_ne_zero_vec {p q r t : ℝ} (hA : magnitudeSquared (wedge (vec p q) (vec r t)) ≠ 0) :
    p * t - q * r ≠ 0 :=
  fun h => hA (by rw [magnitudeSquared_wedge_vec, h]; ring)

/-! ### The reciprocal frame (eqs 3.5, 3.4) -/

/-- **Each reciprocal vector is a vector** (grade 1), as eq 3.7 promises. -/
theorem isVector_recip1 {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) : IsVector (recip1 a1 a2) := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  rw [recip1_vec (area_ne_zero_vec hA)]
  exact isVector_vec _ _

theorem isVector_recip2 {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) : IsVector (recip2 a1 a2) := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  rw [recip2_vec (area_ne_zero_vec hA)]
  exact isVector_vec _ _

-- twin: GacalcProofs.G2.dot_recip_kronecker
/-- **Eq 3.5, the Kronecker delta:** `aᵏ·a_j = 1` when `j = k` and `0` otherwise, all four cases. -/
theorem dot_recip_kronecker {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    (dot (recip1 a1 a2) a1).s = 1 ∧ dot (recip1 a1 a2) a2 = zero ∧
      dot (recip2 a1 a2) a1 = zero ∧ (dot (recip2 a1 a2) a2).s = 1 := by
  rw [dot_s_vec (isVector_recip1 ha1 ha2 hA) ha1, dot_eq_zero_iff (isVector_recip1 ha1 ha2 hA) ha2, dot_eq_zero_iff (isVector_recip2 ha1 ha2 hA) ha1, dot_s_vec (isVector_recip2 ha1 ha2 hA) ha2]
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  have hd := area_ne_zero_vec hA
  rw [recip1_vec hd, recip2_vec hd]
  generalize hdd : p * t - q * r = d at hd ⊢
  refine ⟨?_, ?_, ?_, ?_⟩ <;> simp only [scalarProduct_vec] <;> field_simp <;> subst hdd <;> ring

-- twin: GacalcProofs.G2.reconstruct
/-- **Eq 3.4, reconstruction:** a vector is the sum of its reciprocal-frame coordinates times the frame,
    `y = (a¹·y)*a₁ + (a²·y)*a₂`. -/
theorem reconstruct {a1 a2 y : G2} (ha1 : IsVector a1) (ha2 : IsVector a2) (hy : IsVector y)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    add (smul ((dot (recip1 a1 a2) y).s) a1) (smul ((dot (recip2 a1 a2) y).s) a2) = y := by
  rw [dot_s_vec (isVector_recip1 ha1 ha2 hA) hy, dot_s_vec (isVector_recip2 ha1 ha2 hA) hy]
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  obtain ⟨y1, y2, rfl⟩ : ∃ y1 y2, y = vec y1 y2 := ⟨_, _, eq_vec_of_isVector hy⟩
  have hd := area_ne_zero_vec hA
  rw [recip1_vec hd, recip2_vec hd]
  generalize hdd : p * t - q * r = d at hd ⊢
  ext <;> simp only [add, smul, scalarProduct, mul_table, vec] <;> field_simp <;> subst hdd <;> ring

/-! ### Similar triangles -/

-- twin: GacalcProofs.G2.coord1_of_perp
/-- **One dot product reads off an oblique coordinate.** If `m` is perpendicular to `a₂` and not to
    `a₁`, then the coordinate of `y = x₁*a₁ + x₂*a₂` on `a₁` is `x₁ = (m·y)/(m·a₁)`: the height of `y`
    above `a₂`'s line, in units of `a₁`'s height. Structural (bilinearity of `scalarProduct`). -/
theorem coord1_of_perp {a1 a2 m : G2} (hm : IsVector m) (ha1 : IsVector a1)
    (ha2 : IsVector a2) (x1 x2 : ℝ) (hm2 : dot m a2 = zero) (hm1 : dot m a1 ≠ zero) :
    (dot m (add (smul x1 a1) (smul x2 a2))).s / (dot m a1).s = x1 := by
  rw [dot_eq_zero_iff hm ha2] at hm2
  rw [dot_ne_zero_iff hm ha1] at hm1
  rw [dot_s_vec hm ((ha1.smul _).add (ha2.smul _)), dot_s_vec hm ha1]
  rw [scalarProduct_add_right, scalarProduct_smul_right, scalarProduct_smul_right, hm2]
  field_simp
  ring

-- twin: GacalcProofs.G2.coord2_of_perp
/-- The same for the coordinate on `a₂`, with `m` perpendicular to `a₁`. -/
theorem coord2_of_perp {a1 a2 m : G2} (hm : IsVector m) (ha1 : IsVector a1)
    (ha2 : IsVector a2) (x1 x2 : ℝ) (hm1 : dot m a1 = zero) (hm2 : dot m a2 ≠ zero) :
    (dot m (add (smul x1 a1) (smul x2 a2))).s / (dot m a2).s = x2 := by
  rw [dot_eq_zero_iff hm ha1] at hm1
  rw [dot_ne_zero_iff hm ha2] at hm2
  rw [dot_s_vec hm ((ha1.smul _).add (ha2.smul _)), dot_s_vec hm ha2]
  rw [scalarProduct_add_right, scalarProduct_smul_right, scalarProduct_smul_right, hm1]
  field_simp
  ring

-- twin: GacalcProofs.G2.recip1_eq_normal_div
/-- **The reciprocal vector is that normal, folded with its height:** for any vector `m` perpendicular
    to `a₂` with `m·a₁ ≠ 0`, `a¹ = m/(m·a₁)`. So eq 3.7 builds exactly the similar-triangles ratio. -/
theorem recip1_eq_normal_div {a1 a2 m : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hm : IsVector m) (hA : magnitudeSquared (wedge a1 a2) ≠ 0) (hm2 : dot m a2 = zero)
    (hm1 : dot m a1 ≠ zero) :
    recip1 a1 a2 = smul (1 / (dot m a1).s) m := by
  rw [dot_eq_zero_iff hm ha2] at hm2
  rw [dot_ne_zero_iff hm ha1] at hm1
  rw [dot_s_vec hm ha1]
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  obtain ⟨u, v, rfl⟩ : ∃ u v, m = vec u v := ⟨_, _, eq_vec_of_isVector hm⟩
  have hd := area_ne_zero_vec hA
  rw [scalarProduct_vec] at hm1 hm2 ⊢
  rw [recip1_vec hd]
  generalize hdd : p * t - q * r = d at hd ⊢
  ext <;> simp only [smul, vec] <;> field_simp <;> subst hdd <;>
    first
    | ring1
    | linear_combination q * hm2 | linear_combination (-q) * hm2
    | linear_combination p * hm2 | linear_combination (-p) * hm2

-- twin: GacalcProofs.G2.recip2_eq_normal_div
theorem recip2_eq_normal_div {a1 a2 m : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hm : IsVector m) (hA : magnitudeSquared (wedge a1 a2) ≠ 0) (hm1 : dot m a1 = zero)
    (hm2 : dot m a2 ≠ zero) :
    recip2 a1 a2 = smul (1 / (dot m a2).s) m := by
  rw [dot_eq_zero_iff hm ha1] at hm1
  rw [dot_ne_zero_iff hm ha2] at hm2
  rw [dot_s_vec hm ha2]
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  obtain ⟨u, v, rfl⟩ : ∃ u v, m = vec u v := ⟨_, _, eq_vec_of_isVector hm⟩
  have hd := area_ne_zero_vec hA
  rw [scalarProduct_vec] at hm1 hm2 ⊢
  rw [recip2_vec hd]
  generalize hdd : p * t - q * r = d at hd ⊢
  ext <;> simp only [smul, vec] <;> field_simp <;> subst hdd <;>
    first
    | ring1
    | linear_combination t * hm1 | linear_combination (-t) * hm1
    | linear_combination r * hm1

/-! ### The peel: rejection orthogonality, and the last reciprocal vector -/

-- twin: GacalcProofs.G2.dot_reject_self
/-- **The rejection is perpendicular to what it was rejected from:** `w₂·a₁ = 0`, `w₂ = reject a₁ a₂`.
    The peel's first step rests on it. -/
theorem isVector_reject_of_frame {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) : IsVector (reject a1 a2) := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  rw [reject_vec (sumSq_ne_zero_of_area (area_ne_zero_vec hA))]
  exact isVector_vec _ _

theorem dot_reject_self {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) : dot (reject a1 a2) a1 = zero := by
  rw [dot_eq_zero_iff (isVector_reject_of_frame ha1 ha2 hA) ha1]
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  have hn := sumSq_ne_zero_of_area (area_ne_zero_vec hA)
  rw [reject_vec hn, scalarProduct_vec]
  generalize hnn : p ^ 2 + q ^ 2 = n at hn ⊢
  field_simp
  ring

/-- **The rejection's dot with the vector it came from is its squared length:** `w₂·a₂ = |w₂|²`, since
    `a₂ = w₂ +` (a multiple of `a₁`) and `w₂ ⟂ a₁`. -/
theorem dot_reject_second {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) : (dot (reject a1 a2) a2).s = magnitudeSquared (reject a1 a2) := by
  rw [dot_s_vec (isVector_reject_of_frame ha1 ha2 hA) ha2]
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  have hn := sumSq_ne_zero_of_area (area_ne_zero_vec hA)
  rw [magnitudeSquared_reject_vec hn, reject_vec hn, scalarProduct_vec]
  generalize hnn : p ^ 2 + q ^ 2 = n at hn ⊢
  field_simp
  ring

-- twin: GacalcProofs.G2.peelLast_eq_coordinate
/-- **The peel reads each coordinate the way `frame.py` does.** `peel` computes `x_last` as
    `coordinate(y, v=a₂, m=w₂) = (w₂·y)/(w₂·a₂)`, dividing by the dot with the frame vector; the proofs'
    `peelLast` divides by `|w₂|²`. The two agree because `w₂·a₂ = |w₂|²` (`dot_reject_second`). -/
theorem peelLast_eq_coordinate {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) {y : G2} (hy : IsVector y) :
    peelLast a1 a2 y = (dot (reject a1 a2) y).s / (dot (reject a1 a2) a2).s := by
  rw [dot_s_vec (isVector_reject_of_frame ha1 ha2 hA) hy, dot_s_vec (isVector_reject_of_frame ha1 ha2 hA) ha2]
  rw [peelLast, ← dot_s_vec (isVector_reject_of_frame ha1 ha2 hA) ha2, dot_reject_second ha1 ha2 hA]

-- twin: GacalcProofs.G2.peelFirst_eq_coordinate
/-- The same for the first coordinate: `x₁ = (a₁·r)/(a₁·a₁)`, `w₁ = a₁`. -/
theorem peelFirst_eq_coordinate {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2) {y : G2}
    (hy : IsVector y) :
    peelFirst a1 a2 y
      = (dot a1 (sub y (smul (peelLast a1 a2 y) a2))).s / (dot a1 a1).s := by
  rw [dot_s_vec ha1 (hy.sub (ha2.smul _)), dot_s_vec ha1 ha1]
  rw [peelFirst, ← dot_s_vec ha1 ha1, dot_self_vec_eq_magnitudeSquared ha1]

-- twin: GacalcProofs.G2.recip2_eq_reject_div
/-- **The last reciprocal vector is the last rejection over its squared length:** `a² = w₂/|w₂|²`.
    The peel finds one face normal by rejection; the reciprocal frame folds its height in. -/
theorem recip2_eq_reject_div {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    recip2 a1 a2 = smul (1 / magnitudeSquared (reject a1 a2)) (reject a1 a2) := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  have hd := area_ne_zero_vec hA
  have hn := sumSq_ne_zero_of_area hd
  rw [magnitudeSquared_reject_vec hn, reject_vec hn, recip2_vec hd]
  generalize hdd : p * t - q * r = d at hd ⊢
  generalize hnn : p ^ 2 + q ^ 2 = n at hn ⊢
  ext <;> simp only [smul, vec] <;> field_simp <;> ring

/-! ### Both inverses undo the forward map, and agree -/

-- twin: GacalcProofs.G2.invReciprocal_frameMap
theorem invReciprocal_frameMap {a1 a2 x : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hx : IsVector x) (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    invReciprocal a1 a2 (frameMap a1 a2 x) = x := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  obtain ⟨x1, x2, rfl⟩ : ∃ x1 x2, x = vec x1 x2 := ⟨_, _, eq_vec_of_isVector hx⟩
  have hd := area_ne_zero_vec hA
  simp only [invReciprocal, frameMap, recip1_vec hd, recip2_vec hd]
  generalize hdd : p * t - q * r = d at hd ⊢
  ext <;> simp only [add, smul, scalarProduct, mul_table, vec, e_1, e_2] <;> field_simp <;> subst hdd <;> ring

-- twin: GacalcProofs.G2.frameMap_invReciprocal
theorem frameMap_invReciprocal {a1 a2 y : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hy : IsVector y) (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    frameMap a1 a2 (invReciprocal a1 a2 y) = y := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  obtain ⟨y1, y2, rfl⟩ : ∃ y1 y2, y = vec y1 y2 := ⟨_, _, eq_vec_of_isVector hy⟩
  have hd := area_ne_zero_vec hA
  simp only [invReciprocal, frameMap, recip1_vec hd, recip2_vec hd]
  generalize hdd : p * t - q * r = d at hd ⊢
  ext <;> simp only [add, smul, scalarProduct, mul_table, vec, e_1, e_2] <;> field_simp <;> subst hdd <;> ring

-- twin: GacalcProofs.G2.invPeel_frameMap
theorem invPeel_frameMap {a1 a2 x : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hx : IsVector x) (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    invPeel a1 a2 (frameMap a1 a2 x) = x := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  obtain ⟨x1, x2, rfl⟩ : ∃ x1 x2, x = vec x1 x2 := ⟨_, _, eq_vec_of_isVector hx⟩
  have hd := area_ne_zero_vec hA
  have hn := sumSq_ne_zero_of_area hd
  simp only [invPeel, peelFirst, peelLast, frameMap]
  rw [magnitudeSquared_reject_vec hn, reject_vec hn, magnitudeSquared_vec]
  generalize hdd : p * t - q * r = d at hd ⊢
  generalize hnn : p ^ 2 + q ^ 2 = n at hn ⊢
  ext <;> simp only [add, sub, smul, scalarProduct, mul_table, vec, e_1, e_2] <;> field_simp <;>
    (subst hdd; subst hnn; ring)

-- twin: GacalcProofs.G2.frameMap_invPeel
theorem frameMap_invPeel {a1 a2 y : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hy : IsVector y) (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    frameMap a1 a2 (invPeel a1 a2 y) = y := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  obtain ⟨y1, y2, rfl⟩ : ∃ y1 y2, y = vec y1 y2 := ⟨_, _, eq_vec_of_isVector hy⟩
  have hd := area_ne_zero_vec hA
  have hn := sumSq_ne_zero_of_area hd
  simp only [invPeel, peelFirst, peelLast, frameMap]
  rw [magnitudeSquared_reject_vec hn, reject_vec hn, magnitudeSquared_vec]
  generalize hdd : p * t - q * r = d at hd ⊢
  generalize hnn : p ^ 2 + q ^ 2 = n at hn ⊢
  ext <;> simp only [add, sub, smul, scalarProduct, mul_table, vec, e_1, e_2] <;> field_simp <;>
    (subst hdd; subst hnn; ring)

-- twin: GacalcProofs.G2.invReciprocal_eq_invPeel
/-- **The two inverses agree** on every vector: both recover the unique coordinates. A corollary of
    the round trips: `g_reciprocal y = g_reciprocal (f (g_peel y)) = g_peel y`. -/
theorem invReciprocal_eq_invPeel {a1 a2 y : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hy : IsVector y) (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    invReciprocal a1 a2 y = invPeel a1 a2 y := by
  have hpeel : IsVector (invPeel a1 a2 y) := by
    simp only [invPeel]
    exact ⟨by simp [add, smul, e_1, e_2], by simp [add, smul, e_1, e_2]⟩
  calc invReciprocal a1 a2 y
      = invReciprocal a1 a2 (frameMap a1 a2 (invPeel a1 a2 y)) := by
        rw [frameMap_invPeel ha1 ha2 hy hA]
    _ = invPeel a1 a2 y := invReciprocal_frameMap ha1 ha2 hpeel hA

/-! ### `Frame`'s orthogonal set: the triangular table, the rebuild, the area

    `Frame.orthogonal_vectors()` (`make_orthogonal_frame`) builds `w₁ = a₁`, `w₂ = reject a₁ a₂`.
    They are perpendicular (`dot_reject_self`). -/

-- twin: GacalcProofs.G2.frame_coefficients_triangular
/-- **The coefficient table is triangular with a unit diagonal** (`Frame.coefficients()`): the
    entry `(w₂·a₁)/|w₂|²` is zero, and the diagonal ones are `1`, because `w_i·a_i = |w_i|²`. -/
theorem frame_coefficients_triangular {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    dot (reject a1 a2) a1 = zero ∧ (dot a1 a1).s = magnitudeSquared a1 ∧
      (dot (reject a1 a2) a2).s = magnitudeSquared (reject a1 a2) :=
  ⟨dot_reject_self ha1 ha2 hA, dot_self_vec_eq_magnitudeSquared ha1, dot_reject_second ha1 ha2 hA⟩

-- twin: GacalcProofs.G2.rebuild_second
/-- **The coefficients rebuild `a₂`** (what `iter(frame)` computes):
    `a₂ = ((w₁·a₂)/|w₁|²)*w₁ + ((w₂·a₂)/|w₂|²)*w₂`, with `w₁ = a₁`. -/
theorem rebuild_second {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (hA : magnitudeSquared (wedge a1 a2) ≠ 0) :
    a2 = add (smul ((dot a1 a2).s / magnitudeSquared a1) a1)
      (smul ((dot (reject a1 a2) a2).s / magnitudeSquared (reject a1 a2)) (reject a1 a2)) := by
  rw [dot_s_vec ha1 ha2, dot_s_vec (isVector_reject_of_frame ha1 ha2 hA) ha2]
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  have hd := area_ne_zero_vec hA
  have hn := sumSq_ne_zero_of_area hd
  have hw2 : magnitudeSquared (reject (vec p q) (vec r t)) ≠ 0 := by
    rw [magnitudeSquared_reject_vec hn]; exact div_ne_zero (pow_ne_zero 2 hd) hn
  rw [← dot_s_vec (isVector_reject_of_frame ha1 ha2 hA) ha2, dot_reject_second ha1 ha2 hA, div_self hw2, reject_vec hn, magnitudeSquared_vec, scalarProduct_vec]
  ext <;> simp only [add, smul, vec] <;> field_simp <;> ring

-- twin: GacalcProofs.G2.magnitudeSquared_reject_mul
/-- **The second squared length is a ratio of areas:** `|w₂|²*|a₁|² = |a₁ ∧ a₂|²`, so
    `|w₁|²*|w₂|² = |a₁ ∧ a₂|²`. -/
theorem magnitudeSquared_reject_mul {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha1n : magnitudeSquared a1 ≠ 0) : magnitudeSquared (reject a1 a2) * magnitudeSquared a1 = magnitudeSquared (wedge a1 a2) := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  have hn : p ^ 2 + q ^ 2 ≠ 0 := by rwa [magnitudeSquared_vec] at ha1n
  rw [magnitudeSquared_reject_vec hn, magnitudeSquared_vec, magnitudeSquared_wedge_vec]
  field_simp

/-! ### The Hestenes closed form (`make_orthogonal_frame_hestenes`, H&S p. 27 eqs 3.1–3.2)

    `c₂ = ã₁*(a₁ ∧ a₂)` equals `|a₁|²*w₂`; with `inverse` in place of the reverse
    (`make_orthogonal_frame_hestenes_inverse`) it equals `w₂` exactly. -/

-- twin: GacalcProofs.G2.hestenes_second
/-- **`c₂ = ã₁*(a₁ ∧ a₂) = |a₁|²*w₂`.** -/
theorem hestenes_second {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha1n : magnitudeSquared a1 ≠ 0) :
    mul (reverse a1) (wedge a1 a2) = smul (magnitudeSquared a1) (reject a1 a2) := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  have hn : p ^ 2 + q ^ 2 ≠ 0 := by rwa [magnitudeSquared_vec] at ha1n
  rw [reject_vec hn, magnitudeSquared_vec]
  ext <;> simp only [mul_table, reverse_table, wedge_table, smul, vec] <;> field_simp <;> ring

-- twin: GacalcProofs.G2.hestenes_inverse_second
/-- **`a₁⁻¹*(a₁ ∧ a₂) = w₂`**, exactly. -/
theorem hestenes_inverse_second {a1 a2 : G2} (ha1 : IsVector a1) (ha2 : IsVector a2)
    (ha1n : magnitudeSquared a1 ≠ 0) : mul (inverse a1) (wedge a1 a2) = reject a1 a2 := by
  obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩
  obtain ⟨r, t, rfl⟩ : ∃ r t, a2 = vec r t := ⟨_, _, eq_vec_of_isVector ha2⟩
  have hn : p ^ 2 + q ^ 2 ≠ 0 := by rwa [magnitudeSquared_vec] at ha1n
  rw [reject_vec hn, inverse, magnitudeSquared_vec]
  ext <;> simp only [mul_table, reverse_table, wedge_table, smul, vec] <;> field_simp <;> ring

end GacalcProofs.G2
