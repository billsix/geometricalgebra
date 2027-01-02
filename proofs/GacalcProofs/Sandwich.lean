import GacalcProofs.G2
import GacalcProofs.G3
import GacalcProofs.Versor2D
import GacalcProofs.Rotation3D

/-! # The versor sandwich is an isometry: it preserves lengths and angles (𝒢₂ and 𝒢₃)

    The scale-invariant sandwich `R*v*R⁻¹` (with `R⁻¹ = R̃ / |R|²`) by an even versor `R` — the
    rotations of the plane — preserves the dot product, hence lengths and angles. Proved here in 𝒢₂
    for a general even versor (`evenVersor s c = s + c*e₁₂`, the elements of 𝒢₂'s even subalgebra ≅ ℂ),
    and in 𝒢₃ for an even versor of that algebra, in the same shape. Uses the magnitude-squared (`scalarProduct`)
    form throughout to stay `√`-free. -/
namespace GacalcProofs.G2

/-- The inverse `R⁻¹ = R̃ / |R|²` (valid when `|R|² ≠ 0`). -/
noncomputable def inverse (a : G2) : G2 := smul (1 / magnitudeSquared a) (reverse a)

/-- The scale-invariant versor sandwich `R*v*R⁻¹`. -/
noncomputable def sandwich (r v : G2) : G2 := mul (mul r v) (inverse r)

/-- An **even versor** `s + c*e₁₂` — an element of 𝒢₂'s even subalgebra (≅ ℂ), the rotations. -/
def evenVersor (s c : ℝ) : G2 := ⟨s, 0, 0, c⟩

/-- `R` is an **even versor** (grades 0 and 2): its vector part vanishes — how "`R` is an even versor"
    is stated for an arbitrary `R : G2` (no versor subtype). An even versor need **not** be unit length;
    a *rotor* is a unit even versor — `IsRotor`, below. It is
    `Gn.IsEven` in coordinates (`Gn.isEven_iff_isEvenVersor_toG2`): in 𝒢₂ every nonzero even
    multivector is a product of vectors, so "even" and "versor" agree, as they do not from 𝒢₄ on. -/
def IsEvenVersor (R : G2) : Prop := R.c1 = 0 ∧ R.c2 = 0

/-- An even versor is the `evenVersor` of its own scalar and bivector coordinates — the bridge to the
    `evenVersor …` lemmas. -/
theorem eq_evenVersor_of_isEvenVersor {R : G2} (hR : IsEvenVersor R) : R = evenVersor R.s R.c12 := by
  obtain ⟨h1, h2⟩ := hR
  ext <;> simp only [evenVersor] <;> first | rfl | assumption

/-- A coordinate `evenVersor s c` is an even versor — lets a caller discharge the `IsEvenVersor`
    hypothesis of an object-level theorem when it holds a concrete `evenVersor`. -/
theorem isEvenVersor_evenVersor (s c : ℝ) : IsEvenVersor (evenVersor s c) := ⟨rfl, rfl⟩

/-- `|evenVersor s c|² = s² + c²`. -/
theorem magnitudeSquared_evenVersor (s c : ℝ) : magnitudeSquared (evenVersor s c) = s ^ 2 + c ^ 2 := by
  simp only [magnitudeSquared, evenVersor, mul_table, reverse_table]; ring

/-- `|a|² = a · ã`: `magnitudeSquared` is the scalar part of `a ã`, i.e. the dot with the reverse (definitional). -/
theorem magnitudeSquared_eq_scalarProduct_reverse (a : G2) : magnitudeSquared a = scalarProduct a (reverse a) := rfl

/-- `R*R̃ = |R|²*1` for an even versor `R` (object form) (2D): `R*R̃` is a pure scalar. Leaf, `ext <;> ring`. -/
theorem mul_reverse_self_of_isEvenVersor {R : G2} (hR : IsEvenVersor R) :
    mul R (reverse R) = smul (magnitudeSquared R) one := by
  obtain ⟨hR1, hR2⟩ := hR
  simp only [magnitudeSquared, mul_table, reverse_table, one, smul, hR1, hR2]
  ext <;> ring

/-- `R̃*R = |R|²*1` for an even versor `R` (2D) — the same scalar from the other side. -/
theorem reverse_mul_self_of_isEvenVersor {R : G2} (hR : IsEvenVersor R) :
    mul (reverse R) R = smul (magnitudeSquared R) one := by
  obtain ⟨hR1, hR2⟩ := hR
  simp only [magnitudeSquared, mul_table, reverse_table, one, smul, hR1, hR2]
  ext <;> ring

/-- **Conjugation by an even versor scales the scalar part:** `⟨R*X*R̃⟩₀ = |R|²*⟨X⟩₀` for ANY `X` (2D).
    The scalar part of a product is cyclic (`scalarProduct_comm` moves `R̃` to the front), then `R̃*R = |R|²*1`. -/
theorem scalarProduct_reverse_conj {R : G2} (hR : IsEvenVersor R) (X : G2) :
    scalarProduct (mul R X) (reverse R) = magnitudeSquared R * X.s := by
  rw [scalarProduct_comm]
  simp only [scalarProduct]
  rw [← GacalcProofs.G2.mul_assoc, reverse_mul_self_of_isEvenVersor hR, GacalcProofs.G2.smul_mul,
      GacalcProofs.G2.one_mul]
  simp only [smul]

/-- **The reverse sandwich scales the dot product by `|R|⁴`** (2D): `(R*u*R̃) · (R*v*R̃) = |R|⁴*(u · v)` for an
    even versor `R` and ANY `u`, `v` — no grade hypothesis, because the proof never looks at `u` or `v`:
    `(R*u*R̃)(R*v*R̃) = R u (R̃*R) v R̃ = |R|²*R (u v) R̃` by associativity and `R̃*R = |R|²*1`, then
    `scalarProduct_reverse_conj` on `X = u v`. The dot leaf behind `sandwich_preserves_scalarProduct`. -/
theorem scalarProduct_reverse_sandwich {R : G2} (hR : IsEvenVersor R) {u v : G2} :
    scalarProduct (mul (mul R u) (reverse R)) (mul (mul R v) (reverse R)) = magnitudeSquared R ^ 2 * scalarProduct u v := by
  have h : mul (mul (mul R u) (reverse R)) (mul (mul R v) (reverse R))
      = smul (magnitudeSquared R) (mul (mul R (mul u v)) (reverse R)) := by
    simp only [GacalcProofs.G2.mul_assoc]
    rw [← GacalcProofs.G2.mul_assoc (reverse R) R, reverse_mul_self_of_isEvenVersor hR,
        GacalcProofs.G2.smul_mul, GacalcProofs.G2.one_mul, GacalcProofs.G2.mul_smul,
        GacalcProofs.G2.mul_smul]
  have h2 : scalarProduct (mul (mul R u) (reverse R)) (mul (mul R v) (reverse R))
      = magnitudeSquared R * scalarProduct (mul R (mul u v)) (reverse R) := by
    simp only [scalarProduct]; rw [h]; simp only [smul]
  rw [h2, scalarProduct_reverse_conj hR]
  simp only [scalarProduct]; ring

-- twin: GacalcProofs.G2.sandwich_preserves_scalarProduct
/-- **The sandwich preserves the dot product** (object form, hence angles, 2D): for an even versor `R`
    with `|R|² ≠ 0` and ANY `u`, `v` (stated for vectors in the book; the identity needs no grade),
    `(R*u*R⁻¹) · (R*v*R⁻¹) = u · v`. Structural: pull the inverse's `1/|R|²` out of each factor
    (`mul_smul`), collect through the bilinear dot (`scalarProduct_smul_left/right`), apply
    `scalarProduct_reverse_sandwich`, then cancel. -/
theorem sandwich_preserves_scalarProduct {R : G2} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {u v : G2} :
    scalarProduct (sandwich R u) (sandwich R v) = scalarProduct u v := by
  simp only [sandwich, inverse, GacalcProofs.G2.mul_smul]
  rw [scalarProduct_smul_left, scalarProduct_smul_right, scalarProduct_reverse_sandwich hR]
  field_simp [hr]

/-- `magnitudeSquared` of a scalar multiple: `|k•a|² = k²|a|²` (2D). -/
theorem magnitudeSquared_smul (k : ℝ) (a : G2) : magnitudeSquared (smul k a) = k ^ 2 * magnitudeSquared a := by
  simp only [magnitudeSquared, smul, reverse_table, mul_table]; ring

/-- `|ã|² = |a|²` — the reverse preserves `magnitudeSquared` (the scalar part is symmetric). -/
theorem magnitudeSquared_reverse (a : G2) : magnitudeSquared (reverse a) = magnitudeSquared a := by
  rw [magnitudeSquared_eq_scalarProduct_reverse, reverse_reverse, scalarProduct_comm]; rfl

/-- The reverse pulls out scalars. -/
theorem reverse_smul (k : ℝ) (a : G2) : reverse (smul k a) = smul k (reverse a) := by
  simp only [reverse_table, smul]; ext <;> ring

-- twin: GacalcProofs.G2.mul_vec_inverse_self
/-- **A nonzero vector times its inverse is `1`** (𝒢₂): `a*a⁻¹ = 1`, because `a⁻¹ = ã/|a|² = a/|a|²` and
    `a*a = |a|²`. -/
theorem mul_vec_inverse_self {a : G2} (ha : IsVector a) (han : magnitudeSquared a ≠ 0) :
    mul a (inverse a) = one := by
  rw [inverse, GacalcProofs.G2.mul_smul, GacalcProofs.G2.reverse_of_isVector ha,
    GacalcProofs.G2.mul_vec_self ha]
  simp only [scalar, smul, one]
  ext <;> (try field_simp) <;> ring

/-- **The inverse is an involution:** `(a⁻¹)⁻¹ = a` for `|a|² ≠ 0`. -/
theorem inverse_inverse {a : G2} (ha : magnitudeSquared a ≠ 0) : inverse (inverse a) = a := by
  rw [inverse, inverse, reverse_smul, reverse_reverse, magnitudeSquared_smul, magnitudeSquared_reverse,
      GacalcProofs.G2.smul_smul]
  have h : 1 / ((1 / magnitudeSquared a) ^ 2 * magnitudeSquared a) * (1 / magnitudeSquared a) = 1 := by field_simp
  rw [h, GacalcProofs.G2.one_smul]

/-- `R⁻¹ R = 1` for an even versor with `|R|² ≠ 0`. -/
theorem inverse_mul_self_of_isEvenVersor {R : G2} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) :
    mul (inverse R) R = one := by
  rw [inverse, GacalcProofs.G2.smul_mul, reverse_mul_self_of_isEvenVersor hR,
      GacalcProofs.G2.smul_smul, one_div_mul_cancel hr, GacalcProofs.G2.one_smul]

