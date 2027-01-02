import GacalcProofs.Bootstrap2D
import GacalcProofs.ProjectionRotation3D

/-! # Products of orthogonal vectors in the plane and in space: what projection and rejection do

    The argument of `GnOrthogonalProducts.lean` written out for a line and for a plane, in 𝒢₂ and 𝒢₃.
    Two orthogonal vectors anticommute, so two adjacent ones in a product may be exchanged for a minus
    sign. Let `B` be one vector `b`, or a product `b₁*b₂` of two orthogonal ones.

    * **The part inside** the line or plane: in its product with `B` a vector meets its equal, and
      `b*b = |b|²` is a number. The product goes down a grade, so it is all dot product.
    * **The part perpendicular:** nothing meets its equal. The product goes up a grade, so it is all
      wedge.
    * **Back again:** multiplying by `B⁻¹` cancels `B`.

    So for `a = p + r`, with `p` inside and `r` perpendicular, `project B a = p` and `reject B a = r`. -/
namespace GacalcProofs

namespace G2

/-! ## The swap -/

-- twin: GacalcProofs.G2.swap_adjacent
-- chain
/-- **Two adjacent orthogonal vectors in a product may be exchanged for a minus sign** (𝒢₂). -/
theorem swap_adjacent (x y : G2) {u v : G2} (hu : IsVector u) (hv : IsVector v)
    (h : dot u v = zero) : mul (mul x (mul u v)) y = neg (mul (mul x (mul v u)) y) := by
  calc mul (mul x (mul u v)) y
    -- orthogonal vectors anticommute
    _ = mul (mul x (neg (mul v u))) y := by rw [vec_anticomm_perp hu hv h]
    -- the minus sign moves out of the product with `x`
    _ = mul (neg (mul x (mul v u))) y := by rw [mul_neg]
    -- and out of the product with `y`
    _ = neg (mul (mul x (mul v u)) y) := neg_mul _ _

/-! ## Back again: multiplying by `B` and then by `B⁻¹` -/

/-- The dot product distributes over a sum on its left. -/
theorem dot_add_left (a b B : G2) : dot (add a b) B = add (dot a B) (dot b B) := by
  simp only [dot, inner_table, add]; ext <;> ring

-- chain
/-- **The projection of a sum of two parts is the part inside** (𝒢₂), when the product of `p` with `B`
    is all dot product and `r` has no dot product with `B`. -/
theorem project_add_of_parts {p r B : G2} (hp : IsVector p) (hr : IsVector r)
    (hB : mul B (inverse B) = one) (hpB : mul p B = dot p B) (hrB : dot r B = zero) :
    project B (add p r) = p := by
  calc project B (add p r)
    -- the projection of a vector
    _ = mul (dot (add p r) B) (inverse B) := project_of_isVector (hp.add hr) B
    -- the dot product distributes
    _ = mul (add (dot p B) (dot r B)) (inverse B) := by rw [dot_add_left]
    -- `r` has no dot product with `B`
    _ = mul (add (dot p B) zero) (inverse B) := by rw [hrB]
    -- adding 0 changes nothing
    _ = mul (dot p B) (inverse B) := by rw [add_zero]
    -- the product of `p` with `B` is all dot product
    _ = mul (mul p B) (inverse B) := by rw [hpB]
    -- the product is associative
    _ = mul p (mul B (inverse B)) := mul_assoc _ _ _
    -- `B` times its inverse is 1
    _ = mul p one := by rw [hB]
    -- a multivector times 1 is itself
    _ = p := mul_one p

-- chain
/-- **The rejection of a sum of two parts is the perpendicular part** (𝒢₂), when `p` has no wedge with
    `B` and the product of `r` with `B` is all wedge. -/
