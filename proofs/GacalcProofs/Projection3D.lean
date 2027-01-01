import GacalcProofs.G3
import GacalcProofs.Sandwich

/-! # Projection in 𝒢₃ — the geometric construction

    The chain that builds 3D projection from vector projections + the dual, feeding the
    3D versor sandwich (see `tasks/reference/lean-ga-proof-architecture.md`):

      * `proj a b = (b·a / a·a)*a` — vector projection; the rejection `b − proj_a b` is
        perpendicular to `a` (`reject_perp_scalarProduct`).
      * The wedge sees only the rejection: `a ∧ b = a ∧ (b − proj_a b)` (`wedge_reject`).
      * The dual of `a ∧ b` (the plane normal, gacalc's `cross`) is ⊥ both spanning
        vectors (`dual_wedge_perp_left_scalarProduct`/`_right`).

      * The two parts of `b` meet at a right angle and satisfy Pythagoras
        (`magnitudeSquared_eq_proj_add_reject`).
      * Projection onto a plane is `(c·B)B⁻¹` (`project_onto`), and it and the rejection add back up
        to `c` (`project_add_reject`). -/
namespace GacalcProofs.G3

/-- The projection of `b` onto `a`, `proj_a b = (b·a)*a⁻¹`: Hestenes' `(A·B)*B⁻¹` (H&S eq. 2.9c,
    p. 18), as `Gn.project` and Python's `project` write it. For two vectors it is the number
    `b·a / a·a` times `a` (`proj_vec_eq`), which lies along `a`. -/
noncomputable def proj (a b : G3) : G3 := mul (inner b a) (inverse a)

/-- **Projection through the product** (3D twin of `Bootstrap2D.proj_eq_scalarProduct_mul_inverse`): for
    vectors `a` and `b`, `proj_a b = (b·a)*a⁻¹` with `b·a` the number `scalarProduct b a`. The definition
    of `proj` has the inner product `inner b a`, which for two vectors is that number (`inner_vec`). -/
