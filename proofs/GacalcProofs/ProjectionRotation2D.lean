import GacalcProofs.G2
import GacalcProofs.G3
import GacalcProofs.Versor2D
import GacalcProofs.Projection2D
import GacalcProofs.Sandwich

/-! # A general rotation defined from project/reject — the 𝒢₂ parallel

    The 2D companion of `ProjectionRotation3D.lean` (the 𝒢₃ step 3 of the reduce-to-natural-basis
    bootstrap arc, `tasks/reference/reduction-to-natural-basis.md`). It mirrors that file exactly:
    define a *general* rotation "from `f` to `t`" out of **projection / rejection**, split `v` into its
    in-plane part (turned through the from→to angle by `· f̂ · t̂`) and its perpendicular part (left
    fixed), then show it carries `f ↦ t`, is an isometry, and agrees with the versor sandwich.

    **2D is the degenerate base case of the 3D construction.** In 𝒢₂ the `f ∧ t` plane *is* the whole
    space, so a vector has no component outside it: the rejection `reject (f∧t) v` is `0`
    (`reject_plane_eq_zero`, the general form of `Projection2D.reject_from_I_eq_zero`) and the projection
    onto the plane is the identity. The rotation therefore collapses to the pure rotor action
    `v ↦ v · f̂ · t̂` (`projRotation_eq_vec_mul`) — exactly what `Versor2D.lean` means by "in 𝒢₂ the plane
    is the whole space, so the sandwich is purely the rotation, nothing is left fixed." Reading this file
    beside `ProjectionRotation3D.lean` shows the same three theorems, with the ⊥ term present but provably
    zero. Nothing new is proven here that the existing 𝒢₂ lemmas did not already give; this is the named,
    side-by-side 3D↔2D parallel.

    Getter-native: no coordinate `_coord` scaffold — the `√` tier rests on the object
    lemmas `magnitude_sq_eq_magnitudeSquared` / `magnitude_ne_zero_of_magnitudeSquared_ne_zero` (`G2.lean`). -/
namespace GacalcProofs.G2

open Real

/-- `normalize A = A/|A|`, gacalc's `MultiVectorBase.normalize`, for any multivector; for a vector it
    is the unit vector `v̂`. It is `Gn.normalize` in coordinates (`Gn.toG2_normalize`). -/
noncomputable def normalize (a : G2) : G2 := smul (1 / magnitude a) a

/-- **The rejection of a vector from the `f∧t` plane is zero** (2D): the plane is the whole space, so a
    vector has no perpendicular component. Generalizes `Projection2D.reject_from_I_eq_zero` from `I₂` to
    an arbitrary plane `f∧t` (which in 𝒢₂ is a scalar multiple of the pseudoscalar). -/
theorem reject_plane_eq_zero {f t v : G2} (hf : IsVector f) (ht : IsVector t) (hv : IsVector v) :
    reject (wedge f t) v = (⟨0, 0, 0, 0⟩ : G2) := by
  obtain ⟨hfs, hf12⟩ := hf
  obtain ⟨hts, ht12⟩ := ht
  obtain ⟨hvs, hv12⟩ := hv
  rw [reject]
  have hz : wedge v (wedge f t) = (⟨0, 0, 0, 0⟩ : G2) := by
    simp only [wedge_table, hfs, hf12, hts, ht12, hvs, hv12]; ext <;> ring
  rw [hz]; simp only [mul_table]; ext <;> ring

/-- **General rotation from projection/rejection** (mirrors `G3.projRotation` and
    `transforms.projection_rotation`): `projRotation f t v = (project_{f∧t} v) · f̂ · t̂ + reject_{f∧t} v`.
    The ⊥ term is kept even though it is `0` for a vector of 𝒢₂, so that the definition is the one of
    every dimension: it is `Gn.projRotation` in coordinates (`Gn.toG2_projRotation`). -/
noncomputable def projRotation (f t v : G2) : G2 :=
  add (mul (mul (project (wedge f t) v) (normalize f)) (normalize t))
      (reject (wedge f t) v)

/-- **The projection of a vector onto the plane of 𝒢₂ is the vector:** the plane `f∧t` is the whole
    space, so for a plane that is not degenerate (`|f∧t|² ≠ 0`) nothing is taken away. -/