theorem reject_add_of_parts {p r B : G2} (hB : mul B (inverse B) = one)
    (hpB : wedge p B = zero) (hrB : mul r B = wedge r B) : reject B (add p r) = r := by
  calc reject B (add p r)
    -- the definition
    _ = mul (wedge (add p r) B) (inverse B) := rfl
    -- the wedge distributes
    _ = mul (add (wedge p B) (wedge r B)) (inverse B) := by rw [wedge_add_left]
    -- `p` has no wedge with `B`
    _ = mul (add zero (wedge r B)) (inverse B) := by rw [hpB]
    -- adding 0 changes nothing
    _ = mul (wedge r B) (inverse B) := by rw [zero_add]
    -- the product of `r` with `B` is all wedge
    _ = mul (mul r B) (inverse B) := by rw [hrB]
    -- the product is associative
    _ = mul r (mul B (inverse B)) := mul_assoc _ _ _
    -- `B` times its inverse is 1
    _ = mul r one := by rw [hB]
    -- a multivector times 1 is itself
    _ = r := mul_one r

/-! ## A line: `B` is one vector `b` -/

/-- A vector along `b` has no wedge with `b` (𝒢₂). -/
theorem wedge_smul_self (c : ℝ) {b : G2} (hb : IsVector b) : wedge (smul c b) b = zero := by
  rw [wedge_smul_left, show wedge b b = zero from wedge_self_vec hb]
  simp only [smul, zero]; ext <;> ring

/-- **Along `b` the product goes down a grade,** to a number: `(c*b)*b = (c*b)·b` (𝒢₂). -/
theorem smul_mul_self_eq_dot (c : ℝ) {b : G2} (hb : IsVector b) :
    mul (smul c b) b = dot (smul c b) b := by
  rw [mul_eq_dot_add_wedge (hb.smul c) hb, wedge_smul_self c hb, add_zero]

-- twin: GacalcProofs.G2.project_line_add
/-- **Projection on a line** (𝒢₂): for `r` perpendicular to `b`, the projection of `c*b + r` on `b` is
    `c*b`. -/
theorem project_line_add (c : ℝ) {b r : G2} (hb : IsVector b) (hr : IsVector r)
    (hbn : magnitudeSquared b ≠ 0) (h : dot r b = zero) :
    project b (add (smul c b) r) = smul c b :=
  project_add_of_parts (hb.smul c) hr (mul_vec_inverse_self hb hbn) (smul_mul_self_eq_dot c hb) h

-- twin: GacalcProofs.G2.reject_line_add
/-- **Rejection from a line** (𝒢₂): for `r` perpendicular to `b`, the rejection of `c*b + r` from `b` is
    `r`. -/
theorem reject_line_add (c : ℝ) {b r : G2} (hb : IsVector b) (hr : IsVector r)
    (hbn : magnitudeSquared b ≠ 0) (h : dot r b = zero) :
    reject b (add (smul c b) r) = r :=
  reject_add_of_parts (mul_vec_inverse_self hb hbn) (wedge_smul_self c hb) (mul_eq_wedge_of_perp hr hb h)

/-! ## A plane: `B` is a product `b₁*b₂` of two orthogonal vectors -/

/-- A multivector times a number, on the right (𝒢₂). -/
theorem mul_scalar (k : ℝ) (a : G2) : mul a (scalar k) = smul k a := by
  simp only [mul_table, scalar, smul]; ext <;> ring

-- chain
/-- **The first factor cancels:** `b₁*(b₁*b₂) = |b₁|²*b₂` (𝒢₂). -/
theorem left_mul_mul (b1 b2 : G2) (h1 : IsVector b1) :
    mul b1 (mul b1 b2) = smul (magnitudeSquared b1) b2 := by
  calc mul b1 (mul b1 b2)
    -- the product is associative
    _ = mul (mul b1 b1) b2 := (mul_assoc _ _ _).symm
    -- the square of a vector is its squared length
    _ = mul (scalar (magnitudeSquared b1)) b2 := by rw [mul_vec_self h1]
    -- a number times a multivector
    _ = smul (magnitudeSquared b1) b2 := scalar_mul _ _