theorem proj_eq_dot_mul_inverse {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    proj a b = mul (dot b a) (inverse a) := by
  rw [dot_vec hb ha]
  rw [proj, inner_vec hb ha]

/-- **The projection of a vector onto a vector is `(b·a / a·a)*a`:** the inner product of two
    vectors is a number (`inner_vec`), the inverse of a vector is `a / |a|²`, and `|a|² = a·a`.
    Both sides divide by `a·a`, so no nonzero hypothesis is needed.

    The divisor is written `scalarProduct a a`, the form the proofs that use this theorem
    rewrite with; for a vector it is `magnitudeSquared a` (`dot_self_vec_eq_magnitudeSquared`). -/
theorem proj_vec_eq {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    proj a b = smul ((dot b a).s / (dot a a).s) a := by
  rw [dot_s_vec hb ha, dot_s_vec ha ha]
  rw [proj_eq_dot_mul_inverse ha hb, dot_vec hb ha, GacalcProofs.G3.scalar_mul, inverse, reverse_of_isVector ha,
    GacalcProofs.G3.smul_smul, ← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha]
  congr 1
  ring

/-- The projection of a vector onto a vector is a vector: a number times `a`. -/
theorem isVector_proj {a b : G3} (ha : IsVector a) (hb : IsVector b) : IsVector (proj a b) := by
  rw [proj_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha]; exact ha.smul _

/-- **The rejection is perpendicular to `a`**: `(b − proj_a b) · a = 0`, for vectors with `a·a ≠ 0`. -/
theorem reject_perp_dot {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (haa : dot a a ≠ zero) : dot (sub b (proj a b)) a = zero := by
  rw [dot_ne_zero_iff ha ha] at haa
  rw [dot_eq_zero_iff (hb.sub (isVector_proj ha hb)) ha]
  rw [scalarProduct_sub_left, proj_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha, scalarProduct_smul_left]
  field_simp
  ring

/-- **The wedge sees only the rejection**: for vectors, `a ∧ b = a ∧ (b − proj_a b)`
    (the parallel part `proj_a b` wedges to zero, so only the perpendicular part remains). -/
theorem wedge_reject {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    wedge a (sub b (proj a b)) = wedge a b := by
  rw [wedge_sub_right, proj_vec_eq ha hb, dot_s_vec hb ha, dot_s_vec ha ha, wedge_smul_right, wedge_self_vec ha]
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
    mul a (sub b (proj a b)) = wedge a b := by
  -- Structural, on the fundamental split: `a r = a·r + a∧r` with `r = b − proj_a b` the rejection.
  -- The rejection is ⊥ `a` (`reject_perp_dot`), so the scalar part dies; and the wedge ignores the
  -- parallel part (`wedge_reject`), so the bivector part is `a∧b`.
  have hdaa : scalarProduct a a ≠ 0 := by
    rw [← dot_s_vec hav hav, dot_self_vec_eq_magnitudeSquared hav]; exact ha
  have hrv : IsVector (sub b (proj a b)) := hbv.sub (isVector_proj hav hbv)
  have hd0 : scalarProduct a (sub b (proj a b)) = 0 := by
    rw [scalarProduct_comm]; exact ((dot_eq_zero_iff (hbv.sub (isVector_proj hav hbv)) hav).mp (reject_perp_dot hav hbv ((dot_ne_zero_iff hav hav).mpr hdaa)))
  rw [mul_eq_dot_add_wedge hav hrv, dot_vec hav hrv, wedge_reject hav hbv, hd0]
  simp only [scalar, zero, add]; ext <;> ring

/-- **Hestenes rejection** `reject_B A = (A ∧ B) · B⁻¹` — the component of `A` orthogonal to the
    subspace (blade) `B` (gacalc `reject`, base.py; Hestenes & Sobczyk p.18). `B` may be a vector or a
    (simple) bivector — the *same* formula — using the blade inverse `inverse` (from `Sandwich.lean`,
    `B̃ / (B B̃)`; `B · inverse B = 1`). Companion to `proj`; the outer product picks out only the part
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
    reject a b = sub b (proj a b) := by
  have hsplit : wedge b a = sub (mul b a) (scalar (scalarProduct b a)) := by
    rw [mul_eq_dot_add_wedge hb_isv ha_isv, dot_vec hb_isv ha_isv]; simp only [sub, add, scalar, zero]; ext <;> ring
  rw [reject, hsplit, GacalcProofs.G3.sub_mul, GacalcProofs.G3.mul_assoc,
      mul_vec_inverse_self ha_isv ha, GacalcProofs.G3.mul_one, GacalcProofs.G3.scalar_mul]
  -- Left with `b − (b·a)a⁻¹ = b − proj_a b`; the two rejection terms agree once `a⁻¹`'s scalar is folded.
  congr 1
  rw [proj_eq_dot_mul_inverse ha_isv hb_isv, dot_vec hb_isv ha_isv, GacalcProofs.G3.scalar_mul]

/-- The rejection of a vector from a vector is a vector: the vector minus its projection
    (`reject_vec_eq`), for `|a|² ≠ 0`. -/
theorem isVector_reject {a b : G3} (ha : IsVector a) (hb : IsVector b) (han : magnitudeSquared a ≠ 0) :
    IsVector (reject a b) := by
  rw [reject_vec_eq ha hb han]; exact hb.sub (isVector_proj ha hb)

/-- **The projection and the rejection meet at a right angle**: `proj_a b · reject_a b = 0`, for vectors
    with `|a|² ≠ 0`. The projection is a number times `a`, and the rejection is ⊥ `a`. -/
theorem proj_perp_reject {a b : G3} (ha : IsVector a) (hb : IsVector b) (han : magnitudeSquared a ≠ 0) :
    dot (proj a b) (reject a b) = zero := by
  rw [dot_eq_zero_iff (isVector_proj ha hb) (isVector_reject ha hb han)]
  have hdaa : scalarProduct a a ≠ 0 := by rw [← dot_s_vec ha ha, dot_self_vec_eq_magnitudeSquared ha]; exact han
  rw [reject_vec_eq ha hb han, scalarProduct_comm]
  nth_rewrite 2 [proj_vec_eq ha hb]
  rw [dot_s_vec hb ha, dot_s_vec ha ha]
  rw [scalarProduct_smul_right, ((dot_eq_zero_iff (hb.sub (isVector_proj ha hb)) ha).mp (reject_perp_dot ha hb ((dot_ne_zero_iff ha ha).mpr hdaa))), MulZeroClass.mul_zero]

-- twin: GacalcProofs.G3.magnitudeSquared_eq_proj_add_reject
/-- **Pythagoras for the two parts of a vector** (𝒢₃; the book's `eq-pythagoras`):
    `|b|² = |proj_a b|² + |reject_a b|²`, for vectors with `|a|² ≠ 0`. The two parts are the legs of a
    right triangle (`proj_perp_reject`) and `b` is their sum. -/
theorem magnitudeSquared_eq_proj_add_reject {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) : magnitudeSquared b = magnitudeSquared (proj a b) + magnitudeSquared (reject a b) := by
  have hp : IsVector (proj a b) := isVector_proj ha hb
  have hr : IsVector (reject a b) := isVector_reject ha hb han
  have hsum : add (proj a b) (reject a b) = b := by
    rw [reject_vec_eq ha hb han]; ext <;> simp only [add, sub] <;> ring
  rw [← magnitudeSquared_add_of_perp hp hr (proj_perp_reject ha hb han), hsum]

/-- **Projection of `c` ONTO the `a∧b` plane** (the book's construction): project `c` away
    from the plane's normal `n = dual(a∧b)` (a vector projection) and subtract — what's
    left lies in the plane. -/
noncomputable def proj_plane (a b c : G3) : G3 := sub c (proj (dual (wedge a b)) c)

/-- The projection of a vector onto the plane of two vectors is a vector: the vector minus its
    projection onto the plane's normal. -/
theorem isVector_proj_plane {a b c : G3} (ha : IsVector a) (hb : IsVector b) (hc : IsVector c) :
    IsVector (proj_plane a b c) :=
  hc.sub (isVector_proj (isVector_dual_of_isBivector (isBivector_wedge ha hb)) hc)

/-- The plane-projection lies in the plane: it is ⊥ the normal `dual(a∧b)` — for vectors and a
    nondegenerate plane (`dual(a∧b) · dual(a∧b) ≠ 0`). This is exactly `reject_perp_dot`
    applied to the normal, which is a vector (`isVector_dual_of_isBivector`). -/
theorem proj_plane_perp_normal_dot {a b c : G3} (ha : IsVector a) (hb : IsVector b)
    (hc : IsVector c) (hn : dot (dual (wedge a b)) (dual (wedge a b)) ≠ zero) :
    dot (proj_plane a b c) (dual (wedge a b)) = zero := by
  rw [dot_ne_zero_iff (isVector_dual_of_isBivector (isBivector_wedge ha hb)) (isVector_dual_of_isBivector (isBivector_wedge ha hb))] at hn
  rw [dot_eq_zero_iff (isVector_proj_plane ha hb hc) (isVector_dual_of_isBivector (isBivector_wedge ha hb))]
  rw [proj_plane]
  exact ((dot_eq_zero_iff (hc.sub (isVector_proj (isVector_dual_of_isBivector (isBivector_wedge ha hb)) hc)) (isVector_dual_of_isBivector (isBivector_wedge ha hb))).mp (reject_perp_dot (isVector_dual_of_isBivector (isBivector_wedge ha hb)) hc ((dot_ne_zero_iff (isVector_dual_of_isBivector (isBivector_wedge ha hb)) (isVector_dual_of_isBivector (isBivector_wedge ha hb))).mpr hn)))

/-! ### Hestenes projection onto a plane, via the graded inner product -/

/-- **Hestenes inner product, grade-1 case** `⟨A B⟩₁` — for a vector `A` and a bivector `B`, the
    grade-1 (vector) part of the geometric product `A B`. This is Hestenes' inner product `A · B` for
    this grade pair (*Clifford Algebra to Geometric Calculus*, 1984) — the "vector into the plane"
    component. It is **not** the scalar `scalarProduct` (which is `⟨A B⟩₀`, identically 0 here) and **not** the
    later "contraction." Correct as an inner product only for the vector·bivector grade pair. -/
noncomputable def inner_vb (a b : G3) : G3 := vec (mul a b).c1 (mul a b).c2 (mul a b).c3

-- twin: GacalcProofs.G3.inner_vb_eq_inner
/-- **`inner_vb` is Hestenes' inner product on its grade pair:** for a vector `a` and a bivector
    `B`, `inner_vb a B = inner a B`. Of the nine terms of `inner`, only `r = 1`, `s = 2` is not zero
    here, and it is the grade-1 part of `a*B`. -/
theorem inner_vb_eq_inner {a B : G3} (ha : IsVector a) (hB : IsBivector B) :
    inner_vb a B = inner a B := by
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
  simp only [inner_vb, inner_table, vec, mul_table, has, ha12, ha13, ha23, ha123, hBs, hB1, hB2, hB3, hB123]
  ext <;> ring

/-- **Hestenes projection onto a bivector (plane):** `project_B A = (A·B)*B⁻¹`, the in-plane
    component of the vector `A` (gacalc `project`, base.py; H&S eq. 2.9c, p. 18), with Hestenes'
    inner product `inner` and the blade inverse. It is the formula of `proj` (onto a vector) and of
    `Gn.project`. For a vector and a plane the inner product is the grade-1 part of the product,
    `inner_vb` (`project_onto_vb_eq`). -/
noncomputable def project_onto (onto a : G3) : G3 := mul (inner a onto) (inverse onto)

/-- **The projection of a vector onto a plane, with the grade-1 inner product:**
    `project_B a = ⟨a*B⟩₁*B⁻¹`, for a vector `a` and a bivector `B` (`inner_vb_eq_inner`). The
    proofs that go to coordinates rewrite with this, since `inner_vb` unfolds to three
    components. -/
theorem project_onto_vb_eq {B a : G3} (ha : IsVector a) (hB : IsBivector B) :
    project_onto B a = mul (inner_vb a B) (inverse B) := by
  rw [project_onto, inner_vb_eq_inner ha hB]

/-- **A vector times a plane splits into two parts**, `a B = (a·B) + a∧B`: the vector `inner_vb a B`
    inside the plane and the volume `a ∧ B` sticking out of it. The plane companion of
    `mul_eq_dot_add_wedge`. -/
theorem mul_biv_eq_inner_add_wedge {a B : G3} (ha : IsVector a) (hB : IsBivector B) :
    mul a B = add (inner_vb a B) (wedge a B) := by
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
  ext <;> simp only [mul_table, inner_vb, vec, wedge_table, add, has, ha12, ha13, ha23, ha123, hBs, hB1, hB2, hB3,
    hB123] <;> ring

-- twin: GacalcProofs.G3.project_add_reject
/-- **Projection + rejection = identity** (object form): for a vector `a` and a plane bivector `B`
    (`|B|² ≠ 0`), `(A·B)B⁻¹ + (A∧B)B⁻¹ = A`. Put the two parts of `A B` back together and cancel the
    plane: `(A B) B⁻¹ = A (B B⁻¹) = A`. -/
theorem project_add_reject {B : G3} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0) {a : G3} (ha : IsVector a) :
    add (project_onto B a) (reject B a) = a := by
  rw [project_onto_vb_eq ha hB, reject, ← GacalcProofs.G3.add_mul, ← mul_biv_eq_inner_add_wedge ha hB,
    GacalcProofs.G3.mul_assoc, mul_biv_inverse_self hB hBn, GacalcProofs.G3.mul_one]

/-- `add X Y = Z → X = Z − Y` (componentwise cancellation). -/
theorem add_eq_left_sub (x y z : G3) (h : add x y = z) : x = sub z y := by
  rw [← h]; ext <;> simp only [add, sub] <;> ring

/-- **Rejection from a plane = projection onto its normal** (object form): for a vector `c` and a plane
    bivector `B` (`|B|² ≠ 0`), `(c ∧ B) B⁻¹ = proj_{dual B} c`. -/
theorem reject_eq_proj_normal {B : G3} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0) {c : G3} (hc : IsVector c) :
    reject B c = proj (dual B) c := by
  have hd1 : magnitudeSquared B = B.c12 ^ 2 + B.c13 ^ 2 + B.c23 ^ 2 := by
    rw [← magnitudeSquared_biv, ← eq_bivector_of_isBivector hB]
  -- the normal is a vector, so the projection onto it is a number times it
  rw [proj_vec_eq (isVector_dual_of_isBivector hB) hc, dot_s_vec hc (isVector_dual_of_isBivector hB), dot_s_vec (isVector_dual_of_isBivector hB) (isVector_dual_of_isBivector hB)]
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
    project_onto B c = sub c (reject B c) :=
  add_eq_left_sub _ _ _ (project_add_reject hB hBn hc)

/-- **The normal-based plane projection equals the Hestenes form:** `proj_plane a b c =
    project_onto (a∧b) c`. Both are the in-plane component of `c` — `proj_plane` builds it as
    `c −` (projection onto the normal), Hestenes as `(c·(a∧b))(a∧b)⁻¹`; they agree (for a
    nondegenerate plane, `|a∧b|² ≠ 0`). Verifies gacalc's `project` onto a plane against the geometric
    construction. Assembled from the two literal-bivector lemmas above (instantiated at `a∧b`), so it
    is just rewrites — no re-expansion. -/
theorem proj_plane_eq_project_onto {a b c : G3} (ha : IsVector a) (hb : IsVector b) (hc : IsVector c)
    (hn : magnitudeSquared (wedge a b) ≠ 0) :
    proj_plane a b c = project_onto (wedge a b) c := by
  simp only [proj_plane]
  rw [← reject_eq_proj_normal (isBivector_wedge ha hb) hn hc,
      project_eq_sub_reject (isBivector_wedge ha hb) hn hc]

end GacalcProofs.G3
