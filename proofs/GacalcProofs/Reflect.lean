import GacalcProofs.Projection3D
import GacalcProofs.Projection2D
import GacalcProofs.NaturalBasis2D

/-! # Reflection across a vector (𝒢₂ and 𝒢₃), and in a plane (𝒢₃)

    gacalc's `reflect(across=d)` is "the projection minus the rejection" (base.py),
    `reflect_d v = proj_d v − reject_d v`. Since `project + reject = v` (here via `reject_vec_eq`), this
    equals `2*proj_d v − v`. The proofs follow the book's pages: the product form `d*v*d⁻¹` splits `v`
    into its parts along and across `d`, the length is Pythagoras with one leg flipped, and in 𝒢₂ the
    reflection is also "rotate `d` onto the x-axis, flip, rotate back". From the coverage-map gap audit
    (`tasks/archive/2026/10/01/lean-coverage-gap-audit.md`). -/
namespace GacalcProofs.G3

/-- Reflection of `v` across the vector `d`: `reflect_d v = proj_d v − reject_d v`. -/
noncomputable def reflectVec (d v : G3) : G3 := sub (project d v) (reject d v)

-- twin: GacalcProofs.G3.reflectVec_eq
/-- **Reflection = twice the projection minus the vector**: `reflect_d v = 2*proj_d v − v`
    (equivalently `project − reject`), for a nonzero vector `d` and a vector `v`. The Hestenes reflection's
    defining identity. Structural over `reject_vec_eq` (`reject = v − project`), so `project` stays abstract. -/
theorem reflectVec_eq {d v : G3} (hd_isv : IsVector d) (hv_isv : IsVector v) (hd : magnitudeSquared d ≠ 0) :
    reflectVec d v = sub (smul 2 (project d v)) v := by
  simp only [reflectVec]
  rw [reject_vec_eq hd_isv hv_isv hd]
  ext <;> simp only [sub, smul] <;> ring

/-- **Reflection preserves length** (it is an isometry): `|reflect_d v|² = |v|²`, for a nonzero vector `d`
    and a vector `v`. The projection and the rejection are the legs of a right triangle with hypotenuse
    `v`; reflecting flips one leg, and by Pythagoras the hypotenuse keeps its length. -/
theorem magnitudeSquared_reflectVec {d v : G3} (hd_isv : IsVector d) (hv_isv : IsVector v) (hd : magnitudeSquared d ≠ 0) :
    magnitudeSquared (reflectVec d v) = magnitudeSquared v := by
  have hr : IsVector (reject d v) := isVector_reject hd_isv hv_isv hd
  rw [reflectVec, magnitudeSquared_sub_of_perp (isVector_project hd_isv hv_isv) hr (project_perp_reject hd_isv hv_isv hd)]
  exact (magnitudeSquared_eq_project_add_reject hd_isv hv_isv hd).symm

