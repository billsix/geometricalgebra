import GacalcProofs.G2
import GacalcProofs.G3
import GacalcProofs.Trig
import GacalcProofs.Cross
import GacalcProofs.NaturalBasis2D

/-! # Measures: area, volume, signed area (Williamson & Trotter 1979)

    gacalc's named measures (`measure.py`): `area a b = |a∧b|`, `volume a b c = |a∧b∧c|`, and the 2D
    `signed_area` = the oriented wedge coefficient. `signed_volume` is already covered
    (`Cross.scalarProduct_cross_eq_signedVolume = det[a,b,c]`). Kept squared to avoid `√`. The general `content`
    (`|a₁∧…∧aₖ|`, arbitrary `k`) waits on the general-`Gn` Lean layer; here area/volume are its `k=2,3`
    instances. -/
namespace GacalcProofs

namespace G3

/-- The **area** of the parallelogram on `a`, `b` = `|a ∧ b|` (gacalc `measure.area`). -/
noncomputable def area (a b : G3) : ℝ := magnitude (wedge a b)

/-- The **volume** of the parallelepiped on `a,b,c` = `|a ∧ b ∧ c|` (gacalc `measure.volume`). -/
noncomputable def volume (a b c : G3) : ℝ := magnitude (wedge (wedge a b) c)

/-- The trivector `a∧b∧c` carries only the `e₁₂₃` coefficient, so `|a∧b∧c|² = signedVolume²`. -/
theorem magnitudeSquared_wedge3_eq_signedVolume_sq {a b c : G3}
    (ha : IsVector a) (hb : IsVector b) (hc : IsVector c) :
    magnitudeSquared (wedge (wedge a b) c) = signedVolume a b c ^ 2 := by
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hbs, hb12, hb13, hb23, hb123⟩ := hb
  obtain ⟨hcs, hc12, hc13, hc23, hc123⟩ := hc
  simp only [magnitudeSquared, signedVolume, wedge_table, mul_table, reverse_table,
    has, ha12, ha13, ha23, ha123, hbs, hb12, hb13, hb23, hb123, hcs, hc12, hc13, hc23, hc123]
  ring

-- twin: GacalcProofs.G3.wedge_wedge_eq_signedVolume_smul
/-- **The wedge of three vectors is their signed volume times the unit of volume:**
    `w ∧ (p ∧ q) = signedVolume w p q * e₁₂₃`, sign included. -/
theorem wedge_wedge_eq_signedVolume_smul {w p q : G3}
    (hw : IsVector w) (hp : IsVector p) (hq : IsVector q) :
    wedge w (wedge p q) = smul (signedVolume w p q) e_123 := by
  rw [← wedge_assoc]
  obtain ⟨hws, hw12, hw13, hw23, hw123⟩ := hw
  obtain ⟨hps, hp12, hp13, hp23, hp123⟩ := hp
  obtain ⟨hqs, hq12, hq13, hq23, hq123⟩ := hq
  ext <;> simp [signedVolume, wedge_table, smul, e_123,
    hws, hw12, hw13, hw23, hw123, hps, hp12, hp13, hp23, hp123, hqs, hq12, hq13, hq23, hq123]

/-- `volume² = signedVolume²` — so `volume = |signedVolume| = |det[a,b,c]|`. -/
theorem volume_sq_vec {a b c : G3} (ha : IsVector a) (hb : IsVector b) (hc : IsVector c) :
    volume a b c ^ 2 = signedVolume a b c ^ 2 := by
  simp only [volume, magnitude]
  rw [Real.sq_sqrt (by rw [magnitudeSquared_wedge3_eq_signedVolume_sq ha hb hc]; exact sq_nonneg _)]
  exact magnitudeSquared_wedge3_eq_signedVolume_sq ha hb hc

-- The general `content |a₁∧…∧aₖ|`, for any number of vectors in any dimension, is
-- `Gn.wedgeList` in `GnWedgeList.lean` (`magnitude_wedgeList_cons`: base times height).
-- `area` (k=2) and `volume` (k=3) above are its concrete instances.

end G3

namespace G2

/-- The **area** of the parallelogram on `a`, `b` = `|a ∧ b|` (gacalc `measure.area`), the 2D twin of
    `G3.area`. -/
noncomputable def area (a b : G2) : ℝ := magnitude (wedge a b)

/-- The **signed area** (2D) = the oriented wedge coefficient (gacalc `signed_area`), i.e. the `e₁₂`
    part of `a ∧ b`. -/
noncomputable def signedArea (a b : G2) : ℝ := (wedge a b).c12

/-- The signed area of two vectors is the oriented determinant `a₁*b₂ − a₂*b₁`. -/
theorem signedArea_eq {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    signedArea a b = a.c1 * b.c2 - a.c2 * b.c1 := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  simp only [signedArea, wedge_table, has, ha12, hbs, hb12]; ring

/-- The bivector `a∧b` carries only the `e₁₂` coefficient, so `|a∧b|² = signedArea²` (the 2D twin of
    `G3.magnitudeSquared_wedge3_eq_signedVolume_sq`). -/
theorem magnitudeSquared_wedge_eq_signedArea_sq {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    magnitudeSquared (wedge a b) = signedArea a b ^ 2 := by
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  simp only [magnitudeSquared, signedArea, wedge_table, mul_table, reverse_table, has, ha12, hbs, hb12]; ring

/-- `area² = signedArea²` — so `area = |signedArea| = |det[a,b]|`. -/
theorem area_sq_vec {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    area a b ^ 2 = signedArea a b ^ 2 := by
  simp only [area, magnitude]
  rw [Real.sq_sqrt (by rw [magnitudeSquared_wedge_eq_signedArea_sq ha hb]; exact sq_nonneg _)]
  exact magnitudeSquared_wedge_eq_signedArea_sq ha hb

-- twin: GacalcProofs.G2.dot_wedge_eq_signedArea_smul_rot90
/-- **A vector dotted with a bivector, in the plane:** `v · (a ∧ b) = signedArea a b * rot90 v`, the
    vector turned a quarter turn, times the number in the bivector. -/
theorem dot_wedge_eq_signedArea_smul_rot90 {v a b : G2}
    (hv : IsVector v) (ha : IsVector a) (hb : IsVector b) :
    dot v (wedge a b) = smul (signedArea a b) (rot90 v) := by
  obtain ⟨_, hv12⟩ := hv
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  ext <;> simp [dot, inner, sum, rVectorPart, signedArea, rot90, vec, wedge_table, mul_table, add, zero, smul, one,
    e_1, e_2, e_12, hv12, has, ha12, hbs, hb12] <;> ring

-- twin: GacalcProofs.G2.reject_eq_signedArea_div_smul_rot90
/-- **The rejection in the plane is one number times the quarter turn of `a`:**
    `rej_a x = signedArea a x / |a|² * rot90 a`, for vectors with `|a|² ≠ 0`. -/
theorem reject_eq_signedArea_div_smul_rot90 {a x : G2} (ha : IsVector a) (hx : IsVector x)
    (han : magnitudeSquared a ≠ 0) :
    reject a x = smul (signedArea a x / magnitudeSquared a) (rot90 a) := by
  rw [eq_vec_of_isVector ha] at han ⊢
  rw [eq_vec_of_isVector hx]
  rw [magnitudeSquared_vec] at han ⊢
  rw [reject, inverse, magnitudeSquared_vec, reverse_vec]
  ext <;> simp only [signedArea, rot90, vec, wedge_table, mul_table, smul] <;> field_simp <;> ring

end G2

end GacalcProofs