-- chain
/-- **The second factor cancels after one swap:** `b₂*(b₁*b₂) = −|b₂|²*b₁` (𝒢₂). -/
theorem right_mul_mul {b1 b2 : G2} (h1 : IsVector b1) (h2 : IsVector b2) (h : dot b2 b1 = zero) :
    mul b2 (mul b1 b2) = neg (smul (magnitudeSquared b2) b1) := by
  calc mul b2 (mul b1 b2)
    -- the product is associative
    _ = mul (mul b2 b1) b2 := (mul_assoc _ _ _).symm
    -- swap `b₂` and `b₁`
    _ = mul (neg (mul b1 b2)) b2 := by rw [vec_anticomm_perp h2 h1 h]
    -- the minus sign moves to the front
    _ = neg (mul (mul b1 b2) b2) := neg_mul _ _
    -- the product is associative
    _ = neg (mul b1 (mul b2 b2)) := by rw [mul_assoc]
    -- the square of a vector is its squared length
    _ = neg (mul b1 (scalar (magnitudeSquared b2))) := by rw [mul_vec_self h2]
    -- a multivector times a number
    _ = neg (smul (magnitudeSquared b2) b1) := by rw [mul_scalar]

/-- In the plane every vector's product with a bivector is all dot product: it goes down a grade. -/
theorem mul_bivector_eq_dot {a B : G2} (ha : IsVector a) (hB : IsBivector B) :
    mul a B = dot a B ∧ wedge a B = zero := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hBs, hB1, hB2⟩ := hB
  constructor
  · simp only [dot, inner_table, mul_table, has, ha12, hBs, hB1, hB2]; ext <;> ring
  · simp only [wedge_table, zero, has, hBs, hB1, hB2]; ext <;> ring

/-- A nonzero bivector of the plane times its inverse is 1. -/
theorem mul_bivector_inverse_self {B : G2} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0) :
    mul B (inverse B) = one :=
  mul_inverse_self_of_isEvenVersor ⟨hB.2.1, hB.2.2⟩ hBn

-- twin: GacalcProofs.G2.project_bivector_eq_self
/-- **In the plane every vector is its own projection on the plane.** `B` may be a product of two
    orthogonal vectors or a wedge `a∧b` of any two: each is a bivector. -/
theorem project_bivector_eq_self {a B : G2} (ha : IsVector a) (hB : IsBivector B)
    (hBn : magnitudeSquared B ≠ 0) : project B a = a := by
  have h := project_add_of_parts (r := zero) ha ⟨rfl, rfl⟩ (mul_bivector_inverse_self hB hBn)
    (mul_bivector_eq_dot ha hB).1 (by simp only [dot, inner_table, zero]; ext <;> ring)
  rwa [add_zero] at h

-- twin: GacalcProofs.G2.reject_bivector_eq_zero
/-- **… and nothing is left over:** the rejection from the plane is 0. -/
theorem reject_bivector_eq_zero {a B : G2} (ha : IsVector a) (hB : IsBivector B) :
    reject B a = zero := by
  rw [reject, (mul_bivector_eq_dot ha hB).2, zero_mul]

/-- A product of two orthogonal vectors of the plane is a bivector, so the two theorems above hold
    for it. -/
theorem isBivector_mul_of_perp {b1 b2 : G2} (h1 : IsVector b1) (h2 : IsVector b2)
    (h : dot b1 b2 = zero) : IsBivector (mul b1 b2) := by
  rw [mul_eq_wedge_of_perp h1 h2 h]
  exact ⟨by simp only [wedge_table, h1.1]; ring, by simp only [wedge_table, h1.1, h2.1]; ring,
    by simp only [wedge_table, h1.1, h2.1]; ring⟩

end G2

namespace G3

/-! ## The swap -/

-- twin: GacalcProofs.G3.swap_adjacent
-- chain
/-- **Two adjacent orthogonal vectors in a product may be exchanged for a minus sign** (𝒢₃). -/
theorem swap_adjacent (x y : G3) {u v : G3} (hu : IsVector u) (hv : IsVector v)
    (h : dot u v = zero) : mul (mul x (mul u v)) y = neg (mul (mul x (mul v u)) y) := by
  calc mul (mul x (mul u v)) y
    -- orthogonal vectors anticommute
    _ = mul (mul x (neg (mul v u))) y := by rw [vec_anticomm_perp hu hv h]
    -- the minus sign moves out of the product with `x`
    _ = mul (neg (mul x (mul v u))) y := by rw [mul_neg]
    -- and out of the product with `y`
    _ = neg (mul (mul x (mul v u)) y) := neg_mul _ _

