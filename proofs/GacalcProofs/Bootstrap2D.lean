import GacalcProofs.Projection2D
import GacalcProofs.NaturalBasis2D
import GacalcProofs.ProjectionRotation2D

/-! # The 2D bootstrap: the two steps that redefine projection and rotation through the product

    The book's Part III, "The 2D Bootstrap" (`book/docs/bootstrap-*.rst`), runs the whole arc in 𝒢₂:
    the precalculus rotation → projection from rotation → rotation from projection → the geometric
    product → projection through the product → rotation through the product. Most steps already have
    their theorems elsewhere (cited on each page). This file holds the ones that were missing:

    * `proj_eq_scalarProduct_mul_inverse` — projection through the product: `proj_a b = (b·a)*a⁻¹`, the scalar
      `b·a` (the scalar part of `b*a`) times the inverse of `a`.
    * `mul_proj_eq_scalarProduct`, `mul_reject_eq_wedge` — `a*proj_a b = a·b` and `a*rej_a b = a∧b`, with the
      mirrors `mul_proj_symm` (`b*proj_b a = a*proj_a b`) and `mul_reject_antisymm`
      (`b*rej_b a = −(a*rej_a b)`), and the split `mul_eq_mul_proj_add_mul_reject`.
    * Step 3's rotation from `a` to `b` of every `v`. The book defines it as Step 1's blend with the
      cosine and sine of the angle from `a` to `b`, read off `b`'s projection and rejection on `a`:
      the `rotPlane` of `rotPlane_fromTo_eq_vec_mul`, which shows it is `v*(â*b̂)`.
      `rotPlane_fromTo_eq_rotateFromToProj` identifies it with `rotateFromToProj`, the same map
      written through `v`'s coordinates with `a` rotated onto `e₁` rebuilt along and across `b`.
      `rotateFromToProj` carries the properties:
      * `rotateFromToProj_eq_unalign_align` (it is `(R_b^{e₁})⁻¹ ∘ R_a^{e₁}`);
      * `rotateFromToProj_eq_vec_mul` (it is `v*(â*b̂)`);
      * `rotateFromToProj_preserves_scalarProduct` (it keeps lengths and angles);
      * `rotateFromToProj_smul_smul` (rescaling `a`, `b` by positive numbers changes nothing: only
        directions matter);
      * `rotateFromToProj_normalize` (it carries `â` to `b̂`).

    Objects in, coordinates only in the body. -/
namespace GacalcProofs.G2

/-- **Projection through the product.** For vectors `a` and `b`, the projection of
    `b` onto `a` is the scalar `b·a` times `a⁻¹`: `proj_a b = (b·a)*a⁻¹`. Here `b·a` is `scalarProduct b a`, the
    scalar part of the geometric product `b*a`: the definition of `proj` has the inner product
    `inner b a`, which for two vectors is that number (`inner_vec`). -/
