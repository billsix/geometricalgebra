/- Trial proofs for `tasks/lean-proofs-that-teach-the-book.md`: not part of the library.
   `t_antisym`, `t_parallel`, `t_dual_left`, `t_sandwich` and `t_surveyor` re-prove an existing
   theorem (or a close variant) by the argument its book page gives; the other nine are
   statements the book makes or relies on that have no theorem of their own. Check the file with the full
   (Lean) image, from the repository root:
     podman run --rm -v "$PWD":/gacalc:ro --entrypoint /bin/bash gacalc -c \
       'cd /gacalc/proofs && lake env lean ../tasks/adhoc/lean-proofs-that-teach-the-book/Trial.lean'
   It needs `proofs/.lake/build` from an earlier `make lean`. -/
import GacalcProofs
namespace GacalcProofs.G3

-- T1: wedge antisymmetric part from the split
theorem t_antisym {a b : G3} (ha : IsVector a) (hb : IsVector b) :
    smul (1 / 2) (sub (mul a b) (mul b a)) = wedge a b := by
  rw [mul_eq_dot_add_wedge ha hb, mul_eq_dot_add_wedge hb ha, dot_comm b a,
    wedge_antisymm hb ha]
  ext <;> simp only [smul, sub, add, neg, scalar, zero] <;> ring

-- T2: a ∧ (k a) = k (a ∧ a) = 0
theorem t_parallel {a : G3} (ha : IsVector a) (k : ℝ) : wedge a (smul k a) = zero := by
  rw [wedge_smul_right, wedge_self_vec ha]; ext <;> simp [smul, zero]

-- T3: the Dual in Space page, first line: a·d = |a|²⟨c I⁻¹⟩₀ = 0
theorem t_dual_left {a b : G3} (ha : IsVector a) (hb : IsVector b) (han : normSq a ≠ 0) :
    dot a (dual (wedge a b)) = 0 := by
  have hc : IsVector (sub b (proj a b)) := hb.sub (by rw [proj]; exact ha.smul _)
  rw [← mul_reject_eq_wedge ha hb han, dot, dual, mul_assoc, ← mul_assoc, mul_vec_self ha,
    scalar_mul]
  obtain ⟨hs, h12, h13, h23, h123⟩ := hc
  simp only [smul, mul, I_inv, h123]; ring

-- T4: Pythagoras for a line (eq-pythagoras)
theorem t_pythagoras {a b : G3} (ha : IsVector a) (hb : IsVector b) (han : normSq a ≠ 0) :
    normSq b = normSq (proj a b) + normSq (sub b (proj a b)) := by
  have hp : IsVector (proj a b) := by rw [proj]; exact ha.smul _
  have hr : IsVector (sub b (proj a b)) := hb.sub hp
  have hdaa : dot a a ≠ 0 := by rw [dot_self_vec_eq_normSq ha]; exact han
  have h0 : dot (proj a b) (sub b (proj a b)) = 0 := by
    rw [dot_comm]
    show dot (sub b (proj a b)) (smul _ a) = 0
    rw [dot_smul_right, reject_perp_dot a b hdaa, mul_zero]
  have hsum : b = add (proj a b) (sub b (proj a b)) := by
    ext <;> simp only [add, sub] <;> ring
  conv_lhs => rw [hsum]
  refine normSq_add_of_orthogonal _ _ ?_
  rw [reverse_of_isVector hr]; exact h0

-- T5: area = base times height
theorem t_area {a b : G3} (ha : IsVector a) (hb : IsVector b) (han : normSq a ≠ 0) :
    area a b = magnitude a * magnitude (sub b (proj a b)) := by
  have hr : IsVector (sub b (proj a b)) := hb.sub (by rw [proj]; exact ha.smul _)
  rw [area, ← mul_reject_eq_wedge ha hb han, magnitude, normSq_mul_vec hr,
    Real.sqrt_mul (normSq_nonneg _), mul_comm]
  rfl

-- T6: sine is opposite over hypotenuse
theorem t_sin {a b : G3} (ha : IsVector a) (hb : IsVector b) (han : normSq a ≠ 0) :
    sin_between a b = magnitude (sub b (proj a b)) / magnitude b := by
  have h := t_area ha hb han
  rw [area] at h
  rw [sin_between, h]
  exact mul_div_mul_left _ _ (magnitude_ne_zero_of_normSq_ne_zero han)

