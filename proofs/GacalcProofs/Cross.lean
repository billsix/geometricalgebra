import GacalcProofs.G3
import GacalcProofs.Projection3D

/-! # The cross product, the vector dual, and the scalar triple product (𝒢₃)

    Promotes three symbolic-unit-test identities to Lean theorems (see
    `tasks/archive/2026/09/30/lean-candidates-from-symbolic-tests.md`), all in 𝒢₃:

      * the **cross product** `a × b = (a ∧ b) I₃⁻¹` — the dual of the wedge (gacalc
        `vectorcalc.cross`): its coordinate formula, anticommutativity, and ⊥-ness
        (`tests/test_vectorcalc.py`);
      * the **dual of a vector** is the perpendicular bivector (`tests/test_multivector.py`);
      * the **scalar triple product = signed volume**: `a · (b × c)` equals the pseudoscalar
        (e₁₂₃) coefficient of `a ∧ b ∧ c`, the 3×3 determinant (`tests/test_vectorcalc.py`,
        `tests/test_measure.py`).

    The coordinate formulas are leaves (unfold the definitions and `ring`); the other facts come from
    the wedge and the dual. In Lean `scalarProduct` is the scalar part `⟨A B⟩₀` (gacalc's `scalar_product`),
    which for two vectors is the Euclidean dot product. -/
namespace GacalcProofs.G3

/-- The **cross product** `a × b = (a ∧ b) I₃⁻¹` — the dual of the wedge (gacalc `vectorcalc.cross`).
    In 𝒢₃ the dual of the bivector `a ∧ b` is the vector normal to that plane. -/
noncomputable def cross (a b : G3) : G3 := dual (wedge a b)

/-- **The cross-product coordinate formula:**
    `a × b = (a₂*b₃−a₃*b₂, a₃*b₁−a₁*b₃, a₁*b₂−a₂*b₁)` (right-handed). -/
theorem cross_vec (a1 a2 a3 b1 b2 b3 : ℝ) :
    cross (vec a1 a2 a3) (vec b1 b2 b3)
      = vec (a2 * b3 - a3 * b2) (a3 * b1 - a1 * b3) (a1 * b2 - a2 * b1) := by
  simp only [cross, dual, I_inv, wedge_table, mul_table, vec]; ext <;> ring

-- twin: GacalcProofs.G3.isVector_cross
/-- **The cross product of two vectors is a vector** (grade 1): the dual of the bivector `a ∧ b`. -/
theorem isVector_cross {a b : G3} (ha : IsVector a) (hb : IsVector b) : IsVector (cross a b) := by
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hbs, hb12, hb13, hb23, hb123⟩ := hb
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [cross, dual, I_inv, wedge_table, mul_table, has, ha12, ha13, ha23, ha123, hbs, hb12, hb13, hb23,
      hb123] <;> ring

/-- **The cross product is anticommutative:** `a × b = −(b × a)`, for vectors (the wedge is
    antisymmetric on vectors). -/
theorem cross_anticomm {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    cross a b = neg (cross b a) := by
  rw [cross, cross, wedge_antisymm ha hb, dual, dual, GacalcProofs.G3.neg_mul]

/-- **The cross product is perpendicular to its left factor:** `(a × b) · a = 0`, for vectors. The
    cross product is the dual of the wedge, the normal of the plane of `a` and `b`. -/
theorem cross_perp_left_dot {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    dot (cross a b) a = zero :=
  dual_wedge_perp_left_dot ha hb

/-- **The cross product is perpendicular to its right factor:** `(a × b) · b = 0`, for vectors. -/
theorem cross_perp_right_dot {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    dot (cross a b) b = zero :=
  dual_wedge_perp_right_dot ha hb

/-- **The dual of a 3D vector is a bivector — the perpendicular plane:**
    `(x, y, z)* = −z*e₁₂ + y*e₁₃ − x*e₂₃` (grade 2; its scalar, vector and pseudoscalar parts all
    vanish). This is the 3D companion of the 2D `G2.dual_vec` (which is the −90° turn). -/
theorem dual_vec (x y z : ℝ) :
    dual (vec x y z) = bivector (-z) y (-x) := by
  simp only [dual, I_inv, mul_table, vec, bivector, zero]; ext <;> ring

/-- The **signed volume** of three vectors = the pseudoscalar (e₁₂₃) coefficient of `a ∧ b ∧ c`
    (gacalc `measure.signed_volume`; the 3×3 determinant with rows `a`, `b`, `c`). -/
noncomputable def signedVolume (a b c : G3) : ℝ := (wedge (wedge a b) c).c123

/-- **The wedge is associative** (3D): `(a ∧ b) ∧ c = a ∧ (b ∧ c)`, for every `a`, `b`, `c`. -/
theorem wedge_assoc (a b c : G3) : wedge (wedge a b) c = wedge a (wedge b c) := by
  ext <;> simp only [wedge_table] <;> ring

/-- **The plain-number part of a dual is the pseudoscalar coefficient**: `⟨A I⁻¹⟩₀ = A.c123`, because
    only `e₁₂₃` times `I⁻¹` is a plain number. -/
theorem dual_s (A : G3) : (dual A).s = A.c123 := by
  simp only [dual, mul_table, I_inv]; ring

/-- **The scalar triple product equals the signed volume:** `a · (b × c) = signedVolume a b c`.
    Regroup `a ((b∧c) I⁻¹)` as `(a (b∧c)) I⁻¹`: its plain-number part is the `e₁₂₃` coefficient of
    `a (b∧c)`, which is that of `a ∧ b ∧ c`. Both are the 3×3 determinant `det[a, b, c]`. -/
theorem dot_cross_eq_signedVolume {a b c : G3}
    (ha : IsVector a) (hb : IsVector b) (hc : IsVector c) :
    (dot a (cross b c)).s = signedVolume a b c := by
  rw [dot_s_vec ha (isVector_cross hb hc)]
  rw [scalarProduct, cross, dual, ← GacalcProofs.G3.mul_assoc]
  show (dual (mul a (wedge b c))).s = _
  rw [dual_s, mul_biv_eq_inner_add_wedge ha (isBivector_wedge hb hc), signedVolume, wedge_assoc]
  simp only [add, (isVector_inner_of_isBivector ha (isBivector_wedge hb hc)).2.2.2.2, _root_.zero_add]

end GacalcProofs.G3
