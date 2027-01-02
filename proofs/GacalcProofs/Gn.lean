import Mathlib

/-! # 𝒢ₙ, the geometric algebra of every dimension `n`

    A multivector of 𝒢ₙ is a table of `2ⁿ` real coefficients, one for each set of basis-vector
    indices: the same data as gacalc's `Gn` blade dictionary (`src/gacalc/gn.py`), with the missing
    keys stored as zeros. Everything follows from one rule for blades, `e_S*e_T = ± e_{S ∆ T}`: an
    index in both sets cancels (`eᵢ*eᵢ = 1`), and the sign counts the pairs that are out of order.

    `G2.lean` and `G3.lean` write their algebras out coefficient by coefficient and stay as they
    are; `GnG2G3.lean` proves they are this algebra at `n = 2` and `n = 3`. Unlike them, `Gn n` is a
    ring, so these files write `+`, `*` and `•`, and `noncomm_ring`, `abel` and `module` work.

    1. The data structure and the product (`Gn`, `sign`, `mul_apply`).
    2. The sign is multiplicative (`sign_symmDiff_left`/`_right`), so the product is associative
       (`Gn.mul_assoc`), and 𝒢ₙ is a ring.
    3. `I² = (−1)^(n*(n−1)/2)` (`I_sq`); reversing a product reverses its factors; the grade
       involution.
    4. `|A|² = ⟨A~*A⟩₀` is the sum of the squared coefficients.
    5. Grades, vectors, and Hestenes' dot and wedge (`inner`, `outer`); `a*b = a·b + a∧b`;
       Lagrange's identity and Cauchy–Schwarz.
    6. Vectors from coordinates (`vec`).

    The angle between two vectors is in `GnAngle.lean`, the wedge of `k` vectors in
    `GnWedgeList.lean`, and the map from Mathlib's `CliffordAlgebra` in `GnMathlibBridge.lean`. -/

open Finset
open scoped symmDiff

namespace GacalcProofs

/-! ## 1. The data structure -/

/-- A basis blade of 𝒢ₙ: the set of its basis vectors' indices. `{0, 2}` is `e₁*e₃`. -/
abbrev Gn.Blade (n : ℕ) : Type := Finset (Fin n)

/-- A multivector of 𝒢ₙ: one real coefficient for each of the `2ⁿ` basis blades. -/
def Gn (n : ℕ) : Type := Gn.Blade n → ℝ

namespace Gn

variable {n : ℕ}

noncomputable instance : AddCommGroup (Gn n) := inferInstanceAs (AddCommGroup (Blade n → ℝ))
noncomputable instance : Module ℝ (Gn n) := inferInstanceAs (Module ℝ (Blade n → ℝ))

@[ext] protected theorem ext {A B : Gn n} (h : ∀ S, A S = B S) : A = B := funext h

@[simp] theorem add_apply (A B : Gn n) (S : Blade n) : (A + B) S = A S + B S := rfl
@[simp] theorem sub_apply (A B : Gn n) (S : Blade n) : (A - B) S = A S - B S := rfl
@[simp] theorem neg_apply (A : Gn n) (S : Blade n) : (-A) S = -A S := rfl
@[simp] theorem zero_apply (S : Blade n) : (0 : Gn n) S = 0 := rfl
@[simp] theorem smul_apply (k : ℝ) (A : Gn n) (S : Blade n) : (k • A) S = k * A S := rfl

/-- Moving `e_j` left past `e_i`: a sign if they are out of order, none otherwise. -/
def swapSign (i j : Fin n) : ℤ := if j < i then -1 else 1

/-- The sign of `e_S*e_T`: one flip for each pair that is out of order. -/
def sign (S T : Blade n) : ℤ := ∏ i ∈ S, ∏ j ∈ T, swapSign i j

/-- The **geometric product**: `e_S*e_T = ± e_{S ∆ T}`, extended to sums. The coefficient on `C`
    collects the pairs of blades whose product is `C`: any `S`, with `S ∆ C`. -/
noncomputable instance : Mul (Gn n) where
  mul A B := fun C => ∑ S, (sign S (S ∆ C) : ℝ) * A S * B (S ∆ C)

theorem mul_apply (A B : Gn n) (C : Blade n) :
    (A * B) C = ∑ S, (sign S (S ∆ C) : ℝ) * A S * B (S ∆ C) := rfl

/-- The basis blade `e_S`. -/
noncomputable def e (S : Blade n) : Gn n := fun T => if T = S then 1 else 0

noncomputable instance : One (Gn n) := ⟨e ∅⟩

/-- The scalar unit is the blade of no vectors. -/
theorem e_empty : (e ∅ : Gn n) = 1 := rfl

theorem one_apply (S : Blade n) : (1 : Gn n) S = if S = ∅ then 1 else 0 := rfl

/-- The coefficient of `1` in `1` is 1 … -/
theorem one_apply_empty : (1 : Gn n) ∅ = 1 := rfl
/-- … and in any other basis blade it is 0. -/
theorem e_apply_empty {S : Blade n} (hS : S ≠ ∅) : (e S : Gn n) ∅ = 0 := by
  simp [e, hS.symm]

/-! ## 2. The sign rule, and why the product is associative -/

theorem swapSign_mul_self (i j : Fin n) : swapSign i j * swapSign i j = 1 := by
  unfold swapSign; split <;> norm_num

/-- A product of signs over `S ∆ T` is the product over `S` times the product over `T`: an index in
    both is counted twice, and its sign squares to `1`. -/