theorem project_onto_plane_eq_self {f t v : G2} (hf : IsVector f) (ht : IsVector t) (hv : IsVector v)
    (hpn : magnitudeSquared (wedge f t) ≠ 0) : project (wedge f t) v = v := by
  obtain ⟨hfs, hf12⟩ := hf
  obtain ⟨hts, ht12⟩ := ht
  have hB : wedge f t = ⟨0, 0, 0, f.c1 * t.c2 - f.c2 * t.c1⟩ := by
    simp only [wedge_table, hfs, hf12, hts, ht12]; ext <;> ring
  rw [project_of_isVector hv]
  rw [hB] at hpn ⊢
  generalize f.c1 * t.c2 - f.c2 * t.c1 = k at hpn ⊢
  have hk : k ≠ 0 := by
    rintro rfl
    exact hpn (by simp only [magnitudeSquared, mul_table, reverse_table]; ring)
  obtain ⟨hvs, hv12⟩ := hv
  simp only [inverse, magnitudeSquared, inner_table, mul_table, reverse_table, smul, hv12]
  ext <;> simp only [hvs, hv12] <;> field_simp <;> ring

/-- **A nondegenerate plane has a nonzero first vector:** `|f∧t|² ≠ 0` forces `|f|² ≠ 0`. -/
theorem magnitudeSquared_ne_zero_of_wedge_left {f t : G2} (hf : IsVector f) (ht : IsVector t)
    (hpn : magnitudeSquared (wedge f t) ≠ 0) : magnitudeSquared f ≠ 0 := fun h0 => by
  obtain ⟨hfs, hf12⟩ := hf
  obtain ⟨hts, ht12⟩ := ht
  rw [magnitudeSquared_eq_sum_sq, hfs, hf12] at h0
  have h1 : f.c1 = 0 := by nlinarith [sq_nonneg f.c1, sq_nonneg f.c2]
  have h2 : f.c2 = 0 := by nlinarith [sq_nonneg f.c1, sq_nonneg f.c2]
  refine hpn ?_
  rw [magnitudeSquared_eq_sum_sq]
  simp only [wedge_table, hfs, hf12, hts, ht12, h1, h2]
  ring

/-- The same for the second vector of the plane. -/
theorem magnitudeSquared_ne_zero_of_wedge_right {f t : G2} (hf : IsVector f) (ht : IsVector t)
    (hpn : magnitudeSquared (wedge f t) ≠ 0) : magnitudeSquared t ≠ 0 := by
  refine magnitudeSquared_ne_zero_of_wedge_left ht hf fun h => hpn ?_
  obtain ⟨hfs, hf12⟩ := hf
  obtain ⟨hts, ht12⟩ := ht
  rw [magnitudeSquared_eq_sum_sq] at h ⊢
  simp only [wedge_table, hfs, hf12, hts, ht12] at h ⊢
  linear_combination h

/-- **The rotation collapses to the rotor action** `v ↦ v · f̂ · t̂` in 𝒢₂ — the perpendicular term is
    zero (`reject_plane_eq_zero`) and the projection is `v` (`project_onto_plane_eq_self`). This is the
    degenerate base case of the 3D construction. -/
theorem projRotation_eq_vec_mul {f t v : G2} (hf : IsVector f) (ht : IsVector t) (hv : IsVector v)
    (hpn : magnitudeSquared (wedge f t) ≠ 0) :
    projRotation f t v = mul (mul v (normalize f)) (normalize t) := by
  rw [projRotation, project_onto_plane_eq_self hf ht hv hpn, reject_plane_eq_zero hf ht hv]
  simp only [add, mul_table, normalize, smul]; ext <;> ring

/-! ### Carries from → to -/

/-- **The rotation carries `from` to `to`:** `projRotation f t f = (|f|/|t|)*t` — the defining property.
    `f` is in the plane so its ⊥ part is zero and its in-plane part is `f`; then `f · f̂ · t̂ = |f|*t̂`.
    Mirrors `G3.projRotation_carries_from_to`. -/
theorem projRotation_carries_from_to {f t : G2} (hf : IsVector f) (ht : IsVector t)
    (hpn : magnitudeSquared (wedge f t) ≠ 0) :
    projRotation f t f = smul (magnitude f / magnitude t) t := by
  have hfn := magnitudeSquared_ne_zero_of_wedge_left hf ht hpn
  have htn := magnitudeSquared_ne_zero_of_wedge_right hf ht hpn
  rw [projRotation_eq_vec_mul hf ht hf hpn]
  simp only [normalize, GacalcProofs.G2.mul_smul, GacalcProofs.G2.smul_mul,
    GacalcProofs.G2.smul_smul]
  rw [mul_vec_self hf, GacalcProofs.G2.scalar_mul, GacalcProofs.G2.smul_smul]
  congr 1
  have hmf := magnitude_ne_zero_of_magnitudeSquared_ne_zero hfn
  have hmt := magnitude_ne_zero_of_magnitudeSquared_ne_zero htn
  rw [← magnitude_sq_eq_magnitudeSquared f]; field_simp