-- twin: GacalcProofs.G3.reflectVec_eq_sandwich
/-- **The reflection as a product:** `reflect_d v = d*v*d⁻¹` (the book's `eq-reflect-sandwich`), for a
    nonzero vector `d` and a vector `v`. The part of `v` along `d` commutes with `d` and stays; the part
    across anticommutes and is negated. -/
theorem reflectVec_eq_sandwich {d v : G3} (hd_isv : IsVector d) (hv_isv : IsVector v)
    (hd : magnitudeSquared d ≠ 0) : reflectVec d v = mul (mul d v) (inverse d) := by
  -- `v` is its part along `d` plus its part across
  have hdd : scalarProduct d d ≠ 0 := by rw [← dot_s_vec hd_isv hd_isv, dot_self_vec_eq_magnitudeSquared hd_isv]; exact hd
  have hrv : IsVector (sub v (project d v)) := hv_isv.sub (isVector_project hd_isv hv_isv)
  have hsum : v = add (project d v) (sub v (project d v)) := by
    ext <;> simp only [add, sub] <;> ring
  -- the part along commutes with `d`; the part across anticommutes
  have along : mul d (project d v) = mul (project d v) d := by
    rw [project_vec_eq hd_isv hv_isv, dot_s_vec hv_isv hd_isv, dot_s_vec hd_isv hd_isv, GacalcProofs.G3.mul_smul, GacalcProofs.G3.smul_mul]
  have across : mul d (sub v (project d v)) = neg (mul (sub v (project d v)) d) :=
    vec_anticomm_perp hd_isv hrv ((dot_eq_zero_iff hd_isv hrv).mpr (by rw [scalarProduct_comm]; exact ((dot_eq_zero_iff (hv_isv.sub (isVector_project hd_isv hv_isv)) hd_isv).mp (reject_perp_dot hd_isv hv_isv ((dot_ne_zero_iff hd_isv hd_isv).mpr hdd)))))
  -- so `d` moves past both, the across part picks up a sign, and `d*d⁻¹ = 1`
  have key : mul (mul d (add (project d v) (sub v (project d v)))) (inverse d)
      = sub (project d v) (sub v (project d v)) := by
    rw [GacalcProofs.G3.mul_add, GacalcProofs.G3.add_mul, along, across, GacalcProofs.G3.neg_mul,
      GacalcProofs.G3.mul_assoc, GacalcProofs.G3.mul_assoc, mul_vec_inverse_self hd_isv hd,
      GacalcProofs.G3.mul_one, GacalcProofs.G3.mul_one]
    ext <;> simp only [add, neg, sub] <;> ring
  rw [reflectVec, reject_vec_eq hd_isv hv_isv hd, ← key, ← hsum]

/-- A reflection of a vector is a vector. -/
theorem isVector_reflectVec {d v : G3} (hd_isv : IsVector d) (hv_isv : IsVector v)
    (hd : magnitudeSquared d ≠ 0) : IsVector (reflectVec d v) := by
  rw [reflectVec_eq hd_isv hv_isv hd]
  exact ((isVector_project hd_isv hv_isv).smul 2).sub hv_isv

-- twin: GacalcProofs.G3.reflectVec_twice
/-- **Reflecting twice across the same line gives the vector back** (𝒢₃): `reflect_d (reflect_d v) = v`.
    Reflection is `2*proj_d v − v` and projecting `2*proj_d v − v` onto `d` gives `proj_d v` again, so the
    second reflection is `2*proj_d v − (2*proj_d v − v)`. -/
theorem reflectVec_twice {d v : G3} (hd_isv : IsVector d) (hv_isv : IsVector v)
    (hd : magnitudeSquared d ≠ 0) : reflectVec d (reflectVec d v) = v := by
  have hdd : scalarProduct d d ≠ 0 := by rw [← dot_s_vec hd_isv hd_isv, dot_self_vec_eq_magnitudeSquared hd_isv]; exact hd
  have hdp : scalarProduct (project d v) d = scalarProduct v d := by
    rw [project_vec_eq hd_isv hv_isv, dot_s_vec hv_isv hd_isv, dot_s_vec hd_isv hd_isv, scalarProduct_smul_left]; field_simp
  have hproj : project d (sub (smul 2 (project d v)) v) = project d v := by
    have e : scalarProduct (sub (smul 2 (project d v)) v) d = scalarProduct v d := by
      rw [scalarProduct_sub_left, scalarProduct_smul_left, hdp]; ring
    rw [project_vec_eq hd_isv (((isVector_project hd_isv hv_isv).smul 2).sub hv_isv), dot_s_vec (((isVector_project hd_isv hv_isv).smul 2).sub hv_isv) hd_isv, dot_s_vec hd_isv hd_isv, e, project_vec_eq hd_isv hv_isv, dot_s_vec hv_isv hd_isv, dot_s_vec hd_isv hd_isv]
  rw [reflectVec_eq hd_isv (isVector_reflectVec hd_isv hv_isv hd) hd, reflectVec_eq hd_isv hv_isv hd,
    hproj]
  ext <;> simp only [sub, smul] <;> ring

/-! ## Reflection in a plane, and across the plane's normal -/

/-- **A plane's normal is as long as the plane**: `|dual B|² = |B|²`, for a bivector `B`. -/
theorem magnitudeSquared_dual_of_isBivector {B : G3} (hB : IsBivector B) : magnitudeSquared (dual B) = magnitudeSquared B := by
  obtain ⟨hBs, hB1, hB2, hB3, hB123⟩ := hB
  simp only [magnitudeSquared, dual, I_inv, mul_table, reverse_table, hBs, hB1, hB2, hB3, hB123]
  ring

/-- Reflection of `v` in the plane `B`: `reflect_B v = project_B v − reject_B v` (gacalc's
    `reflect(across=B)`, base.py): the in-plane part kept, the perpendicular part flipped. -/
noncomputable def reflectPlane (B v : G3) : G3 := sub (project B v) (reject B v)

-- twin: GacalcProofs.G3.reflectPlane_eq_neg_reflectVec_dual
/-- **The mirror in a plane is minus the reflection across its normal**: for a plane bivector `B`
    (`|B|² ≠ 0`) and a vector `v`, `reflect_B v = −reflect_{dual B} v`. The in-plane part of `v` is its
    rejection from the normal and the perpendicular part is its projection onto the normal
    (`reject_eq_project_normal`), so the two reflections keep and flip opposite parts. -/
theorem reflectPlane_eq_neg_reflectVec_dual {B v : G3} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0)
    (hv : IsVector v) : reflectPlane B v = neg (reflectVec (dual B) v) := by
  have hn_isv : IsVector (dual B) := isVector_dual_of_isBivector hB
  have hn : magnitudeSquared (dual B) ≠ 0 := by rw [magnitudeSquared_dual_of_isBivector hB]; exact hBn
  simp only [reflectPlane, reflectVec]
  rw [project_eq_sub_reject hB hBn hv, reject_eq_project_normal hB hBn hv,
    reject_vec_eq hn_isv hv hn]
  ext <;> simp only [sub, neg] <;> ring