-- T7: the projection is |b| cos(θ) along the unit vector
theorem t_cos {a b : G3} (ha : IsVector a) (han : normSq a ≠ 0) (hbn : normSq b ≠ 0) :
    proj a b = smul (magnitude b * cos_between a b) (normalizeVec a) := by
  have hma := magnitude_ne_zero_of_normSq_ne_zero han
  have hmb := magnitude_ne_zero_of_normSq_ne_zero hbn
  rw [proj, normalizeVec, smul_smul, dot_self_vec_eq_normSq ha, ← magnitude_sq_eq_normSq a,
    cos_between, dot_comm b a]
  congr 1; field_simp

-- T8: d x d⁻¹ keeps the along part, flips the across part
theorem t_sandwich {d v : G3} (hd : IsVector d) (hv : IsVector v) (hdn : normSq d ≠ 0) :
    mul (mul d v) (inverse d) = sub (proj d v) (sub v (proj d v)) := by
  have hdd : dot d d ≠ 0 := by rw [dot_self_vec_eq_normSq hd]; exact hdn
  have hr : IsVector (sub v (proj d v)) := hv.sub (by rw [proj]; exact hd.smul _)
  have hinv : mul d (inverse d) = one := by
    rw [inverse, mul_smul, reverse_of_isVector hd, mul_vec_self hd]
    ext <;> simp [smul, scalar, one, zero, hdn]
  have along : mul d (proj d v) = mul (proj d v) d := by rw [proj, mul_smul, smul_mul]
  have across : mul d (sub v (proj d v)) = neg (mul (sub v (proj d v)) d) :=
    vec_anticomm_perp hd hr (by rw [dot_comm]; exact reject_perp_dot d v hdd)
  have hsum : v = add (proj d v) (sub v (proj d v)) := by
    ext <;> simp only [add, sub] <;> ring
  have hneg : ∀ x y : G3, mul (neg x) y = neg (mul x y) := by
    intro x y; ext <;> simp only [mul, neg] <;> ring
  have key : mul (mul d (add (proj d v) (sub v (proj d v)))) (inverse d)
      = sub (proj d v) (sub v (proj d v)) := by
    rw [mul_add, add_mul, along, across, hneg, mul_assoc, mul_assoc, hinv, mul_one, mul_one]
    ext <;> simp only [add, neg, sub] <;> ring
  rwa [← hsum] at key
end GacalcProofs.G3

namespace GacalcProofs.G2
-- T9: the surveyor's formula by bilinearity
theorem t_surveyor {a b c : G2} (ha : IsVector a) (hb : IsVector b) (hc : IsVector c) :
    wedge (sub b a) (sub c a) = add (add (wedge a b) (wedge b c)) (wedge c a) := by
  rw [wedge_sub_left, wedge_sub_right, wedge_sub_right, wedge_self_vec ha, wedge_antisymm hb ha,
    wedge_antisymm ha hc]
  ext <;> simp only [add, sub, neg] <;> ring
end GacalcProofs.G2

namespace GacalcProofs.G3
-- N1: the bisector makes equal angles with both vectors
theorem n_bisector {a b : G3} (ha : IsVector a) (hb : IsVector b)
    (han : normSq a ≠ 0) (hbn : normSq b ≠ 0) :
    cos_between a (bisector a b) = cos_between b (bisector a b) := by
  have hma := magnitude_ne_zero_of_normSq_ne_zero han
  have hmb := magnitude_ne_zero_of_normSq_ne_zero hbn
  have e1 : dot a (bisector a b) = magnitude a * (magnitude a * magnitude b + dot a b) := by
    rw [bisector, dot_add_right, dot_smul_right, dot_smul_right, dot_self_vec_eq_normSq ha,
      ← magnitude_sq_eq_normSq a]; ring
  have e2 : dot b (bisector a b) = magnitude b * (magnitude a * magnitude b + dot a b) := by
    rw [bisector, dot_add_right, dot_smul_right, dot_smul_right, dot_self_vec_eq_normSq hb,
      ← magnitude_sq_eq_normSq b, dot_comm b a]; ring
  rw [cos_between, cos_between, e1, e2, mul_div_mul_left _ _ hma, mul_div_mul_left _ _ hmb]