/-! ## Back again: multiplying by `B` and then by `B⁻¹` -/

/-- The dot product distributes over a sum on its left. -/
theorem dot_add_left (a b B : G3) : dot (add a b) B = add (dot a B) (dot b B) := by
  simp only [dot, inner_table, add]; ext <;> ring

-- chain
/-- **The projection of a sum of two parts is the part inside** (𝒢₃), when the product of `p` with `B`
    is all dot product and `r` has no dot product with `B`. -/
theorem project_add_of_parts {p r B : G3} (hp : IsVector p) (hr : IsVector r)
    (hB : mul B (inverse B) = one) (hpB : mul p B = dot p B) (hrB : dot r B = zero) :
    project B (add p r) = p := by
  calc project B (add p r)
    -- the projection of a vector
    _ = mul (dot (add p r) B) (inverse B) := project_of_isVector (hp.add hr) B
    -- the dot product distributes
    _ = mul (add (dot p B) (dot r B)) (inverse B) := by rw [dot_add_left]
    -- `r` has no dot product with `B`
    _ = mul (add (dot p B) zero) (inverse B) := by rw [hrB]
    -- adding 0 changes nothing
    _ = mul (dot p B) (inverse B) := by rw [add_zero]
    -- the product of `p` with `B` is all dot product
    _ = mul (mul p B) (inverse B) := by rw [hpB]
    -- the product is associative
    _ = mul p (mul B (inverse B)) := mul_assoc _ _ _
    -- `B` times its inverse is 1
    _ = mul p one := by rw [hB]
    -- a multivector times 1 is itself
    _ = p := mul_one p

-- chain
/-- **The rejection of a sum of two parts is the perpendicular part** (𝒢₃), when `p` has no wedge with
    `B` and the product of `r` with `B` is all wedge. -/
theorem reject_add_of_parts {p r B : G3} (hB : mul B (inverse B) = one)
    (hpB : wedge p B = zero) (hrB : mul r B = wedge r B) : reject B (add p r) = r := by
  calc reject B (add p r)
    -- the definition
    _ = mul (wedge (add p r) B) (inverse B) := rfl
    -- the wedge distributes
    _ = mul (add (wedge p B) (wedge r B)) (inverse B) := by rw [wedge_add_left]
    -- `p` has no wedge with `B`
    _ = mul (add zero (wedge r B)) (inverse B) := by rw [hpB]
    -- adding 0 changes nothing
    _ = mul (wedge r B) (inverse B) := by rw [zero_add]
    -- the product of `r` with `B` is all wedge
    _ = mul (mul r B) (inverse B) := by rw [hrB]
    -- the product is associative
    _ = mul r (mul B (inverse B)) := mul_assoc _ _ _
    -- `B` times its inverse is 1
    _ = mul r one := by rw [hB]
    -- a multivector times 1 is itself
    _ = r := mul_one r

/-! ## A line: `B` is one vector `b` -/

/-- A vector along `b` has no wedge with `b` (𝒢₃). -/
theorem wedge_smul_self (c : ℝ) {b : G3} (hb : IsVector b) : wedge (smul c b) b = zero := by
  rw [wedge_smul_left, show wedge b b = zero from wedge_self_vec hb]
  simp only [smul, zero]; ext <;> ring

/-- **Along `b` the product goes down a grade,** to a number: `(c*b)*b = (c*b)·b` (𝒢₃). -/
theorem smul_mul_self_eq_dot (c : ℝ) {b : G3} (hb : IsVector b) :
    mul (smul c b) b = dot (smul c b) b := by
  rw [mul_eq_dot_add_wedge (hb.smul c) hb, wedge_smul_self c hb, add_zero]

-- twin: GacalcProofs.G3.project_line_add
/-- **Projection on a line** (𝒢₃): for `r` perpendicular to `b`, the projection of `c*b + r` on `b` is
    `c*b`. -/