/-- `R*R⁻¹ = 1` for an even versor with `|R|² ≠ 0`. -/
theorem mul_inverse_self_of_isEvenVersor {R : G2} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) :
    mul R (inverse R) = one := by
  rw [inverse, GacalcProofs.G2.mul_smul, mul_reverse_self_of_isEvenVersor hR,
      GacalcProofs.G2.smul_smul, one_div_mul_cancel hr, GacalcProofs.G2.one_smul]

/-! ## Rotors: unit even versors, for which the sandwich is `R*v*R̃`

    gacalc's vocabulary: a **versor** is even of any magnitude (`IsEvenVersor`; sandwich `R*v*R⁻¹`), a
    **rotor** is a *unit* versor, `|R|² = 1`. For a rotor `R⁻¹ = R̃/|R|² = R̃`, so the sandwich needs no
    division — the textbook `R*v*R̃`. Every `sandwich_preserves_*` theorem applies to a rotor unchanged
    (`magnitudeSquared_ne_zero_of_isRotor` discharges its `|R|² ≠ 0` guard); the headline
    `sandwich_eq_reverse_sandwich_of_isRotor` rewrites the inverse form into the reverse form. -/

/-- `R` is a **rotor**: an even versor of unit squared magnitude. It is
    `Gn.IsRotor` in coordinates (`Gn.isRotor_iff_isRotor_toG2`). -/
def IsRotor (R : G2) : Prop := IsEvenVersor R ∧ magnitudeSquared R = 1

/-- A rotor is invertible, `|R|² = 1 ≠ 0` — discharges the guard of every `sandwich_preserves_*`. -/
theorem magnitudeSquared_ne_zero_of_isRotor {R : G2} (hR : IsRotor R) : magnitudeSquared R ≠ 0 := by
  rw [hR.2]; exact one_ne_zero

/-- An even versor with `R*R̃ = 1` is a rotor — how a construction proven unit in the `R*R̃ = 1` form
    (the half-angle 2D rotor) enters the layer: `|R|²` is the scalar part of `R*R̃`. -/
theorem isRotor_of_mul_reverse_eq_one {R : G2} (hR : IsEvenVersor R) (h : mul R (reverse R) = one) :
    IsRotor R := ⟨hR, by simp only [magnitudeSquared, h, one]⟩

/-- **For a rotor the inverse IS the reverse:** `R⁻¹ = R̃/|R|² = R̃`. -/
theorem inverse_eq_reverse_of_isRotor {R : G2} (hR : IsRotor R) : inverse R = reverse R := by
  rw [inverse, hR.2, div_one, GacalcProofs.G2.one_smul]

/-- **The rotor sandwich is `R*v*R̃`** (headline): for a rotor the inverse sandwich `R*v*R⁻¹`
    (`sandwich`) equals the reverse sandwich, for ANY `v` — no division. Every `sandwich_preserves_*`
    statement transfers to the `R*v*R̃` form by rewriting with this. -/
theorem sandwich_eq_reverse_sandwich_of_isRotor {R : G2} (hR : IsRotor R) (v : G2) :
    sandwich R v = mul (mul R v) (reverse R) := by
  rw [sandwich, inverse_eq_reverse_of_isRotor hR]

/-- **The inverse sandwich undoes the sandwich:** `sandwich (inverse R) (sandwich R v) = v` for ANY
    `v` — `sandwich R⁻¹` is the inverse map of `sandwich R`, which is what
    `transforms.versor_rotation`'s `backward` relies on. Uses `(R⁻¹)⁻¹ = R` and `R⁻¹ R = 1`. -/