theorem prod_symmDiff (f : Fin n → ℤ) (hf : ∀ i, f i * f i = 1) (S T : Blade n) :
    ∏ i ∈ S ∆ T, f i = (∏ i ∈ S, f i) * ∏ i ∈ T, f i := by
  have hd : Disjoint (S \ T) (T \ S) := disjoint_sdiff_sdiff
  have hS := Finset.prod_inter_mul_prod_sdiff S T f
  have hT := Finset.prod_inter_mul_prod_sdiff T S f
  have hI : (∏ i ∈ S ∩ T, f i) * ∏ i ∈ S ∩ T, f i = 1 := by
    rw [← Finset.prod_mul_distrib]; exact Finset.prod_eq_one fun i _ => hf i
  rw [Finset.inter_comm T S] at hT
  rw [symmDiff_def, Finset.sup_eq_union, Finset.prod_union hd, ← hS, ← hT]
  linear_combination (-(∏ i ∈ S \ T, f i) * ∏ i ∈ T \ S, f i) * hI

theorem rowSign_mul_self (i : Fin n) (T : Blade n) :
    (∏ j ∈ T, swapSign i j) * ∏ j ∈ T, swapSign i j = 1 := by
  rw [← Finset.prod_mul_distrib]; exact Finset.prod_eq_one fun j _ => swapSign_mul_self i j

theorem sign_mul_self (S T : Blade n) : sign S T * sign S T = 1 := by
  rw [sign, ← Finset.prod_mul_distrib]; exact Finset.prod_eq_one fun i _ => rowSign_mul_self i T

/-- The sign is multiplicative on the left … -/
theorem sign_symmDiff_left (S T U : Blade n) : sign (S ∆ T) U = sign S U * sign T U :=
  prod_symmDiff _ (fun i => rowSign_mul_self i U) S T

/-- … and on the right. -/
theorem sign_symmDiff_right (S T U : Blade n) : sign S (T ∆ U) = sign S T * sign S U := by
  simp only [sign, ← Finset.prod_mul_distrib]
  exact Finset.prod_congr rfl fun i _ => prod_symmDiff _ (swapSign_mul_self i) T U

@[simp] theorem sign_empty_left (S : Blade n) : sign ∅ S = 1 := by simp [sign]
@[simp] theorem sign_empty_right (S : Blade n) : sign S ∅ = 1 := by simp [sign]

/-- `S ↦ T ∆ S` is its own inverse, so it only reorders a sum over blades. -/
theorem sum_symmDiff (T : Blade n) (f : Blade n → ℝ) : ∑ S, f (T ∆ S) = ∑ S, f S :=
  Equiv.sum_comp (Function.Involutive.toPerm (T ∆ ·) fun S => symmDiff_symmDiff_cancel_left T S) f

/-- **The geometric product is associative**, in every dimension. -/
protected theorem mul_assoc (A B C : Gn n) : A * B * C = A * (B * C) := by
  ext W
  simp only [mul_apply, Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun S _ => ?_
  rw [← sum_symmDiff S]
  refine Finset.sum_congr rfl fun T _ => ?_
  have h1 : S ∆ (S ∆ T) = T := symmDiff_symmDiff_cancel_left S T
  have h2 : T ∆ (S ∆ W) = S ∆ T ∆ W := by rw [← symmDiff_assoc, symmDiff_comm T S]
  have h3 : S ∆ W = T ∆ (S ∆ T ∆ W) := by rw [← h2, symmDiff_symmDiff_cancel_left]
  have hs : sign (S ∆ T) (S ∆ T ∆ W) * sign S T = sign S (S ∆ W) * sign T (S ∆ T ∆ W) := by
    have h4 : sign S (S ∆ W) = sign S T * sign S (S ∆ T ∆ W) := by rw [← sign_symmDiff_right, ← h3]
    rw [sign_symmDiff_left S T, h4]; ring
  rw [h1, h2]
  have hs' : (sign (S ∆ T) (S ∆ T ∆ W) : ℝ) * sign S T = sign S (S ∆ W) * sign T (S ∆ T ∆ W) := by
    exact_mod_cast hs
  linear_combination (A S * B T * C (S ∆ T ∆ W)) * hs'

protected theorem one_mul (A : Gn n) : 1 * A = A := by
  ext C
  have hC : ∅ ∆ C = C := bot_symmDiff C
  rw [mul_apply, Finset.sum_eq_single ∅]
  · simp [one_apply, hC]
  · intro S _ hS; simp [one_apply, hS]
  · simp

protected theorem mul_one (A : Gn n) : A * 1 = A := by
  ext C
  rw [mul_apply, Finset.sum_eq_single C]
  · simp [one_apply]
  · intro S _ hS
    have : S ∆ C ≠ ∅ := fun h => hS (symmDiff_eq_bot.mp h)
    simp [one_apply, this]
  · simp

/-- 𝒢ₙ is a ring, so `noncomm_ring` and `abel` work on multivectors. -/
noncomputable instance : Ring (Gn n) where
  __ := (inferInstance : AddCommGroup (Gn n))
  mul := (· * ·)
  one := 1
  mul_assoc := Gn.mul_assoc
  one_mul := Gn.one_mul
  mul_one := Gn.mul_one
  zero_mul A := by ext C; simp [mul_apply]
  mul_zero A := by ext C; simp [mul_apply]
  left_distrib A B C := by
    ext W; simp only [mul_apply, add_apply, mul_add, Finset.sum_add_distrib]
  right_distrib A B C := by
    ext W; simp only [mul_apply, add_apply, mul_add, add_mul, Finset.sum_add_distrib]

/-- … and an algebra over the reals: numbers pull out of products. -/
noncomputable instance : Algebra ℝ (Gn n) :=
  Algebra.ofModule
    (fun k A B => by
      ext C; simp only [mul_apply, smul_apply, Finset.mul_sum]
      exact Finset.sum_congr rfl fun _ _ => by ring)
    (fun k A B => by
      ext C; simp only [mul_apply, smul_apply, Finset.mul_sum]
      exact Finset.sum_congr rfl fun _ _ => by ring)

/-- The blade rule itself: `e_S*e_T = ± e_{S ∆ T}`. -/
theorem e_mul_e (S T : Blade n) : e S * e T = (sign S T : ℝ) • e (S ∆ T) := by
  ext C
  rw [mul_apply, Finset.sum_eq_single S]
  · by_cases h : C = S ∆ T
    · subst h; simp [e]
    · have : S ∆ C ≠ T := fun h' => h (by rw [← h', symmDiff_symmDiff_cancel_left])
      simp [e, h, this]
  · intro U _ hU; simp [e, hU]
  · simp