/-! ### Isometry -/

/-- **A triple product of vectors is norm-multiplicative** (2D): `|v f t|² = |v|²*|f|²*|t|²` — the
    Brahmagupta–Fibonacci identity applied twice (the product of three 2D vectors is again a vector). -/
theorem magnitudeSquared_mul_three_vec {v f t : G2} (hv : IsVector v) (ht : IsVector t) :
    magnitudeSquared (mul (mul v f) t) = magnitudeSquared v * magnitudeSquared f * magnitudeSquared t := by
  obtain ⟨hvs, hv12⟩ := hv
  obtain ⟨hts, ht12⟩ := ht
  simp only [magnitudeSquared, mul_table, reverse_table, hvs, hv12, hts, ht12]
  ring

/-- **The rotation is an isometry:** `|projRotation f t v|² = |v|²`. The rotation is `v · f̂ · t̂` with
    `f̂`, `t̂` unit, so its squared length is `|v|²*1*1`. Mirrors `G3.projRotation_isometry` (in 2D the
    √ dissolves the same way — `|f̂|² = |t̂|² = 1`). -/
theorem projRotation_isometry {f t v : G2} (hf : IsVector f) (ht : IsVector t) (hv : IsVector v)
    (hpn : magnitudeSquared (wedge f t) ≠ 0) :
    magnitudeSquared (projRotation f t v) = magnitudeSquared v := by
  have hfn := magnitudeSquared_ne_zero_of_wedge_left hf ht hpn
  have htn := magnitudeSquared_ne_zero_of_wedge_right hf ht hpn
  rw [projRotation_eq_vec_mul hf ht hv hpn]
  simp only [normalize, GacalcProofs.G2.mul_smul, GacalcProofs.G2.smul_mul,
    GacalcProofs.G2.smul_smul, magnitudeSquared_smul]
  rw [magnitudeSquared_mul_three_vec hv ht]
  have hmf := magnitude_ne_zero_of_magnitudeSquared_ne_zero hfn
  have hmt := magnitude_ne_zero_of_magnitudeSquared_ne_zero htn
  rw [← magnitude_sq_eq_magnitudeSquared f, ← magnitude_sq_eq_magnitudeSquared t]; field_simp

/-! ### Route-equivalence: projection-formula route P = versor-sandwich route V

    The 2D twin of `G3.projRotation_eq_sandwich`. The versor `R = versorFromVectors f t = t*f + |f|*|t|`
    (`Versor2D.lean`) is even, so `R v = v R̃` for any vector `v` (`versorFromVectors_mul_vec_eq`); then
    `R*v*R⁻¹ = v (R̃*R⁻¹) = v (f̂ t̂)` once `R̃*R⁻¹ = f̂ t̂` (`fhat_that_eq_reverse_mul_inverse`), which is
    `projRotation`. The `√` lives only inside `R`'s scalar `|f|*|t|`; it is handled structurally (the key
    identity `|f|*|t|*R̃² = |R|²*(f t)`, `key_reverse_sq`, reduces by the one fact `(|f|*|t|)² = |f|²*|t|²`),
    never expanded per-coordinate. -/

/-- `R v = v R̃` for the even versor `R = versorFromVectors f t` and any vector `v` — a pure identity
    (true of every even element in 𝒢₂). -/
theorem versorFromVectors_mul_vec_eq {f t v : G2} (hf : IsVector f) (ht : IsVector t)
    (hv : IsVector v) :
    mul (versorFromVectors f t) v = mul v (reverse (versorFromVectors f t)) := by
  obtain ⟨hfs, hf12⟩ := hf
  obtain ⟨hts, ht12⟩ := ht
  obtain ⟨hvs, hv12⟩ := hv
  simp only [versorFromVectors, mul_table, reverse_table, add, smul, one, hfs, hf12, hts, ht12, hvs, hv12]
  ext <;> ring

/-- **The key √-bearing identity**, proven structurally: `|f|*|t|*R̃² = |R|²*(f t)`. The only analytic
    input is `(|f|*|t|)² = |f|²*|t|²`; the per-coordinate residue is pure `ring`
    (Brahmagupta–Fibonacci, `|f|²*|t|² = (f·t)² + (f∧t)²`). -/