theorem sandwich_inverse_sandwich {R : G2} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) (v : G2) :
    sandwich (inverse R) (sandwich R v) = v := by
  simp only [sandwich]
  rw [inverse_inverse hr]
  simp only [GacalcProofs.G2.mul_assoc]
  rw [inverse_mul_self_of_isEvenVersor hR hr, GacalcProofs.G2.mul_one,
      ← GacalcProofs.G2.mul_assoc, inverse_mul_self_of_isEvenVersor hR hr, GacalcProofs.G2.one_mul]

/-- **The reverse sandwich scales the norm by `|R|⁴`** (2D): `|R*v*R̃|² = |R|⁴ |v|²` for an even versor
    `R` and ANY `v` (the versor norm is multiplicative through the reverse sandwich). Structural: `|X|²`
    is `X · X̃`, the reverse is an anti-automorphism (`R*v*R̃` reverses to `R ṽ R̃`), so this is
    `scalarProduct_reverse_sandwich` at `u = v`, `v = ṽ`. -/
theorem magnitudeSquared_reverse_sandwich {R : G2} (hR : IsEvenVersor R) {v : G2} :
    magnitudeSquared (mul (mul R v) (reverse R)) = magnitudeSquared R ^ 2 * magnitudeSquared v := by
  rw [magnitudeSquared_eq_scalarProduct_reverse (mul (mul R v) (reverse R)), reverse_mul, reverse_mul, reverse_reverse,
      ← GacalcProofs.G2.mul_assoc, scalarProduct_reverse_sandwich hR, magnitudeSquared_eq_scalarProduct_reverse v]

/-- **The sandwich preserves the squared magnitude** (object form, 2D): `|R*v*R⁻¹|² = |v|²` for ANY `v`. -/
theorem sandwich_preserves_magnitudeSquared {R : G2} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {v : G2} :
    magnitudeSquared (sandwich R v) = magnitudeSquared v := by
  rw [sandwich, inverse, GacalcProofs.G2.mul_smul, magnitudeSquared_smul, magnitudeSquared_reverse_sandwich hR]
  field_simp [hr]

/-- **The sandwich preserves the magnitude** (object form, 2D): `|R*v*R⁻¹| = |v|` for ANY `v`. -/
theorem magnitude_sandwich {R : G2} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {v : G2} :
    magnitude (sandwich R v) = magnitude v := by
  simp only [magnitude]
  rw [sandwich_preserves_magnitudeSquared hR hr]

/-- The from-vectors versor `b*a + |a|*|b|` is even (𝒢₂), so `R*R̃ = |R|²*1` and `R*R⁻¹ = 1` follow from the
    general even-versor lemmas. -/
