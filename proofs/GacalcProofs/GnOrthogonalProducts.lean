import GacalcProofs.GnOperations
import GacalcProofs.GnWedgeList

/-! # Products of orthogonal vectors in 𝒢ₙ: what projection and rejection do

    Two orthogonal vectors anticommute, so two adjacent ones inside a product may be exchanged for a
    minus sign (`swap_adjacent`). Everything here follows from that. Let `B = b₁*b₂*…*bₖ` be a product
    of orthogonal vectors, none of them zero.

    * **The part inside** the space of `B`. In `bᵢ*B` the `bᵢ` of `B` moves to the front one swap at a
      time and meets its equal, and `bᵢ*bᵢ = |bᵢ|²` is a number: what is left is a product of `k − 1`
      vectors (`mem_mul_prod`). So the product goes down a grade: it is all dot product.
    * **The part perpendicular** to every `bᵢ`. Its product with `B` is a product of `k + 1` orthogonal
      vectors: it goes up a grade (`isRVector_perp_mul_prod`), so it is all wedge.
    * **Back again.** Multiplying by `B⁻¹` cancels `B`, which returns the part unchanged.

    So `project B` returns the part inside and sends the other to 0, and `reject B` returns the part
    perpendicular and sends the other to 0 (`project_prod_add`, `reject_prod_add`). -/

open Finset

namespace GacalcProofs

namespace Gn

variable {n : ℕ}

/-! ## The swap -/

/-- **Orthogonal vectors anticommute:** `u*v = −(v*u)` when `u·v = 0`. The sum `u*v + v*u` is twice the
    dot product. -/
theorem vec_anticomm_perp {u v : Gn n} (hu : IsVector u) (hv : IsVector v) (h : dot u v = 0) :
    u * v = -(v * u) := by
  have hs := mul_add_mul_swap hu hv
  rw [(dot_eq_zero_iff hu hv).mp h, mul_zero, zero_smul] at hs
  exact eq_neg_of_add_eq_zero_left hs

-- twin: GacalcProofs.Gn.swap_adjacent
-- chain
/-- **Two adjacent orthogonal vectors in a product may be exchanged for a minus sign.** -/
theorem swap_adjacent (x y : Gn n) {u v : Gn n} (hu : IsVector u) (hv : IsVector v)
    (h : dot u v = 0) : x * (u * v) * y = -(x * (v * u) * y) := by
  calc x * (u * v) * y
    -- orthogonal vectors anticommute, above
    _ = x * -(v * u) * y := by rw [vec_anticomm_perp hu hv h]
    -- the minus sign moves out past `x`
    _ = -(x * (v * u)) * y := by rw [mul_neg]
    -- and out past `y`
    _ = -(x * (v * u) * y) := neg_mul _ _

/-! ## Back again: multiplying by `B` and then by `B⁻¹` -/

-- chain
/-- **When `a*B` is all dot product, the projection returns `a`.** -/
theorem project_of_mul_eq_dot {a B : Gn n} (ha : IsVector a) (hB : B * inverse B = 1)
    (h : a * B = dot a B) : project B a = a := by
  calc project B a
    -- the projection of a vector
    _ = dot a B * inverse B := project_of_isVector ha B
    -- the product is all dot product
    _ = a * B * inverse B := by rw [h]
    -- the product is associative
    _ = a * (B * inverse B) := mul_assoc _ _ _
    -- `B` times its inverse is 1
    _ = a * 1 := by rw [hB]
    -- a multivector times 1 is itself
    _ = a := mul_one a

-- chain
/-- **When `a*B` is all wedge, the rejection returns `a`.** -/
theorem reject_of_mul_eq_wedge {a B : Gn n} (hB : B * inverse B = 1) (h : a * B = wedge a B) :
    reject B a = a := by
  calc reject B a
    -- the definition
    _ = wedge a B * inverse B := rfl
    -- the product is all wedge
    _ = a * B * inverse B := by rw [h]
    -- the product is associative
    _ = a * (B * inverse B) := mul_assoc _ _ _
    -- `B` times its inverse is 1
    _ = a * 1 := by rw [hB]
    -- a multivector times 1 is itself
    _ = a := mul_one a