/-! ## 3. The pseudoscalar's square in every dimension, the reverse and the grade involution -/

/-- **`e_S*e_S = (−1)^(r*(r−1)/2)`** for a blade of `r` basis vectors (`r choose 2`): the last one
    passes the other `r − 1`, then the same for what is left. -/
theorem sign_self (S : Blade n) : sign S S = (-1) ^ S.card.choose 2 := by
  induction S using Finset.induction_on_max with
  | empty => simp
  | insert m s hm ih =>
    have hms : m ∉ s := fun h => lt_irrefl _ (hm m h)
    have hrow : ∏ j ∈ insert m s, swapSign m j = (-1) ^ s.card := by
      rw [Finset.prod_insert hms, swapSign, ite_eq_right (lt_irrefl _), one_mul]
      rw [Finset.prod_congr rfl fun j hj => show swapSign m j = -1 from ite_eq_left (hm j hj),
        Finset.prod_const]
    have hrest : ∏ i ∈ s, ∏ j ∈ insert m s, swapSign i j = sign s s := by
      refine Finset.prod_congr rfl fun i hi => ?_
      rw [Finset.prod_insert hms, swapSign, ite_eq_right (not_lt_of_gt (hm i hi)), one_mul]
    rw [sign, Finset.prod_insert hms, hrow, hrest, ih, Finset.card_insert_of_notMem hms, ← pow_add]
    congr 1
    rw [Nat.choose_succ_succ' s.card 1, Nat.choose_one_right]

/-- The unit pseudoscalar `e₁*…*eₙ`. -/
noncomputable def I : Gn n := e univ

/-- **`I² = (−1)^(n*(n−1)/2)` in every dimension.** -/
theorem I_sq : (I : Gn n) * I = ((-1 : ℝ) ^ n.choose 2) • 1 := by
  rw [I, e_mul_e, sign_self, symmDiff_self, Finset.card_univ, Fintype.card_fin]
  push_cast; rfl

/-- The **reverse**: each blade's factors in the opposite order, `(−1)^(r*(r−1)/2)` on grade `r`
    (`sign_self`). -/
noncomputable def reverse (A : Gn n) : Gn n := fun S => (sign S S : ℝ) * A S

/-- **Reversing a product reverses the factors**: `(A*B)~ = B~*A~`. -/
theorem reverse_mul (A B : Gn n) : reverse (A * B) = reverse B * reverse A := by
  ext C
  simp only [reverse, mul_apply, Finset.mul_sum]
  rw [← sum_symmDiff C]
  refine Finset.sum_congr rfl fun S _ => ?_
  have h1 : C ∆ S ∆ C = S := by rw [symmDiff_comm C S, symmDiff_symmDiff_cancel_right]
  have h2 : C ∆ S = S ∆ C := symmDiff_comm C S
  rw [h1, h2]
  have hC : C = S ∆ (S ∆ C) := (symmDiff_symmDiff_cancel_left S C).symm
  have hs : sign C C * sign (S ∆ C) S = sign S (S ∆ C) * sign S S * sign (S ∆ C) (S ∆ C) := by
    generalize hT : S ∆ C = T at *
    rw [hC, sign_symmDiff_left, sign_symmDiff_right, sign_symmDiff_right]
    linear_combination (sign S S * sign S T * sign T T) * sign_mul_self T S
  have hs' : (sign C C : ℝ) * sign (S ∆ C) S
      = sign S (S ∆ C) * sign S S * sign (S ∆ C) (S ∆ C) := by exact_mod_cast hs
  linear_combination (A (S ∆ C) * B S) * hs'

theorem reverse_add (A B : Gn n) : reverse (A + B) = reverse A + reverse B := by
  ext S; simp only [reverse, add_apply]; ring

theorem reverse_sub (A B : Gn n) : reverse (A - B) = reverse A - reverse B := by
  ext S; simp only [reverse, sub_apply]; ring

theorem reverse_smul (k : ℝ) (A : Gn n) : reverse (k • A) = k • reverse A := by
  ext S; simp only [reverse, smul_apply]; ring

theorem reverse_one : reverse (1 : Gn n) = 1 := by
  ext S; by_cases h : S = ∅ <;> simp [reverse, one_apply, h]

/-- The **grade involution** `A^`: a sign on every odd grade. -/
noncomputable def involute (A : Gn n) : Gn n := fun S => (-1) ^ S.card * A S

theorem neg_one_pow_symmDiff (S T : Blade n) :
    (-1 : ℤ) ^ (S ∆ T).card = (-1) ^ S.card * (-1) ^ T.card := by
  simpa using prod_symmDiff (fun _ : Fin n => (-1 : ℤ)) (fun _ => by norm_num) S T

theorem involute_mul (A B : Gn n) : involute (A * B) = involute A * involute B := by
  ext C
  simp only [involute, mul_apply, Finset.mul_sum]
  refine Finset.sum_congr rfl fun S _ => ?_
  have h := neg_one_pow_symmDiff S (S ∆ C)
  rw [symmDiff_symmDiff_cancel_left] at h
  have h' : (-1 : ℝ) ^ C.card = (-1) ^ S.card * (-1) ^ (S ∆ C).card := by exact_mod_cast h
  rw [h']; ring

theorem involute_add (A B : Gn n) : involute (A + B) = involute A + involute B := by
  ext S; simp only [involute, add_apply]; ring
theorem involute_smul (k : ℝ) (A : Gn n) : involute (k • A) = k • involute A := by
  ext S; simp only [involute, smul_apply]; ring
theorem involute_one : involute (1 : Gn n) = 1 := by
  ext S; by_cases h : S = ∅ <;> simp [involute, one_apply, h]
theorem involute_involute (A : Gn n) : involute (involute A) = A := by
  ext S; simp only [involute, ← mul_assoc, ← pow_add, ← two_mul]; simp

/-! ## 4. Magnitude -/

/-- `|A|²`, the plain-number part of `A~*A`, as in Hestenes. -/
noncomputable def magnitudeSquared (A : Gn n) : ℝ := (reverse A * A) ∅

/-- `|A|²` is the sum of the squared coefficients. -/
theorem magnitudeSquared_eq_sum (A : Gn n) : magnitudeSquared A = ∑ S, A S ^ 2 := by
  rw [magnitudeSquared, mul_apply]
  refine Finset.sum_congr rfl fun S _ => ?_
  have h : (sign S S : ℝ) * sign S S = 1 := by exact_mod_cast sign_mul_self S S
  have hS : S ∆ ∅ = S := symmDiff_bot S
  rw [hS, reverse]; linear_combination (A S ^ 2) * h

theorem magnitudeSquared_nonneg (A : Gn n) : 0 ≤ magnitudeSquared A := by
  rw [magnitudeSquared_eq_sum]; exact Finset.sum_nonneg fun _ _ => sq_nonneg _

theorem magnitudeSquared_eq_zero {A : Gn n} : magnitudeSquared A = 0 ↔ A = 0 := by
  have h0 : ∀ S ∈ (univ : Finset (Blade n)), 0 ≤ A S ^ 2 := fun _ _ => sq_nonneg _
  rw [magnitudeSquared_eq_sum, Finset.sum_eq_zero_iff_of_nonneg h0]
  constructor
  · intro h; ext S; simpa using h S (Finset.mem_univ S)
  · rintro rfl S _; simp

/-- The magnitude `|A|`. -/
noncomputable def magnitude (A : Gn n) : ℝ := √(magnitudeSquared A)

theorem magnitude_sq (A : Gn n) : magnitude A ^ 2 = magnitudeSquared A := Real.sq_sqrt (magnitudeSquared_nonneg A)

theorem magnitude_nonneg (A : Gn n) : 0 ≤ magnitude A := Real.sqrt_nonneg _

theorem magnitude_pos {A : Gn n} (h : A ≠ 0) : 0 < magnitude A :=
  Real.sqrt_pos.mpr ((magnitudeSquared_nonneg A).lt_of_ne fun h0 => h (magnitudeSquared_eq_zero.mp h0.symm))

/-- The plain-number part does not care about the order of two factors. -/
theorem scalar_mul_comm (A B : Gn n) : (A * B) ∅ = (B * A) ∅ := by
  simp only [mul_apply]
  refine Finset.sum_congr rfl fun S _ => ?_
  have h : S ∆ ∅ = S := symmDiff_bot S
  rw [h]; ring

/-! ## 5. Grades, and Hestenes' dot and wedge -/

/-- `⟨A⟩_r`, the grade-`r` part: the coefficients on blades of `r` basis vectors. -/
noncomputable def rVectorPart (r : ℕ) (A : Gn n) : Gn n := fun S => if S.card = r then A S else 0

@[simp] theorem rVectorPart_zero (r : ℕ) : rVectorPart r (0 : Gn n) = 0 := by
  ext S; simp [rVectorPart]

/-! The grade part is linear: it passes through a sum, a numerical factor and a minus sign. -/

theorem rVectorPart_add (r : ℕ) (A B : Gn n) :
    rVectorPart r (A + B) = rVectorPart r A + rVectorPart r B := by
  ext S; by_cases h : S.card = r <;> simp [rVectorPart, h]
theorem rVectorPart_smul (r : ℕ) (k : ℝ) (A : Gn n) :
    rVectorPart r (k • A) = k • rVectorPart r A := by
  ext S; by_cases h : S.card = r <;> simp [rVectorPart, h]
theorem rVectorPart_neg (r : ℕ) (A : Gn n) : rVectorPart r (-A) = -rVectorPart r A := by
  ext S; by_cases h : S.card = r <;> simp [rVectorPart, h]

/-- A basis blade of `r` vectors is its own grade-`r` part … -/
theorem rVectorPart_e_of_card {r : ℕ} {S : Blade n} (h : S.card = r) : rVectorPart r (e S) = e S := by
  ext T; by_cases hT : T = S
  · subst hT; simp [rVectorPart, h]
  · simp [rVectorPart, e, hT]

/-- … and has no part of any other grade. -/
theorem rVectorPart_e_of_card_ne {r : ℕ} {S : Blade n} (h : S.card ≠ r) : rVectorPart r (e S) = 0 := by
  ext T; by_cases hT : T = S
  · subst hT; simp [rVectorPart, h]
  · simp [rVectorPart, e, hT]

/-- **A multivector is the sum of its grade parts** (H&S eq. 1.9), `A = ⟨A⟩₀ + ⟨A⟩₁ + … + ⟨A⟩ₙ`: the
    first step of every calculation that breaks a product down by grades. -/
theorem eq_sum_rVectorPart (A : Gn n) : A = ∑ r ∈ range (n + 1), rVectorPart r A := by
  ext S
  have happ : (∑ r ∈ range (n + 1), rVectorPart r A) S = ∑ r ∈ range (n + 1), rVectorPart r A S :=
    Finset.sum_apply S _ _
  have hS : S.card < n + 1 := Nat.lt_succ_of_le (by simpa using Finset.card_le_univ S)
  rw [happ]; simp [rVectorPart, hS]

/-- **The reverse is the signed sum of the grade parts:** grade `r` takes `(−1)^(r*(r−1)/2)`
    (H&S eq. 1.19). `G1.reverse`, `G2.reverse` and `G3.reverse` are this sum written out. -/
theorem reverse_eq_sum_rVectorPart (A : Gn n) :
    reverse A = ∑ r ∈ range (n + 1), ((-1 : ℝ) ^ (r * (r - 1) / 2)) • rVectorPart r A := by
  ext S
  have happ : (∑ r ∈ range (n + 1), ((-1 : ℝ) ^ (r * (r - 1) / 2)) • rVectorPart r A) S
      = ∑ r ∈ range (n + 1), (-1 : ℝ) ^ (r * (r - 1) / 2) * rVectorPart r A S :=
    Finset.sum_apply S _ _
  have hS : S.card < n + 1 := Nat.lt_succ_of_le (by simpa using Finset.card_le_univ S)
  rw [happ, reverse, sign_self, Nat.choose_two_right]; simp [rVectorPart, hS]

-- chain
/-- **The product, expanded by grades:** `A*B = Σ_r Σ_s ⟨A⟩_r*⟨B⟩_s`. The inner and the outer
    product below are this sum with one grade kept of each term. -/
theorem mul_eq_sum_rVectorPart_mul (A B : Gn n) :
    A * B = ∑ r ∈ range (n + 1), ∑ s ∈ range (n + 1), rVectorPart r A * rVectorPart s B := by
  calc A * B
    -- each factor is the sum of its grade parts (H&S eq. 1.9)
    _ = (∑ r ∈ range (n + 1), rVectorPart r A) * ∑ s ∈ range (n + 1), rVectorPart s B := by
        rw [← eq_sum_rVectorPart A, ← eq_sum_rVectorPart B]
    -- the product distributes over both sums
    _ = ∑ r ∈ range (n + 1), ∑ s ∈ range (n + 1), rVectorPart r A * rVectorPart s B := by
        rw [Finset.sum_mul_sum]

/-- A vector: only grade 1. -/
def IsVector (a : Gn n) : Prop := ∀ S, S.card ≠ 1 → a S = 0

/-- `A` is homogeneous of grade `r` (an `r`-vector): every coefficient on a blade of another grade
    is zero. gacalc's `is_homogeneous_of_grade_r`; `0` qualifies for every `r`. -/
def IsRVector (r : ℕ) (A : Gn n) : Prop := ∀ S, S.card ≠ r → A S = 0

/-- A vector is an `r`-vector of grade 1. -/
theorem isVector_iff_isRVector_one (a : Gn n) : IsVector a ↔ IsRVector 1 a := Iff.rfl

/-- `A` is a scalar: homogeneous of grade 0. gacalc's `is_scalar`. -/
def IsScalar (A : Gn n) : Prop := IsRVector 0 A

/-- `B` is a bivector: homogeneous of grade 2. gacalc's `is_bivector`; its coordinate forms are
    `G2.IsBivector` and `G3.IsBivector` (`isBivector_toG2`, `isBivector_toG3`). -/
def IsBivector (B : Gn n) : Prop := IsRVector 2 B

/-- `T` is a trivector: homogeneous of grade 3. gacalc's `is_trivector`; its coordinate form is
    `G3.IsTrivector` (`isTrivector_toG3`). -/
def IsTrivector (T : Gn n) : Prop := IsRVector 3 T

theorem IsVector.add {a b : Gn n} (ha : IsVector a) (hb : IsVector b) : IsVector (a + b) :=
  fun S hS => by simp [ha S hS, hb S hS]
theorem IsVector.sub {a b : Gn n} (ha : IsVector a) (hb : IsVector b) : IsVector (a - b) :=
  fun S hS => by simp [ha S hS, hb S hS]
theorem IsVector.smul {a : Gn n} (ha : IsVector a) (k : ℝ) : IsVector (k • a) :=
  fun S hS => by simp [ha S hS]

/-- Hestenes' **inner product** of multivectors (H&S eq. 1.21): `⟨⟨A⟩_r ⟨B⟩_s⟩_{|r−s|}` summed over the
    grades, with `0` when either is a plain number. -/
noncomputable def inner (A B : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1), ∑ s ∈ range (n + 1),
    if r = 0 ∨ s = 0 then 0 else rVectorPart (max r s - min r s) (rVectorPart r A * rVectorPart s B)

/-- Hestenes' **outer product** (H&S eq. 1.22): `⟨⟨A⟩_r ⟨B⟩_s⟩_{r+s}` summed over the grades. -/
noncomputable def outer (A B : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1), ∑ s ∈ range (n + 1), rVectorPart (r + s) (rVectorPart r A * rVectorPart s B)

/-- The dot product `A·B` of any two multivectors: a spelling of `inner`, as Python's `dot` is a
    spelling of `inner_product`. For two vectors it is `scalarProduct a b • 1` (`inner_vec`). -/
noncomputable def dot (A B : Gn n) : Gn n := inner A B

/-- The scalar product `⟨A*B⟩₀` (H&S eq. 1.44), the plain-number part of `a*b`: Python's
    `scalar_product`. On two vectors it is the dot product as a number. -/
noncomputable def scalarProduct (a b : Gn n) : ℝ := (a * b) ∅

/-- The wedge `A∧B` of any two multivectors: a spelling of `outer`, as `dot` is a spelling of
    `inner`, and as `wedge` is the general operation in `G1`, `G2` and `G3`. For two vectors it is
    the grade-2 part of `a*b` (`wedge_vec`). -/
noncomputable def wedge (A B : Gn n) : Gn n := outer A B

theorem rVectorPart_vec {a : Gn n} (ha : IsVector a) (r : ℕ) :
    rVectorPart r a = if r = 1 then a else 0 := by
  ext S
  by_cases hr : r = 1
  · subst hr; by_cases hS : S.card = 1 <;> simp [rVectorPart, hS, ha S]
  · by_cases hS : S.card = r
    · simp [rVectorPart, hS, hr, ha S (by omega)]
    · simp [rVectorPart, hS, hr]

/-- A vector is its own grade-1 part … -/
theorem rVectorPart_one_of_isVector {a : Gn n} (ha : IsVector a) : rVectorPart 1 a = a := by
  rw [rVectorPart_vec ha, ite_eq_left rfl]

/-- … and its other grade parts are 0. -/
theorem rVectorPart_of_isVector_of_ne {a : Gn n} (ha : IsVector a) {r : ℕ} (hr : r ≠ 1) :
    rVectorPart r a = 0 := by
  rw [rVectorPart_vec ha, ite_eq_right hr]

/-- **On two vectors the outer product is the grade-2 part of the product:** of the sum over
    grades only `r = s = 1` is not zero. -/
theorem outer_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    outer a b = rVectorPart 2 (a * b) := by
  rcases Nat.eq_zero_or_pos n with rfl | hn
  · have ha0 : a = 0 := by ext S; exact ha S (by simp [Subsingleton.elim S ∅])
    subst ha0
    ext S; simp [outer, rVectorPart, mul_apply]
  · rw [outer, Finset.sum_eq_single 1, Finset.sum_eq_single 1]
    · simp [rVectorPart_vec ha, rVectorPart_vec hb]
    · intro s _ hs; simp [rVectorPart_vec hb, hs]
    · intro h; simp at h; omega
    · intro r _ hr; simp [rVectorPart_vec ha, hr]
    · intro h; simp at h; omega

/-- **The wedge of two vectors is the grade-2 part of their product.** `wedge` is the outer
    product of any two multivectors; a proof about two vectors starts from this form. -/
theorem wedge_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    wedge a b = rVectorPart 2 (a * b) :=
  outer_vec ha hb

/-- On two vectors Hestenes' inner product is the scalar product, as a scalar. -/
theorem inner_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) : inner a b = scalarProduct a b • 1 := by
  rcases Nat.eq_zero_or_pos n with rfl | hn
  · have ha0 : a = 0 := by ext S; exact ha S (by simp [Subsingleton.elim S ∅])
    subst ha0
    ext S; simp [inner, scalarProduct, mul_apply]
  · rw [inner, Finset.sum_eq_single 1, Finset.sum_eq_single 1]
    · simp only [rVectorPart_vec ha, rVectorPart_vec hb]
      ext S; by_cases hS : S = ∅ <;> simp [rVectorPart, scalarProduct, one_apply, hS]
    · intro s _ hs; simp [rVectorPart_vec hb, hs]
    · intro h; simp at h; omega
    · intro r _ hr; simp [rVectorPart_vec ha, hr]
    · intro h; simp at h; omega

/-- **For two vectors the dot product is their scalar product, as a scalar:** `inner_vec` under
    the name `dot`. A statement about two vectors is written with `dot`, and its proof reaches
    the number by rewriting with this. -/
theorem dot_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) : dot a b = scalarProduct a b • 1 :=
  inner_vec ha hb