theorem key_reverse_sq {f t : G2} (hf : IsVector f) (ht : IsVector t) :
    smul (magnitude f * magnitude t)
         (mul (reverse (versorFromVectors f t)) (reverse (versorFromVectors f t)))
      = smul (magnitudeSquared (versorFromVectors f t)) (mul f t) := by
  have hK2 : (magnitude f * magnitude t) ^ 2 = (f.c1 ^ 2 + f.c2 ^ 2) * (t.c1 ^ 2 + t.c2 ^ 2) := by
    rw [mul_pow, magnitude_sq_eq_magnitudeSquared, magnitude_sq_eq_magnitudeSquared, magnitudeSquared_eq_sum_sq, magnitudeSquared_eq_sum_sq,
      hf.1, hf.2, ht.1, ht.2]; ring
  obtain ⟨hfs, hf12⟩ := hf
  obtain ⟨hts, ht12⟩ := ht
  -- Expose the versor's internal magnitudes, then abstract them so unfolding can't rewrite them
  -- into a form `hK2` no longer matches.
  simp only [versorFromVectors]
  set Mf := magnitude f
  set Mt := magnitude t
  simp only [reverse_table, mul_table, add, smul, one, magnitudeSquared, hfs, hf12, hts, ht12]
  ext
  · linear_combination (Mf * Mt + (f.c1 * t.c1 + f.c2 * t.c2)) * hK2
  · ring
  · ring
  · linear_combination (f.c1 * t.c2 - f.c2 * t.c1) * hK2

/-- `f̂ t̂ = R̃*R⁻¹`: the one-sided unit-vector product equals the reverse-times-inverse of the versor.
    Derived from `key_reverse_sq` by clearing the two nonzero scalars `|f|*|t|` and `|R|²`. -/
theorem fhat_that_eq_reverse_mul_inverse {f t : G2} (hf : IsVector f) (ht : IsVector t)
    (hfn : magnitudeSquared f ≠ 0) (htn : magnitudeSquared t ≠ 0) (hr : magnitudeSquared (versorFromVectors f t) ≠ 0) :
    mul (normalize f) (normalize t)
      = mul (reverse (versorFromVectors f t)) (inverse (versorFromVectors f t)) := by
  have hmf := magnitude_ne_zero_of_magnitudeSquared_ne_zero hfn
  have hmt := magnitude_ne_zero_of_magnitudeSquared_ne_zero htn
  have hK : magnitude f * magnitude t ≠ 0 := mul_ne_zero hmf hmt
  -- `R̃² = (nR/(|f|*|t|))*(f t)` — divide `key_reverse_sq` through by the nonzero scalar `|f|*|t|`.
  have hXeq : mul (reverse (versorFromVectors f t)) (reverse (versorFromVectors f t))
      = smul (1 / (magnitude f * magnitude t) * magnitudeSquared (versorFromVectors f t)) (mul f t) := by
    have hc := congrArg (smul (1 / (magnitude f * magnitude t))) (key_reverse_sq hf ht)
    rw [GacalcProofs.G2.smul_smul, GacalcProofs.G2.smul_smul, one_div_mul_cancel hK,
      GacalcProofs.G2.one_smul] at hc
    exact hc
  rw [normalize, normalize, inverse]
  simp only [GacalcProofs.G2.smul_mul, GacalcProofs.G2.mul_smul, GacalcProofs.G2.smul_smul]
  rw [hXeq, GacalcProofs.G2.smul_smul]
  congr 1
  field_simp

/-- **Route-equivalence (2D):** `projRotation f t v = sandwich (versorFromVectors f t) v` — the
    projection-formula rotation (route P) equals the versor sandwich (route V). The 2D twin of
    `G3.projRotation_eq_sandwich`. -/
theorem projRotation_eq_sandwich {f t v : G2} (hf : IsVector f) (ht : IsVector t) (hv : IsVector v)
    (hpn : magnitudeSquared (wedge f t) ≠ 0) (hr : magnitudeSquared (versorFromVectors f t) ≠ 0) :
    projRotation f t v = sandwich (versorFromVectors f t) v := by
  have hfn := magnitudeSquared_ne_zero_of_wedge_left hf ht hpn
  have htn := magnitudeSquared_ne_zero_of_wedge_right hf ht hpn
  rw [projRotation_eq_vec_mul hf ht hv hpn, GacalcProofs.G2.mul_assoc, sandwich,
    versorFromVectors_mul_vec_eq hf ht hv, GacalcProofs.G2.mul_assoc,
    fhat_that_eq_reverse_mul_inverse hf ht hfn htn hr]

end GacalcProofs.G2