theorem proj_eq_scalarProduct_mul_inverse {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    proj a b = mul (dot b a) (inverse a) := by
  rw [dot_vec hb ha]
  rw [proj, inner_vec hb ha]

-- twin: GacalcProofs.G2.mul_proj_eq_scalarProduct
/-- **The dot product is `a` times the projection of `b` onto `a`:** `a*proj_a b = a·b`. The
    projection lies along `a`, so its product with `a` has no area part and is the plain number
    `a·b`. A result about the product, stated for vectors (Step 4). -/
theorem mul_proj_eq_scalarProduct {a b : G2} (ha : IsVector a) (hb : IsVector b) (han : normSq a ≠ 0) :
    mul a (proj a b) = dot a b := by
  rw [dot_vec ha hb]
  -- the projection is a number times `a`, the number comes out, and `a a = |a|²` cancels `a·a`
  have hdaa : scalarProduct a a ≠ 0 := by rw [← dot_s_vec ha ha, scalarProduct_self_vec_eq_normSq ha]; exact han
  rw [proj_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha, GacalcProofs.G2.mul_smul, mul_vec_self ha, ← scalarProduct_self_vec_eq_normSq ha, dot_s_vec ha ha, scalarProduct_comm b a]
  ext <;> simp only [smul, scalar, MulZeroClass.mul_zero]
  field_simp

-- twin: GacalcProofs.G2.mul_reject_eq_wedge
/-- **The wedge is `a` times the rejection of `b` from `a`:** `a*rej_a b = a∧b`. The rejection lies
    across `a`, so its product with `a` is pure area. A result about the product, stated for vectors
    (Step 4). -/
theorem mul_reject_eq_wedge {a b : G2} (ha : IsVector a) (hb : IsVector b) (han : normSq a ≠ 0) :
    mul a (reject a b) = wedge a b := by
  -- the rejection is ⊥ `a`, so the product is pure wedge; and the wedge ignores the part along `a`
  have hdaa : scalarProduct a a ≠ 0 := by rw [← dot_s_vec ha ha, scalarProduct_self_vec_eq_normSq ha]; exact han
  have hperp : scalarProduct a (sub b (proj a b)) = 0 := by rw [scalarProduct_comm]; exact ((dot_eq_zero_iff (hb.sub (isVector_proj ha hb)) ha).mp (reject_perp_scalarProduct ha hb ((dot_ne_zero_iff ha ha).mpr hdaa)))
  rw [reject_vec_eq ha hb han, mul_eq_wedge_of_perp ha (hb.sub (isVector_proj ha hb)) ((dot_eq_zero_iff ha (hb.sub (isVector_proj ha hb))).mpr hperp), wedge_sub_right,
    proj_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha, wedge_smul_right, wedge_self_vec ha]
  ext <;> simp only [sub, smul] <;> ring

/-- **The mirror of the dot:** `b*proj_b a = a*proj_a b`, both `a·b`. Projecting the other way and
    multiplying by the other vector gives the same number. -/
theorem mul_proj_symm {a b : G2} (ha : IsVector a) (hb : IsVector b) (han : normSq a ≠ 0)
    (hbn : normSq b ≠ 0) :
    mul b (proj b a) = mul a (proj a b) := by
  rw [mul_proj_eq_scalarProduct hb ha hbn, dot_vec hb ha, mul_proj_eq_scalarProduct ha hb han, dot_vec ha hb, scalarProduct_comm]

/-- **The mirror of the wedge flips its sign:** `b*rej_b a = −(a*rej_a b)`, that is `b∧a = −(a∧b)`.
    Unlike the dot, the wedge is antisymmetric. -/
theorem mul_reject_antisymm {a b : G2} (ha : IsVector a) (hb : IsVector b) (han : normSq a ≠ 0)
    (hbn : normSq b ≠ 0) :
    mul b (reject b a) = neg (mul a (reject a b)) := by
  rw [mul_reject_eq_wedge hb ha hbn, mul_reject_eq_wedge ha hb han]
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  simp only [wedge_table, neg]
  ext <;> simp only [has, ha12, hbs, hb12] <;> ring

/-- **The product splits along and across `a`:** `a*b = a*proj_a b + a*rej_a b`, which is
    `a·b + a∧b` by `mul_proj_eq_scalarProduct` and `mul_reject_eq_wedge`. -/
theorem mul_eq_mul_proj_add_mul_reject {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (han : normSq a ≠ 0) :
    mul a b = add (mul a (proj a b)) (mul a (reject a b)) := by
  rw [mul_proj_eq_scalarProduct ha hb han, dot_vec ha hb, mul_reject_eq_wedge ha hb han, mul_eq_scalarProduct_add_wedge ha hb, dot_vec ha hb]

/-- **The rotation from projection is the one-sided product.** The elementary rotation whose cosine
    and sine are `(a·b)/(|a|*|b|)` and `(a∧b)/(|a|*|b|)` — the projection and rejection of `b` measured
    with `a` rotated onto `e₁`, divided by `|b|` (`bprime_coords`, `rotateFromTo_collapse`) — applied
    to a vector `v` equals `v*(â*b̂)`, the right product with the two unit vectors. -/
theorem rotPlane_fromTo_eq_vec_mul {a b v : G2} (ha : IsVector a) (hb : IsVector b)
    (hv : IsVector v) (hma : magnitude a ≠ 0) (hmb : magnitude b ≠ 0) :
    rotPlane ((dot a b).s / (magnitude a * magnitude b)) ((wedge a b).c12 / (magnitude a * magnitude b)) v
      = mul v (mul (normalizeVec a) (normalizeVec b)) := by
  rw [dot_s_vec ha hb]
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  obtain ⟨hvs, hv12⟩ := hv
  simp only [rotPlane, normalizeVec, smul, mul_table, scalarProduct, wedge_table, has, ha12, hbs, hb12, hvs, hv12]
  ext <;> simp only <;> field_simp <;> ring

/-! ### Step 3: the rotation from `a` to `b`, defined for every vector, from projection -/

/-- **Step 3's rotation from `a` to `b`**, for any `v`. Read `v`'s coordinates `(x, y)` with
    `a` rotated onto `e₁` (`alignNB a v`): `x` is the signed length of `v`'s projection on `a`, `y` of its
    rejection. Rebuild them along and across `b`: `x*b̂ + y*b̂⊥`, with `b̂⊥ = rot90 b̂` the quarter turn
    of the unit vector along `b`. Only the directions `â`, `b̂` enter. -/
noncomputable def rotateFromToProj (a b v : G2) : G2 :=
  add (smul (alignNB a v).c1 (normalizeVec b)) (smul (alignNB a v).c2 (rot90 (normalizeVec b)))

/-- The rotation from `a` to `b` sends every multivector to a vector, when `b` is one: its value
    is a number times `b`'s unit vector plus a number times that vector's quarter turn. -/
theorem isVector_rotateFromToProj (a : G2) {b : G2} (hb : IsVector b) (v : G2) :
    IsVector (rotateFromToProj a b v) :=
  ((hb.smul _).smul _).add ((isVector_vec _ _).smul _)

/-- **It is the composition of Step 2's two rotations:** `(R_b^{e₁})⁻¹ ∘ R_a^{e₁}`, turning `a`'s
    frame onto the x-axis and then the x-axis onto `b`'s frame. -/
theorem rotateFromToProj_eq_unalign_align {a b v : G2} (hb : IsVector b) (hv : IsVector v) :
    rotateFromToProj a b v = unalignNB b (alignNB a v) := by
  obtain ⟨hbs, hb12⟩ := hb
  obtain ⟨hvs, hv12⟩ := hv
  simp only [rotateFromToProj, unalignNB, alignNB, rotPlane, normalizeVec, smul, add, rot90, vec,
    hbs, hb12, hvs, hv12]
  ext <;> simp only <;> ring

/-- **It is the one-sided product:** `rotateFromToProj a b v = v*(â*b̂)`. -/
theorem rotateFromToProj_eq_vec_mul {a b v : G2} (ha : IsVector a) (hb : IsVector b)
    (hv : IsVector v) :
    rotateFromToProj a b v = mul v (mul (normalizeVec a) (normalizeVec b)) := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  obtain ⟨hvs, hv12⟩ := hv
  simp only [rotateFromToProj, alignNB, rotPlane, normalizeVec, smul, add, rot90, vec, mul_table,
    has, ha12, hbs, hb12, hvs, hv12]
  ext <;> simp only <;> ring

/-- `(b₁/|b|, b₂/|b|)` is a unit pair: the cosine and sine `unalignNB b` turns by. -/
theorem cs_unit_unalign {b : G2} (hbv : IsVector b) (hb : magnitude b ≠ 0) :
    (b.c1 / magnitude b) ^ 2 + (b.c2 / magnitude b) ^ 2 = 1 := by
  rw [div_pow, div_pow, ← add_div, ← magnitude_sq_of_isVector hbv]
  exact div_self (pow_ne_zero 2 hb)

/-- **It is a rotation: it keeps every dot product**, so every length and every angle:
    `R u · R w = u · w`. -/
theorem rotateFromToProj_preserves_scalarProduct {a b u w : G2} (ha : IsVector a) (hb : IsVector b)
    (hu : IsVector u) (hw : IsVector w) (hma : magnitude a ≠ 0) (hmb : magnitude b ≠ 0) :
    (dot (rotateFromToProj a b u) (rotateFromToProj a b w)).s = (dot u w).s := by
  rw [dot_s_vec (isVector_rotateFromToProj a hb u) (isVector_rotateFromToProj a hb w), dot_s_vec hu hw]
  rw [rotateFromToProj_eq_unalign_align hb hu, rotateFromToProj_eq_unalign_align hb hw]
  simp only [unalignNB, alignNB]
  rw [rotPlane_preserves_scalarProduct _ _ (cs_unit_unalign hb hmb),
    rotPlane_preserves_scalarProduct _ _ (cs_unit ha hma)]

/-- A scalar multiple of a vector is a vector. -/
theorem isVector_smul_of_isVector (k : ℝ) {a : G2} (ha : IsVector a) : IsVector (smul k a) :=
  ⟨by simp [smul, ha.1], by simp [smul, ha.2]⟩

/-- `|k*a| = k*|a|` for `k ≥ 0`. -/
theorem magnitude_smul_of_nonneg {k : ℝ} (hk : 0 ≤ k) (a : G2) :
    magnitude (smul k a) = k * magnitude a := by
  unfold magnitude
  rw [normSq_smul, Real.sqrt_mul (sq_nonneg k), Real.sqrt_sq hk]

/-- Rescaling by a positive number does not change the direction: `normalizeVec (k*a) = â`. -/
theorem normalizeVec_smul_of_pos {k : ℝ} (hk : 0 < k) {a : G2} (hma : magnitude a ≠ 0) :
    normalizeVec (smul k a) = normalizeVec a := by
  have hk' : k ≠ 0 := hk.ne'
  unfold normalizeVec
  rw [magnitude_smul_of_nonneg hk.le]
  simp only [smul]
  ext <;> simp only <;> field_simp

/-- **Only directions matter:** rescaling `a` and `b` by positive numbers gives the same rotation. -/
theorem rotateFromToProj_smul_smul {a b v : G2} {k m : ℝ} (hk : 0 < k) (hm : 0 < m)
    (ha : IsVector a) (hb : IsVector b) (hv : IsVector v)
    (hma : magnitude a ≠ 0) (hmb : magnitude b ≠ 0) :
    rotateFromToProj (smul k a) (smul m b) v = rotateFromToProj a b v := by
  rw [rotateFromToProj_eq_vec_mul (isVector_smul_of_isVector k ha) (isVector_smul_of_isVector m hb) hv,
    rotateFromToProj_eq_vec_mul ha hb hv, normalizeVec_smul_of_pos hk hma,
    normalizeVec_smul_of_pos hm hmb]

/-- **It carries `â` to `b̂`:** `a`'s direction lands on `b`'s. -/
theorem rotateFromToProj_normalize {a b : G2} (ha : IsVector a) (hma : magnitude a ≠ 0) :
    rotateFromToProj a b (normalizeVec a) = normalizeVec b := by
  have hx : (alignNB a (normalizeVec a)).c1 = 1 := by
    have e : (alignNB a (normalizeVec a)).c1 = (a.c1 ^ 2 + a.c2 ^ 2) / magnitude a ^ 2 := by
      simp only [alignNB, rotPlane, normalizeVec, smul]
      ring
    rw [e, ← magnitude_sq_of_isVector ha]
    exact div_self (pow_ne_zero 2 hma)
  have hy : (alignNB a (normalizeVec a)).c2 = 0 := by
    simp only [alignNB, rotPlane, normalizeVec, smul]
    ring
  simp only [rotateFromToProj, hx, hy]
  simp only [normalizeVec, smul, add, rot90, vec]
  ext <;> simp only <;> ring

/-- **The book's definition and `rotateFromToProj` are the same map.** Step 1's blend with the
    cosine and sine of the angle from `a` to `b` (read off `b`'s projection and rejection on `a`)
    equals `v`'s coordinates with `a` rotated onto `e₁` rebuilt along and across `b`: both are
    `v*(â*b̂)`. -/
theorem rotPlane_fromTo_eq_rotateFromToProj {a b v : G2} (ha : IsVector a) (hb : IsVector b)
    (hv : IsVector v) (hma : magnitude a ≠ 0) (hmb : magnitude b ≠ 0) :
    rotPlane ((dot a b).s / (magnitude a * magnitude b)) ((wedge a b).c12 / (magnitude a * magnitude b)) v
      = rotateFromToProj a b v := by
  rw [dot_s_vec ha hb]
  rw [← dot_s_vec ha hb, rotPlane_fromTo_eq_vec_mul ha hb hv hma hmb, rotateFromToProj_eq_vec_mul ha hb hv]

end GacalcProofs.G2