theorem project_line_add (c : ℝ) {b r : G3} (hb : IsVector b) (hr : IsVector r)
    (hbn : magnitudeSquared b ≠ 0) (h : dot r b = zero) :
    project b (add (smul c b) r) = smul c b :=
  project_add_of_parts (hb.smul c) hr (mul_vec_inverse_self hb hbn) (smul_mul_self_eq_dot c hb) h

-- twin: GacalcProofs.G3.reject_line_add
/-- **Rejection from a line** (𝒢₃): for `r` perpendicular to `b`, the rejection of `c*b + r` from `b` is
    `r`. -/
theorem reject_line_add (c : ℝ) {b r : G3} (hb : IsVector b) (hr : IsVector r)
    (hbn : magnitudeSquared b ≠ 0) (h : dot r b = zero) :
    reject b (add (smul c b) r) = r :=
  reject_add_of_parts (mul_vec_inverse_self hb hbn) (wedge_smul_self c hb) (mul_eq_wedge_of_perp hr hb h)

/-! ## A plane: `B` is a product `b₁*b₂` of two orthogonal vectors -/

/-- A multivector times a number, on the right (𝒢₃). -/
theorem mul_scalar (k : ℝ) (a : G3) : mul a (scalar k) = smul k a := by
  simp only [mul_table, scalar, zero, smul]; ext <;> ring

-- chain
/-- **The first factor cancels:** `b₁*(b₁*b₂) = |b₁|²*b₂` (𝒢₃). -/
theorem left_mul_mul (b1 b2 : G3) (h1 : IsVector b1) :
    mul b1 (mul b1 b2) = smul (magnitudeSquared b1) b2 := by
  calc mul b1 (mul b1 b2)
    -- the product is associative
    _ = mul (mul b1 b1) b2 := (mul_assoc _ _ _).symm
    -- the square of a vector is its squared length
    _ = mul (scalar (magnitudeSquared b1)) b2 := by rw [mul_vec_self h1]
    -- a number times a multivector
    _ = smul (magnitudeSquared b1) b2 := scalar_mul _ _

-- chain
/-- **The second factor cancels after one swap:** `b₂*(b₁*b₂) = −|b₂|²*b₁` (𝒢₃). -/
theorem right_mul_mul {b1 b2 : G3} (h1 : IsVector b1) (h2 : IsVector b2) (h : dot b2 b1 = zero) :
    mul b2 (mul b1 b2) = neg (smul (magnitudeSquared b2) b1) := by
  calc mul b2 (mul b1 b2)
    -- the product is associative
    _ = mul (mul b2 b1) b2 := (mul_assoc _ _ _).symm
    -- swap `b₂` and `b₁`
    _ = mul (neg (mul b1 b2)) b2 := by rw [vec_anticomm_perp h2 h1 h]
    -- the minus sign moves to the front
    _ = neg (mul (mul b1 b2) b2) := neg_mul _ _
    -- the product is associative
    _ = neg (mul b1 (mul b2 b2)) := by rw [mul_assoc]
    -- the square of a vector is its squared length
    _ = neg (mul b1 (scalar (magnitudeSquared b2))) := by rw [mul_vec_self h2]
    -- a multivector times a number
    _ = neg (smul (magnitudeSquared b2) b1) := by rw [mul_scalar]

/-- A product of two orthogonal vectors is a bivector. -/
theorem isBivector_mul_of_perp {b1 b2 : G3} (h1 : IsVector b1) (h2 : IsVector b2)
    (h : dot b1 b2 = zero) : IsBivector (mul b1 b2) := by
  rw [mul_eq_wedge_of_perp h1 h2 h]; exact isBivector_wedge h1 h2

/-- The squared length of a product of two vectors is the product of the squared lengths. -/
theorem magnitudeSquared_mul_of_vectors {b1 b2 : G3} (h1 : IsVector b1) (h2 : IsVector b2) :
    magnitudeSquared (mul b1 b2) = magnitudeSquared b1 * magnitudeSquared b2 := by
  rw [eq_vec_of_isVector h1, eq_vec_of_isVector h2]
  simp only [magnitudeSquared, mul_table, reverse_table, vec]; ring

/-- When the product of a vector and a bivector is a vector, it is all dot product: the wedge would be
    a trivector. -/
