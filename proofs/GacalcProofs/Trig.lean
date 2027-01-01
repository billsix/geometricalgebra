import GacalcProofs.G3
import GacalcProofs.Lagrange
import GacalcProofs.Projection2D

/-! # Sine and cosine from the inner and outer products

    The sin/cos characterization of two vectors, read off the **inner and outer products** (no angle
    computed): `cos(θ) = (a·b)/(|a|*|b|)`, `sin(θ) = |a∧b|/(|a|*|b|)`, with `cos²(θ) + sin²(θ) = 1` — the leaf
    property the higher (rotation/angle) proofs build on. `cos²(θ) + sin²(θ) = 1` is exactly Lagrange's
    identity in coordinate-free form (`lagrange_property`: `(a·b)² + |a∧b|² = |a|²*|b|²`), which
    `Lagrange.lean` proves on the coordinates (`lagrange_2d`, `lagrange_3d`). Proved for both 𝒢₂ and 𝒢₃. See `tasks/reference/lean-ga-proof-architecture.md`. -/

namespace GacalcProofs.G3

/-- **Lagrange, as a property** (object form): `(a·b)² + |a∧b|² = |a|²*|b|²` for vectors `a`, `b`. -/
theorem lagrange_property {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    (dot a b).s ^ 2 + magnitudeSquared (wedge a b) = magnitudeSquared a * magnitudeSquared b := by
  rw [dot_s_vec ha hb]
  obtain ⟨_, ha12, ha13, ha23, ha123⟩ := ha
  obtain ⟨hbs, hb12, hb13, hb23, hb123⟩ := hb
  simp only [scalarProduct, magnitudeSquared, wedge_table, mul_table, reverse_table, ha12, ha13, ha23, ha123,
             hbs, hb12, hb13, hb23, hb123]
  linear_combination (-1 : ℝ) * GacalcProofs.lagrange_3d a.c1 a.c2 a.c3 b.c1 b.c2 b.c3

/-- `cos` of the angle between two multivectors, from the scalar product with the reverse:
    `⟨Ã B⟩/(|A|*|B|)` (Hestenes and Sobczyk p. 14, eq. 1.53b; gacalc `cosine`).
    For two vectors it is `(a·b)/(|a|*|b|)` (`cosine_vec`). -/
noncomputable def cosine (a b : G3) : ℝ :=
  scalarProduct (reverse a) b / (magnitude a * magnitude b)

/-- **For two vectors the cosine is `(a·b)/(|a|*|b|)`:** a vector is its own reverse. -/
theorem cosine_vec {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    cosine a b = (dot a b).s / (magnitude a * magnitude b) := by
  rw [cosine, reverse_of_isVector ha, dot_s_vec ha hb]

/-- `sin` of the angle between two vectors, from the outer product: `|a∧b|/(|a|*|b|)` (≥ 0). -/
noncomputable def absSin (a b : G3) : ℝ := magnitude (wedge a b) / (magnitude a * magnitude b)

/-- **`cos²(θ) + sin²(θ) = 1`** — the Pythagorean identity for the sin/cos read off the inner/outer products,
    a corollary of `lagrange_property`. For nondegenerate vectors (`|a|², |b|² ≠ 0`). -/
theorem cos_sq_add_sin_sq {a b : G3} (ha_isv : IsVector a) (hb_isv : IsVector b)
    (ha : magnitudeSquared a ≠ 0) (hb : magnitudeSquared b ≠ 0) :
    cosine a b ^ 2 + absSin a b ^ 2 = 1 := by
  have hla := lagrange_property ha_isv hb_isv
  rw [dot_s_vec ha_isv hb_isv] at hla
  rw [cosine_vec ha_isv hb_isv, dot_s_vec ha_isv hb_isv]
  simp only [absSin, magnitude, div_pow, mul_pow, Real.sq_sqrt (magnitudeSquared_nonneg a),
             Real.sq_sqrt (magnitudeSquared_nonneg b), Real.sq_sqrt (magnitudeSquared_nonneg (wedge a b))]
  rw [← add_div, hla]
  exact div_self (mul_ne_zero ha hb)

/-- **The reverse of a sandwich is the sandwich of the reverse:** `(R*u*R⁻¹)~ = R*ũ*R⁻¹`. -/
theorem reverse_sandwich (R u : G3) : reverse (sandwich R u) = sandwich R (reverse u) := by
  simp only [sandwich, inverse, reverse_table, mul_table, smul]
  ext <;> ring

/-- **A rotation preserves the cosine of the angle**: `cos(R*u*R⁻¹, R*v*R⁻¹) = cos(u, v)` for an even
    versor `R` with `|R|² ≠ 0` and any multivectors `u`, `v`, from the scalar product and magnitude
    isometries. -/
theorem sandwich_preserves_cos {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {u v : G3} :
    cosine (sandwich R u) (sandwich R v) = cosine u v := by
  simp only [cosine]
  rw [reverse_sandwich, sandwich_preserves_scalarProduct hR hr, magnitude_sandwich hR hr, magnitude_sandwich hR hr]

/-- **A rotation preserves the sine of the angle**: `sin(R*u*R⁻¹, R*v*R⁻¹) = sin(u, v)` for an even
    versor `R` with `|R|² ≠ 0` and ANY `u`, `v` (meaningful for vectors). The numerator `|u∧v|` is preserved by the
    outermorphism + bivector isometry; the denominators by `magnitude_sandwich`. -/
theorem sandwich_preserves_sin {R : G3} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {u v : G3} :
    absSin (sandwich R u) (sandwich R v) = absSin u v := by
  have hnum : magnitude (wedge (sandwich R u) (sandwich R v)) = magnitude (wedge u v) := by
    rw [sandwich_preserves_wedge hR]
    simp only [magnitude]
    rw [sandwich_preserves_magnitudeSquared_of_wedge hR hr]
  simp only [absSin]
  rw [hnum, magnitude_sandwich hR hr, magnitude_sandwich hR hr]

end GacalcProofs.G3

namespace GacalcProofs.G2

/-- **Lagrange, as a property** (object form, 2D): `(a·b)² + |a∧b|² = |a|²*|b|²` for vectors `a`, `b`. -/
theorem lagrange_property {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    (dot a b).s ^ 2 + magnitudeSquared (wedge a b) = magnitudeSquared a * magnitudeSquared b := by
  rw [dot_s_vec ha hb]
  obtain ⟨has, ha12⟩ := ha
  obtain ⟨hbs, hb12⟩ := hb
  simp only [scalarProduct, magnitudeSquared, wedge_table, mul_table, reverse_table, has, ha12, hbs, hb12]
  linear_combination (-1 : ℝ) * GacalcProofs.lagrange_2d a.c1 a.c2 b.c1 b.c2

/-- `cos` of the angle between two multivectors, from the scalar product with the reverse:
    `⟨Ã B⟩/(|A|*|B|)` (Hestenes and Sobczyk p. 14, eq. 1.53b; gacalc `cosine`).
    For two vectors it is `(a·b)/(|a|*|b|)` (`cosine_vec`). -/
noncomputable def cosine (a b : G2) : ℝ :=
  scalarProduct (reverse a) b / (magnitude a * magnitude b)

/-- **For two vectors the cosine is `(a·b)/(|a|*|b|)`:** a vector is its own reverse. -/
theorem cosine_vec {a b : G2} (ha : IsVector a) (hb : IsVector b) :
    cosine a b = (dot a b).s / (magnitude a * magnitude b) := by
  rw [cosine, reverse_of_isVector ha, dot_s_vec ha hb]

/-- `sin` from the outer product (2D). -/
noncomputable def absSin (a b : G2) : ℝ := magnitude (wedge a b) / (magnitude a * magnitude b)

/-- **`cos²(θ) + sin²(θ) = 1`** in 𝒢₂, from `lagrange_property`. -/
theorem cos_sq_add_sin_sq {a b : G2} (ha_isv : IsVector a) (hb_isv : IsVector b)
    (ha : magnitudeSquared a ≠ 0) (hb : magnitudeSquared b ≠ 0) :
    cosine a b ^ 2 + absSin a b ^ 2 = 1 := by
  have hla := lagrange_property ha_isv hb_isv
  rw [dot_s_vec ha_isv hb_isv] at hla
  rw [cosine_vec ha_isv hb_isv, dot_s_vec ha_isv hb_isv]
  simp only [absSin, magnitude, div_pow, mul_pow, Real.sq_sqrt (magnitudeSquared_nonneg a),
             Real.sq_sqrt (magnitudeSquared_nonneg b), Real.sq_sqrt (magnitudeSquared_nonneg (wedge a b))]
  rw [← add_div, hla]
  exact div_self (mul_ne_zero ha hb)

/-- **The reverse of a sandwich is the sandwich of the reverse** (2D). -/
theorem reverse_sandwich (R u : G2) : reverse (sandwich R u) = sandwich R (reverse u) := by
  simp only [sandwich, inverse, reverse_table, mul_table, smul]
  ext <;> ring

/-- **A rotation preserves the cosine of the angle** (2D): `cos(R*u*R⁻¹, R*v*R⁻¹) = cos(u, v)` for an
    even versor `R` with `|R|² ≠ 0` and any multivectors `u`, `v`. -/
theorem sandwich_preserves_cos {R : G2} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {u v : G2} :
    cosine (sandwich R u) (sandwich R v) = cosine u v := by
  simp only [cosine]
  rw [reverse_sandwich, sandwich_preserves_scalarProduct hR hr, magnitude_sandwich hR hr, magnitude_sandwich hR hr]

/-- **A rotation preserves the sine of the angle** (2D): `sin(R*u*R⁻¹, R*v*R⁻¹) = sin(u, v)` for an
    even versor `R` with `|R|² ≠ 0` and ANY `u`, `v` (meaningful for vectors). -/
theorem sandwich_preserves_sin {R : G2} (hR : IsEvenVersor R) (hr : magnitudeSquared R ≠ 0) {u v : G2} :
    absSin (sandwich R u) (sandwich R v) = absSin u v := by
  have hnum : magnitude (wedge (sandwich R u) (sandwich R v)) = magnitude (wedge u v) := by
    rw [sandwich_preserves_wedge hR]
    simp only [magnitude]
    rw [sandwich_preserves_magnitudeSquared_of_wedge hR hr]
  simp only [absSin]
  rw [hnum, magnitude_sandwich hR hr, magnitude_sandwich hR hr]

end GacalcProofs.G2