/-- With no dot product there is no projection. -/
theorem project_of_dot_eq_zero {a B : Gn n} (ha : IsVector a) (h : dot a B = 0) : project B a = 0 := by
  rw [project_of_isVector ha B, show inner a B = 0 from h, zero_mul]

/-- With no wedge there is no rejection. -/
theorem reject_of_wedge_eq_zero {a B : Gn n} (h : wedge a B = 0) : reject B a = 0 := by
  rw [reject, show outer a B = 0 from h, zero_mul]

/-! ## The grade of a product with a vector -/

/-- The outer product of an `r`-vector and an `s`-vector is the grade-`(r+s)` part of their product. -/
theorem outer_of_isRVector {r s : ℕ} {A B : Gn n} (hA : IsRVector r A) (hB : IsRVector s B) :
    outer A B = rVectorPart (r + s) (A * B) := by
  have hz : ∀ k, rVectorPart k (0 : Gn n) = 0 := fun k => by ext S; simp [rVectorPart]
  rw [outer, Finset.sum_eq_single r, Finset.sum_eq_single s]
  · simp [rVectorPart_of_isRVector hA, rVectorPart_of_isRVector hB]
  · intro k _ hk; simp [rVectorPart_of_isRVector hB, hk, hz]
  · intro h
    have h0 : B = 0 := eq_zero_of_isRVector_of_lt hB (by simp at h; omega)
    simp [h0, hz]
  · intro k _ hk; simp [rVectorPart_of_isRVector hA, hk, hz]
  · intro h
    have h0 : A = 0 := eq_zero_of_isRVector_of_lt hA (by simp at h; omega)
    simp [h0, hz]

/-- The dot product of a vector and an `s`-vector, `s ≥ 1`, is the grade-`(s−1)` part of their product. -/
theorem dot_of_isRVector {s : ℕ} {a B : Gn n} (ha : IsVector a) (hB : IsRVector s B) (hs : 1 ≤ s) :
    dot a B = rVectorPart (s - 1) (a * B) := by
  have hz : ∀ k, rVectorPart k (0 : Gn n) = 0 := fun k => by ext S; simp [rVectorPart]
  rw [dot, inner, Finset.sum_eq_single 1, Finset.sum_eq_single s]
  · simp [rVectorPart_of_isRVector (r := 1) ha, rVectorPart_of_isRVector hB,
      show s ≠ 0 by omega, max_eq_right hs, min_eq_left hs]
  · intro k _ hk; simp [rVectorPart_of_isRVector hB, hk, hz]
  · intro h
    have h0 : B = 0 := eq_zero_of_isRVector_of_lt hB (by simp at h; omega)
    simp [h0, hz]
  · intro k _ hk; simp [rVectorPart_of_isRVector (r := 1) ha, hk, hz]
  · intro h
    have h0 : a = 0 := eq_zero_of_isRVector_of_lt (r := 1) ha (by simp at h; omega)
    simp [h0, hz]

/-! ## A product of orthogonal vectors -/

/-- The factors of `B = b₁*b₂*…*bₖ`: vectors, none of them zero, each pair orthogonal. -/
structure OrthogonalFactors (L : List (Gn n)) : Prop where
  isVector : ∀ b ∈ L, IsVector b
  ne_zero : ∀ b ∈ L, b ≠ 0
  orthogonal : L.Pairwise fun a b => dot a b = 0

/-- What is left of the factors without the first. -/
theorem OrthogonalFactors.tail {b : Gn n} {L : List (Gn n)} (h : OrthogonalFactors (b :: L)) :
    OrthogonalFactors L where
  isVector := fun c hc => h.isVector c (List.mem_cons_of_mem b hc)
  ne_zero := fun c hc => h.ne_zero c (List.mem_cons_of_mem b hc)
  orthogonal := (List.pairwise_cons.mp h.orthogonal).2

