import GacalcProofs.G2

/-! # The volume change of a slide and a stretch (𝒢₂)

    The results the preview page `notebooks/preview-moving-a-triangle.py` shows with numbers
    (it shows them and explains nothing; the proofs are here). A triangle's sides are vectors
    `b − a`; its area is half the size of the wedge of two sides. So:

      * a **slide** `x ↦ x + t` leaves every side vector as it was, so it keeps every length,
        angle and area;
      * a **stretch of the axes** `S_{m₁, m₂}` multiplies the wedge of any two vectors by
        `m₁ * m₂`, the step's **volume change** (in the plane, volume is area);
      * an **even stretch** `S_m = S_{m, m}` multiplies it by `m * m`.

    Every statement takes and returns objects; the proofs drop to coefficients. -/
namespace GacalcProofs.G2

/-- The stretch of the axes `S_{m₁, m₂}`: the `e₁` coefficient times `m₁`, the `e₂` coefficient
    times `m₂`. It is stated for vectors; the scalar and `e₁*e₂` parts are left as they are. -/
noncomputable def scaleNonUniform (m₁ m₂ : ℝ) (a : G2) : G2 :=
  ⟨a.s, m₁ * a.c1, m₂ * a.c2, a.c12⟩

-- twin: GacalcProofs.G2.slide_keeps_side
/-- **A slide keeps every side vector**: sliding both ends of the side from `a` to `b` by the same
    `t` leaves the side as it was, `(b + t) − (a + t) = b − a`. -/
theorem slide_keeps_side (a b t : G2) : sub (add b t) (add a t) = sub b a := by
  ext <;> simp only [sub, add] <;> ring

-- twin: GacalcProofs.G2.wedge_scaleNonUniform
/-- **Stretching the axes multiplies a wedge by the product of the stretches**: for vectors `u`
    and `v`, `S_{m₁, m₂}(u) ∧ S_{m₁, m₂}(v) = (m₁ * m₂) * (u ∧ v)`. So every parallelogram, and
    every triangle, has its area multiplied by `m₁ * m₂`, the volume change. -/
theorem wedge_scaleNonUniform (m₁ m₂ : ℝ) {u v : G2} (hu : IsVector u) (hv : IsVector v) :
    wedge (scaleNonUniform m₁ m₂ u) (scaleNonUniform m₁ m₂ v) = smul (m₁ * m₂) (wedge u v) := by
  obtain ⟨hus, hu12⟩ := hu
  obtain ⟨hvs, hv12⟩ := hv
  ext <;> simp only [wedge, scaleNonUniform, smul, hus, hu12, hvs, hv12] <;> ring

-- twin: GacalcProofs.G2.wedge_smul_smul
/-- **An even stretch multiplies a wedge by the square of the stretch**:
    `(m * u) ∧ (m * v) = (m * m) * (u ∧ v)`, the volume change of `S_m`. -/
theorem wedge_smul_smul (m : ℝ) (u v : G2) :
    wedge (smul m u) (smul m v) = smul (m * m) (wedge u v) := by
  ext <;> simp only [wedge, smul] <;> ring

end GacalcProofs.G2