/-- **The dot product of two vectors is 0 exactly when their scalar product is the number 0.** -/
theorem dot_eq_zero_iff {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    dot a b = 0 ↔ scalarProduct a b = 0 := by
  rw [dot_vec ha hb]
  constructor
  · intro h
    have h0 := congrFun h (∅ : Blade n)
    simpa [one_apply] using h0
  · intro h
    rw [h, zero_smul]

/-- The product of two vectors has only grades 0 and 2: two singletons differ in 0 or 2 places. -/
theorem mul_vec_grades {a b : Gn n} (ha : IsVector a) (hb : IsVector b) (C : Blade n)
    (h0 : C ≠ ∅) (h2 : C.card ≠ 2) : (a * b) C = 0 := by
  rw [mul_apply]
  refine Finset.sum_eq_zero fun S _ => ?_
  by_cases hS : S.card = 1
  · by_cases hT : (S ∆ C).card = 1
    · exfalso
      obtain ⟨i, rfl⟩ := Finset.card_eq_one.mp hS
      obtain ⟨j, hj⟩ := Finset.card_eq_one.mp hT
      have hC : C = {i} ∆ {j} := by rw [← hj, symmDiff_symmDiff_cancel_left]
      by_cases hij : i = j
      · subst hij; exact h0 (by rw [hC, symmDiff_self]; rfl)
      · apply h2
        have hd : Disjoint ({i} : Blade n) {j} := by simpa using hij
        rw [hC, hd.symmDiff_eq_sup, Finset.sup_eq_union, Finset.card_union_of_disjoint hd]
        simp
    · rw [hb _ hT, mul_zero]
  · rw [ha S hS, mul_zero, zero_mul]

/-- **The fundamental identity `a*b = a·b + a∧b`**, for vectors in every dimension. -/
theorem mul_eq_dot_add_wedge {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    a * b = dot a b + wedge a b := by
  rw [dot_vec ha hb, wedge_vec ha hb]
  ext C
  by_cases h0 : C = ∅
  · subst h0; simp [scalarProduct, rVectorPart, one_apply]
  · by_cases h2 : C.card = 2
    · simp [rVectorPart, one_apply, h0, h2]
    · simp [rVectorPart, one_apply, h0, h2, mul_vec_grades ha hb C h0 h2]

/-- Reversing does nothing to a vector. -/
theorem reverse_vec {a : Gn n} (ha : IsVector a) : reverse a = a := by
  ext S
  by_cases hS : S.card = 1
  · simp [reverse, sign_self, hS]
  · simp [reverse, ha S hS]

theorem involute_vec {v : Gn n} (hv : IsVector v) : involute v = -v := by
  ext S; by_cases hS : S.card = 1 <;> simp [involute, hS, hv S]

theorem reverse_mul_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    reverse (a * b) = b * a := by
  rw [reverse_mul, reverse_vec ha, reverse_vec hb]

theorem scalarProduct_comm (a b : Gn n) : scalarProduct a b = scalarProduct b a :=
  scalar_mul_comm a b

/-- The wedge changes sign when the vectors swap. -/
theorem wedge_antisymm {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    wedge b a = -wedge a b := by
  ext C
  rw [wedge_vec hb ha, wedge_vec ha hb, ← reverse_mul_vec ha hb]
  by_cases h2 : C.card = 2 <;> simp [rVectorPart, reverse, h2, sign_self]

/-- **`a·b = ½(ab + ba)`** (H&S). -/
theorem dot_is_sym_part {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    (1 / 2 : ℝ) • (a * b + b * a) = dot a b := by
  rw [dot_vec ha hb, mul_eq_dot_add_wedge ha hb, dot_vec ha hb, mul_eq_dot_add_wedge hb ha, dot_vec hb ha, wedge_antisymm ha hb, scalarProduct_comm b a]
  module

/-- **`a∧b = ½(ab − ba)`** (H&S). -/
theorem wedge_is_antisym_part {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    (1 / 2 : ℝ) • (a * b - b * a) = wedge a b := by
  rw [mul_eq_dot_add_wedge ha hb, dot_vec ha hb, mul_eq_dot_add_wedge hb ha, dot_vec hb ha, wedge_antisymm ha hb, scalarProduct_comm b a]
  module

/-- **`a*a = |a|²`**: a vector times itself is a plain number, since `a∧a = −(a∧a)`. -/
theorem vec_mul_self {a : Gn n} (ha : IsVector a) : a * a = magnitudeSquared a • 1 := by
  have hw : wedge a a = 0 := by
    have h := wedge_antisymm ha ha
    have h2 : (2 : ℝ) • wedge a a = 0 := by rw [two_smul]; nth_rewrite 1 [h]; simp
    exact (smul_eq_zero.mp h2).resolve_left two_ne_zero
  rw [mul_eq_dot_add_wedge ha ha, dot_vec ha ha, hw, add_zero, magnitudeSquared, reverse_vec ha, scalarProduct]

theorem scalarProduct_self {a : Gn n} (ha : IsVector a) : scalarProduct a a = magnitudeSquared a := by
  rw [magnitudeSquared, reverse_vec ha, scalarProduct]

theorem scalarProduct_add_left (a b c : Gn n) : scalarProduct (a + b) c = scalarProduct a c + scalarProduct b c := by
  simp only [scalarProduct, add_mul, add_apply]
theorem scalarProduct_sub_left (a b c : Gn n) : scalarProduct (a - b) c = scalarProduct a c - scalarProduct b c := by
  simp only [scalarProduct, sub_mul, sub_apply]
theorem scalarProduct_smul_left (k : ℝ) (a b : Gn n) : scalarProduct (k • a) b = k * scalarProduct a b := by
  simp only [scalarProduct, smul_mul_assoc, smul_apply]
theorem scalarProduct_add_right (a b c : Gn n) : scalarProduct a (b + c) = scalarProduct a b + scalarProduct a c := by
  simp only [scalarProduct, mul_add, add_apply]
theorem scalarProduct_sub_right (a b c : Gn n) : scalarProduct a (b - c) = scalarProduct a b - scalarProduct a c := by
  simp only [scalarProduct, mul_sub, sub_apply]
theorem scalarProduct_smul_right (k : ℝ) (a b : Gn n) : scalarProduct a (k • b) = k * scalarProduct a b := by
  simp only [scalarProduct, mul_smul_comm, smul_apply]

/-- Multiplying ANY multivector by a vector scales `|·|²` by the vector's: `(A*r)~*(A*r)` is
    `r*(A~*A)*r`, the plain-number part does not care about the order of two factors, and
    `r*r = |r|²`. -/
theorem magnitudeSquared_mul_vec (A : Gn n) {r : Gn n} (hr : IsVector r) :
    magnitudeSquared (A * r) = magnitudeSquared A * magnitudeSquared r := by
  calc magnitudeSquared (A * r) = (r * (reverse A * A * r)) ∅ := by
        rw [magnitudeSquared, reverse_mul, reverse_vec hr]; simp only [mul_assoc]
    _ = (reverse A * A * (r * r)) ∅ := by rw [scalar_mul_comm]; simp only [mul_assoc]
    _ = magnitudeSquared A * magnitudeSquared r := by rw [vec_mul_self hr]; simp [magnitudeSquared, mul_comm]

/-- … and so multiplies the magnitudes. -/
theorem magnitude_mul_vec (A : Gn n) {r : Gn n} (hr : IsVector r) :
    magnitude (A * r) = magnitude A * magnitude r := by
  rw [magnitude, magnitudeSquared_mul_vec A hr, Real.sqrt_mul (magnitudeSquared_nonneg A)]; rfl

/-- **Lagrange's identity in every dimension**: `(a·b)² + |a∧b|² = |a|²*|b|²`. The two grades of `a*b`
    split its squared length. -/
theorem lagrange {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    scalarProduct a b ^ 2 + magnitudeSquared (wedge a b) = magnitudeSquared a * magnitudeSquared b := by
  rw [← magnitudeSquared_mul_vec a hb, mul_eq_dot_add_wedge ha hb, dot_vec ha hb, magnitudeSquared_eq_sum, magnitudeSquared_eq_sum,
    ← Finset.add_sum_erase _ _ (Finset.mem_univ ∅),
    ← Finset.add_sum_erase _ (fun S => (scalarProduct a b • (1 : Gn n) + wedge a b) S ^ 2)
      (Finset.mem_univ ∅)]
  have h0 : wedge a b ∅ = 0 := by rw [wedge_vec ha hb]; simp [rVectorPart]
  have hr : ∀ S ∈ univ.erase (∅ : Blade n),
      (scalarProduct a b • (1 : Gn n) + wedge a b) S ^ 2 = wedge a b S ^ 2 := by
    intro S hS; simp [one_apply, Finset.ne_of_mem_erase hS]
  rw [Finset.sum_congr rfl hr]
  simp [one_apply, h0]

/-- Cauchy–Schwarz, from Lagrange: a squared length is not negative. -/
theorem abs_scalarProduct_le {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    |scalarProduct a b| ≤ magnitude a * magnitude b := by
  apply abs_le_of_sq_le_sq _ (mul_nonneg (magnitude_nonneg a) (magnitude_nonneg b))
  rw [mul_pow, magnitude_sq, magnitude_sq, ← lagrange ha hb]
  linarith [magnitudeSquared_nonneg (wedge a b)]

theorem wedge_add_right (a b c : Gn n) : wedge a (b + c) = wedge a b + wedge a c := by
  simp only [wedge, outer, rVectorPart_add, mul_add, Finset.sum_add_distrib]
theorem wedge_smul_right (k : ℝ) (a b : Gn n) : wedge a (k • b) = k • wedge a b := by
  simp only [wedge, outer, rVectorPart_smul, mul_smul_comm, Finset.smul_sum]
theorem wedge_self {a : Gn n} (ha : IsVector a) : wedge a a = 0 := by
  rw [wedge_vec ha ha]
  ext S
  by_cases h : S.card = 2
  · have : S ≠ ∅ := by rintro rfl; simp at h
    simp [rVectorPart, vec_mul_self ha, one_apply, this]
  · simp [rVectorPart, h]

theorem mul_add_mul_swap {u v : Gn n} (hu : IsVector u) (hv : IsVector v) :
    u * v + v * u = (2 * scalarProduct u v) • 1 := by
  have h := dot_is_sym_part hu hv
  rw [dot_vec hu hv] at h
  rw [mul_smul, ← h, smul_smul]; norm_num

/-! ## 6. Vectors from coordinates -/

/-- The vector with coordinates `x`. -/
noncomputable def vec (x : Fin n → ℝ) : Gn n := fun S => ∑ i, if S = {i} then x i else 0

theorem isVector_vec (x : Fin n → ℝ) : IsVector (vec x) := fun S hS =>
  Finset.sum_eq_zero fun i _ => by
    rw [ite_eq_right]; rintro rfl; simp at hS

@[simp] theorem vec_singleton (x : Fin n → ℝ) (i : Fin n) : vec x {i} = x i := by
  simp [vec, Finset.singleton_inj]

/-- A sum over blades that is zero off the singletons is a sum over the axes. -/
theorem sum_singletons (f : Blade n → ℝ) (hf : ∀ S, S.card ≠ 1 → f S = 0) :
    ∑ S, f S = ∑ i, f {i} := by
  rw [← Finset.sum_image (s := univ) (g := fun i : Fin n => ({i} : Blade n))
    (fun i _ j _ h => Finset.singleton_injective h)]
  refine (Finset.sum_subset (Finset.subset_univ _) fun S _ hS => hf S fun h => hS ?_).symm
  obtain ⟨i, rfl⟩ := Finset.card_eq_one.mp h
  exact Finset.mem_image_of_mem _ (Finset.mem_univ i)

/-- The dot product in coordinates, `x₁*y₁ + … + xₙ*yₙ`. -/
theorem scalarProduct_vec (x y : Fin n → ℝ) : scalarProduct (vec x) (vec y) = ∑ i, x i * y i := by
  rw [scalarProduct, mul_apply, sum_singletons _ fun S hS => by rw [isVector_vec x S hS]; ring]
  refine Finset.sum_congr rfl fun i _ => ?_
  have h : ({i} : Blade n) ∆ ∅ = {i} := symmDiff_bot _
  rw [h]; simp [sign_self]

/-- The squared length in coordinates. -/
theorem magnitudeSquared_vec (x : Fin n → ℝ) : magnitudeSquared (vec x) = ∑ i, x i ^ 2 := by
  rw [← scalarProduct_self (isVector_vec x), scalarProduct_vec]; exact Finset.sum_congr rfl fun i _ => by ring

end Gn

end GacalcProofs