/-- **A vector orthogonal to every factor passes through the product,** with one sign for each. -/
theorem perp_mul_prod {L : List (Gn n)} (hL : ∀ b ∈ L, IsVector b) {r : Gn n} (hr : IsVector r)
    (hperp : ∀ b ∈ L, dot r b = 0) : r * L.prod = involute L.prod * r := by
  induction L with
  | nil => simp [involute_one]
  | cons b L ih =>
    have hb : IsVector b := hL b (by simp)
    have ih' := ih (fun c hc => hL c (by simp [hc])) fun c hc => hperp c (by simp [hc])
    calc r * (b :: L).prod
      -- the first factor by itself
      _ = r * (b * L.prod) := by rw [List.prod_cons]
      -- the product is associative
      _ = r * b * L.prod := (mul_assoc _ _ _).symm
      -- swap `r` and `b`
      _ = -(b * r) * L.prod := by rw [vec_anticomm_perp hr hb (hperp b (by simp))]
      -- regroup, with the minus sign on `b`
      _ = -b * (r * L.prod) := by rw [neg_mul, neg_mul, mul_assoc]
      -- the other factors, by induction
      _ = -b * (involute L.prod * r) := by rw [ih']
      -- the sign that `b` takes
      _ = involute b * (involute L.prod * r) := by rw [involute_vec hb]
      -- regroup
      _ = involute b * involute L.prod * r := (mul_assoc _ _ _).symm
      -- the signs of a product are the signs of its factors
      _ = involute (b :: L).prod * r := by rw [List.prod_cons, involute_mul]

/-- **The product goes up a grade:** an `r` orthogonal to every factor, times a product that is a
    `k`-vector, is a `(k+1)`-vector. -/
theorem isRVector_perp_mul_prod {L : List (Gn n)} (hL : ∀ b ∈ L, IsVector b) {k : ℕ}
    (hk : IsRVector k L.prod) {r : Gn n} (hr : IsVector r) (hperp : ∀ b ∈ L, dot r b = 0) :
    IsRVector (k + 1) (r * L.prod) := by
  have hi : IsRVector k (involute L.prod) := fun S hS => by rw [involute, hk S hS, mul_zero]
  have hw : r * L.prod = outer (involute L.prod) r := by
    rw [← wedgeVec_eq_outer _ hr, wedgeVec, involute_involute, perp_mul_prod hL hr hperp]
    module
  rw [hw, outer_of_isRVector hi (s := 1) hr]
  exact fun S hS => by simp [rVectorPart, hS]

/-- **A product of `k` orthogonal vectors is a `k`-vector.** -/
theorem OrthogonalFactors.isRVector_prod {L : List (Gn n)} (h : OrthogonalFactors L) :
    IsRVector L.length L.prod := by
  induction L with
  | nil =>
    intro S hS
    rw [List.prod_nil, one_apply, ite_eq_right]
    rintro rfl
    exact hS (by simp)
  | cons b L ih =>
    rw [List.prod_cons, List.length_cons]
    exact isRVector_perp_mul_prod h.tail.isVector (ih h.tail) (h.isVector b (by simp))
      (List.pairwise_cons.mp h.orthogonal).1

/-- The squared length of a product of orthogonal vectors is not 0. -/
theorem OrthogonalFactors.magnitudeSquared_prod_ne_zero {L : List (Gn n)} (h : OrthogonalFactors L) :
    magnitudeSquared L.prod ≠ 0 := by
  rw [Ne, magnitudeSquared_eq_zero]
  induction L with
  | nil =>
    intro h0
    have h1 := congrFun h0 (∅ : Blade n)
    simp [one_apply] at h1
  | cons b L ih =>
    intro h0
    have hb : magnitudeSquared b ≠ 0 := fun hz => h.ne_zero b (by simp) (magnitudeSquared_eq_zero.mp hz)
    have h1 : b * (b * L.prod) = 0 := by rw [← List.prod_cons, h0, mul_zero]
    rw [← mul_assoc, vec_mul_self (h.isVector b (by simp)), smul_mul_assoc, one_mul] at h1
    exact ih h.tail ((smul_eq_zero.mp h1).resolve_left hb)

/-- **`B*B⁻¹ = 1`** for a product of orthogonal vectors. -/
theorem OrthogonalFactors.prod_mul_inverse {L : List (Gn n)} (h : OrthogonalFactors L) :
    L.prod * inverse L.prod = 1 := by
  have hrev : ∀ M : List (Gn n), (∀ b ∈ M, IsVector b) →
      M.prod * reverse M.prod = magnitudeSquared (reverse M.prod) • 1 := by
    intro M
    induction M with
    | nil => intro _; simp [reverse_one, magnitudeSquared, one_apply]
    | cons b M ih =>
      intro hM
      have hb : IsVector b := hM b (by simp)
      have ihM := ih fun c hc => hM c (by simp [hc])
      rw [List.prod_cons, reverse_mul, reverse_vec hb, magnitudeSquared_mul_vec _ hb]
      calc b * M.prod * (reverse M.prod * b) = b * (M.prod * reverse M.prod) * b := by noncomm_ring
        _ = (magnitudeSquared (reverse M.prod) * magnitudeSquared b) • 1 := by
          rw [ihM, mul_smul_comm, smul_mul_assoc, mul_one, vec_mul_self hb, smul_smul]
  have hsame : magnitudeSquared (reverse L.prod) = magnitudeSquared L.prod := by
    rw [magnitudeSquared_eq_sum, magnitudeSquared_eq_sum]
    refine Finset.sum_congr rfl fun S _ => ?_
    have hs : (sign S S : ℝ) * (sign S S : ℝ) = 1 := by exact_mod_cast sign_mul_self S S
    rw [reverse, mul_pow, sq (sign S S : ℝ), hs, one_mul]
  rw [inverse, mul_smul_comm, hrev L h.isVector, hsame, smul_smul,
    one_div_mul_cancel h.magnitudeSquared_prod_ne_zero, one_smul]

/-- **A factor cancels inside the product.** `bᵢ*B` is a number times the product of the other factors:
    the `bᵢ` of `B` moves to the front, one swap at a time, and `bᵢ*bᵢ = |bᵢ|²`. -/
theorem mem_mul_prod {L : List (Gn n)} (h : OrthogonalFactors L) {b : Gn n} (hb : b ∈ L) :
    ∃ (c : ℝ) (M : List (Gn n)), M.Sublist L ∧ M.length + 1 = L.length ∧ b * L.prod = c • M.prod := by
  induction L with
  | nil => simp at hb
  | cons d L ih =>
    have hd : IsVector d := h.isVector d (by simp)
    rcases List.mem_cons.mp hb with rfl | hbL
    · refine ⟨magnitudeSquared b, L, List.sublist_cons_self b L, rfl, ?_⟩
      calc b * (b :: L).prod
        -- the first factor by itself
        _ = b * (b * L.prod) := by rw [List.prod_cons]
        -- the product is associative
        _ = b * b * L.prod := (mul_assoc _ _ _).symm
        -- the square of a vector is its squared length
        _ = magnitudeSquared b • 1 * L.prod := by rw [vec_mul_self hd]
        -- a number times the rest
        _ = magnitudeSquared b • L.prod := by rw [smul_mul_assoc, one_mul]
    · obtain ⟨c, M, hM, hlen, hprod⟩ := ih h.tail hbL
      refine ⟨-c, d :: M, List.Sublist.cons_cons d hM, by simp [hlen], ?_⟩
      have hswap : d * b = -(b * d) :=
        vec_anticomm_perp hd (h.isVector b (by simp [hbL])) ((List.pairwise_cons.mp h.orthogonal).1 b hbL)
      calc b * (d :: L).prod
        -- the first factor by itself
        _ = b * (d * L.prod) := by rw [List.prod_cons]
        -- the product is associative
        _ = b * d * L.prod := (mul_assoc _ _ _).symm
        -- swap `b` and `d`
        _ = -(d * b) * L.prod := by rw [hswap, neg_neg]
        -- regroup
        _ = -(d * (b * L.prod)) := by rw [neg_mul, mul_assoc]
        -- the other factors, by induction
        _ = -(d * (c • M.prod)) := by rw [hprod]
        -- the number moves to the front
        _ = -c • (d * M.prod) := by rw [mul_smul_comm, neg_smul]
        -- the product with `d` as its first factor
        _ = -c • (d :: M).prod := by rw [List.prod_cons]

/-- **The product goes down a grade:** a combination of the `k` factors, times their product, is a
    `(k−1)`-vector. -/
theorem isRVector_span_mul_prod {L : List (Gn n)} (h : OrthogonalFactors L) {p : Gn n}
    (hp : p ∈ Submodule.span ℝ {b | b ∈ L}) : IsRVector (L.length - 1) (p * L.prod) := by
  induction hp using Submodule.span_induction with
  | mem b hb =>
    obtain ⟨c, M, hM, hlen, hprod⟩ := mem_mul_prod h hb
    have hMf : OrthogonalFactors M :=
      ⟨fun d hd => h.isVector d (hM.subset hd), fun d hd => h.ne_zero d (hM.subset hd), h.orthogonal.sublist hM⟩
    intro S hS
    rw [hprod, smul_apply, hMf.isRVector_prod S (by omega), mul_zero]
  | zero => intro S _; rw [zero_mul]; rfl
  | add u v _ _ hu hv => intro S hS; rw [add_mul, add_apply, hu S hS, hv S hS, add_zero]
  | smul k v _ hv => intro S hS; rw [smul_mul_assoc, smul_apply, hv S hS, mul_zero]

/-! ## The two parts -/

/-- The dot product distributes over a sum on its left. -/
theorem dot_add_left (a b B : Gn n) : dot (a + b) B = dot a B + dot b B := by
  simp only [dot, inner, rVectorPart_add, add_mul, ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun s _ => ?_
  by_cases h : r = 0 ∨ s = 0 <;> simp [h]

/-- The wedge distributes over a sum on its left. -/
theorem wedge_add_left (a b B : Gn n) : wedge (a + b) B = wedge a B + wedge b B := by
  simp only [wedge, outer, rVectorPart_add, add_mul, ← Finset.sum_add_distrib]

/-- A combination of vectors is a vector. -/
theorem isVector_of_mem_span {L : List (Gn n)} (hL : ∀ b ∈ L, IsVector b) {p : Gn n}
    (hp : p ∈ Submodule.span ℝ {b | b ∈ L}) : IsVector p := by
  induction hp using Submodule.span_induction with
  | mem b hb => exact hL b hb
  | zero => exact fun S _ => rfl
  | add u v _ _ hu hv => exact hu.add hv
  | smul k v _ hv => exact hv.smul k

/-- **Inside, the product is all dot product:** `p*B = p·B` and `p∧B = 0`. -/
theorem span_mul_prod {L : List (Gn n)} (h : OrthogonalFactors L) {p : Gn n}
    (hp : p ∈ Submodule.span ℝ {b | b ∈ L}) : p * L.prod = dot p L.prod ∧ wedge p L.prod = 0 := by
  have hv : IsVector p := isVector_of_mem_span h.isVector hp
  have hg := isRVector_span_mul_prod h hp
  have hw : wedge p L.prod = 0 := by
    rw [wedge, outer_of_isRVector (r := 1) hv h.isRVector_prod, rVectorPart_of_isRVector hg,
      ite_eq_right (by omega)]
  refine ⟨?_, hw⟩
  rcases Nat.eq_zero_or_pos L.length with h0 | h1
  · have hnil : L = [] := List.length_eq_zero_iff.mp h0
    subst hnil
    have hp0 : p = 0 := by simpa using hp
    rw [hp0, zero_mul, dot, zero_inner]
  · rw [dot_of_isRVector hv h.isRVector_prod h1, rVectorPart_of_isRVector hg, ite_eq_left rfl]

/-- **Outside, the product is all wedge:** `r*B = r∧B` and `r·B = 0`. -/
theorem perp_mul_prod_eq_wedge {L : List (Gn n)} (h : OrthogonalFactors L) {r : Gn n}
    (hr : IsVector r) (hperp : ∀ b ∈ L, dot r b = 0) :
    r * L.prod = wedge r L.prod ∧ dot r L.prod = 0 := by
  have hg := isRVector_perp_mul_prod h.isVector h.isRVector_prod hr hperp
  constructor
  · rw [wedge, outer_of_isRVector (r := 1) hr h.isRVector_prod, rVectorPart_of_isRVector hg,
      ite_eq_left (by omega)]
  · rcases Nat.eq_zero_or_pos L.length with h0 | h1
    · have hnil : L = [] := List.length_eq_zero_iff.mp h0
      subst hnil
      have h1' : maxGrade (1 : Gn n) = 0 := by
        rw [maxGrade]
        refine le_antisymm (Finset.sup_le fun S _ => ?_) (Nat.zero_le _)
        by_cases hS : S = ∅ <;> simp [one_apply, hS]
      rw [List.prod_nil, dot, inner_of_maxGrade_eq_zero r h1']
    · rw [dot_of_isRVector hr h.isRVector_prod h1, rVectorPart_of_isRVector hg, ite_eq_right (by omega)]

-- twin: GacalcProofs.Gn.project_prod_add
-- chain
/-- **The projection returns the part inside.** For `B = b₁*…*bₖ` and `a = p + r`, with `p` a combination
    of the `bᵢ` and `r` orthogonal to each of them, `project B a = p`. -/
theorem project_prod_add {L : List (Gn n)} (h : OrthogonalFactors L) {p r : Gn n}
    (hp : p ∈ Submodule.span ℝ {b | b ∈ L}) (hr : IsVector r) (hperp : ∀ b ∈ L, dot r b = 0) :
    project L.prod (p + r) = p := by
  have hv : IsVector p := isVector_of_mem_span h.isVector hp
  calc project L.prod (p + r)
    -- the projection of a vector
    _ = dot (p + r) L.prod * inverse L.prod := project_of_isVector (hv.add hr) _
    -- the dot product distributes
    _ = (dot p L.prod + dot r L.prod) * inverse L.prod := by rw [dot_add_left]
    -- the product distributes
    _ = dot p L.prod * inverse L.prod + dot r L.prod * inverse L.prod := add_mul _ _ _
    -- the first term is the projection of `p`
    _ = project L.prod p + dot r L.prod * inverse L.prod :=
        congrArg (· + dot r L.prod * inverse L.prod) (project_of_isVector hv _).symm
    -- the second term is the projection of `r`
    _ = project L.prod p + project L.prod r :=
        congrArg (project L.prod p + ·) (project_of_isVector hr _).symm
    -- the part inside comes back
    _ = p + project L.prod r := by
        rw [project_of_mul_eq_dot hv h.prod_mul_inverse (span_mul_prod h hp).1]
    -- the perpendicular part goes to 0
    _ = p + 0 := by rw [project_of_dot_eq_zero hr (perp_mul_prod_eq_wedge h hr hperp).2]
    -- adding 0 changes nothing
    _ = p := add_zero p

-- twin: GacalcProofs.Gn.reject_prod_add
-- chain
/-- **The rejection returns the perpendicular part:** `reject B (p + r) = r`. -/
theorem reject_prod_add {L : List (Gn n)} (h : OrthogonalFactors L) {p r : Gn n}
    (hp : p ∈ Submodule.span ℝ {b | b ∈ L}) (hr : IsVector r) (hperp : ∀ b ∈ L, dot r b = 0) :
    reject L.prod (p + r) = r := by
  calc reject L.prod (p + r)
    -- the definition
    _ = wedge (p + r) L.prod * inverse L.prod := rfl
    -- the wedge distributes
    _ = (wedge p L.prod + wedge r L.prod) * inverse L.prod := by rw [wedge_add_left]
    -- the product distributes
    _ = wedge p L.prod * inverse L.prod + wedge r L.prod * inverse L.prod := add_mul _ _ _
    -- the definition, read from right to left
    _ = reject L.prod p + reject L.prod r := rfl
    -- the part inside goes to 0
    _ = 0 + reject L.prod r := by rw [reject_of_wedge_eq_zero (span_mul_prod h hp).2]
    -- the perpendicular part comes back
    _ = 0 + r := by
        rw [reject_of_mul_eq_wedge h.prod_mul_inverse (perp_mul_prod_eq_wedge h hr hperp).1]
    -- adding 0 changes nothing
    _ = r := zero_add r

end Gn

end GacalcProofs
