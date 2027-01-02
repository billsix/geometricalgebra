import GacalcProofs.G3
import GacalcProofs.Sandwich

/-! # Projection in 𝒢₃ — the geometric construction

    The chain that builds 3D projection from vector projections + the dual, feeding the
    3D versor sandwich (see `tasks/reference/lean-ga-proof-architecture.md`):

      * `project a b = (b·a / a·a)*a` — vector projection; the rejection `b − proj_a b` is
        perpendicular to `a` (`reject_perp_scalarProduct`).
      * The wedge sees only the rejection: `a ∧ b = a ∧ (b − proj_a b)` (`wedge_reject`).
      * The dual of `a ∧ b` (the plane normal, gacalc's `cross`) is ⊥ both spanning
        vectors (`dual_wedge_perp_left_scalarProduct`/`_right`).

      * The two parts of `b` meet at a right angle and satisfy Pythagoras
        (`magnitudeSquared_eq_project_add_reject`).
      * Projection onto a plane is `(c·B)B⁻¹` (`project`), and it and the rejection add back up
        to `c` (`project_add_reject`). -/
namespace GacalcProofs.G3

/-- The highest grade present in `a`, and 0 for `a = 0`: `Gn.maxGrade` in coordinates
    (`Gn.toG3_maxGrade`). -/
noncomputable def maxGrade (a : G3) : ℕ :=
  if a.c123 ≠ 0 then 3 else if a.c12 ≠ 0 ∨ a.c13 ≠ 0 ∨ a.c23 ≠ 0 then 2
  else if a.c1 ≠ 0 ∨ a.c2 ≠ 0 ∨ a.c3 ≠ 0 then 1 else 0

/-- **The projection of `b` onto the blade `a`** (H&S p. 18), grade by grade: the scalar part is kept
    (eq. 2.9b), a part of grade `r` goes to `(⟨b⟩_r·a)*a⁻¹` when `r` is at most the grade of `a`
    (eq. 2.9c), and to 0 when it is higher. It is `Gn.project` with the grades filled in
    (`Gn.toG3_project`), and Python's `project`. For a vector `b` it is `(b·a)*a⁻¹`
    (`project_of_isVector`): onto a vector `a` the number `b·a / a·a` times `a` (`project_vec_eq`),
    and onto a plane the component of `b` in the plane, with the inner product the grade-1 part of the
    product (`inner_eq_rVectorPart_one`). -/
noncomputable def project (a b : G3) : G3 :=
  sum [
    rVectorPart 0 b,
    if 1 ≤ maxGrade a then mul (inner (rVectorPart 1 b) a) (inverse a) else zero,
    if 2 ≤ maxGrade a then mul (inner (rVectorPart 2 b) a) (inverse a) else zero,
    if 3 ≤ maxGrade a then mul (inner (rVectorPart 3 b) a) (inverse a) else zero]

/-- **The projection of a vector is `(b·a)*a⁻¹`** (H&S eq. 2.9c): only its grade-1 part is not zero.
    `a` may be anything: when it has no part above grade 0 both sides are 0. -/
theorem project_of_isVector {b : G3} (hb : IsVector b) (a : G3) :
    project a b = mul (inner b a) (inverse a) := by
  obtain ⟨hs, h12, h13, h23, h123⟩ := hb
  have h0 : rVectorPart 0 b = zero := by rw [rVectorPart_0, hs]; rfl
  have h1 : rVectorPart 1 b = b := by rw [rVectorPart_1]; ext <;> simp only [hs, h12, h13, h23, h123]
  have h2 : rVectorPart 2 b = zero := by rw [rVectorPart_2, h12, h13, h23]; rfl
  have h3 : rVectorPart 3 b = zero := by rw [rVectorPart_3, h123]; rfl
  have hz : mul (inner zero a) (inverse a) = zero := by
    rw [show inner zero a = zero by rw [inner_table]; ext <;> simp [zero], zero_mul]
  rw [project, h0, h1, h2, h3, hz, ite_self, ite_self, sum_cons, sum_cons, sum_cons, sum_cons, sum_nil,
    add_zero, add_zero, add_zero, zero_add]
  by_cases h : 1 ≤ maxGrade a
  · rw [ite_eq_left h]
  · rw [ite_eq_right h]
    have ha : a.c123 = 0 ∧ (a.c12 = 0 ∧ a.c13 = 0 ∧ a.c23 = 0) ∧ a.c1 = 0 ∧ a.c2 = 0 ∧ a.c3 = 0 := by
      rw [maxGrade] at h
      split_ifs at h <;> first | omega | simp_all
    obtain ⟨ha123, ⟨ha12, ha13, ha23⟩, ha1, ha2, ha3⟩ := ha
    rw [show inner b a = zero by
      rw [inner_table]; ext <;> simp [zero, ha12, ha13, ha23, ha123, ha1, ha2, ha3], zero_mul]

/-- **Projection through the product** (3D twin of `Bootstrap2D.proj_eq_scalarProduct_mul_inverse`): for
    vectors `a` and `b`, `proj_a b = (b·a)*a⁻¹` with `b·a` the number `scalarProduct b a`. The projection
    of a vector has the inner product `inner b a` (`project_of_isVector`), which for two vectors is that number (`inner_vec`). -/
theorem project_eq_dot_mul_inverse {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    project a b = mul (dot b a) (inverse a) := by
  rw [dot_vec hb ha]
  rw [project_of_isVector hb, inner_vec hb ha]

/-- **The projection of a vector onto a vector is `(b·a / a·a)*a`:** the inner product of two
    vectors is a number (`inner_vec`), the inverse of a vector is `a / |a|²`, and `|a|² = a·a`.
    Both sides divide by `a·a`, so no nonzero hypothesis is needed.

    The divisor is written `scalarProduct a a`, the form the proofs that use this theorem
    rewrite with; for a vector it is `magnitudeSquared a` (`dot_self_vec_eq_magnitudeSquared`). -/
theorem project_vec_eq {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    project a b = smul ((dot b a).s / (dot a a).s) a := by
  rw [dot_s_vec hb ha, dot_s_vec ha ha]
  rw [project_eq_dot_mul_inverse ha hb, dot_vec hb ha, GacalcProofs.G3.scalar_mul, inverse, reverse_of_isVector ha,
    GacalcProofs.G3.smul_smul, ← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha]
  congr 1
  ring

/-- The projection of a vector onto a vector is a vector: a number times `a`. -/
theorem isVector_project {a b : G3} (ha : IsVector a) (hb : IsVector b) : IsVector (project a b) := by
  rw [project_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha]; exact ha.smul _

/-- **The rejection is perpendicular to `a`**: `(b − proj_a b) · a = 0`, for vectors with `a·a ≠ 0`. -/
theorem reject_perp_dot {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (haa : dot a a ≠ zero) : dot (sub b (project a b)) a = zero := by
  rw [dot_ne_zero_iff ha ha] at haa
  rw [dot_eq_zero_iff (hb.sub (isVector_project ha hb)) ha]
  rw [scalarProduct_sub_left, project_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha, scalarProduct_smul_left]
  field_simp
  ring

/-- **The wedge sees only the rejection**: for vectors, `a ∧ b = a ∧ (b − proj_a b)`
    (the parallel part `proj_a b` wedges to zero, so only the perpendicular part remains). -/
theorem wedge_reject {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    wedge a (sub b (project a b)) = wedge a b := by
  rw [wedge_sub_right, project_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha, wedge_smul_right, wedge_self_vec ha]
  simp only [smul, zero, sub]; ext <;> ring

/-- **A vector times a plane that contains it stays in the plane**: `a (a∧b) = |a|²*b − (a·b)*a`, for
    vectors. Since `a∧b = a b − a·b`, multiplying by `a` on the left gives `(a a) b − (a·b) a`. -/
theorem mul_wedge_self {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    mul a (wedge a b) = sub (smul (magnitudeSquared a) b) (smul ((dot a b).s) a) := by
  rw [dot_s_vec ha hb]
  have hw : wedge a b = sub (mul a b) (scalar (scalarProduct a b)) := by
    rw [mul_eq_dot_add_wedge ha hb, dot_vec ha hb]; ext <;> simp only [sub, add, scalar, zero] <;> ring
  have hs : mul a (scalar (scalarProduct a b)) = smul (scalarProduct a b) a := by
    ext <;> simp only [mul_table, scalar, zero, smul] <;> ring
  rw [hw, mul_sub, ← mul_assoc, mul_vec_self ha, scalar_mul, hs]

/-- **A vector times `I⁻¹` has no plain-number part** (it is a plane, the vector's dual). -/
theorem dual_s_of_isVector {v : G3} (hv : IsVector v) : (dual v).s = 0 := by
  simp only [dual, mul_table, I_inv, hv.1, hv.2.2.2.2]; ring

/-- **The dual of a plane is a vector**: for a bivector `B`, `dual B = B*I⁻¹` has only grade-1
    parts. -/
theorem isVector_dual_of_isBivector {B : G3} (hB : IsBivector B) : IsVector (dual B) := by
  obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [dual, I_inv, mul_table, hBs, hB1, hB2, hB3, hB123] <;> ring

-- twin: GacalcProofs.G3.dual_wedge_perp_left_dot
/-- **The dual of `a ∧ b` (the plane normal) is ⊥ `a`** — for vectors `a`, `b`. The dual of
    the wedge is `cross a b` (gacalc), and `(a × b) · a = 0`. The book's argument (`dual-3d.rst`):
    regroup `a ((a∧b) I⁻¹)` as `(a (a∧b)) I⁻¹`; the bracket is a vector (`mul_wedge_self`, which is
    `|a|²*rej_a(b)`), and a vector times `I⁻¹` has no plain-number part. -/
theorem dual_wedge_perp_left_dot {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    dot (dual (wedge a b)) a = zero := by
  rw [dot_eq_zero_iff (isVector_dual_of_isBivector (isBivector_wedge ha hb)) ha]
  rw [scalarProduct_comm, scalarProduct, dual, ← mul_assoc, mul_wedge_self ha hb, dot_s_vec ha hb]
  exact dual_s_of_isVector ((hb.smul _).sub (ha.smul _))

-- twin: GacalcProofs.G3.dual_wedge_perp_right_dot
/-- …and ⊥ `b`: swapping the factors only flips the normal's sign, so this is the case above. -/
theorem dual_wedge_perp_right_dot {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    dot (dual (wedge a b)) b = zero := by
  rw [dot_eq_zero_iff (isVector_dual_of_isBivector (isBivector_wedge ha hb)) hb]
  have h := ((dot_eq_zero_iff (isVector_dual_of_isBivector (isBivector_wedge hb ha)) hb).mp (dual_wedge_perp_left_dot hb ha))
  have hneg : scalarProduct (dual (neg (wedge b a))) b = -scalarProduct (dual (wedge b a)) b := by
    simp only [scalarProduct, dual, GacalcProofs.G3.neg_mul]; rfl
  rw [wedge_antisymm ha hb, hneg, h, _root_.neg_zero]

/-- **The rotation plane is `a (b − proj_a b)`**: for a vector `a` with `a·a ≠ 0`,
    `a (b − proj_a b) = a ∧ b`. The rejection `r = b − proj_a b` is ⊥ `a`, so the geometric
    product loses its scalar (inner) part and only the bivector survives, and the wedge ignores the
    rejection — exhibiting the plane of rotation as the pure bivector `a ∧ b`, built from `a` and
    `b`. This is the step that reduces the 3D versor sandwich to the 2D case. -/
theorem mul_reject_eq_wedge {a b : G3} (hav : IsVector a) (hbv : IsVector b) (ha : magnitudeSquared a ≠ 0) :
    mul a (sub b (project a b)) = wedge a b := by
  -- Structural, on the fundamental split: `a r = a·r + a∧r` with `r = b − proj_a b` the rejection.
  -- The rejection is ⊥ `a` (`reject_perp_dot`), so the scalar part dies; and the wedge ignores the
  -- parallel part (`wedge_reject`), so the bivector part is `a∧b`.
  have hdaa : scalarProduct a a ≠ 0 := by
    rw [← dot_s_vec hav hav, dot_self_vec_eq_magnitudeSquared hav]; exact ha
  have hrv : IsVector (sub b (project a b)) := hbv.sub (isVector_project hav hbv)
  have hd0 : scalarProduct a (sub b (project a b)) = 0 := by
    rw [scalarProduct_comm]; exact ((dot_eq_zero_iff (hbv.sub (isVector_project hav hbv)) hav).mp (reject_perp_dot hav hbv ((dot_ne_zero_iff hav hav).mpr hdaa)))
  rw [mul_eq_dot_add_wedge hav hrv, dot_vec hav hrv, wedge_reject hav hbv, hd0]
  simp only [scalar, zero, add]; ext <;> ring

/-- **Hestenes rejection** `reject_B A = (A ∧ B) · B⁻¹` — the component of `A` orthogonal to the
    subspace (blade) `B` (gacalc `reject`, base.py; Hestenes & Sobczyk p.18). `B` may be a vector or a
    (simple) bivector — the *same* formula — using the blade inverse `inverse` (from `Sandwich.lean`,
    `B̃ / (B B̃)`; `B · inverse B = 1`). Companion to `project`; the outer product picks out only the part
    of `A` outside `B`. -/
noncomputable def reject (awayFrom a : G3) : G3 := mul (wedge a awayFrom) (inverse awayFrom)

/-- **A vector times its own inverse is `1`** (the blade-inverse identity `B B⁻¹ = 1` for a vector,
    `a·a ≠ 0`): `a⁻¹ = ã/|a|² = a/|a|²`, and `a a = |a|²`, so `a a⁻¹ = |a|²/|a|² = 1`. -/
theorem mul_vec_inverse_self {a : G3} (hav : IsVector a) (ha : magnitudeSquared a ≠ 0) :
    mul a (inverse a) = one := by
  rw [inverse, reverse_of_isVector hav, GacalcProofs.G3.mul_smul, mul_vec_self hav]
  simp only [smul, scalar, zero, one]
  ext <;> field_simp <;> ring

/-- **Hestenes rejection onto a vector equals the projection-complement:** `reject_a b = b − proj_a b`,
    for a nonzero vector `a` (`|a|² ≠ 0`) and a vector `b`. Structural (Hestenes): `b∧a = ba − (b·a)·1`,
    so `(b∧a)a⁻¹ = b(a a⁻¹) − (b·a)a⁻¹ = b − proj_a b`. Object-in, getters in the body. -/
theorem reject_vec_eq {a b : G3} (ha_isv : IsVector a) (hb_isv : IsVector b) (ha : magnitudeSquared a ≠ 0) :
    reject a b = sub b (project a b) := by
  have hsplit : wedge b a = sub (mul b a) (scalar (scalarProduct b a)) := by
    rw [mul_eq_dot_add_wedge hb_isv ha_isv, dot_vec hb_isv ha_isv]; simp only [sub, add, scalar, zero]; ext <;> ring
  rw [reject, hsplit, GacalcProofs.G3.sub_mul, GacalcProofs.G3.mul_assoc,
      mul_vec_inverse_self ha_isv ha, GacalcProofs.G3.mul_one, GacalcProofs.G3.scalar_mul]
  -- Left with `b − (b·a)a⁻¹ = b − proj_a b`; the two rejection terms agree once `a⁻¹`'s scalar is folded.
  congr 1
  rw [project_eq_dot_mul_inverse ha_isv hb_isv, dot_vec hb_isv ha_isv, GacalcProofs.G3.scalar_mul]

/-- The rejection of a vector from a vector is a vector: the vector minus its projection
    (`reject_vec_eq`), for `|a|² ≠ 0`. -/
theorem isVector_reject {a b : G3} (ha : IsVector a) (hb : IsVector b) (han : magnitudeSquared a ≠ 0) :
    IsVector (reject a b) := by
  rw [reject_vec_eq ha hb han]; exact hb.sub (isVector_project ha hb)

/-- **The projection and the rejection meet at a right angle**: `proj_a b · reject_a b = 0`, for vectors
    with `|a|² ≠ 0`. The projection is a number times `a`, and the rejection is ⊥ `a`. -/
theorem project_perp_reject {a b : G3} (ha : IsVector a) (hb : IsVector b) (han : magnitudeSquared a ≠ 0) :
    dot (project a b) (reject a b) = zero := by
  rw [dot_eq_zero_iff (isVector_project ha hb) (isVector_reject ha hb han)]
  have hdaa : scalarProduct a a ≠ 0 := by rw [← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha]; exact han
  rw [reject_vec_eq ha hb han, scalarProduct_comm]
  nth_rewrite 2 [project_vec_eq ha hb]
  rw [dot_s_vec hb ha, dot_s_vec ha ha]
  rw [scalarProduct_smul_right, ((dot_eq_zero_iff (hb.sub (isVector_project ha hb)) ha).mp (reject_perp_dot ha hb ((dot_ne_zero_iff ha ha).mpr hdaa))), MulZeroClass.mul_zero]

-- twin: GacalcProofs.G3.magnitudeSquared_eq_project_add_reject
/-- **Pythagoras for the two parts of a vector** (𝒢₃; the book's `eq-pythagoras`):
    `|b|² = |proj_a b|² + |reject_a b|²`, for vectors with `|a|² ≠ 0`. The two parts are the legs of a
    right triangle (`project_perp_reject`) and `b` is their sum. -/
theorem magnitudeSquared_eq_project_add_reject {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) : magnitudeSquared b = magnitudeSquared (project a b) + magnitudeSquared (reject a b) := by
  have hp : IsVector (project a b) := isVector_project ha hb
  have hr : IsVector (reject a b) := isVector_reject ha hb han
  have hsum : add (project a b) (reject a b) = b := by
    rw [reject_vec_eq ha hb han]; ext <;> simp only [add, sub] <;> ring
  rw [← magnitudeSquared_add_of_perp hp hr (project_perp_reject ha hb han), hsum]

/-- **Projection of `c` ONTO the `a∧b` plane** (the book's construction): project `c` away
    from the plane's normal `n = dual(a∧b)` (a vector projection) and subtract — what's
    left lies in the plane. -/
noncomputable def project_plane (a b c : G3) : G3 := sub c (project (dual (wedge a b)) c)

/-- The projection of a vector onto the plane of two vectors is a vector: the vector minus its
    projection onto the plane's normal. -/
theorem isVector_project_plane {a b c : G3} (ha : IsVector a) (hb : IsVector b) (hc : IsVector c) :
    IsVector (project_plane a b c) :=
  hc.sub (isVector_project (isVector_dual_of_isBivector (isBivector_wedge ha hb)) hc)

/-- The plane-projection lies in the plane: it is ⊥ the normal `dual(a∧b)` — for vectors and a
    nondegenerate plane (`dual(a∧b) · dual(a∧b) ≠ 0`). This is exactly `reject_perp_dot`
    applied to the normal, which is a vector (`isVector_dual_of_isBivector`). -/
theorem project_plane_perp_normal_dot {a b c : G3} (ha : IsVector a) (hb : IsVector b)
    (hc : IsVector c) (hn : dot (dual (wedge a b)) (dual (wedge a b)) ≠ zero) :
    dot (project_plane a b c) (dual (wedge a b)) = zero := by
  rw [dot_ne_zero_iff (isVector_dual_of_isBivector (isBivector_wedge ha hb)) (isVector_dual_of_isBivector (isBivector_wedge ha hb))] at hn
  rw [dot_eq_zero_iff (isVector_project_plane ha hb hc) (isVector_dual_of_isBivector (isBivector_wedge ha hb))]
  rw [project_plane]
  exact ((dot_eq_zero_iff (hc.sub (isVector_project (isVector_dual_of_isBivector (isBivector_wedge ha hb)) hc)) (isVector_dual_of_isBivector (isBivector_wedge ha hb))).mp (reject_perp_dot (isVector_dual_of_isBivector (isBivector_wedge ha hb)) hc ((dot_ne_zero_iff (isVector_dual_of_isBivector (isBivector_wedge ha hb)) (isVector_dual_of_isBivector (isBivector_wedge ha hb))).mpr hn)))

/-! ### Hestenes projection onto a plane, via the graded inner product -/

-- twin: GacalcProofs.G3.inner_eq_rVectorPart_one
/-- **The inner product of a vector and a plane is the grade-1 part of their product:** for a vector
    `a` and a bivector `B`, `a·B = ⟨a*B⟩₁`. Of the nine terms of `inner`, only `r = 1`, `s = 2` is not
    zero here. It is a vector, where the scalar product `⟨a*B⟩₀` of the two is 0. -/
theorem inner_eq_rVectorPart_one {a B : G3} (ha : IsVector a) (hB : IsBivector B) :
    inner a B = rVectorPart 1 (mul a B) := by
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
  simp only [inner_table, rVectorPart, mul_table, has, ha12, ha13, ha23, ha123, hBs, hB1, hB2, hB3, hB123]
  ext <;> ring

/-- The inner product of a vector and a plane is a vector. -/
theorem isVector_inner_of_isBivector {a B : G3} (ha : IsVector a) (hB : IsBivector B) :
    IsVector (inner a B) := by
  rw [inner_eq_rVectorPart_one ha hB]; exact ⟨rfl, rfl, rfl, rfl, rfl⟩

/-- **A vector times a plane splits into two parts**, `a B = (a·B) + a∧B`: the vector `a·B`
    inside the plane and the volume `a ∧ B` sticking out of it. The plane companion of
    `mul_eq_dot_add_wedge`. -/
theorem mul_biv_eq_inner_add_wedge {a B : G3} (ha : IsVector a) (hB : IsBivector B) :
    mul a B = add (inner a B) (wedge a B) := by
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
  ext <;> simp only [mul_table, inner_table, wedge_table, add, has, ha12, ha13, ha23, ha123, hBs, hB1, hB2, hB3,
    hB123] <;> ring

-- twin: GacalcProofs.G3.project_add_reject
/-- **Projection + rejection = identity** (object form): for a vector `a` and a plane bivector `B`
    (`|B|² ≠ 0`), `(A·B)B⁻¹ + (A∧B)B⁻¹ = A`. Put the two parts of `A B` back together and cancel the
    plane: `(A B) B⁻¹ = A (B B⁻¹) = A`. -/
theorem project_add_reject {B : G3} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0) {a : G3} (ha : IsVector a) :
    add (project B a) (reject B a) = a := by
  rw [project_of_isVector ha, reject, ← GacalcProofs.G3.add_mul, ← mul_biv_eq_inner_add_wedge ha hB,
    GacalcProofs.G3.mul_assoc, mul_biv_inverse_self hB hBn, GacalcProofs.G3.mul_one]

/-- `add X Y = Z → X = Z − Y` (componentwise cancellation). -/
theorem add_eq_left_sub (x y z : G3) (h : add x y = z) : x = sub z y := by
  rw [← h]; ext <;> simp only [add, sub] <;> ring

/-- **Rejection from a plane = projection onto its normal** (object form): for a vector `c` and a plane
    bivector `B` (`|B|² ≠ 0`), `(c ∧ B) B⁻¹ = proj_{dual B} c`. -/
theorem reject_eq_project_normal {B : G3} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0) {c : G3} (hc : IsVector c) :
    reject B c = project (dual B) c := by
  have hd1 : magnitudeSquared B = B.c12 ^ 2 + B.c13 ^ 2 + B.c23 ^ 2 := by
    rw [← magnitudeSquared_biv, ← eq_bivector_of_isBivector hB]
  -- the normal is a vector, so the projection onto it is a number times it
  rw [project_vec_eq (isVector_dual_of_isBivector hB) hc, dot_s_vec hc (isVector_dual_of_isBivector hB), dot_s_vec (isVector_dual_of_isBivector hB) (isVector_dual_of_isBivector hB)]
  obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
  obtain ⟨hcs, _, _, _, _⟩ := hc
  have hd2 : scalarProduct (dual B) (dual B) = B.c12 ^ 2 + B.c13 ^ 2 + B.c23 ^ 2 := by
    simp only [scalarProduct, dual, I_inv, mul_table, hBs, hB1, hB2, hB3, hB123]; ring
  rw [hd1] at hBn
  simp only [reject, inverse, hd1, hd2]
  simp only [dual, I_inv, wedge_table, mul_table, reverse_table, smul, scalarProduct, hBs, hB1, hB2, hB3, hB123,
             hcs]
  ext <;> field_simp [hBn] <;> ring

/-- `project` onto a plane = `c −` (rejection from the plane) (object form) — a rearrangement of
    `project_add_reject`, for a vector `c` and a plane bivector `B` (`|B|² ≠ 0`). -/
theorem project_eq_sub_reject {B : G3} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0) {c : G3} (hc : IsVector c) :
    project B c = sub c (reject B c) :=
  add_eq_left_sub _ _ _ (project_add_reject hB hBn hc)

/-- **The normal-based plane projection equals the Hestenes form:** `project_plane a b c =
    project (a∧b) c`. Both are the in-plane component of `c` — `project_plane` builds it as
    `c −` (projection onto the normal), Hestenes as `(c·(a∧b))(a∧b)⁻¹`; they agree (for a
    nondegenerate plane, `|a∧b|² ≠ 0`). Verifies gacalc's `project` onto a plane against the geometric
    construction. Assembled from the two literal-bivector lemmas above (instantiated at `a∧b`), so it
    is just rewrites — no re-expansion. -/
theorem project_plane_eq_project {a b c : G3} (ha : IsVector a) (hb : IsVector b) (hc : IsVector c)
    (hn : magnitudeSquared (wedge a b) ≠ 0) :
    project_plane a b c = project (wedge a b) c := by
  simp only [project_plane]
  rw [← reject_eq_project_normal (isBivector_wedge ha hb) hn hc,
      project_eq_sub_reject (isBivector_wedge ha hb) hn hc]

end GacalcProofs.G3