-- twin: GacalcProofs.G3.magnitudeSquared_reflectPlane
/-- **The mirror in a plane keeps every length** (𝒢₃): `|reflect_B v|² = |v|²`, for a plane `B` with
    `|B|² ≠ 0` and a vector `v`. It is minus the reflection across the plane's normal, and negation and
    reflection across a vector both keep length. -/
theorem magnitudeSquared_reflectPlane {B v : G3} (hB : IsBivector B) (hBn : magnitudeSquared B ≠ 0) (hv : IsVector v) :
    magnitudeSquared (reflectPlane B v) = magnitudeSquared v := by
  have hn_isv : IsVector (dual B) := isVector_dual_of_isBivector hB
  have hn : magnitudeSquared (dual B) ≠ 0 := by rw [magnitudeSquared_dual_of_isBivector hB]; exact hBn
  rw [reflectPlane_eq_neg_reflectVec_dual hB hBn hv, ← magnitudeSquared_reflectVec hn_isv hv hn]
  simp only [magnitudeSquared, neg, mul_table, reverse_table]
  ring

/-- **A plane is its normal times `I`**: `B = (dual B)*I`, since `dual B = B*I⁻¹`. -/
theorem dual_mul_I (B : G3) : mul (dual B) I = B := by
  rw [dual, GacalcProofs.G3.mul_assoc, ← I_mul_comm I_inv, I_mul_I_inv, GacalcProofs.G3.mul_one]

/-- `I*B⁻¹ = n⁻¹` for a plane `B` and its normal `n = dual B`: both are `n / |B|²`. -/
theorem I_mul_inverse_biv {B : G3} (hB : IsBivector B) :
    mul I (inverse B) = inverse (dual B) := by
  have hrev : mul I (reverse B) = dual B := by
    obtain ⟨hs, h1, h2, h3, h123⟩ := hB
    ext <;> simp only [mul_table, I, e_123, reverse_table, dual, I_inv, hs, h1, h2, h3, h123] <;> ring
  rw [inverse, inverse, magnitudeSquared_dual_of_isBivector hB, reverse_of_isVector (isVector_dual_of_isBivector hB),
    GacalcProofs.G3.mul_smul, hrev]