-- N4: B * x * B^-1 = n * x * n^-1 for the normal n = dual B (reflection-3d.rst)
theorem n_plane_sandwich {B x : G3} (hB : IsBivector B) (hx : IsVector x) :
    mul (mul B x) (inverse B) = mul (mul (dual B) x) (inverse (dual B)) := by
  have hn := normSq_dual_of_isBivector hB
  obtain ⟨hs, h1, h2, h3, h123⟩ := hB
  obtain ⟨xs, x12, x13, x23, x123⟩ := hx
  rw [inverse, inverse, hn, mul_smul, mul_smul]
  congr 1
  ext <;> simp only [dual, I_inv, mul, reverse, hs, h1, h2, h3, h123, xs, x12, x13, x23, x123] <;> ring
end GacalcProofs.G3

namespace GacalcProofs.G2
-- N2: the perpendicular bisector is the set of points equally far from both ends
theorem n_perp_bisector {a b p : G2} (ha : IsVector a) (hb : IsVector b) (hp : IsVector p) :
    normSq (sub p a) = normSq (sub p b) ↔ dot (sub p (segmentMidpoint a b)) (sub b a) = 0 := by
  obtain ⟨as, a12⟩ := ha; obtain ⟨bs, b12⟩ := hb; obtain ⟨ps, p12⟩ := hp
  simp only [normSq, dot, segmentMidpoint, sub, smul, add, mul, reverse, as, a12, bs, b12, ps, p12]
  constructor <;> intro h <;> linarith

-- N5: reflect by standard position: align, flip the second coordinate, rotate back
theorem n_reflect_sp {a x : G2} (ha : IsVector a) (hx : IsVector x) (hm : magnitude a ≠ 0)
    (hn : normSq a ≠ 0) :
    unalignSP a (vec (alignSP a x).c1 (-(alignSP a x).c2)) = reflectVec a x := by
  have hflip : vec (alignSP a x).c1 (-(alignSP a x).c2)
      = sub (vec (alignSP a x).c1 0) (sub (alignSP a x) (vec (alignSP a x).c1 0)) := by
    obtain ⟨xs, x12⟩ := hx
    ext <;> simp only [vec, sub, alignSP, rotPlane, xs, x12] <;> ring
  rw [hflip, unalignSP_sub]
  show sub (projectSP x a) (rejectSPByRotation x a) = _
  rw [← rejectSP_eq_rotate_keep_rest ha hm, projectSP_eq_proj ha hm,
    rejectSP_eq_reject hx ha hm hn, reflectVec]

-- N3: in an orthogonal frame the coordinates are projections (eq-orthogonal-coordinates).
-- The difference x - proj_u x is across u; in the plane so is v, so it is proj_v x.
theorem n_orthogonal_coords {u v x : G2} (hu : IsVector u) (hv : IsVector v) (hx : IsVector x)
    (hun : normSq u ≠ 0) (hvn : normSq v ≠ 0) (h : dot u v = 0) :
    x = add (proj u x) (proj v x) := by
  obtain ⟨u1, u2, rfl⟩ : ∃ p q, u = vec p q := ⟨_, _, eq_vec_of_isVector hu⟩
  obtain ⟨v1, v2, rfl⟩ : ∃ p q, v = vec p q := ⟨_, _, eq_vec_of_isVector hv⟩
  obtain ⟨x1, x2, rfl⟩ : ∃ p q, x = vec p q := ⟨_, _, eq_vec_of_isVector hx⟩
  rw [normSq_vec] at hun hvn
  have h' : u1 * v1 + u2 * v2 = 0 := by simpa [dot, mul, vec] using h
  -- v is a multiple of the quarter turn of u
  obtain ⟨k, hk1, hk2⟩ : ∃ k, v1 = -(k * u2) ∧ v2 = k * u1 := by
    refine ⟨(u1 * v2 - u2 * v1) / (u1 ^ 2 + u2 ^ 2), ?_, ?_⟩ <;> field_simp
    · linear_combination u1 * h'
    · linear_combination u2 * h'
  subst hk1 hk2
  have hk : k ≠ 0 := by rintro rfl; exact hvn (by ring)
  have hd : dot (vec (-(k * u2)) (k * u1)) (vec (-(k * u2)) (k * u1))
      = k ^ 2 * (u1 ^ 2 + u2 ^ 2) := by simp only [dot, mul, vec]; ring
  have hu' : dot (vec u1 u2) (vec u1 u2) = u1 ^ 2 + u2 ^ 2 := by simp only [dot, mul, vec]; ring
  simp only [proj, hd, hu']
  ext <;> simp only [vec, add, smul, dot, mul] <;> field_simp <;> ring
end GacalcProofs.G2