theorem mul_eq_dot_of_isVector_mul {a B : G3} (ha : IsVector a) (hB : IsBivector B)
    (h : IsVector (mul a B)) : mul a B = dot a B ∧ wedge a B = zero := by
  have hw : wedge a B = zero := by
    have h123 : (mul a B).c123 = 0 := h.2.2.2.2
    obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
    obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
    simp only [mul_table, has, ha12, ha13, ha23, ha123, hBs, hB1, hB2, hB3, hB123] at h123
    ext <;> simp only [wedge_table, zero, has, ha12, ha13, ha23, ha123, hBs, hB1, hB2, hB3, hB123] <;>
      linarith
  exact ⟨by rw [mul_biv_eq_inner_add_wedge ha hB, hw, add_zero]; rfl, hw⟩

/-- **In the plane of `b₁` and `b₂` the product goes down a grade,** to a vector of that plane:
    `(c₁*b₁ + c₂*b₂)*(b₁*b₂) = c₁*|b₁|²*b₂ − c₂*|b₂|²*b₁`. -/
theorem comb_mul_mul (c1 c2 : ℝ) {b1 b2 : G3} (h1 : IsVector b1) (h2 : IsVector b2)
    (h : dot b2 b1 = zero) :
    mul (add (smul c1 b1) (smul c2 b2)) (mul b1 b2)
      = add (smul c1 (smul (magnitudeSquared b1) b2)) (smul c2 (neg (smul (magnitudeSquared b2) b1))) := by
  rw [add_mul, smul_mul, smul_mul, left_mul_mul b1 b2 h1, right_mul_mul h1 h2 h]

/-- So the product of a vector of the plane with `b₁*b₂` is a vector. -/
theorem isVector_comb_mul_mul (c1 c2 : ℝ) {b1 b2 : G3} (h1 : IsVector b1) (h2 : IsVector b2)
    (h : dot b2 b1 = zero) : IsVector (mul (add (smul c1 b1) (smul c2 b2)) (mul b1 b2)) := by
  rw [comb_mul_mul c1 c2 h1 h2 h]
  refine ((h2.smul _).smul c1).add (IsVector.smul ?_ c2)
  rw [show neg (smul (magnitudeSquared b2) b1) = smul (-magnitudeSquared b2) b1 by
    simp only [neg, smul]; ext <;> ring]
  exact h1.smul _

-- chain
/-- **A vector perpendicular to both factors commutes with their product,** after two swaps. -/
theorem perp_mul_mul_comm {b1 b2 r : G3} (h1 : IsVector b1) (h2 : IsVector b2) (hr : IsVector r)
    (hr1 : dot r b1 = zero) (hr2 : dot r b2 = zero) :
    mul r (mul b1 b2) = mul (mul b1 b2) r := by
  calc mul r (mul b1 b2)
    -- the product is associative
    _ = mul (mul r b1) b2 := (mul_assoc _ _ _).symm
    -- swap `r` and `b₁`
    _ = mul (neg (mul b1 r)) b2 := by rw [vec_anticomm_perp hr h1 hr1]
    -- the minus sign moves to the front
    _ = neg (mul (mul b1 r) b2) := neg_mul _ _
    -- the product is associative
    _ = neg (mul b1 (mul r b2)) := by rw [mul_assoc]
    -- swap `r` and `b₂`
    _ = neg (mul b1 (neg (mul b2 r))) := by rw [vec_anticomm_perp hr h2 hr2]
    -- the second minus sign moves to the front
    _ = neg (neg (mul b1 (mul b2 r))) := by rw [mul_neg]
    -- two minus signs cancel
    _ = mul b1 (mul b2 r) := neg_neg _
    -- the product is associative
    _ = mul (mul b1 b2) r := (mul_assoc _ _ _).symm

/-- **Perpendicular to the plane the product goes up a grade:** a vector that commutes with a bivector
    has no dot product with it, so the product is all wedge. -/