-- twin: GacalcProofs.G3.biv_sandwich_eq_normal_sandwich
/-- **The plane and its normal give the same sandwich** (the book's `reflection-3d.rst`):
    `B*x*B⁻¹ = n*x*n⁻¹` for a plane `B` with normal `n = dual B`. Write `B = n*I`; `I` commutes
    with everything, so it slides past `x`, and `I*B⁻¹ = n⁻¹`. -/
theorem biv_sandwich_eq_normal_sandwich {B : G3} (hB : IsBivector B) (x : G3) :
    mul (mul B x) (inverse B) = mul (mul (dual B) x) (inverse (dual B)) := by
  conv_lhs => rw [← dual_mul_I B]
  rw [GacalcProofs.G3.mul_assoc (dual B) I x, I_mul_comm x, ← GacalcProofs.G3.mul_assoc (dual B) x I,
    GacalcProofs.G3.mul_assoc _ I, dual_mul_I, I_mul_inverse_biv hB]

end GacalcProofs.G3

namespace GacalcProofs.G2

/-- Reflection of `v` across the vector `d` in 𝒢₂: `reflect_d v = proj_d v − reject_d v`. -/
noncomputable def reflectVec (d v : G2) : G2 := sub (project d v) (reject d v)

-- twin: GacalcProofs.G2.reflectVec_eq
/-- **Reflection is twice the projection minus the vector** (𝒢₂): `reflect_d v = 2*proj_d v − v`. -/
theorem reflectVec_eq {d v : G2} (hd_isv : IsVector d) (hv_isv : IsVector v) (hd : magnitudeSquared d ≠ 0) :
    reflectVec d v = sub (smul 2 (project d v)) v := by
  rw [reflectVec, reject_vec_eq hd_isv hv_isv hd]
  ext <;> simp only [sub, smul] <;> ring

-- twin: GacalcProofs.G2.reflectVec_eq_sandwich
/-- **The reflection as a product, 𝒢₂:** `reflect_d v = d*v*d⁻¹` for a nonzero vector `d` and a vector
    `v`: the part along `d` commutes with `d` and stays, the part across anticommutes and is negated.
    The easy case `d = e₁` multiplies out to `(x, y) ↦ (x, −y)`. -/
theorem reflectVec_eq_sandwich {d v : G2} (hd_isv : IsVector d) (hv_isv : IsVector v)
    (hd : magnitudeSquared d ≠ 0) : reflectVec d v = mul (mul d v) (inverse d) := by
  -- `v` is its part along `d` plus its part across
  have hdd : scalarProduct d d ≠ 0 := by rw [← dot_s_vec hd_isv hd_isv, dot_self_vec_eq_magnitudeSquared hd_isv]; exact hd
  have hrv : IsVector (sub v (project d v)) := hv_isv.sub (isVector_project hd_isv hv_isv)
  have hsum : v = add (project d v) (sub v (project d v)) := by
    ext <;> simp only [add, sub] <;> ring
  -- the part along commutes with `d`; the part across anticommutes
  have along : mul d (project d v) = mul (project d v) d := by
    rw [project_vec_eq hd_isv hv_isv, dot_s_vec hv_isv hd_isv, dot_s_vec hd_isv hd_isv, GacalcProofs.G2.mul_smul, GacalcProofs.G2.smul_mul]
  have across : mul d (sub v (project d v)) = neg (mul (sub v (project d v)) d) :=
    vec_anticomm_perp hd_isv hrv ((dot_eq_zero_iff hd_isv hrv).mpr (by rw [scalarProduct_comm]; exact ((dot_eq_zero_iff (hv_isv.sub (isVector_project hd_isv hv_isv)) hd_isv).mp (reject_perp_dot hd_isv hv_isv ((dot_ne_zero_iff hd_isv hd_isv).mpr hdd)))))
  -- so `d` moves past both, the across part picks up a sign, and `d*d⁻¹ = 1`
  have key : mul (mul d (add (project d v) (sub v (project d v)))) (inverse d)
      = sub (project d v) (sub v (project d v)) := by
    rw [GacalcProofs.G2.mul_add, GacalcProofs.G2.add_mul, along, across, GacalcProofs.G2.neg_mul,
      GacalcProofs.G2.mul_assoc, GacalcProofs.G2.mul_assoc, mul_vec_inverse_self hd_isv hd,
      GacalcProofs.G2.mul_one, GacalcProofs.G2.mul_one]
    ext <;> simp only [add, neg, sub] <;> ring
  rw [reflectVec, reject_vec_eq hd_isv hv_isv hd, ← key, ← hsum]

/-- **A reflection keeps every length** (𝒢₂): `|reflect_d v|² = |v|²`. Flipping one leg of a right
    triangle keeps the hypotenuse's length (Pythagoras), as in 𝒢₃. -/
theorem magnitudeSquared_reflectVec {d v : G2} (hd_isv : IsVector d) (hv_isv : IsVector v)
    (hd : magnitudeSquared d ≠ 0) : magnitudeSquared (reflectVec d v) = magnitudeSquared v := by
  have hr : IsVector (reject d v) := isVector_reject hd_isv hv_isv hd
  rw [reflectVec, magnitudeSquared_sub_of_perp (isVector_project hd_isv hv_isv) hr (project_perp_reject hd_isv hv_isv hd)]
  exact (magnitudeSquared_eq_project_add_reject hd_isv hv_isv hd).symm

/-- A reflection of a vector is a vector (𝒢₂). -/
theorem isVector_reflectVec {d v : G2} (hd_isv : IsVector d) (hv_isv : IsVector v)
    (hd : magnitudeSquared d ≠ 0) : IsVector (reflectVec d v) := by
  rw [reflectVec_eq hd_isv hv_isv hd]
  exact ((isVector_project hd_isv hv_isv).smul 2).sub hv_isv

-- twin: GacalcProofs.G2.reflectVec_twice
/-- **Reflecting twice across the same line gives the vector back** (𝒢₂), by the same two steps as 𝒢₃. -/
theorem reflectVec_twice {d v : G2} (hd_isv : IsVector d) (hv_isv : IsVector v)
    (hd : magnitudeSquared d ≠ 0) : reflectVec d (reflectVec d v) = v := by
  have hdd : scalarProduct d d ≠ 0 := by rw [← dot_s_vec hd_isv hd_isv, dot_self_vec_eq_magnitudeSquared hd_isv]; exact hd
  have hdp : scalarProduct (project d v) d = scalarProduct v d := by
    rw [project_vec_eq hd_isv hv_isv, dot_s_vec hv_isv hd_isv, dot_s_vec hd_isv hd_isv, scalarProduct_smul_left]; field_simp
  have hproj : project d (sub (smul 2 (project d v)) v) = project d v := by
    have e : scalarProduct (sub (smul 2 (project d v)) v) d = scalarProduct v d := by
      rw [scalarProduct_sub_left, scalarProduct_smul_left, hdp]; ring
    rw [project_vec_eq hd_isv (((isVector_project hd_isv hv_isv).smul 2).sub hv_isv), dot_s_vec (((isVector_project hd_isv hv_isv).smul 2).sub hv_isv) hd_isv, dot_s_vec hd_isv hd_isv, e, project_vec_eq hd_isv hv_isv, dot_s_vec hv_isv hd_isv, dot_s_vec hd_isv hd_isv]
  rw [reflectVec_eq hd_isv (isVector_reflectVec hd_isv hv_isv hd) hd, reflectVec_eq hd_isv hv_isv hd,
    hproj]
  ext <;> simp only [sub, smul] <;> ring

-- twin: GacalcProofs.G2.reflectVec_eq_align_flip
/-- **Reflection by the natural basis** (the book's `eq-reflect-vector`): rotate `d` onto the x-axis,
    flip the second coordinate, rotate back, and the result is `proj_d v − reject_d v`. With `d`
    on the x-axis the first coordinate is the projection and the second the rejection, so the flipped vector
    is one minus the other, and rotating back is linear (`unalignNB_sub`). -/
theorem reflectVec_eq_align_flip {d v : G2} (hd_isv : IsVector d) (hv_isv : IsVector v)
    (hd : magnitudeSquared d ≠ 0) :
    unalignNB d (vec (alignNB d v).c1 (-(alignNB d v).c2)) = reflectVec d v := by
  have hm : magnitude d ≠ 0 := magnitude_ne_zero_of_magnitudeSquared_ne_zero hd
  have hflip : vec (alignNB d v).c1 (-(alignNB d v).c2)
      = sub (vec (alignNB d v).c1 0) (sub (alignNB d v) (vec (alignNB d v).c1 0)) := by
    obtain ⟨hvs, hv12⟩ := hv_isv
    ext <;> simp only [vec, sub, alignNB, rotPlane, hvs, hv12] <;> ring
  rw [hflip, unalignNB_sub]
  show sub (projectNB v d) (rejectNBByRotation v d) = _
  rw [← rejectNB_eq_rotate_keep_rest hd_isv hm, projectNB_eq_project hd_isv hm hv_isv,
    rejectNB_eq_reject hv_isv hd_isv hm hd, reflectVec]

end GacalcProofs.G2
