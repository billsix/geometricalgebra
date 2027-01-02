import GacalcProofs.GnAngle

/-! # The wedge of any number of vectors of 𝒢ₙ: volume is base times height

    `a₁∧…∧aₖ` is built one vector at a time (`wedgeList`), each step Hestenes' outer product with a
    vector (`wedgeVec_eq_outer`). The result: `|a₁∧…∧aₖ∧b| = |a₁∧…∧aₖ|*|r|`, where `r` is the part
    of `b` perpendicular to every `aᵢ` (`magnitude_wedgeList_cons`). For one `a` this is
    `|a∧b| = |a|*|b|*sin(θ)` of `GnAngle.lean`. Such an `r` always exists
    (`exists_span_add_perp`, `exists_height_magnitude_wedgeList`). -/

open Finset
open scoped symmDiff

namespace GacalcProofs

namespace Gn

variable {n : ℕ}

/-- Wedge a multivector with a vector `v`, `A∧v = ½(A*v + v*A^)`: the grade-raising part of `A*v`
    (`wedgeVec_eq_outer` proves it is Hestenes' outer product). -/
noncomputable def wedgeVec (A v : Gn n) : Gn n := (1 / 2 : ℝ) • (A * v + v * involute A)

/-- The wedge of a list of vectors, `a₁∧…∧aₖ` (the last vector first in the list). -/
noncomputable def wedgeList : List (Gn n) → Gn n
  | [] => 1
  | v :: vs => wedgeVec (wedgeList vs) v

/-- `e_i` past a blade: one flip for each basis vector of `S` other than `e_i` itself. -/
theorem sign_singleton_comm (i : Fin n) (S : Blade n) :
    sign {i} S * (-1) ^ S.card = (if i ∈ S then -1 else 1) * sign S {i} := by
  have hflip : ∀ j, swapSign i j * -1 = (if j = i then -1 else 1) * swapSign j i := by
    intro j
    unfold swapSign
    rcases lt_trichotomy i j with h | h | h
    · simp [h, h.ne', not_lt_of_gt h]
    · simp [h]
    · simp [h, h.ne, not_lt_of_gt h]
  simp only [sign, Finset.prod_singleton]
  rw [← Finset.prod_const, ← Finset.prod_mul_distrib, Finset.prod_congr rfl fun j _ => hflip j,
    Finset.prod_mul_distrib, Finset.prod_ite_eq']

/-- **`wedgeVec` is Hestenes' outer product** with a vector: it keeps the grade-raising part. -/
theorem wedgeVec_eq_outer (A : Gn n) {v : Gn n} (hv : IsVector v) : wedgeVec A v = outer A v := by
  ext C
  have hcard : ∀ S : Blade n, S.card < n + 1 := fun S =>
    Nat.lt_succ_of_le (by simpa using Finset.card_le_univ S)
  -- both sides are sums over the blade `S` of `A`, keeping the ones `v` raises to `C`
  have hL : wedgeVec A v C
      = ∑ S, if C.card = S.card + 1 then (sign S (S ∆ C) : ℝ) * A S * v (S ∆ C) else 0 := by
    simp only [wedgeVec, smul_apply, add_apply, mul_apply]
    rw [← sum_symmDiff C (fun S => (sign S (S ∆ C) : ℝ) * v S * involute A (S ∆ C)),
      ← Finset.sum_add_distrib, Finset.mul_sum]
    refine Finset.sum_congr rfl fun S _ => ?_
    have h1 : C ∆ S ∆ C = S := by rw [symmDiff_comm C S, symmDiff_symmDiff_cancel_right]
    rw [h1, symmDiff_comm C S]
    by_cases h : (S ∆ C).card = 1
    · obtain ⟨i, hi⟩ := Finset.card_eq_one.mp h
      have hC : C = S ∆ {i} := by rw [← hi, symmDiff_symmDiff_cancel_left]
      have hs : (sign {i} S : ℝ) * (-1) ^ S.card = (if i ∈ S then -1 else 1) * sign S {i} := by
        have := sign_singleton_comm i S
        split <;> rename_i hiS <;> simp only [hiS, ite_true, ite_false] at this <;> exact_mod_cast this
      rw [hi, involute]
      by_cases hiS : i ∈ S
      · have hCS : C.card ≠ S.card + 1 := by
          have hle : C.card ≤ S.card := by
            refine Finset.card_le_card fun j hj => ?_
            rw [hC, Finset.mem_symmDiff] at hj
            rcases hj with ⟨hj, -⟩ | ⟨hj, -⟩
            · exact hj
            · rw [Finset.mem_singleton.mp hj]; exact hiS
          omega
        rw [ite_eq_right hCS]
        simp only [hiS, ite_true] at hs
        linear_combination (1 / 2 * v {i} * A S) * hs
      · have hCS : C.card = S.card + 1 := by
          have hd : Disjoint S {i} := Finset.disjoint_singleton_right.mpr hiS
          rw [hC, hd.symmDiff_eq_sup, Finset.sup_eq_union, Finset.card_union_of_disjoint hd]; simp
        rw [ite_eq_left hCS]
        simp only [hiS, ite_false] at hs
        linear_combination (1 / 2 * v {i} * A S) * hs
    · rw [hv _ h]; simp
  have hR : outer A v C = ∑ r ∈ range (n + 1), ∑ S, if C.card = r + 1 then
      (if S.card = r then (sign S (S ∆ C) : ℝ) * A S * v (S ∆ C) else 0) else 0 := by
    have h1 : outer A v = ∑ r ∈ range (n + 1), rVectorPart (r + 1) (rVectorPart r A * v) := by
      refine Finset.sum_congr rfl fun r _ => ?_
      rcases Nat.eq_zero_or_pos n with rfl | hn
      · have hv0 : v = 0 := by ext S; exact hv S (by simp [Subsingleton.elim S ∅])
        simp [hv0]
      · rw [Finset.sum_eq_single 1]
        · simp [rVectorPart_vec hv]
        · intro s _ hs; simp [rVectorPart_vec hv, hs]
        · intro h; simp at h; omega
    have happ : (∑ r ∈ range (n + 1), rVectorPart (r + 1) (rVectorPart r A * v)) C
        = ∑ r ∈ range (n + 1), rVectorPart (r + 1) (rVectorPart r A * v) C := Finset.sum_apply C _ _
    rw [h1, happ]
    refine Finset.sum_congr rfl fun r _ => ?_
    by_cases h : C.card = r + 1
    · simp only [rVectorPart, h, ite_true, mul_apply]
      exact Finset.sum_congr rfl fun S _ => by split <;> simp
    · simp [rVectorPart, h]
  rw [hL, hR, Finset.sum_comm]
  refine Finset.sum_congr rfl fun S _ => ?_
  rw [Finset.sum_eq_single S.card]
  · simp
  · intro r _ hr; simp [hr.symm]
  · intro h; exact absurd (Finset.mem_range.mpr (hcard S)) h

theorem wedgeVec_add (A u v : Gn n) : wedgeVec A (u + v) = wedgeVec A u + wedgeVec A v := by
  simp only [wedgeVec, mul_add, add_mul]; module
theorem wedgeVec_smul (k : ℝ) (A v : Gn n) : wedgeVec A (k • v) = k • wedgeVec A v := by
  simp only [wedgeVec, mul_smul_comm, smul_mul_assoc]; module

theorem zero_wedgeVec (v : Gn n) : wedgeVec 0 v = 0 := by
  have h : involute (0 : Gn n) = 0 := by ext S; simp [involute]
  rw [wedgeVec, h]; simp

/-- Swapping the last two vectors flips the sign. -/
theorem wedgeVec_swap (A : Gn n) {u v : Gn n} (hu : IsVector u) (hv : IsVector v) :
    wedgeVec (wedgeVec A u) v = -wedgeVec (wedgeVec A v) u := by
  have hA : involute (wedgeVec A u) = -((1 / 2 : ℝ) • (involute A * u + u * A)) := by
    rw [wedgeVec, involute_smul, involute_add, involute_mul, involute_mul, involute_involute,
      involute_vec hu]; simp only [mul_neg, neg_mul]; module
  have hB : involute (wedgeVec A v) = -((1 / 2 : ℝ) • (involute A * v + v * A)) := by
    rw [wedgeVec, involute_smul, involute_add, involute_mul, involute_mul, involute_involute,
      involute_vec hv]; simp only [mul_neg, neg_mul]; module
  have h1 : A * u * v + A * v * u = (2 * scalarProduct u v) • A := by
    rw [mul_assoc, mul_assoc, ← mul_add, mul_add_mul_swap hu hv]; simp
  have h2 : v * (u * A) + u * (v * A) = (2 * scalarProduct u v) • A := by
    rw [← mul_assoc, ← mul_assoc, ← add_mul, add_comm, mul_add_mul_swap hu hv]; simp
  rw [eq_neg_iff_add_eq_zero]
  have hl : ∀ x y : Gn n, wedgeVec (wedgeVec A x) y
      = (1 / 2 : ℝ) • (wedgeVec A x * y + y * involute (wedgeVec A x)) := fun _ _ => rfl
  rw [hl, hl, hA, hB]
  simp only [wedgeVec, mul_neg, mul_smul_comm, smul_mul_assoc, mul_add, add_mul]
  have h3 : (4 : ℝ)⁻¹ • ((A * u * v + A * v * u) - (v * (u * A) + u * (v * A))) = 0 := by
    rw [h1, h2, sub_self, smul_zero]
  rw [← h3]
  simp only [mul_assoc]
  module

theorem wedgeVec_twice (A : Gn n) {v : Gn n} (hv : IsVector v) : wedgeVec (wedgeVec A v) v = 0 := by
  have h := wedgeVec_swap A hv hv
  have h2 : (2 : ℝ) • wedgeVec (wedgeVec A v) v = 0 := by
    rw [two_smul]; nth_rewrite 1 [h]; simp
  exact (smul_eq_zero.mp h2).resolve_left two_ne_zero

/-- Wedging again with a vector already there gives `0` … -/
theorem wedgeList_mem {L : List (Gn n)} (hL : ∀ a ∈ L, IsVector a) {v : Gn n} (hv : v ∈ L) :
    wedgeVec (wedgeList L) v = 0 := by
  induction L with
  | nil => simp at hv
  | cons a L ih =>
    have ha := hL a (by simp)
    rcases List.mem_cons.mp hv with rfl | hv'
    · exact wedgeVec_twice _ ha
    · have hL' : ∀ b ∈ L, IsVector b := fun b hb => hL b (by simp [hb])
      rw [wedgeList, wedgeVec_swap _ ha (hL' v hv'), ih hL' hv', zero_wedgeVec, neg_zero]

/-- … and so does any combination of them. -/
theorem wedgeList_span {L : List (Gn n)} (hL : ∀ a ∈ L, IsVector a) {p : Gn n}
    (hp : p ∈ Submodule.span ℝ {a | a ∈ L}) : wedgeVec (wedgeList L) p = 0 := by
  induction hp using Submodule.span_induction with
  | mem v hv => exact wedgeList_mem hL hv
  | zero => simp [wedgeVec]
  | add u v _ _ hu hv => rw [wedgeVec_add, hu, hv, add_zero]
  | smul k v _ hv => rw [wedgeVec_smul, hv, smul_zero]

/-- A vector perpendicular to every factor passes through their wedge, with a sign for each. -/
theorem perp_mul_wedgeList {L : List (Gn n)} (hL : ∀ a ∈ L, IsVector a) {r : Gn n}
    (hr : IsVector r) (hperp : ∀ a ∈ L, dot a r = 0) :
    r * wedgeList L = involute (wedgeList L) * r := by
  induction L with
  | nil => simp [wedgeList, involute_one]
  | cons a L ih =>
    have ha := hL a (by simp)
    have ih' := ih (fun b hb => hL b (by simp [hb])) fun b hb => hperp b (by simp [hb])
    set W := wedgeList L
    have hra : r * a = -(a * r) := by
      have h := mul_add_mul_swap ha hr
      rw [(dot_eq_zero_iff ha hr).mp (hperp a (by simp)), mul_zero, zero_smul, add_comm] at h
      exact eq_neg_of_add_eq_zero_left h
    have ih2 : r * involute W = W * r := by
      have h := congrArg involute ih'
      rw [involute_mul, involute_mul, involute_involute, involute_vec hr, neg_mul, mul_neg] at h
      exact neg_injective h
    rw [wedgeList, wedgeVec, involute_smul, involute_add, involute_mul, involute_mul,
      involute_involute, involute_vec ha, mul_smul_comm, smul_mul_assoc]
    congr 1
    calc r * (W * a + a * involute W) = r * W * a + r * a * involute W := by noncomm_ring
      _ = involute W * (r * a) - a * (r * involute W) := by
          have h : r * a * involute W = -(a * (r * involute W)) := by rw [hra, neg_mul, mul_assoc]
          rw [ih', h, mul_assoc]; abel
      _ = (involute W * -a + -a * W) * r := by
          rw [hra, ih2]; simp only [mul_neg, neg_mul, add_mul, mul_assoc]; abel

/-- **Volume is base times height, for any number of vectors in any dimension**:
    `|a₁∧…∧aₖ∧b| = |a₁∧…∧aₖ|*|r|`, where `b = p + r`, `p` is in the span of the `aᵢ` and `r` is
    perpendicular to them all. For one `a` this is `|a∧b| = |a|*|b|*sin(θ)`. -/
theorem magnitude_wedgeList_cons {L : List (Gn n)} (hL : ∀ a ∈ L, IsVector a) {p r : Gn n}
    (hp : p ∈ Submodule.span ℝ {a | a ∈ L}) (hr : IsVector r) (hperp : ∀ a ∈ L, Perp a r) :
    magnitude (wedgeList ((p + r) :: L)) = magnitude (wedgeList L) * magnitude r := by
  have hcomm := perp_mul_wedgeList hL hr fun a ha => (perp_iff_dot_eq_zero (hL a ha) hr).mp (hperp a ha)
  have h2 : r * involute (wedgeList L) = wedgeList L * r := by
    have h := congrArg involute hcomm
    rw [involute_mul, involute_mul, involute_involute, involute_vec hr, neg_mul, mul_neg] at h
    exact neg_injective h
  have h : wedgeList ((p + r) :: L) = wedgeList L * r := by
    rw [wedgeList, wedgeVec_add, wedgeList_span hL hp, zero_add, wedgeVec, h2]; module
  rw [h, magnitude_mul_vec _ hr]

/-! ## The height always exists

    `magnitude_wedgeList_cons` is given the split `b = p + r`. It always exists: take from `b` its part
    along each `aᵢ` in turn, having first made that `aᵢ` perpendicular to the ones before it
    (Gram–Schmidt, `book/docs/frames-qr.rst`). -/

/-- A vector perpendicular to each of the `aᵢ` is perpendicular to every combination of them. -/
theorem dot_eq_zero_of_mem_span {L : List (Gn n)} (hL : ∀ a ∈ L, IsVector a) {r : Gn n}
    (hr : IsVector r) (hperp : ∀ a ∈ L, dot a r = 0) {p : Gn n}
    (hp : p ∈ Submodule.span ℝ {a | a ∈ L}) : dot p r = 0 := by
  have h : IsVector p ∧ scalarProduct p r = 0 := by
    induction hp using Submodule.span_induction with
    | mem v hv => exact ⟨hL v hv, (dot_eq_zero_iff (hL v hv) hr).mp (hperp v hv)⟩
    | zero => exact ⟨fun S _ => rfl, by simp [scalarProduct]⟩
    | add u v _ _ hu hv => exact ⟨hu.1.add hv.1, by rw [scalarProduct_add_left, hu.2, hv.2, add_zero]⟩
    | smul k v _ hv => exact ⟨hv.1.smul k, by rw [scalarProduct_smul_left, hv.2, mul_zero]⟩
  exact (dot_eq_zero_iff h.1 hr).mpr h.2

/-- The split, with "perpendicular" as `a·r = 0`. One more vector `a` in the list: split `a` itself
    against the others, `a = pa + ra`, and `b`, `b = pb + rb`; then what is left of `rb` after its
    part along `ra` is perpendicular to the others and to `a`. When `ra = 0` (`a` is a combination of
    the others) nothing is taken, since Lean's `x / 0` is `0`. -/
theorem exists_span_add_dot_eq_zero {L : List (Gn n)} (hL : ∀ a ∈ L, IsVector a) :
    ∀ {b : Gn n}, IsVector b → ∃ p r : Gn n, p ∈ Submodule.span ℝ {a | a ∈ L} ∧ IsVector r ∧
      (∀ a ∈ L, dot a r = 0) ∧ b = p + r := by
  induction L with
  | nil =>
    intro b hb
    exact ⟨0, b, Submodule.zero_mem _, hb, by simp, by simp⟩
  | cons a L ih =>
    intro b hb
    have ha := hL a (by simp)
    have hL' : ∀ c ∈ L, IsVector c := fun c hc => hL c (by simp [hc])
    obtain ⟨pa, ra, hpa, hra, hperpa, hsplita⟩ := ih hL' ha
    obtain ⟨pb, rb, hpb, hrb, hperpb, hsplitb⟩ := ih hL' hb
    set k : ℝ := scalarProduct ra rb / magnitudeSquared ra with hk
    have hsub : Submodule.span ℝ {c | c ∈ L} ≤ Submodule.span ℝ {c | c ∈ a :: L} :=
      Submodule.span_mono fun c hc => List.mem_cons_of_mem a hc
    have hamem : a ∈ Submodule.span ℝ {c | c ∈ a :: L} := Submodule.subset_span (by simp)
    have hrr : scalarProduct ra (rb - k • ra) = 0 := by
      rw [scalarProduct_sub_right, scalarProduct_smul_right, scalarProduct_self hra]
      by_cases h0 : magnitudeSquared ra = 0
      · rw [h0, mul_zero, sub_zero, magnitudeSquared_eq_zero.mp h0]; simp [scalarProduct]
      · have hkn : k * magnitudeSquared ra = scalarProduct ra rb := by rw [hk]; field_simp
        rw [hkn, sub_self]
    have hr : IsVector (rb - k • ra) := hrb.sub (hra.smul k)
    have hperpL : ∀ c ∈ L, dot c (rb - k • ra) = 0 := fun c hc => by
      rw [dot_eq_zero_iff (hL' c hc) hr, scalarProduct_sub_right, scalarProduct_smul_right,
        (dot_eq_zero_iff (hL' c hc) hrb).mp (hperpb c hc),
        (dot_eq_zero_iff (hL' c hc) hra).mp (hperpa c hc), mul_zero, sub_zero]
    have hara : a - pa = ra := by rw [hsplita]; abel
    refine ⟨pb + k • (a - pa), rb - k • ra, ?_, hrb.sub (hra.smul k), ?_, ?_⟩
    · exact Submodule.add_mem _ (hsub hpb)
        (Submodule.smul_mem _ _ (Submodule.sub_mem _ hamem (hsub hpa)))
    · intro c hc
      rcases List.mem_cons.mp hc with hca | hc'
      · have hpar := dot_eq_zero_of_mem_span hL' hr hperpL hpa
        have hpav : IsVector pa := by rw [← sub_eq_of_eq_add hsplita]; exact ha.sub hra
        rw [hca, dot_eq_zero_iff ha hr, hsplita, scalarProduct_add_left, hrr, add_zero]
        exact (dot_eq_zero_iff hpav hr).mp hpar
      · exact hperpL c hc'
    · rw [hara, hsplitb]; module

/-- **Every vector splits against any list of vectors**: `b = p + r`, with `p` a combination of the
    `aᵢ` and `r` perpendicular to each of them. -/
theorem exists_span_add_perp {L : List (Gn n)} (hL : ∀ a ∈ L, IsVector a) {b : Gn n}
    (hb : IsVector b) : ∃ p r : Gn n, p ∈ Submodule.span ℝ {a | a ∈ L} ∧ IsVector r ∧
      (∀ a ∈ L, Perp a r) ∧ b = p + r := by
  obtain ⟨p, r, hp, hr, hperp, hsplit⟩ := exists_span_add_dot_eq_zero hL hb
  exact ⟨p, r, hp, hr, fun a ha => (perp_iff_dot_eq_zero (hL a ha) hr).mpr (hperp a ha), hsplit⟩

/-- **Volume is base times height, for any vectors at all**: `b` has a height `r` over the `aᵢ`,
    perpendicular to each and differing from `b` by a combination of them, and
    `|a₁∧…∧aₖ∧b| = |a₁∧…∧aₖ|*|r|`. -/
theorem exists_height_magnitude_wedgeList {L : List (Gn n)} (hL : ∀ a ∈ L, IsVector a) {b : Gn n}
    (hb : IsVector b) : ∃ r : Gn n, IsVector r ∧ (∀ a ∈ L, Perp a r) ∧
      b - r ∈ Submodule.span ℝ {a | a ∈ L} ∧
      magnitude (wedgeList (b :: L)) = magnitude (wedgeList L) * magnitude r := by
  obtain ⟨p, r, hp, hr, hperp, rfl⟩ := exists_span_add_perp hL hb
  exact ⟨r, hr, hperp, by simpa using hp, magnitude_wedgeList_cons hL hp hr hperp⟩

/-! ## The content of a list of vectors -/

/-- The content of the parallelotope on a list of vectors: the magnitude of their outer product,
    `|a₁∧…∧aₖ|`. gacalc's `measure.content`; for two vectors it is the area and for three the
    volume (`Gn.area`, `Gn.volume` in `GnOperations.lean`). -/
noncomputable def content (vs : List (Gn n)) : ℝ := magnitude (wedgeList vs)

/-- The signed content of `n` vectors of 𝒢ₙ: the coefficient of their outer product on the unit
    pseudoscalar, the determinant of their coordinates. gacalc's `measure.signed_content`. -/
noncomputable def signedContent (vs : List (Gn n)) : ℝ := wedgeList vs univ

end Gn

end GacalcProofs