theorem dot_eq_zero_of_comm {r B : G3} (hr : IsVector r) (hB : IsBivector B)
    (h : mul r B = mul B r) : dot r B = zero ∧ mul r B = wedge r B := by
  have hd : dot r B = zero := by
    have e1 := congrArg G3.c1 h
    have e2 := congrArg G3.c2 h
    have e3 := congrArg G3.c3 h
    obtain ⟨hrs, hr12, hr13, hr23, hr123⟩ := hr
    obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
    simp only [mul_table, hrs, hr12, hr13, hr23, hr123, hBs, hB1, hB2, hB3, hB123] at e1 e2 e3
    ext <;> simp only [dot, inner_table, zero, hr12, hr13, hr23, hr123, hB1, hB2, hB3, hB123] <;> linarith
  refine ⟨hd, ?_⟩
  rw [mul_biv_eq_inner_add_wedge hr hB, show inner r B = zero from hd, zero_add]

/-- The product of two nonzero orthogonal vectors, times its inverse, is 1. -/
theorem mul_mul_inverse_self {b1 b2 : G3} (h1 : IsVector b1) (h2 : IsVector b2)
    (h1n : magnitudeSquared b1 ≠ 0) (h2n : magnitudeSquared b2 ≠ 0) (h : dot b1 b2 = zero) :
    mul (mul b1 b2) (inverse (mul b1 b2)) = one :=
  mul_biv_inverse_self (isBivector_mul_of_perp h1 h2 h)
    (by rw [magnitudeSquared_mul_of_vectors h1 h2]; exact mul_ne_zero h1n h2n)

/-- The dot product of two orthogonal vectors is 0 in either order. -/
theorem dot_eq_zero_symm {u v : G3} (hu : IsVector u) (hv : IsVector v) (h : dot u v = zero) :
    dot v u = zero := by
  rw [dot_eq_zero_iff hv hu, scalarProduct_comm]; exact (dot_eq_zero_iff hu hv).mp h

-- twin: GacalcProofs.G3.project_plane_add
/-- **Projection on a plane** (𝒢₃), for `B = b₁*b₂` with `b₁` and `b₂` orthogonal: a vector of the plane
    plus an `r` perpendicular to it projects to the vector of the plane. -/
theorem project_plane_add (c1 c2 : ℝ) {b1 b2 r : G3} (h1 : IsVector b1) (h2 : IsVector b2)
    (hr : IsVector r) (h1n : magnitudeSquared b1 ≠ 0) (h2n : magnitudeSquared b2 ≠ 0)
    (h : dot b1 b2 = zero) (hr1 : dot r b1 = zero) (hr2 : dot r b2 = zero) :
    project (mul b1 b2) (add (add (smul c1 b1) (smul c2 b2)) r) = add (smul c1 b1) (smul c2 b2) := by
  have hB := isBivector_mul_of_perp h1 h2 h
  have hp : IsVector (add (smul c1 b1) (smul c2 b2)) := (h1.smul c1).add (h2.smul c2)
  exact project_add_of_parts hp hr (mul_mul_inverse_self h1 h2 h1n h2n h)
    (mul_eq_dot_of_isVector_mul hp hB (isVector_comb_mul_mul c1 c2 h1 h2 (dot_eq_zero_symm h1 h2 h))).1
    (dot_eq_zero_of_comm hr hB (perp_mul_mul_comm h1 h2 hr hr1 hr2)).1

-- twin: GacalcProofs.G3.reject_plane_add
/-- **Rejection from a plane** (𝒢₃): the same sum is rejected to its perpendicular part `r`. -/
theorem reject_plane_add (c1 c2 : ℝ) {b1 b2 r : G3} (h1 : IsVector b1) (h2 : IsVector b2)
    (hr : IsVector r) (h1n : magnitudeSquared b1 ≠ 0) (h2n : magnitudeSquared b2 ≠ 0)
    (h : dot b1 b2 = zero) (hr1 : dot r b1 = zero) (hr2 : dot r b2 = zero) :
    reject (mul b1 b2) (add (add (smul c1 b1) (smul c2 b2)) r) = r := by
  have hB := isBivector_mul_of_perp h1 h2 h
  have hp : IsVector (add (smul c1 b1) (smul c2 b2)) := (h1.smul c1).add (h2.smul c2)
  exact reject_add_of_parts (mul_mul_inverse_self h1 h2 h1n h2n h)
    (mul_eq_dot_of_isVector_mul hp hB (isVector_comb_mul_mul c1 c2 h1 h2 (dot_eq_zero_symm h1 h2 h))).2
    (dot_eq_zero_of_comm hr hB (perp_mul_mul_comm h1 h2 hr hr1 hr2)).2