theorem isEvenVersor_versorFromVectors {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    IsEvenVersor (versorFromVectors a b) := by
  obtain ⟨ha_s, ha_c12⟩ := ha
  obtain ⟨hb_s, hb_c12⟩ := hb
  refine ⟨?_, ?_⟩ <;>
    simp only [versorFromVectors, add, mul_table, smul, one, ha_s, ha_c12, hb_s, hb_c12] <;> ring

/-- **The versor from `a, b` carries `a` to `b`** in 𝒢₂: `R*a*R⁻¹ = (|a|/|b|)*b` (angle-free) — the
    2D twin of `Rotation3D`'s `sandwich_carries_from_to`, same assembly. In 𝒢₂ the plane is the whole
    space, so this is the whole rotation. Needs `|b| ≠ 0`, `|R|² ≠ 0`. Structural: `R a = |a|*h`,
    `b R = |b|*h`, `R*R̃ = |R|²*1`; getter-native (no coordinate scaffold). -/
theorem sandwich_carries_from_to {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (hbn : magnitude b ≠ 0) (hr : magnitudeSquared (versorFromVectors a b) ≠ 0) :
    sandwich (versorFromVectors a b) a = smul (magnitude a / magnitude b) b := by
  have hbis : halfwayVector a b = smul (1 / magnitude b) (mul b (versorFromVectors a b)) := by
    rw [from_mul_versor_eq_halfwayVector hb, GacalcProofs.G2.smul_smul, one_div_mul_cancel hbn,
        GacalcProofs.G2.one_smul]
  have hkey : mul (halfwayVector a b) (inverse (versorFromVectors a b)) = smul (1 / magnitude b) b := by
    rw [hbis, GacalcProofs.G2.smul_mul, inverse, GacalcProofs.G2.mul_smul,
        GacalcProofs.G2.mul_assoc, mul_reverse_self_of_isEvenVersor (isEvenVersor_versorFromVectors ha hb),
        GacalcProofs.G2.mul_smul,
        GacalcProofs.G2.mul_one, GacalcProofs.G2.smul_smul, GacalcProofs.G2.smul_smul]
    congr 1
    field_simp
  rw [sandwich, versor_mul_from_eq_halfwayVector ha, GacalcProofs.G2.smul_mul, hkey,
      GacalcProofs.G2.smul_smul, mul_one_div]

/-- **The reverse-sandwich is an outermorphism up to `|R|²`** (2D): `(R*u*R̃) ∧ (R*v*R̃) = |R|²*R*(u∧v)*R̃`.
    A pure polynomial identity (atomic `magnitudeSquared R`) — the unnormalized core of the 2D
    `sandwich_preserves_wedge`. -/
theorem wedge_reverse_sandwich {R : G2} (hR : IsEvenVersor R) {u v : G2} :
    wedge (mul (mul R u) (reverse R)) (mul (mul R v) (reverse R))
      = smul (magnitudeSquared R) (mul (mul R (wedge u v)) (reverse R)) := by
  obtain ⟨hR1, hR2⟩ := hR
  simp only [magnitudeSquared, wedge_table, mul_table, reverse_table, smul, hR1, hR2]
  ext <;> ring

/-- **The sandwich preserves the outer product** (object form, 2D outermorphism):
    `(R*u*R⁻¹) ∧ (R*v*R⁻¹) = R*(u∧v)*R⁻¹` for an even versor `R` with `|R|² ≠ 0` and ANY `u`, `v`.
    In 𝒢₂ the wedge is the pseudoscalar (signed area), so this is "a rotation preserves signed area." -/
theorem sandwich_preserves_wedge {R : G2} (hR : IsEvenVersor R) {u v : G2} :
    wedge (sandwich R u) (sandwich R v) = sandwich R (wedge u v) := by
  simp only [sandwich, inverse, GacalcProofs.G2.mul_smul, GacalcProofs.G2.wedge_smul_left,
             GacalcProofs.G2.wedge_smul_right, GacalcProofs.G2.smul_smul]
  rw [wedge_reverse_sandwich hR, GacalcProofs.G2.smul_smul]
  congr 1
  field_simp

/-- **The reverse sandwich scales the wedge's norm by `|R|²`** (2D): `|R*(u∧v)*R̃|² = |R|⁴*|u∧v|²`,
    stated on the pseudoscalar `u∧v` itself (atomic `magnitudeSquared R`). Pure polynomial. -/
theorem magnitudeSquared_reverse_sandwich_wedge {R : G2} (hR : IsEvenVersor R) {u v : G2} :
    magnitudeSquared (mul (mul R (wedge u v)) (reverse R)) = magnitudeSquared R ^ 2 * magnitudeSquared (wedge u v) := by
  obtain ⟨hR1, hR2⟩ := hR
  simp only [magnitudeSquared, wedge_table, mul_table, reverse_table, hR1, hR2]
  ring

/-- **The sandwich preserves the wedge's squared magnitude** (object form, 2D): `|R*(u∧v)*R⁻¹|² = |u∧v|²`
    for an even versor `R` with `|R|² ≠ 0` and ANY `u`, `v` — a rotation preserves signed area. -/
theorem sandwich_preserves_magnitudeSquared_of_wedge {R : G2} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0)
    {u v : G2} :
    magnitudeSquared (sandwich R (wedge u v)) = magnitudeSquared (wedge u v) := by
  rw [sandwich, inverse, GacalcProofs.G2.mul_smul, magnitudeSquared_smul, magnitudeSquared_reverse_sandwich_wedge hR]
  field_simp [hr]

end GacalcProofs.G2

namespace GacalcProofs.G3

/-- The inverse `R⁻¹ = R̃ / |R|²` (valid when `|R|² ≠ 0`). -/
noncomputable def inverse (a : G3) : G3 := smul (1 / magnitudeSquared a) (reverse a)

/-- The scale-invariant versor sandwich `R*v*R⁻¹`. -/
noncomputable def sandwich (r v : G3) : G3 := mul (mul r v) (inverse r)

/-- An **even versor** `s + c₁₂*e₁₂ + c₁₃*e₁₃ + c₂₃*e₂₃` — an element of 𝒢₃'s even subalgebra
    (≅ the quaternions), whose nonzero elements are exactly the rotations via `R*v*R⁻¹`. -/
def evenVersor (s c12 c13 c23 : ℝ) : G3 := ⟨s, 0, 0, 0, c12, c13, c23, 0⟩

/-- `R` is an **even versor** (grades 0 and 2): its vector and pseudoscalar parts vanish — how "`R` is an
    even versor" is stated for an arbitrary `R : G3`. An even versor need **not** be unit length; a *rotor*
    is a unit even versor — `IsRotor`, below. It is
    `Gn.IsEven` in coordinates (`Gn.isEven_iff_isEvenVersor_toG3`): in 𝒢₃ every nonzero even
    multivector is a product of vectors, so "even" and "versor" agree, as they do not from 𝒢₄ on. -/
def IsEvenVersor (R : G3) : Prop := R.c1 = 0 ∧ R.c2 = 0 ∧ R.c3 = 0 ∧ R.c123 = 0

/-- An even versor is the `evenVersor` of its own scalar and bivector coordinates — the bridge to the
    `evenVersor …` lemmas. -/
theorem eq_evenVersor_of_isEvenVersor {R : G3} (hR : IsEvenVersor R) :
    R = evenVersor R.s R.c12 R.c13 R.c23 := by
  obtain ⟨h1, h2, h3, h123⟩ := hR
  ext <;> simp only [evenVersor] <;> first | rfl | assumption

/-- A coordinate `evenVersor s c₁₂ c₁₃ c₂₃` is an even versor — lets a caller discharge the
    `IsEvenVersor` hypothesis of an object-level theorem when it holds a concrete `evenVersor`. -/
theorem isEvenVersor_evenVersor (s c12 c13 c23 : ℝ) :
    IsEvenVersor (evenVersor s c12 c13 c23) := ⟨rfl, rfl, rfl, rfl⟩

/-- `|evenVersor s c₁₂ c₁₃ c₂₃|² = s² + c₁₂² + c₁₃² + c₂₃²`. -/
theorem magnitudeSquared_evenVersor (s c12 c13 c23 : ℝ) :
    magnitudeSquared (evenVersor s c12 c13 c23) = s ^ 2 + c12 ^ 2 + c13 ^ 2 + c23 ^ 2 := by
  simp only [magnitudeSquared, evenVersor, mul_table, reverse_table]; ring

/-- **Leaf:** `|B|² = p² + q² + r²` for a bivector `B = p*e₁₂ + q*e₁₃ + r*e₂₃`. Reuse instead of
    re-deriving inline. -/
theorem magnitudeSquared_biv (p q r : ℝ) : magnitudeSquared (bivector p q r) = p ^ 2 + q ^ 2 + r ^ 2 := by
  simp only [magnitudeSquared, bivector, zero, mul_table, reverse_table]; ring

/-- `T T̃ = |T|²*1` for a trivector (pseudoscalar) `T` (object form). -/
theorem mul_triv_reverse_self {T : G3} (hT : IsTrivector T) :
    mul T (reverse T) = smul (magnitudeSquared T) one := by
  obtain ⟨hTs, _, _, _, hT12, hT13, hT23⟩ := hT
  simp only [magnitudeSquared, mul_table, reverse_table, one, smul, hTs, hT12, hT13, hT23]
  ext <;> ring

/-- `T T⁻¹ = 1` for a trivector `T` with `|T|² ≠ 0` (object form). -/
theorem mul_triv_inverse_self {T : G3} (hT : IsTrivector T) (hTn : magnitudeSquared T ≠ 0) :
    mul T (inverse T) = one := by
  rw [inverse, GacalcProofs.G3.mul_smul, mul_triv_reverse_self hT, GacalcProofs.G3.smul_smul,
      one_div_mul_cancel hTn, GacalcProofs.G3.one_smul]

/-- **Reverse is an anti-automorphism:** `(a b)~ = b~ a~`. General (no evenness needed). -/
theorem reverse_mul (a b : G3) : reverse (mul a b) = mul (reverse b) (reverse a) := by
  simp only [reverse_table, mul_table]; ext <;> ring

/-- `|a|² = a · ã`: `magnitudeSquared` is the scalar part of `a ã`, i.e. the dot with the reverse (definitional). -/
theorem magnitudeSquared_eq_scalarProduct_reverse (a : G3) : magnitudeSquared a = scalarProduct a (reverse a) := rfl

/-- `R*R̃ = |R|²*1` for an even versor `R` (object form): `R*R̃` is a pure scalar. Leaf, `ext <;> ring`. -/
theorem mul_reverse_self_of_isEvenVersor {R : G3} (hR : IsEvenVersor R) :
    mul R (reverse R) = smul (magnitudeSquared R) one := by
  obtain ⟨hR1, hR2, hR3, hR123⟩ := hR
  simp only [magnitudeSquared, mul_table, reverse_table, one, smul, hR1, hR2, hR3, hR123]
  ext <;> ring

/-- `R̃*R = |R|²*1` for an even versor `R` — the same scalar from the other side. -/
theorem reverse_mul_self_of_isEvenVersor {R : G3} (hR : IsEvenVersor R) :
    mul (reverse R) R = smul (magnitudeSquared R) one := by
  obtain ⟨hR1, hR2, hR3, hR123⟩ := hR
  simp only [magnitudeSquared, mul_table, reverse_table, one, smul, hR1, hR2, hR3, hR123]
  ext <;> ring

/-- **Conjugation by an even versor scales the scalar part:** `⟨R*X*R̃⟩₀ = |R|²*⟨X⟩₀` for ANY `X`.
    The scalar part of a product is cyclic (`scalarProduct_comm` moves `R̃` to the front), then `R̃*R = |R|²*1`. -/
theorem scalarProduct_reverse_conj {R : G3} (hR : IsEvenVersor R) (X : G3) :
    scalarProduct (mul R X) (reverse R) = magnitudeSquared R * X.s := by
  rw [scalarProduct_comm]
  simp only [scalarProduct]
  rw [← GacalcProofs.G3.mul_assoc, reverse_mul_self_of_isEvenVersor hR, GacalcProofs.G3.smul_mul,
      GacalcProofs.G3.one_mul]
  simp only [smul]

/-- **The reverse sandwich scales the dot product by `|R|⁴`**: `(R*u*R̃) · (R*v*R̃) = |R|⁴*(u · v)` for an
    even versor `R` and ANY `u`, `v` — no grade hypothesis, because the proof never looks at `u` or `v`:
    `(R*u*R̃)(R*v*R̃) = R u (R̃*R) v R̃ = |R|²*R (u v) R̃` by associativity and `R̃*R = |R|²*1`, then
    `scalarProduct_reverse_conj` on `X = u v`. The dot leaf behind `sandwich_preserves_scalarProduct`. -/
theorem scalarProduct_reverse_sandwich {R : G3} (hR : IsEvenVersor R) {u v : G3} :
    scalarProduct (mul (mul R u) (reverse R)) (mul (mul R v) (reverse R)) = magnitudeSquared R ^ 2 * scalarProduct u v := by
  have h : mul (mul (mul R u) (reverse R)) (mul (mul R v) (reverse R))
      = smul (magnitudeSquared R) (mul (mul R (mul u v)) (reverse R)) := by
    simp only [GacalcProofs.G3.mul_assoc]
    rw [← GacalcProofs.G3.mul_assoc (reverse R) R, reverse_mul_self_of_isEvenVersor hR,
        GacalcProofs.G3.smul_mul, GacalcProofs.G3.one_mul, GacalcProofs.G3.mul_smul,
        GacalcProofs.G3.mul_smul]
  have h2 : scalarProduct (mul (mul R u) (reverse R)) (mul (mul R v) (reverse R))
      = magnitudeSquared R * scalarProduct (mul R (mul u v)) (reverse R) := by
    simp only [scalarProduct]; rw [h]; simp only [smul]
  rw [h2, scalarProduct_reverse_conj hR]
  simp only [scalarProduct]; ring

-- twin: GacalcProofs.G3.sandwich_preserves_scalarProduct
/-- **The sandwich preserves the dot product** (object form, hence angles): for an even versor `R` with
    `|R|² ≠ 0` and ANY `u`, `v` (stated for vectors in the book; the identity needs no grade),
    `(R*u*R⁻¹) · (R*v*R⁻¹) = u · v`. Structural: pull the inverse's `1/|R|²` out of each factor
    (`mul_smul`), collect through the bilinear dot (`scalarProduct_smul_left/right`), apply
    `scalarProduct_reverse_sandwich`, then cancel `(1/|R|²)²*|R|⁴ = 1`. -/
theorem sandwich_preserves_scalarProduct {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {u v : G3} :
    scalarProduct (sandwich R u) (sandwich R v) = scalarProduct u v := by
  simp only [sandwich, inverse, GacalcProofs.G3.mul_smul]
  rw [scalarProduct_smul_left, scalarProduct_smul_right, scalarProduct_reverse_sandwich hR]
  field_simp [hr]

/-- The from-vectors versor `b*a + |a|*|b|` is even (𝒢₃), so `R*R̃ = |R|²*1` and `R*R⁻¹ = 1` follow from the
    general even-versor lemmas (`mul_reverse_self_of_isEvenVersor`, `mul_inverse_self_of_isEvenVersor`). -/
theorem isEvenVersor_versorFromVectors {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    IsEvenVersor (versorFromVectors a b) := by
  obtain ⟨ha_s, ha_c12, ha_c13, ha_c23, ha_c123⟩ := ha
  obtain ⟨hb_s, hb_c12, hb_c13, hb_c23, hb_c123⟩ := hb
  refine ⟨?_, ?_, ?_, ?_⟩ <;>
    simp only [versorFromVectors, add, mul_table, smul, one, ha_s, ha_c12, ha_c13, ha_c23, ha_c123,
      hb_s, hb_c12, hb_c13, hb_c23, hb_c123] <;> ring

theorem mul_biv_reverse_self {B : G3} (hB : IsBivector B) :
    mul B (reverse B) = smul (magnitudeSquared B) one := by
  obtain ⟨_, hB1, hB2, hB3, hB123⟩ := hB
  simp only [magnitudeSquared, mul_table, reverse_table, one, smul, hB1, hB2, hB3, hB123]
  ext <;> ring

theorem mul_biv_inverse_self {B : G3} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0) :
    mul B (inverse B) = one := by
  rw [inverse, GacalcProofs.G3.mul_smul, mul_biv_reverse_self hB, GacalcProofs.G3.smul_smul,
      one_div_mul_cancel hBn, GacalcProofs.G3.one_smul]

/-- **The versor from `a, b` carries `a` to `b`**: `R*a*R⁻¹ = (|a|/|b|)*b` (angle-free). The
    scale-invariant sandwich sends the from-vector to the to-vector, scaled to length `|a|` (the
    rotation preserves length, so `a` of length `|a|` lands on `b̂` at length `|a|`). Assembled from
    `R a = |a|*h`, `b R = |b|*h`, `R*R̃ = |R|²*1`. Needs `|b| ≠ 0`, `|R|² ≠ 0`. Getter-native (no
    coordinate scaffold). -/
theorem sandwich_carries_from_to {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (hbn : magnitude b ≠ 0) (hr : magnitudeSquared (versorFromVectors a b) ≠ 0) :
    sandwich (versorFromVectors a b) a = smul (magnitude a / magnitude b) b := by
  -- The bisector expressed via `b R` (from `b R = |b|*h`, undone with |b| ≠ 0).
  have hbis : halfwayVector a b = smul (1 / magnitude b) (mul b (versorFromVectors a b)) := by
    rw [from_mul_versor_eq_halfwayVector hb, GacalcProofs.G3.smul_smul, one_div_mul_cancel hbn,
        GacalcProofs.G3.one_smul]
  -- The heart: h R⁻¹ = (1/|b|)*b, via associativity + R R̃ = |R|² + mul_one.
  have hkey : mul (halfwayVector a b) (inverse (versorFromVectors a b)) = smul (1 / magnitude b) b := by
    rw [hbis, GacalcProofs.G3.smul_mul, inverse, GacalcProofs.G3.mul_smul,
        GacalcProofs.G3.mul_assoc, mul_reverse_self_of_isEvenVersor (isEvenVersor_versorFromVectors ha hb),
        GacalcProofs.G3.mul_smul,
        GacalcProofs.G3.mul_one, GacalcProofs.G3.smul_smul, GacalcProofs.G3.smul_smul]
    congr 1
    field_simp
  -- Assemble: sandwich R a = |a|*(h R⁻¹) = |a|*(1/|b|)*b = (|a|/|b|)*b.
  rw [sandwich, versor_mul_from_eq_halfwayVector ha, GacalcProofs.G3.smul_mul, hkey,
      GacalcProofs.G3.smul_smul, mul_one_div]

/-- `magnitudeSquared` of a scalar multiple: `|k•a|² = k²|a|²`. -/
theorem magnitudeSquared_smul (k : ℝ) (a : G3) : magnitudeSquared (smul k a) = k ^ 2 * magnitudeSquared a := by
  simp only [magnitudeSquared, smul, reverse_table, mul_table]; ring

/-- `|ã|² = |a|²` — the reverse preserves `magnitudeSquared` (the scalar part is symmetric). -/
theorem magnitudeSquared_reverse (a : G3) : magnitudeSquared (reverse a) = magnitudeSquared a := by
  rw [magnitudeSquared_eq_scalarProduct_reverse, reverse_reverse, scalarProduct_comm]; rfl

/-- The reverse pulls out scalars. -/
theorem reverse_smul (k : ℝ) (a : G3) : reverse (smul k a) = smul k (reverse a) := by
  simp only [reverse_table, smul]; ext <;> ring

/-- **The inverse is an involution:** `(a⁻¹)⁻¹ = a` for `|a|² ≠ 0`. -/
theorem inverse_inverse {a : G3} (ha : magnitudeSquared a ≠ 0) : inverse (inverse a) = a := by
  rw [inverse, inverse, reverse_smul, reverse_reverse, magnitudeSquared_smul, magnitudeSquared_reverse,
      GacalcProofs.G3.smul_smul]
  have h : 1 / ((1 / magnitudeSquared a) ^ 2 * magnitudeSquared a) * (1 / magnitudeSquared a) = 1 := by field_simp
  rw [h, GacalcProofs.G3.one_smul]

/-- `R⁻¹ R = 1` for an even versor with `|R|² ≠ 0`. -/
theorem inverse_mul_self_of_isEvenVersor {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) :
    mul (inverse R) R = one := by
  rw [inverse, GacalcProofs.G3.smul_mul, reverse_mul_self_of_isEvenVersor hR,
      GacalcProofs.G3.smul_smul, one_div_mul_cancel hr, GacalcProofs.G3.one_smul]

/-- `R*R⁻¹ = 1` for an even versor with `|R|² ≠ 0`. -/
theorem mul_inverse_self_of_isEvenVersor {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) :
    mul R (inverse R) = one := by
  rw [inverse, GacalcProofs.G3.mul_smul, mul_reverse_self_of_isEvenVersor hR,
      GacalcProofs.G3.smul_smul, one_div_mul_cancel hr, GacalcProofs.G3.one_smul]

/-! ## Rotors: unit even versors, for which the sandwich is `R*v*R̃`

    gacalc's vocabulary: a **versor** is even of any magnitude (`IsEvenVersor`; sandwich `R*v*R⁻¹`), a
    **rotor** is a *unit* versor, `|R|² = 1`. For a rotor `R⁻¹ = R̃/|R|² = R̃`, so the sandwich needs no
    division — the textbook `R*v*R̃`. Every `sandwich_preserves_*` theorem applies to a rotor unchanged
    (`magnitudeSquared_ne_zero_of_isRotor` discharges its `|R|² ≠ 0` guard); the headline
    `sandwich_eq_reverse_sandwich_of_isRotor` rewrites the inverse form into the reverse form. -/

/-- `R` is a **rotor**: an even versor of unit squared magnitude. It is
    `Gn.IsRotor` in coordinates (`Gn.isRotor_iff_isRotor_toG3`). -/
def IsRotor (R : G3) : Prop := IsEvenVersor R ∧ magnitudeSquared R = 1

/-- A rotor is invertible, `|R|² = 1 ≠ 0` — discharges the guard of every `sandwich_preserves_*`. -/
theorem magnitudeSquared_ne_zero_of_isRotor {R : G3} (hR : IsRotor R) : magnitudeSquared R ≠ 0 := by
  rw [hR.2]; exact one_ne_zero

/-- An even versor with `R*R̃ = 1` is a rotor — how a construction proven unit in the `R*R̃ = 1` form
    (the half-angle 2D rotor) enters the layer: `|R|²` is the scalar part of `R*R̃`. -/
theorem isRotor_of_mul_reverse_eq_one {R : G3} (hR : IsEvenVersor R) (h : mul R (reverse R) = one) :
    IsRotor R := ⟨hR, by simp only [magnitudeSquared, h, one]⟩

/-- **For a rotor the inverse IS the reverse:** `R⁻¹ = R̃/|R|² = R̃`. -/
theorem inverse_eq_reverse_of_isRotor {R : G3} (hR : IsRotor R) : inverse R = reverse R := by
  rw [inverse, hR.2, div_one, GacalcProofs.G3.one_smul]

/-- **The rotor sandwich is `R*v*R̃`** (headline): for a rotor the inverse sandwich `R*v*R⁻¹`
    (`sandwich`) equals the reverse sandwich, for ANY `v` — no division. Every `sandwich_preserves_*`
    statement transfers to the `R*v*R̃` form by rewriting with this. -/
theorem sandwich_eq_reverse_sandwich_of_isRotor {R : G3} (hR : IsRotor R) (v : G3) :
    sandwich R v = mul (mul R v) (reverse R) := by
  rw [sandwich, inverse_eq_reverse_of_isRotor hR]

/-- **The inverse sandwich undoes the sandwich:** `sandwich (inverse R) (sandwich R v) = v` for ANY
    `v` — `sandwich R⁻¹` is the inverse map of `sandwich R`, which is what
    `transforms.versor_rotation`'s `backward` relies on. Uses `(R⁻¹)⁻¹ = R` and `R⁻¹ R = 1`. -/
theorem sandwich_inverse_sandwich {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) (v : G3) :
    sandwich (inverse R) (sandwich R v) = v := by
  simp only [sandwich]
  rw [inverse_inverse hr]
  simp only [GacalcProofs.G3.mul_assoc]
  rw [inverse_mul_self_of_isEvenVersor hR hr, GacalcProofs.G3.mul_one,
      ← GacalcProofs.G3.mul_assoc, inverse_mul_self_of_isEvenVersor hR hr, GacalcProofs.G3.one_mul]

/-- **The reverse sandwich scales the norm by `|R|⁴`**: `|R*v*R̃|² = |R|⁴ |v|²` for an even versor
    `R` and ANY `v` (the versor norm is multiplicative through the reverse sandwich). Structural: `|X|²`
    is `X · X̃`, the reverse is an anti-automorphism (`R*v*R̃` reverses to `R ṽ R̃`), so this is
    `scalarProduct_reverse_sandwich` at `u = v`, `v = ṽ`. -/
theorem magnitudeSquared_reverse_sandwich {R : G3} (hR : IsEvenVersor R) {v : G3} :
    magnitudeSquared (mul (mul R v) (reverse R)) = magnitudeSquared R ^ 2 * magnitudeSquared v := by
  rw [magnitudeSquared_eq_scalarProduct_reverse (mul (mul R v) (reverse R)), reverse_mul, reverse_mul, reverse_reverse,
      ← GacalcProofs.G3.mul_assoc, scalarProduct_reverse_sandwich hR, magnitudeSquared_eq_scalarProduct_reverse v]

/-- **The sandwich preserves the squared magnitude** (object form): `|R*v*R⁻¹|² = |v|²` for ANY `v` — the
    inverse sandwich is an isometry. Structural: factor the inverse's scalar (`mul_smul`), scale by
    `magnitudeSquared_smul`, use `|R*v*R̃|² = |R|⁴|v|²`, then cancel `(1/|R|²)²*|R|⁴ = 1` (`|R|² ≠ 0`). -/
theorem sandwich_preserves_magnitudeSquared {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {v : G3} :
    magnitudeSquared (sandwich R v) = magnitudeSquared v := by
  rw [sandwich, inverse, GacalcProofs.G3.mul_smul, magnitudeSquared_smul, magnitudeSquared_reverse_sandwich hR]
  field_simp [hr]

/-- **The sandwich preserves the magnitude** (object form): `|R*v*R⁻¹| = |v|` for ANY `v`. -/
theorem magnitude_sandwich {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {v : G3} :
    magnitude (sandwich R v) = magnitude v := by
  simp only [magnitude]
  rw [sandwich_preserves_magnitudeSquared hR hr]

/-- **The reverse-sandwich is an outermorphism up to `|R|²`:** `(R*u*R̃) ∧ (R*v*R̃) = |R|²*R (u∧v) R̃`.
    A pure polynomial identity (no division) — the unnormalized core of `sandwich_preserves_wedge`, the
    outer-product twin of `magnitudeSquared_reverse_sandwich`. -/
theorem wedge_reverse_sandwich {R : G3} (hR : IsEvenVersor R) {u v : G3} :
    wedge (mul (mul R u) (reverse R)) (mul (mul R v) (reverse R))
      = smul (magnitudeSquared R) (mul (mul R (wedge u v)) (reverse R)) := by
  obtain ⟨hR1, hR2, hR3, hR123⟩ := hR
  simp only [magnitudeSquared, wedge_table, mul_table, reverse_table, smul, hR1, hR2, hR3, hR123]
  ext <;> ring

/-- **The sandwich preserves the outer product** (object form, the *outermorphism* property):
    `(R*u*R⁻¹) ∧ (R*v*R⁻¹) = R (u ∧ v) R⁻¹` for an even versor `R` with `|R|² ≠ 0` and ANY `u`, `v`.
    Since it is multiplicative and grade-preserving, it carries the plane bivector `u ∧ v` intact
    (orientation included) — the outer-product analogue of `sandwich_preserves_scalarProduct`, and the leaf behind
    sine / oriented-angle preservation. Structural: pull the inverse's `1/|R|²` out of each factor
    (`mul_smul`), collect the scalars through the bilinear wedge, apply `wedge_reverse_sandwich`, then
    `(1/|R|²)²*|R|² = 1/|R|²`. -/
theorem sandwich_preserves_wedge {R : G3} (hR : IsEvenVersor R) {u v : G3} :
    wedge (sandwich R u) (sandwich R v) = sandwich R (wedge u v) := by
  simp only [sandwich, inverse, GacalcProofs.G3.mul_smul, GacalcProofs.G3.wedge_smul_left,
             GacalcProofs.G3.wedge_smul_right, GacalcProofs.G3.smul_smul]
  rw [wedge_reverse_sandwich hR, GacalcProofs.G3.smul_smul]
  congr 1
  field_simp

/-- **The reverse sandwich scales the wedge's norm by `|R|²`:** `|R (u∧v) R̃|² = |R|⁴ |u∧v|²` for an
    even versor — the grade-2 twin of `magnitudeSquared_reverse_sandwich`, stated on the plane bivector `u∧v`
    itself (not a raw coordinate literal). Pure polynomial. -/
theorem magnitudeSquared_reverse_sandwich_wedge {R : G3} (hR : IsEvenVersor R) {u v : G3} :
    magnitudeSquared (mul (mul R (wedge u v)) (reverse R)) = magnitudeSquared R ^ 2 * magnitudeSquared (wedge u v) := by
  obtain ⟨hR1, hR2, hR3, hR123⟩ := hR
  simp only [magnitudeSquared, wedge_table, mul_table, reverse_table, hR1, hR2, hR3, hR123]
  ring

/-- **The sandwich preserves the wedge's squared magnitude** (object form): `|R (u∧v) R⁻¹|² = |u∧v|²` — a
    rotation is an isometry on the plane bivector too, not just on vectors (ANY `u`, `v`). Same structural
    shape as `sandwich_preserves_magnitudeSquared`, over `magnitudeSquared_reverse_sandwich_wedge`. -/
theorem sandwich_preserves_magnitudeSquared_of_wedge {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0)
    {u v : G3} :
    magnitudeSquared (sandwich R (wedge u v)) = magnitudeSquared (wedge u v) := by
  rw [sandwich, inverse, GacalcProofs.G3.mul_smul, magnitudeSquared_smul, magnitudeSquared_reverse_sandwich_wedge hR]
  field_simp [hr]

/-- The sandwich is **linear** in the rotated vector: it distributes over addition. -/
theorem sandwich_add (r u v : G3) : sandwich r (add u v) = add (sandwich r u) (sandwich r v) := by
  simp only [sandwich]; rw [GacalcProofs.G3.mul_add, GacalcProofs.G3.add_mul]

/-- The sandwich is **linear** in the rotated vector: it pulls out scalars. -/
theorem sandwich_smul (k : ℝ) (r v : G3) : sandwich r (smul k v) = smul k (sandwich r v) := by
  simp only [sandwich]; rw [GacalcProofs.G3.mul_smul, GacalcProofs.G3.smul_mul]

/-- The sandwich is **linear** in the rotated vector: it distributes over subtraction. -/
theorem sandwich_sub (r u v : G3) : sandwich r (sub u v) = sub (sandwich r u) (sandwich r v) := by
  simp only [sandwich]; rw [GacalcProofs.G3.mul_sub, GacalcProofs.G3.sub_mul]

/-- **The sandwich of a vector by an even versor stays a vector** — grade-preserving (the scalar,
    bivector and pseudoscalar parts of `R*v*R⁻¹` all vanish), for any even versor `R` and vector `v`
    (no `|R|² ≠ 0` needed: each vanishing part is `(1/|R|²)*0`). -/
theorem sandwich_evenVersor_vec_isVector {R : G3} (hR : IsEvenVersor R) {v : G3} (hv : IsVector v) :
    IsVector (sandwich R v) := by
  rw [eq_evenVersor_of_isEvenVersor hR, eq_vec_of_isVector hv]
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;>
    simp only [sandwich, inverse, evenVersor, mul_table, reverse_table, smul, vec] <;> ring

/-- **The from-vectors versor is an even versor** — `versorFromVectors a b = evenVersor …`, its scalar
    part `b*a + |a|*|b|` and its bivector part `b∧a`. This bridge lets the general `evenVersor` results
    (isometry, fixed bivector, fixed normal) apply to the actual a→b rotation. -/
theorem versorFromVectors_eq_evenVersor (a1 a2 a3 b1 b2 b3 : ℝ) :
    versorFromVectors (vec a1 a2 a3) (vec b1 b2 b3)
      = evenVersor (b1 * a1 + b2 * a2 + b3 * a3 + magnitude (vec a1 a2 a3) * magnitude (vec b1 b2 b3))
          (b1 * a2 - b2 * a1) (b1 * a3 - b3 * a1) (b2 * a3 - b3 * a2) := by
  simp only [versorFromVectors, evenVersor, mul_table, add, smul, one, vec]; ext <;> ring

/-- **What commutes with a rotation is fixed by it:** if `R x = x R` then `R x R⁻¹ = x`, because `x`
    rides through `R R⁻¹ = 1`. Needs `|R|² ≠ 0` so the inverse exists. -/
theorem sandwich_of_commute {R x : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0)
    (h : mul R x = mul x R) : sandwich R x = x := by
  rw [sandwich, h, mul_assoc, mul_inverse_self_of_isEvenVersor hR hr, mul_one]

/-- An even versor `R = s + B` commutes with its own plane bivector `B = p*e₁₂ + q*e₁₃ + t*e₂₃`:
    `R B = s B + B B = B R`. -/
theorem evenVersor_mul_bivector_comm (s p q t : ℝ) :
    mul (evenVersor s p q t) (bivector p q t) = mul (bivector p q t) (evenVersor s p q t) := by
  simp only [evenVersor, bivector, zero, mul_table]; ext <;> ring

/-- An even versor commutes with the normal `n = t*e₁ − q*e₂ + p*e₃` to its plane (the dual of its
    plane bivector). -/
theorem evenVersor_mul_normal_comm (s p q t : ℝ) :
    mul (evenVersor s p q t) (vec t (-q) p) = mul (vec t (-q) p) (evenVersor s p q t) := by
  simp only [evenVersor, vec, mul_table]; ext <;> ring

-- twin: GacalcProofs.G3.sandwich_fixes_own_bivector
/-- **A rotation fixes its own plane bivector** (orientation preserved): for an even versor
    `R = s + B` with `B = p*e₁₂ + q*e₁₃ + t*e₂₃` and `|R|² ≠ 0`, `sandwich R B = B`, because `B`
    commutes with `R` (`evenVersor_mul_bivector_comm`) and so rides through `R*R⁻¹ = 1`. This is the
    "rotates the oriented angle correctly / it's a rotation, not a reflection" content: the plane of
    rotation is kept, with its orientation. -/
theorem sandwich_fixes_own_bivector {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) :
    sandwich R (bivector R.c12 R.c13 R.c23) = bivector R.c12 R.c13 R.c23 := by
  refine sandwich_of_commute hR hr ?_
  have h := evenVersor_mul_bivector_comm R.s R.c12 R.c13 R.c23
  rwa [← eq_evenVersor_of_isEvenVersor hR] at h

/-- **A rotation fixes the normal to its plane** (perpendicular components unchanged): for an even
    versor `R = s + (p*e₁₂ + q*e₁₃ + t*e₂₃)` with `|R|² ≠ 0`, the vector `n = t*e₁ − q*e₂ + p*e₃` — the
    dual of the plane bivector, i.e. the axis ⊥ the plane — satisfies `sandwich R n = n`, because `n`
    commutes with `R` (`evenVersor_mul_normal_comm`). -/
theorem sandwich_fixes_own_normal {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) :
    sandwich R (vec R.c23 (-R.c13) R.c12) = vec R.c23 (-R.c13) R.c12 := by
  refine sandwich_of_commute hR hr ?_
  have h := evenVersor_mul_normal_comm R.s R.c12 R.c13 R.c23
  rwa [← eq_evenVersor_of_isEvenVersor hR] at h

/-! ### Composition: rotations compose by multiplying versors -/

/-- `reverse` fixes any grade-1 element (the `IsVector` form of `reverse_vec`): the grades 2 and 3
    it flips are absent from a vector. -/
theorem reverse_of_isVector {a : G3} (ha : IsVector a) : reverse a = a := by
  obtain ⟨_, h12, h13, h23, h123⟩ := ha
  simp only [reverse_table]; ext <;> simp [h12, h13, h23, h123]

/-- **Reverse reverses a product of three vectors:** `(a b c)~ = c b a` for vectors `a, b, c` (3D).
    Corollary of `reverse_mul` applied twice, `reverse_of_isVector`, and associativity
    (`mul_assoc`) to normalise the result to `(c b) a`. -/
theorem reverse_mul3_vec {a b c : G3} (ha : IsVector a) (hb : IsVector b) (hc : IsVector c) :
    reverse (mul (mul a b) c) = mul (mul c b) a := by
  rw [reverse_mul, reverse_of_isVector hc, reverse_mul, reverse_of_isVector hb,
      reverse_of_isVector ha]
  exact (GacalcProofs.G3.mul_assoc c b a).symm

/-- **The versor norm is multiplicative:** `|R₁ R₂|² = |R₁|²*|R₂|²` for even versors (the norm on
    𝒢₃'s even subalgebra ≅ the quaternions). -/
theorem magnitudeSquared_mul {R1 R2 : G3} (h1 : IsEvenVersor R1) (h2 : IsEvenVersor R2) :
    magnitudeSquared (mul R1 R2) = magnitudeSquared R1 * magnitudeSquared R2 := by
  obtain ⟨a1, a2, a3, a123⟩ := h1
  obtain ⟨b1, b2, b3, b123⟩ := h2
  simp only [magnitudeSquared, mul_table, reverse_table, a1, a2, a3, a123, b1, b2, b3, b123]
  ring

/-- **Inverse of a product:** `(R₁ R₂)⁻¹ = R₂⁻¹ R₁⁻¹` for even versors, with no nonzero guard (at
    `|R|² = 0` both sides are 0, as `1/0 = 0`). Uses the anti-automorphism of reverse and
    multiplicativity of the norm. -/
theorem inverse_mul {R1 R2 : G3} (h1 : IsEvenVersor R1) (h2 : IsEvenVersor R2) :
    inverse (mul R1 R2) = mul (inverse R2) (inverse R1) := by
  simp only [inverse, reverse_mul, magnitudeSquared_mul h1 h2, GacalcProofs.G3.smul_mul,
             GacalcProofs.G3.mul_smul, GacalcProofs.G3.smul_smul]
  congr 1
  field_simp

/-- **Rotations compose by multiplying versors:** `(R₁ R₂) v (R₁ R₂)⁻¹ = R₁ (R₂ v R₂⁻¹) R₁⁻¹`, i.e.
    applying the sandwich by `R₂` then by `R₁` equals the single sandwich by the product `R₁ R₂`,
    for even versors `R₁`, `R₂` and any `v`. (`inverse_mul` + associativity.) -/
theorem sandwich_comp {R1 R2 : G3} (hR1 : IsEvenVersor R1) (hR2 : IsEvenVersor R2) (v : G3) :
    sandwich (mul R1 R2) v = sandwich R1 (sandwich R2 v) := by
  simp only [sandwich]
  rw [inverse_mul hR1 hR2]
  simp only [GacalcProofs.G3.mul_assoc]

/-! ### Object-form wrappers for the scaffold lemmas -/


end GacalcProofs.G3