/-! ### A plane `a∧b` whose vectors are not orthogonal

    The part of `b` perpendicular to `a` is `b' = reject a b`, and `a∧b = a*b'`
    (`mul_reject_eq_wedge`): a product of two orthogonal vectors, for the same plane. -/

/-- What `b' = reject a b` gives: it is a vector, not zero, orthogonal to `a`, and `b` is a multiple of
    `a` plus `b'`. -/
theorem orthogonal_second_factor {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (hB : magnitudeSquared (wedge a b) ≠ 0) :
    IsVector (reject a b) ∧ magnitudeSquared (reject a b) ≠ 0 ∧ dot a (reject a b) = zero ∧
      ∃ k : ℝ, b = add (smul k a) (reject a b) := by
  have han := magnitudeSquared_ne_zero_of_wedge_left ha hb hB
  have hv := isVector_reject ha hb han
  have hdaa : dot a a ≠ zero := by
    rw [dot_ne_zero_iff ha ha, ← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha]; exact han
  refine ⟨hv, fun h0 => hB ?_, ?_, scalarProduct b a / scalarProduct a a, ?_⟩
  · rw [← mul_reject_eq_wedge ha hb han, ← reject_vec_eq ha hb han, magnitudeSquared_mul_of_vectors ha hv, h0,
      MulZeroClass.mul_zero]
  · rw [reject_vec_eq ha hb han]
    exact dot_eq_zero_symm (hb.sub (isVector_project ha hb)) ha (reject_perp_dot ha hb hdaa)
  · rw [reject_vec_eq ha hb han, project_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha]
    simp only [add, sub, smul]; ext <;> ring

-- twin: GacalcProofs.G3.project_reject_wedge_plane
/-- **Projection on the plane `a∧b` and rejection from it** (𝒢₃), for any two vectors `a` and `b` that
    span a plane: a vector `c₁*a + c₂*b` of the plane plus an `r` perpendicular to `a` and to `b`
    projects to the first and is rejected to the second. -/
theorem project_reject_wedge_plane (c1 c2 : ℝ) {a b r : G3} (ha : IsVector a) (hb : IsVector b)
    (hr : IsVector r) (hB : magnitudeSquared (wedge a b) ≠ 0) (hra : dot r a = zero)
    (hrb : dot r b = zero) :
    project (wedge a b) (add (add (smul c1 a) (smul c2 b)) r) = add (smul c1 a) (smul c2 b) ∧
      reject (wedge a b) (add (add (smul c1 a) (smul c2 b)) r) = r := by
  have han := magnitudeSquared_ne_zero_of_wedge_left ha hb hB
  obtain ⟨hv, hvn, hperp, k, hk⟩ := orthogonal_second_factor ha hb hB
  have hplane : wedge a b = mul a (reject a b) := by
    rw [reject_vec_eq ha hb han, mul_reject_eq_wedge ha hb han]
  have hcomb : add (smul c1 a) (smul c2 b) = add (smul (c1 + c2 * k) a) (smul c2 (reject a b)) := by
    conv_lhs => rw [hk]
    simp only [add, smul]; ext <;> ring
  have hrv : dot r (reject a b) = zero := by
    have h1 := (dot_eq_zero_iff hr hb).mp hrb
    rw [hk, scalarProduct_add_right, scalarProduct_smul_right, (dot_eq_zero_iff hr ha).mp hra,
      MulZeroClass.mul_zero, _root_.zero_add] at h1
    exact (dot_eq_zero_iff hr hv).mpr h1
  rw [hplane, hcomb]
  exact ⟨project_plane_add _ _ ha hv hr han hvn hperp hra hrv, reject_plane_add _ _ ha hv hr han hvn hperp hra hrv⟩

end G3

end GacalcProofs
