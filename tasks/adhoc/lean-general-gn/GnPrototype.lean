import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Geometry.Euclidean.Angle.Unoriented.Basic
import Mathlib.LinearAlgebra.CliffordAlgebra.Contraction
import Mathlib.LinearAlgebra.ExteriorAlgebra.Basis
import Mathlib.Tactic
import GacalcProofs.G2
import GacalcProofs.G3

/-! # Prototype: the algebra 𝒢ₙ for every dimension `n`

    For the maintainer's review; not part of the library (`tasks/lean-general-gn-product-and-hestenes-dot-wedge.md`).

    A multivector of 𝒢ₙ is a table of `2ⁿ` real coefficients, one for each set of basis-vector indices,
    the same data as gacalc's `Gn` dictionary (`src/gacalc/gn.py`). Everything else follows from one
    rule for blades, `e_S * e_T = ± e_{S ∆ T}`: an index in both sets cancels (`eᵢ*eᵢ = 1`), and the sign
    counts the pairs that are out of order.

    1. The data structure and the product (`Gn`, `sign`, `mul_apply`).
    2. The sign is multiplicative (`sign_symmDiff_left`/`_right`), so the product is associative
       (`mul_assoc'`), and 𝒢ₙ is a ring.
    3. `I² = (−1)^(n*(n−1)/2)` (`I_sq`); reversing a product reverses its factors.
    4. `|A|² = ⟨A~*A⟩₀` is the sum of the squared coefficients.
    5. Hestenes' dot and wedge by grades (`inner`, `outer`); `a*b = a·b + a∧b`.
    6. **The angle, defined by a right triangle, with no dot or wedge** (`IsAngleBetween`); every two
       nonzero vectors have exactly one (`existsUnique_angle`); then `dot_eq_magnitude_mul_cos` and
       `magnitude_wedge_eq_magnitude_mul_sin`.
    7. That angle is Mathlib's (`isAngleBetween_iff_angle`).
    8. At `n = 2, 3` the product is the hand-written one of `G2.lean` and `G3.lean` (`toG2_mul`,
       `toG3_mul`).
    9. 𝒢ₙ is Mathlib's `CliffordAlgebra` of `ℝⁿ` (`ofClifford_bijective`).
    10. The wedge of `k` vectors: volume is base times height (`magnitude_wedgeList_cons`). -/

open Finset
open scoped symmDiff

namespace GnPrototype

/-! ## 1. The data structure -/

/-- A basis blade of 𝒢ₙ: the set of its basis vectors' indices. `{0, 2}` is `e₁*e₃`. -/
abbrev Blade (n : ℕ) : Type := Finset (Fin n)

/-- A multivector of 𝒢ₙ: one real coefficient for each of the `2ⁿ` basis blades. -/
def Gn (n : ℕ) : Type := Blade n → ℝ

variable {n : ℕ}

noncomputable instance : AddCommGroup (Gn n) := inferInstanceAs (AddCommGroup (Blade n → ℝ))
noncomputable instance : Module ℝ (Gn n) := inferInstanceAs (Module ℝ (Blade n → ℝ))

@[ext] theorem Gn.ext {A B : Gn n} (h : ∀ S, A S = B S) : A = B := funext h

@[simp] theorem add_apply (A B : Gn n) (S : Blade n) : (A + B) S = A S + B S := rfl
@[simp] theorem sub_apply (A B : Gn n) (S : Blade n) : (A - B) S = A S - B S := rfl
@[simp] theorem neg_apply (A : Gn n) (S : Blade n) : (-A) S = -A S := rfl
@[simp] theorem zero_apply (S : Blade n) : (0 : Gn n) S = 0 := rfl
@[simp] theorem smul_apply (k : ℝ) (A : Gn n) (S : Blade n) : (k • A) S = k * A S := rfl

/-- Moving `e_j` left past `e_i`: a sign if they are out of order, none otherwise. -/
def swapSign (i j : Fin n) : ℤ := if j < i then -1 else 1

/-- The sign of `e_S * e_T`: one flip for each pair that is out of order. -/
def sign (S T : Blade n) : ℤ := ∏ i ∈ S, ∏ j ∈ T, swapSign i j

/-- The **geometric product**: `e_S * e_T = ± e_{S ∆ T}`, extended to sums. The coefficient on `C`
    collects the pairs of blades whose product is `C`: any `S`, with `S ∆ C`. -/
noncomputable instance : Mul (Gn n) where
  mul A B := fun C => ∑ S, (sign S (S ∆ C) : ℝ) * A S * B (S ∆ C)

theorem mul_apply (A B : Gn n) (C : Blade n) :
    (A * B) C = ∑ S, (sign S (S ∆ C) : ℝ) * A S * B (S ∆ C) := rfl

/-- The basis blade `e_S`. -/
noncomputable def e (S : Blade n) : Gn n := fun T => if T = S then 1 else 0

noncomputable instance : One (Gn n) := ⟨e ∅⟩

theorem one_apply (S : Blade n) : (1 : Gn n) S = if S = ∅ then 1 else 0 := rfl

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
theorem mul_assoc' (A B C : Gn n) : A * B * C = A * (B * C) := by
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

theorem one_mul' (A : Gn n) : 1 * A = A := by
  ext C
  have hC : ∅ ∆ C = C := bot_symmDiff C
  rw [mul_apply, Finset.sum_eq_single ∅]
  · simp [one_apply, hC]
  · intro S _ hS; simp [one_apply, hS]
  · simp

theorem mul_one' (A : Gn n) : A * 1 = A := by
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
  mul_assoc := mul_assoc'
  one_mul := one_mul'
  mul_one := mul_one'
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

/-- The blade rule itself: `e_S * e_T = ± e_{S ∆ T}`. -/
theorem e_mul_e (S T : Blade n) : e S * e T = (sign S T : ℝ) • e (S ∆ T) := by
  ext C
  rw [mul_apply, Finset.sum_eq_single S]
  · by_cases h : C = S ∆ T
    · subst h; simp [e]
    · have : S ∆ C ≠ T := fun h' => h (by rw [← h', symmDiff_symmDiff_cancel_left])
      simp [e, h, this]
  · intro U _ hU; simp [e, hU]
  · simp

/-! ## 3. Reverse, and the pseudoscalar's square in every dimension -/

/-- **`e_S * e_S = (−1)^(r*(r−1)/2)`** for a blade of `r` basis vectors (`r choose 2`): the last one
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

/-- **Reversing a product reverses the factors**: `(A*B)~ = B~ * A~`. -/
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

theorem reverse_sub (A B : Gn n) : reverse (A - B) = reverse A - reverse B := by
  ext S; simp only [reverse, sub_apply]; ring

theorem reverse_smul (k : ℝ) (A : Gn n) : reverse (k • A) = k • reverse A := by
  ext S; simp only [reverse, smul_apply]; ring

theorem reverse_one : reverse (1 : Gn n) = 1 := by
  ext S; by_cases h : S = ∅ <;> simp [reverse, one_apply, h]

/-! ## 4. Magnitude -/

/-- `|A|²`, the plain-number part of `A~ * A`, as in Hestenes. -/
noncomputable def normSq (A : Gn n) : ℝ := (reverse A * A) ∅

/-- `|A|²` is the sum of the squared coefficients. -/
theorem normSq_eq_sum (A : Gn n) : normSq A = ∑ S, A S ^ 2 := by
  rw [normSq, mul_apply]
  refine Finset.sum_congr rfl fun S _ => ?_
  have h : (sign S S : ℝ) * sign S S = 1 := by exact_mod_cast sign_mul_self S S
  have hS : S ∆ ∅ = S := symmDiff_bot S
  rw [hS, reverse]; linear_combination (A S ^ 2) * h

theorem normSq_nonneg (A : Gn n) : 0 ≤ normSq A := by
  rw [normSq_eq_sum]; exact Finset.sum_nonneg fun _ _ => sq_nonneg _

theorem normSq_eq_zero {A : Gn n} : normSq A = 0 ↔ A = 0 := by
  have h0 : ∀ S ∈ (univ : Finset (Blade n)), 0 ≤ A S ^ 2 := fun _ _ => sq_nonneg _
  rw [normSq_eq_sum, Finset.sum_eq_zero_iff_of_nonneg h0]
  constructor
  · intro h; ext S; simpa using h S (Finset.mem_univ S)
  · rintro rfl S _; simp

/-- The magnitude `|A|`. -/
noncomputable def magnitude (A : Gn n) : ℝ := √(normSq A)

theorem magnitude_sq (A : Gn n) : magnitude A ^ 2 = normSq A := Real.sq_sqrt (normSq_nonneg A)

theorem magnitude_nonneg (A : Gn n) : 0 ≤ magnitude A := Real.sqrt_nonneg _

theorem magnitude_pos {A : Gn n} (h : A ≠ 0) : 0 < magnitude A :=
  Real.sqrt_pos.mpr ((normSq_nonneg A).lt_of_ne fun h0 => h (normSq_eq_zero.mp h0.symm))

/-! ## 5. Grades, and Hestenes' dot and wedge -/

/-- `⟨A⟩_r`, the grade-`r` part: the coefficients on blades of `r` basis vectors. -/
noncomputable def gradePart (r : ℕ) (A : Gn n) : Gn n := fun S => if S.card = r then A S else 0

@[simp] theorem gradePart_zero (r : ℕ) : gradePart r (0 : Gn n) = 0 := by
  ext S; simp [gradePart]

/-- A multivector is the sum of its grades. -/
theorem sum_gradePart (A : Gn n) : ∑ r ∈ range (n + 1), gradePart r A = A := by
  ext S
  have happ : (∑ r ∈ range (n + 1), gradePart r A) S = ∑ r ∈ range (n + 1), gradePart r A S :=
    Finset.sum_apply S _ _
  have hS : S.card < n + 1 := Nat.lt_succ_of_le (by simpa using Finset.card_le_univ S)
  rw [happ]; simp [gradePart, hS]

/-- A vector: only grade 1. -/
def IsVector (a : Gn n) : Prop := ∀ S, S.card ≠ 1 → a S = 0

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
    if r = 0 ∨ s = 0 then 0 else gradePart (max r s - min r s) (gradePart r A * gradePart s B)

/-- Hestenes' **outer product** (H&S eq. 1.22): `⟨⟨A⟩_r ⟨B⟩_s⟩_{r+s}` summed over the grades. -/
noncomputable def outer (A B : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1), ∑ s ∈ range (n + 1), gradePart (r + s) (gradePart r A * gradePart s B)

/-- The dot product of two vectors, as a number: the plain-number part of `a*b`. -/
noncomputable def dot (a b : Gn n) : ℝ := (a * b) ∅

/-- The wedge of two vectors: the grade-2 part of `a*b`. -/
noncomputable def wedge (a b : Gn n) : Gn n := gradePart 2 (a * b)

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
    a * b = dot a b • 1 + wedge a b := by
  ext C
  by_cases h0 : C = ∅
  · subst h0; simp [dot, wedge, gradePart, one_apply]
  · by_cases h2 : C.card = 2
    · simp [wedge, gradePart, one_apply, h0, h2]
    · simp [wedge, gradePart, one_apply, h0, h2, mul_vec_grades ha hb C h0 h2]

/-- Reversing does nothing to a vector. -/
theorem reverse_vec {a : Gn n} (ha : IsVector a) : reverse a = a := by
  ext S
  by_cases hS : S.card = 1
  · simp [reverse, sign_self, hS]
  · simp [reverse, ha S hS]

theorem reverse_mul_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    reverse (a * b) = b * a := by
  rw [reverse_mul, reverse_vec ha, reverse_vec hb]

theorem dot_comm {a b : Gn n} (ha : IsVector a) (hb : IsVector b) : dot a b = dot b a := by
  rw [dot, dot, ← reverse_mul_vec ha hb]; simp [reverse]

/-- The wedge changes sign when the vectors swap. -/
theorem wedge_antisymm {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    wedge b a = -wedge a b := by
  ext C
  rw [wedge, wedge, ← reverse_mul_vec ha hb]
  by_cases h2 : C.card = 2 <;> simp [gradePart, reverse, h2, sign_self]

/-- **`a·b = ½(ab + ba)`** (H&S). -/
theorem dot_is_sym_part {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    (1 / 2 : ℝ) • (a * b + b * a) = dot a b • (1 : Gn n) := by
  rw [mul_eq_dot_add_wedge ha hb, mul_eq_dot_add_wedge hb ha, wedge_antisymm ha hb, dot_comm hb ha]
  module

/-- **`a∧b = ½(ab − ba)`** (H&S). -/
theorem wedge_is_antisym_part {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    (1 / 2 : ℝ) • (a * b - b * a) = wedge a b := by
  rw [mul_eq_dot_add_wedge ha hb, mul_eq_dot_add_wedge hb ha, wedge_antisymm ha hb, dot_comm hb ha]
  module

theorem gradePart_vec {a : Gn n} (ha : IsVector a) (r : ℕ) :
    gradePart r a = if r = 1 then a else 0 := by
  ext S
  by_cases hr : r = 1
  · subst hr; by_cases hS : S.card = 1 <;> simp [gradePart, hS, ha S]
  · by_cases hS : S.card = r
    · simp [gradePart, hS, hr, ha S (by omega)]
    · simp [gradePart, hS, hr]

/-- `dot` and `wedge` ARE Hestenes' general products, on vectors. -/
theorem outer_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) : outer a b = wedge a b := by
  rcases Nat.eq_zero_or_pos n with rfl | hn
  · have ha0 : a = 0 := by ext S; exact ha S (by simp [Subsingleton.elim S ∅])
    subst ha0
    ext S; simp [outer, wedge, gradePart, mul_apply]
  · rw [outer, Finset.sum_eq_single 1, Finset.sum_eq_single 1]
    · simp [gradePart_vec ha, gradePart_vec hb, wedge]
    · intro s _ hs; simp [gradePart_vec hb, hs]
    · intro h; simp at h; omega
    · intro r _ hr; simp [gradePart_vec ha, hr]
    · intro h; simp at h; omega

theorem inner_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) : inner a b = dot a b • 1 := by
  rcases Nat.eq_zero_or_pos n with rfl | hn
  · have ha0 : a = 0 := by ext S; exact ha S (by simp [Subsingleton.elim S ∅])
    subst ha0
    ext S; simp [inner, dot, mul_apply]
  · rw [inner, Finset.sum_eq_single 1, Finset.sum_eq_single 1]
    · simp only [gradePart_vec ha, gradePart_vec hb]
      ext S; by_cases hS : S = ∅ <;> simp [gradePart, dot, one_apply, hS]
    · intro s _ hs; simp [gradePart_vec hb, hs]
    · intro h; simp at h; omega
    · intro r _ hr; simp [gradePart_vec ha, hr]
    · intro h; simp at h; omega

/-- **`a*a = |a|²`**: a vector times itself is a plain number, since `a∧a = −(a∧a)`. -/
theorem vec_mul_self {a : Gn n} (ha : IsVector a) : a * a = normSq a • 1 := by
  have hw : wedge a a = 0 := by
    have h := wedge_antisymm ha ha
    have h2 : (2 : ℝ) • wedge a a = 0 := by rw [two_smul]; nth_rewrite 1 [h]; simp
    exact (smul_eq_zero.mp h2).resolve_left two_ne_zero
  rw [mul_eq_dot_add_wedge ha ha, hw, add_zero, normSq, reverse_vec ha, dot]

theorem dot_self {a : Gn n} (ha : IsVector a) : dot a a = normSq a := by
  rw [normSq, reverse_vec ha, dot]

theorem dot_add_right (a b c : Gn n) : dot a (b + c) = dot a b + dot a c := by
  simp only [dot, mul_add, add_apply]
theorem dot_sub_right (a b c : Gn n) : dot a (b - c) = dot a b - dot a c := by
  simp only [dot, mul_sub, sub_apply]
theorem dot_smul_right (k : ℝ) (a b : Gn n) : dot a (k • b) = k * dot a b := by
  simp only [dot, mul_smul_comm, smul_apply]

/-- Multiplying by a vector scales `|·|²` by the vector's: `(A*v)~ * (A*v) = v * A~ * A * v`, and for a
    product of vectors the middle is a plain number. -/
theorem normSq_mul_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    normSq (a * b) = normSq a * normSq b := by
  have h : reverse (a * b) * (a * b) = (normSq a * normSq b) • 1 := by
    calc reverse (a * b) * (a * b) = b * (a * a) * b := by
          rw [reverse_mul_vec ha hb]; noncomm_ring
      _ = normSq a • (b * b) := by rw [vec_mul_self ha]; simp
      _ = _ := by rw [vec_mul_self hb, smul_smul]
  rw [normSq, h]; simp [one_apply]

/-- **Lagrange's identity in every dimension**: `(a·b)² + |a∧b|² = |a|²*|b|²`. The two grades of `a*b`
    split its squared length. -/
theorem lagrange {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    dot a b ^ 2 + normSq (wedge a b) = normSq a * normSq b := by
  rw [← normSq_mul_vec ha hb, mul_eq_dot_add_wedge ha hb, normSq_eq_sum, normSq_eq_sum,
    ← Finset.add_sum_erase _ _ (Finset.mem_univ ∅),
    ← Finset.add_sum_erase _ (fun S => (dot a b • (1 : Gn n) + wedge a b) S ^ 2)
      (Finset.mem_univ ∅)]
  have h0 : wedge a b ∅ = 0 := by simp [wedge, gradePart]
  have hr : ∀ S ∈ univ.erase (∅ : Blade n),
      (dot a b • (1 : Gn n) + wedge a b) S ^ 2 = wedge a b S ^ 2 := by
    intro S hS; simp [one_apply, Finset.ne_of_mem_erase hS]
  rw [Finset.sum_congr rfl hr]
  simp [one_apply, h0]

/-! ## 6. The angle, and the two formulas -/

/-- **Perpendicular, said without the dot product**: `u` and `w` are the legs of a right triangle, so
    Pythagoras holds, `|u + w|² = |u|² + |w|²`. -/
def Perp (u w : Gn n) : Prop := normSq (u + w) = normSq u + normSq w

/-- Perpendicular in that sense is `u·w = 0`. -/
theorem perp_iff_dot_eq_zero {u w : Gn n} (hu : IsVector u) (hw : IsVector w) :
    Perp u w ↔ dot u w = 0 := by
  have h : normSq (u + w) = normSq u + 2 * dot u w + normSq w := by
    have h1 : (u + w) * (u + w) = u * u + (u * w + w * u) + w * w := by noncomm_ring
    have h2 : dot (u + w) (u + w) = dot u u + (dot u w + dot w u) + dot w w := by
      simp only [dot, h1, add_apply]
    rw [← dot_self (hu.add hw), h2, dot_comm hw hu, dot_self hu, dot_self hw]; ring
  rw [Perp, h]; constructor <;> intro h' <;> linarith

/-- **`θ` is the angle between `a` and `b`**, as a geometry class says it: drop the perpendicular `r`
    from the tip of `b` to the line of `a`. In that right triangle `b` is the hypotenuse, the leg along
    `a` reaches `|b|*cos(θ)` and the leg across has length `|b|*sin(θ)`. Neither the dot nor the wedge
    appears. -/
structure IsAngleBetween (θ : ℝ) (a b : Gn n) : Prop where
  nonneg : 0 ≤ θ
  le_pi : θ ≤ Real.pi
  triangle : ∃ r : Gn n, IsVector r ∧ Perp a r ∧
    b = (magnitude b * Real.cos θ / magnitude a) • a + r ∧ magnitude r = magnitude b * Real.sin θ

/-- **`a·b = |a|*|b|*cos(θ)`, in every dimension.** Dot both sides of `b = (|b|*cos(θ)/|a|)*a + r` with
    `a`: the part across contributes nothing. -/
theorem dot_eq_magnitude_mul_cos {a b : Gn n} {θ : ℝ} (ha : IsVector a) (ha0 : a ≠ 0)
    (h : IsAngleBetween θ a b) : dot a b = magnitude a * magnitude b * Real.cos θ := by
  obtain ⟨r, hr, hperp, hsplit, -⟩ := h.triangle
  have hm := (magnitude_pos ha0).ne'
  have hd : dot a b = magnitude b * Real.cos θ / magnitude a * magnitude a ^ 2 := by
    nth_rewrite 1 [hsplit]
    rw [dot_add_right, dot_smul_right, (perp_iff_dot_eq_zero ha hr).mp hperp, dot_self ha,
      magnitude_sq, add_zero]
  rw [hd]; field_simp

theorem wedge_add_right (a b c : Gn n) : wedge a (b + c) = wedge a b + wedge a c := by
  ext S; by_cases h : S.card = 2 <;> simp [wedge, gradePart, mul_add, h]
theorem wedge_smul_right (k : ℝ) (a b : Gn n) : wedge a (k • b) = k • wedge a b := by
  ext S; simp [wedge, gradePart]
theorem wedge_self {a : Gn n} (ha : IsVector a) : wedge a a = 0 := by
  ext S
  by_cases h : S.card = 2
  · have : S ≠ ∅ := by rintro rfl; simp at h
    simp [wedge, gradePart, vec_mul_self ha, one_apply, this]
  · simp [wedge, gradePart, h]

/-- **`|a∧b| = |a|*|b|*sin(θ)`, in every dimension**: base times height. The wedge ignores the part of
    `b` along `a`, so `a∧b = a∧r`; `r` is across `a`, so `a∧r` is the whole product `a*r`, whose length
    is `|a|*|r|`. -/
theorem magnitude_wedge_eq_magnitude_mul_sin {a b : Gn n} {θ : ℝ} (ha : IsVector a)
    (h : IsAngleBetween θ a b) :
    magnitude (wedge a b) = magnitude a * magnitude b * Real.sin θ := by
  obtain ⟨r, hr, hperp, hsplit, hlen⟩ := h.triangle
  have hw : wedge a b = a * r := by
    rw [mul_eq_dot_add_wedge ha hr, (perp_iff_dot_eq_zero ha hr).mp hperp, zero_smul, zero_add]
    nth_rewrite 1 [hsplit]
    rw [wedge_add_right, wedge_smul_right, wedge_self ha, smul_zero, zero_add]
  rw [hw, magnitude, normSq_mul_vec ha hr, Real.sqrt_mul (normSq_nonneg a)]
  change magnitude a * magnitude r = _
  rw [hlen]; ring

/-- Cauchy–Schwarz, from Lagrange: a squared length is not negative. -/
theorem abs_dot_le {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    |dot a b| ≤ magnitude a * magnitude b := by
  apply abs_le_of_sq_le_sq _ (mul_nonneg (magnitude_nonneg a) (magnitude_nonneg b))
  rw [mul_pow, magnitude_sq, magnitude_sq, ← lagrange ha hb]
  linarith [normSq_nonneg (wedge a b)]

/-- **Every two nonzero vectors have exactly one angle**, so the two formulas are about something. -/
theorem existsUnique_angle {a b : Gn n} (ha : IsVector a) (hb : IsVector b) (ha0 : a ≠ 0)
    (hb0 : b ≠ 0) : ∃! θ, IsAngleBetween θ a b := by
  have hma := magnitude_pos ha0
  have hmb := magnitude_pos hb0
  have hab := mul_pos hma hmb
  have hcs := abs_le.mp (abs_dot_le ha hb)
  set c : ℝ := dot a b / (magnitude a * magnitude b) with hc
  have hc1 : -1 ≤ c := by rw [hc, le_div_iff₀ hab]; linarith
  have hc2 : c ≤ 1 := by rw [hc, div_le_iff₀ hab]; linarith
  have hcos : Real.cos (Real.arccos c) = c := Real.cos_arccos hc1 hc2
  have hd : dot a b = magnitude a * magnitude b * c := by rw [hc]; field_simp
  refine ⟨Real.arccos c, ⟨Real.arccos_nonneg c, Real.arccos_le_pi c, ?_⟩, ?_⟩
  · set k : ℝ := magnitude b * c / magnitude a with hk
    have hr : IsVector (b - k • a) := hb.sub (ha.smul k)
    have hkd : k * normSq a = dot a b := by rw [hd, hk, ← magnitude_sq]; field_simp
    refine ⟨b - k • a, hr, ?_, ?_, ?_⟩
    · rw [perp_iff_dot_eq_zero ha hr, dot_sub_right, dot_smul_right, dot_self ha, hkd, sub_self]
    · rw [hcos, ← hk]; abel
    · have hs : 0 ≤ Real.sin (Real.arccos c) :=
        Real.sin_nonneg_of_nonneg_of_le_pi (Real.arccos_nonneg c) (Real.arccos_le_pi c)
      have hperp : Perp (k • a) (b - k • a) := by
        rw [perp_iff_dot_eq_zero (ha.smul k) hr, dot_comm (ha.smul k) hr, dot_smul_right,
          dot_comm hr ha, dot_sub_right, dot_smul_right, dot_self ha, hkd, sub_self, mul_zero]
      have hpyth : normSq b = normSq (k • a) + normSq (b - k • a) := by
        rw [← hperp]; congr 1; abel
      have hka : normSq (k • a) = (magnitude b * c) ^ 2 := by
        have : normSq (k • a) = k ^ 2 * normSq a := by
          rw [← dot_self (ha.smul k), dot_smul_right, dot_comm (ha.smul k) ha, dot_smul_right,
            dot_self ha]; ring
        rw [this, hk, ← magnitude_sq a]; field_simp
      rw [← sq_eq_sq₀ (magnitude_nonneg _) (mul_nonneg hmb.le hs), mul_pow, Real.sin_sq, hcos,
        magnitude_sq, magnitude_sq]
      rw [hka, mul_pow, magnitude_sq] at hpyth
      linarith
  · intro φ hφ
    have h1 := dot_eq_magnitude_mul_cos ha ha0 hφ
    have h2 : Real.cos φ = Real.cos (Real.arccos c) := by
      rw [hcos]; rw [hd] at h1; exact (mul_left_cancel₀ hab.ne' h1).symm
    exact Real.injOn_cos ⟨hφ.nonneg, hφ.le_pi⟩ ⟨Real.arccos_nonneg c, Real.arccos_le_pi c⟩ h2

/-! ## 7. Vectors from coordinates, and Mathlib's angle -/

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
theorem dot_vec (x y : Fin n → ℝ) : dot (vec x) (vec y) = ∑ i, x i * y i := by
  rw [dot, mul_apply, sum_singletons _ fun S hS => by rw [isVector_vec x S hS]; ring]
  refine Finset.sum_congr rfl fun i _ => ?_
  have h : ({i} : Blade n) ∆ ∅ = {i} := symmDiff_bot _
  rw [h]; simp [sign_self]

/-- The squared length in coordinates. -/
theorem normSq_vec (x : Fin n → ℝ) : normSq (vec x) = ∑ i, x i ^ 2 := by
  rw [← dot_self (isVector_vec x), dot_vec]; exact Finset.sum_congr rfl fun i _ => by ring

theorem magnitude_vec (x : EuclideanSpace ℝ (Fin n)) : magnitude (vec x) = ‖x‖ := by
  rw [magnitude, normSq_vec, EuclideanSpace.norm_eq]; simp

/-- **The triangle's angle is Mathlib's angle**, so a theorem about either is about the other. -/
theorem isAngleBetween_iff_angle {x y : EuclideanSpace ℝ (Fin n)} (hx : x ≠ 0) (hy : y ≠ 0)
    (θ : ℝ) : IsAngleBetween θ (vec x) (vec y) ↔ θ = InnerProductGeometry.angle x y := by
  have hx0 : vec x ≠ 0 := fun h => hx (by ext i; simpa using congrFun h {i})
  have hy0 : vec y ≠ 0 := fun h => hy (by ext i; simpa using congrFun h {i})
  obtain ⟨φ, hφ, huniq⟩ := existsUnique_angle (isVector_vec x) (isVector_vec y) hx0 hy0
  have hang : φ = InnerProductGeometry.angle x y := by
    have h1 := dot_eq_magnitude_mul_cos (isVector_vec x) hx0 hφ
    rw [magnitude_vec, magnitude_vec, dot_vec] at h1
    have h2 : (Inner.inner ℝ x y : ℝ) = ∑ i, x i * y i := by simp [PiLp.inner_apply, mul_comm]
    have h3 : Real.cos φ = Real.cos (InnerProductGeometry.angle x y) := by
      rw [InnerProductGeometry.cos_angle]
      have hnx := norm_pos_iff.mpr hx
      have hny := norm_pos_iff.mpr hy
      rw [eq_div_iff (mul_pos hnx hny).ne']
      change _ = (Inner.inner ℝ x y : ℝ)
      rw [h2, h1]; ring
    exact Real.injOn_cos ⟨hφ.nonneg, hφ.le_pi⟩
      ⟨InnerProductGeometry.angle_nonneg x y, InnerProductGeometry.angle_le_pi x y⟩ h3
  constructor
  · intro h; rw [huniq θ h, hang]
  · rintro rfl; rw [← hang]; exact hφ

/-! ## 8. The hand-written 𝒢₂ and 𝒢₃ are the cases `n = 2` and `n = 3` -/

/-- The 4 blades of 𝒢₂, listed. -/
theorem univ_blade2 : (univ : Finset (Blade 2)) = {(∅ : Blade 2), ({0} : Blade 2), ({1} : Blade 2), ({0, 1} : Blade 2)} := by decide

/-- A sum over the blades of 𝒢₂, written out. -/
theorem sum_blade2 (f : Blade 2 → ℝ) : ∑ S, f S = f (∅ : Blade 2) + f ({0} : Blade 2) + f ({1} : Blade 2) + f ({0, 1} : Blade 2) := by
  rw [univ_blade2]
  repeat rw [Finset.sum_insert (by decide)]
  rw [Finset.sum_singleton]; ring

/-- Read a `Gn 2` as the hand-written `G2`. -/
def toG2 (A : Gn 2) : GacalcProofs.G2 :=
  ⟨A (∅ : Blade 2), A ({0} : Blade 2), A ({1} : Blade 2), A ({0, 1} : Blade 2)⟩

/-- **The general product at `n = 2` is the product written out in `G2.lean`.** -/
theorem toG2_mul (A B : Gn 2) : toG2 (A * B) = GacalcProofs.G2.mul (toG2 A) (toG2 B) := by
  have h0 : (A * B) (∅ : Blade 2) = (A (∅ : Blade 2) * B (∅ : Blade 2)) + (A ({0} : Blade 2) * B ({0} : Blade 2)) + (A ({1} : Blade 2) * B ({1} : Blade 2)) + -(A ({0, 1} : Blade 2) * B ({0, 1} : Blade 2)) := by
    rw [mul_apply, sum_blade2]
    simp only [show (∅ : Blade 2) ∆ (∅ : Blade 2) = (∅ : Blade 2) from by decide, show ({0} : Blade 2) ∆ (∅ : Blade 2) = ({0} : Blade 2) from by decide, show ({1} : Blade 2) ∆ (∅ : Blade 2) = ({1} : Blade 2) from by decide, show ({0, 1} : Blade 2) ∆ (∅ : Blade 2) = ({0, 1} : Blade 2) from by decide]
    simp only [show sign (∅ : Blade 2) (∅ : Blade 2) = 1 from by decide, show sign ({0} : Blade 2) ({0} : Blade 2) = 1 from by decide, show sign ({1} : Blade 2) ({1} : Blade 2) = 1 from by decide, show sign ({0, 1} : Blade 2) ({0, 1} : Blade 2) = -1 from by decide]
    push_cast; ring
  have h1 : (A * B) ({0} : Blade 2) = (A (∅ : Blade 2) * B ({0} : Blade 2)) + (A ({0} : Blade 2) * B (∅ : Blade 2)) + -(A ({1} : Blade 2) * B ({0, 1} : Blade 2)) + (A ({0, 1} : Blade 2) * B ({1} : Blade 2)) := by
    rw [mul_apply, sum_blade2]
    simp only [show (∅ : Blade 2) ∆ ({0} : Blade 2) = ({0} : Blade 2) from by decide, show ({0} : Blade 2) ∆ ({0} : Blade 2) = (∅ : Blade 2) from by decide, show ({1} : Blade 2) ∆ ({0} : Blade 2) = ({0, 1} : Blade 2) from by decide, show ({0, 1} : Blade 2) ∆ ({0} : Blade 2) = ({1} : Blade 2) from by decide]
    simp only [show sign (∅ : Blade 2) ({0} : Blade 2) = 1 from by decide, show sign ({0} : Blade 2) (∅ : Blade 2) = 1 from by decide, show sign ({1} : Blade 2) ({0, 1} : Blade 2) = -1 from by decide, show sign ({0, 1} : Blade 2) ({1} : Blade 2) = 1 from by decide]
    push_cast; ring
  have h2 : (A * B) ({1} : Blade 2) = (A (∅ : Blade 2) * B ({1} : Blade 2)) + (A ({0} : Blade 2) * B ({0, 1} : Blade 2)) + (A ({1} : Blade 2) * B (∅ : Blade 2)) + -(A ({0, 1} : Blade 2) * B ({0} : Blade 2)) := by
    rw [mul_apply, sum_blade2]
    simp only [show (∅ : Blade 2) ∆ ({1} : Blade 2) = ({1} : Blade 2) from by decide, show ({0} : Blade 2) ∆ ({1} : Blade 2) = ({0, 1} : Blade 2) from by decide, show ({1} : Blade 2) ∆ ({1} : Blade 2) = (∅ : Blade 2) from by decide, show ({0, 1} : Blade 2) ∆ ({1} : Blade 2) = ({0} : Blade 2) from by decide]
    simp only [show sign (∅ : Blade 2) ({1} : Blade 2) = 1 from by decide, show sign ({0} : Blade 2) ({0, 1} : Blade 2) = 1 from by decide, show sign ({1} : Blade 2) (∅ : Blade 2) = 1 from by decide, show sign ({0, 1} : Blade 2) ({0} : Blade 2) = -1 from by decide]
    push_cast; ring
  have h3 : (A * B) ({0, 1} : Blade 2) = (A (∅ : Blade 2) * B ({0, 1} : Blade 2)) + (A ({0} : Blade 2) * B ({1} : Blade 2)) + -(A ({1} : Blade 2) * B ({0} : Blade 2)) + (A ({0, 1} : Blade 2) * B (∅ : Blade 2)) := by
    rw [mul_apply, sum_blade2]
    simp only [show (∅ : Blade 2) ∆ ({0, 1} : Blade 2) = ({0, 1} : Blade 2) from by decide, show ({0} : Blade 2) ∆ ({0, 1} : Blade 2) = ({1} : Blade 2) from by decide, show ({1} : Blade 2) ∆ ({0, 1} : Blade 2) = ({0} : Blade 2) from by decide, show ({0, 1} : Blade 2) ∆ ({0, 1} : Blade 2) = (∅ : Blade 2) from by decide]
    simp only [show sign (∅ : Blade 2) ({0, 1} : Blade 2) = 1 from by decide, show sign ({0} : Blade 2) ({1} : Blade 2) = 1 from by decide, show sign ({1} : Blade 2) ({0} : Blade 2) = -1 from by decide, show sign ({0, 1} : Blade 2) (∅ : Blade 2) = 1 from by decide]
    push_cast; ring
  ext <;> simp only [toG2, GacalcProofs.G2.mul, h0, h1, h2, h3] <;> ring

/-- The 8 blades of 𝒢₃, listed. -/
theorem univ_blade3 : (univ : Finset (Blade 3)) = {(∅ : Blade 3), ({0} : Blade 3), ({1} : Blade 3), ({2} : Blade 3), ({0, 1} : Blade 3), ({0, 2} : Blade 3), ({1, 2} : Blade 3), ({0, 1, 2} : Blade 3)} := by decide

/-- A sum over the blades of 𝒢₃, written out. -/
theorem sum_blade3 (f : Blade 3 → ℝ) : ∑ S, f S = f (∅ : Blade 3) + f ({0} : Blade 3) + f ({1} : Blade 3) + f ({2} : Blade 3) + f ({0, 1} : Blade 3) + f ({0, 2} : Blade 3) + f ({1, 2} : Blade 3) + f ({0, 1, 2} : Blade 3) := by
  rw [univ_blade3]
  repeat rw [Finset.sum_insert (by decide)]
  rw [Finset.sum_singleton]; ring

/-- Read a `Gn 3` as the hand-written `G3`. -/
def toG3 (A : Gn 3) : GacalcProofs.G3 :=
  ⟨A (∅ : Blade 3), A ({0} : Blade 3), A ({1} : Blade 3), A ({2} : Blade 3), A ({0, 1} : Blade 3), A ({0, 2} : Blade 3), A ({1, 2} : Blade 3), A ({0, 1, 2} : Blade 3)⟩

/-- **The general product at `n = 3` is the product written out in `G3.lean`.** -/
theorem toG3_mul (A B : Gn 3) : toG3 (A * B) = GacalcProofs.G3.mul (toG3 A) (toG3 B) := by
  have h0 : (A * B) (∅ : Blade 3) = (A (∅ : Blade 3) * B (∅ : Blade 3)) + (A ({0} : Blade 3) * B ({0} : Blade 3)) + (A ({1} : Blade 3) * B ({1} : Blade 3)) + (A ({2} : Blade 3) * B ({2} : Blade 3)) + -(A ({0, 1} : Blade 3) * B ({0, 1} : Blade 3)) + -(A ({0, 2} : Blade 3) * B ({0, 2} : Blade 3)) + -(A ({1, 2} : Blade 3) * B ({1, 2} : Blade 3)) + -(A ({0, 1, 2} : Blade 3) * B ({0, 1, 2} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ (∅ : Blade 3) = (∅ : Blade 3) from by decide, show ({0} : Blade 3) ∆ (∅ : Blade 3) = ({0} : Blade 3) from by decide, show ({1} : Blade 3) ∆ (∅ : Blade 3) = ({1} : Blade 3) from by decide, show ({2} : Blade 3) ∆ (∅ : Blade 3) = ({2} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ (∅ : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ (∅ : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ (∅ : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ (∅ : Blade 3) = ({0, 1, 2} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({0} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({1} : Blade 3) = 1 from by decide, show sign ({2} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({0, 1} : Blade 3) ({0, 1} : Blade 3) = -1 from by decide, show sign ({0, 2} : Blade 3) ({0, 2} : Blade 3) = -1 from by decide, show sign ({1, 2} : Blade 3) ({1, 2} : Blade 3) = -1 from by decide, show sign ({0, 1, 2} : Blade 3) ({0, 1, 2} : Blade 3) = -1 from by decide]
    push_cast; ring
  have h1 : (A * B) ({0} : Blade 3) = (A (∅ : Blade 3) * B ({0} : Blade 3)) + (A ({0} : Blade 3) * B (∅ : Blade 3)) + -(A ({1} : Blade 3) * B ({0, 1} : Blade 3)) + -(A ({2} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({0, 1} : Blade 3) * B ({1} : Blade 3)) + (A ({0, 2} : Blade 3) * B ({2} : Blade 3)) + -(A ({1, 2} : Blade 3) * B ({0, 1, 2} : Blade 3)) + -(A ({0, 1, 2} : Blade 3) * B ({1, 2} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({0} : Blade 3) = ({0} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({0} : Blade 3) = (∅ : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({0} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({0} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({0} : Blade 3) = ({1} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({0} : Blade 3) = ({2} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({0} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({0} : Blade 3) = ({1, 2} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({0} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({0, 1} : Blade 3) = -1 from by decide, show sign ({2} : Blade 3) ({0, 2} : Blade 3) = -1 from by decide, show sign ({0, 1} : Blade 3) ({1} : Blade 3) = 1 from by decide, show sign ({0, 2} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({1, 2} : Blade 3) ({0, 1, 2} : Blade 3) = -1 from by decide, show sign ({0, 1, 2} : Blade 3) ({1, 2} : Blade 3) = -1 from by decide]
    push_cast; ring
  have h2 : (A * B) ({1} : Blade 3) = (A (∅ : Blade 3) * B ({1} : Blade 3)) + (A ({0} : Blade 3) * B ({0, 1} : Blade 3)) + (A ({1} : Blade 3) * B (∅ : Blade 3)) + -(A ({2} : Blade 3) * B ({1, 2} : Blade 3)) + -(A ({0, 1} : Blade 3) * B ({0} : Blade 3)) + (A ({0, 2} : Blade 3) * B ({0, 1, 2} : Blade 3)) + (A ({1, 2} : Blade 3) * B ({2} : Blade 3)) + (A ({0, 1, 2} : Blade 3) * B ({0, 2} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({1} : Blade 3) = ({1} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({1} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({1} : Blade 3) = (∅ : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({1} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({1} : Blade 3) = ({0} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({1} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({1} : Blade 3) = ({2} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({1} : Blade 3) = ({0, 2} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({1} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({0, 1} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({2} : Blade 3) ({1, 2} : Blade 3) = -1 from by decide, show sign ({0, 1} : Blade 3) ({0} : Blade 3) = -1 from by decide, show sign ({0, 2} : Blade 3) ({0, 1, 2} : Blade 3) = 1 from by decide, show sign ({1, 2} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({0, 1, 2} : Blade 3) ({0, 2} : Blade 3) = 1 from by decide]
    push_cast; ring
  have h3 : (A * B) ({2} : Blade 3) = (A (∅ : Blade 3) * B ({2} : Blade 3)) + (A ({0} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({1} : Blade 3) * B ({1, 2} : Blade 3)) + (A ({2} : Blade 3) * B (∅ : Blade 3)) + -(A ({0, 1} : Blade 3) * B ({0, 1, 2} : Blade 3)) + -(A ({0, 2} : Blade 3) * B ({0} : Blade 3)) + -(A ({1, 2} : Blade 3) * B ({1} : Blade 3)) + -(A ({0, 1, 2} : Blade 3) * B ({0, 1} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({2} : Blade 3) = ({2} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({2} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({2} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({2} : Blade 3) = (∅ : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({2} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({2} : Blade 3) = ({0} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({2} : Blade 3) = ({1} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({2} : Blade 3) = ({0, 1} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({0, 2} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({1, 2} : Blade 3) = 1 from by decide, show sign ({2} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({0, 1} : Blade 3) ({0, 1, 2} : Blade 3) = -1 from by decide, show sign ({0, 2} : Blade 3) ({0} : Blade 3) = -1 from by decide, show sign ({1, 2} : Blade 3) ({1} : Blade 3) = -1 from by decide, show sign ({0, 1, 2} : Blade 3) ({0, 1} : Blade 3) = -1 from by decide]
    push_cast; ring
  have h4 : (A * B) ({0, 1} : Blade 3) = (A (∅ : Blade 3) * B ({0, 1} : Blade 3)) + (A ({0} : Blade 3) * B ({1} : Blade 3)) + -(A ({1} : Blade 3) * B ({0} : Blade 3)) + (A ({2} : Blade 3) * B ({0, 1, 2} : Blade 3)) + (A ({0, 1} : Blade 3) * B (∅ : Blade 3)) + -(A ({0, 2} : Blade 3) * B ({1, 2} : Blade 3)) + (A ({1, 2} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({0, 1, 2} : Blade 3) * B ({2} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({0, 1} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({0, 1} : Blade 3) = ({1} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({0, 1} : Blade 3) = ({0} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({0, 1} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({0, 1} : Blade 3) = (∅ : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({0, 1} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({0, 1} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({0, 1} : Blade 3) = ({2} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({0, 1} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({1} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({0} : Blade 3) = -1 from by decide, show sign ({2} : Blade 3) ({0, 1, 2} : Blade 3) = 1 from by decide, show sign ({0, 1} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({0, 2} : Blade 3) ({1, 2} : Blade 3) = -1 from by decide, show sign ({1, 2} : Blade 3) ({0, 2} : Blade 3) = 1 from by decide, show sign ({0, 1, 2} : Blade 3) ({2} : Blade 3) = 1 from by decide]
    push_cast; ring
  have h5 : (A * B) ({0, 2} : Blade 3) = (A (∅ : Blade 3) * B ({0, 2} : Blade 3)) + (A ({0} : Blade 3) * B ({2} : Blade 3)) + -(A ({1} : Blade 3) * B ({0, 1, 2} : Blade 3)) + -(A ({2} : Blade 3) * B ({0} : Blade 3)) + (A ({0, 1} : Blade 3) * B ({1, 2} : Blade 3)) + (A ({0, 2} : Blade 3) * B (∅ : Blade 3)) + -(A ({1, 2} : Blade 3) * B ({0, 1} : Blade 3)) + -(A ({0, 1, 2} : Blade 3) * B ({1} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({0, 2} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({0, 2} : Blade 3) = ({2} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({0, 2} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({0, 2} : Blade 3) = ({0} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({0, 2} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({0, 2} : Blade 3) = (∅ : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({0, 2} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({0, 2} : Blade 3) = ({1} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({0, 2} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({0, 1, 2} : Blade 3) = -1 from by decide, show sign ({2} : Blade 3) ({0} : Blade 3) = -1 from by decide, show sign ({0, 1} : Blade 3) ({1, 2} : Blade 3) = 1 from by decide, show sign ({0, 2} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({1, 2} : Blade 3) ({0, 1} : Blade 3) = -1 from by decide, show sign ({0, 1, 2} : Blade 3) ({1} : Blade 3) = -1 from by decide]
    push_cast; ring
  have h6 : (A * B) ({1, 2} : Blade 3) = (A (∅ : Blade 3) * B ({1, 2} : Blade 3)) + (A ({0} : Blade 3) * B ({0, 1, 2} : Blade 3)) + (A ({1} : Blade 3) * B ({2} : Blade 3)) + -(A ({2} : Blade 3) * B ({1} : Blade 3)) + -(A ({0, 1} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({0, 2} : Blade 3) * B ({0, 1} : Blade 3)) + (A ({1, 2} : Blade 3) * B (∅ : Blade 3)) + (A ({0, 1, 2} : Blade 3) * B ({0} : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({1, 2} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({1, 2} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({1, 2} : Blade 3) = ({2} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({1, 2} : Blade 3) = ({1} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({1, 2} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({1, 2} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({1, 2} : Blade 3) = (∅ : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({1, 2} : Blade 3) = ({0} : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({1, 2} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({0, 1, 2} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({2} : Blade 3) ({1} : Blade 3) = -1 from by decide, show sign ({0, 1} : Blade 3) ({0, 2} : Blade 3) = -1 from by decide, show sign ({0, 2} : Blade 3) ({0, 1} : Blade 3) = 1 from by decide, show sign ({1, 2} : Blade 3) (∅ : Blade 3) = 1 from by decide, show sign ({0, 1, 2} : Blade 3) ({0} : Blade 3) = 1 from by decide]
    push_cast; ring
  have h7 : (A * B) ({0, 1, 2} : Blade 3) = (A (∅ : Blade 3) * B ({0, 1, 2} : Blade 3)) + (A ({0} : Blade 3) * B ({1, 2} : Blade 3)) + -(A ({1} : Blade 3) * B ({0, 2} : Blade 3)) + (A ({2} : Blade 3) * B ({0, 1} : Blade 3)) + (A ({0, 1} : Blade 3) * B ({2} : Blade 3)) + -(A ({0, 2} : Blade 3) * B ({1} : Blade 3)) + (A ({1, 2} : Blade 3) * B ({0} : Blade 3)) + (A ({0, 1, 2} : Blade 3) * B (∅ : Blade 3)) := by
    rw [mul_apply, sum_blade3]
    simp only [show (∅ : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({0, 1, 2} : Blade 3) from by decide, show ({0} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({1, 2} : Blade 3) from by decide, show ({1} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({0, 2} : Blade 3) from by decide, show ({2} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({0, 1} : Blade 3) from by decide, show ({0, 1} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({2} : Blade 3) from by decide, show ({0, 2} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({1} : Blade 3) from by decide, show ({1, 2} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = ({0} : Blade 3) from by decide, show ({0, 1, 2} : Blade 3) ∆ ({0, 1, 2} : Blade 3) = (∅ : Blade 3) from by decide]
    simp only [show sign (∅ : Blade 3) ({0, 1, 2} : Blade 3) = 1 from by decide, show sign ({0} : Blade 3) ({1, 2} : Blade 3) = 1 from by decide, show sign ({1} : Blade 3) ({0, 2} : Blade 3) = -1 from by decide, show sign ({2} : Blade 3) ({0, 1} : Blade 3) = 1 from by decide, show sign ({0, 1} : Blade 3) ({2} : Blade 3) = 1 from by decide, show sign ({0, 2} : Blade 3) ({1} : Blade 3) = -1 from by decide, show sign ({1, 2} : Blade 3) ({0} : Blade 3) = 1 from by decide, show sign ({0, 1, 2} : Blade 3) (∅ : Blade 3) = 1 from by decide]
    push_cast; ring
  ext <;> simp only [toG3, GacalcProofs.G3.mul, h0, h1, h2, h3, h4, h5, h6, h7] <;> ring

/-! ## 9. The map from Mathlib's `CliffordAlgebra` -/

/-- The quadratic form `|x|² = x₁² + … + xₙ²`. -/
noncomputable def Q (n : ℕ) : QuadraticForm ℝ (Fin n → ℝ) := QuadraticMap.weightedSumSquares ℝ fun _ : Fin n => (1 : ℝ)

/-- `vec` as a linear map. -/
noncomputable def vecLinear : (Fin n → ℝ) →ₗ[ℝ] Gn n where
  toFun := vec
  map_add' x y := by
    ext S; simp only [vec, Pi.add_apply, add_apply, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by split <;> simp
  map_smul' k x := by
    ext S; simp only [vec, Pi.smul_apply, smul_apply, Finset.mul_sum, smul_eq_mul, RingHom.id_apply]
    exact Finset.sum_congr rfl fun i _ => by split <;> simp

/-- `v*v = |v|²` is the one law that defines a Clifford algebra, so Mathlib's maps onto ours. -/
noncomputable def ofClifford : CliffordAlgebra (Q n) →ₐ[ℝ] Gn n :=
  CliffordAlgebra.lift (Q n) ⟨vecLinear, fun x => by
    change vec x * vec x = _
    rw [vec_mul_self (isVector_vec x), normSq_vec, Algebra.algebraMap_eq_smul_one]
    congr 1
    simp [Q, QuadraticMap.weightedSumSquares_apply, pow_two]⟩

theorem ofClifford_ι (x : Fin n → ℝ) : ofClifford (CliffordAlgebra.ι (Q n) x) = vec x :=
  CliffordAlgebra.lift_ι_apply _ _ x

theorem e_singleton (i : Fin n) : e {i} = vec (Pi.single i 1) := by
  ext S
  by_cases hS : S.card = 1
  · obtain ⟨j, rfl⟩ := Finset.card_eq_one.mp hS
    by_cases hij : j = i <;> simp [e, Finset.singleton_inj, hij]
  · rw [isVector_vec _ S hS, e, ite_eq_right]; rintro rfl; simp at hS

/-- Every basis blade is a product of basis vectors, so Mathlib's algebra reaches all of 𝒢ₙ. -/
theorem ofClifford_surjective : Function.Surjective (ofClifford (n := n)) := by
  have hblade : ∀ S : Blade n, e S ∈ (ofClifford (n := n)).range := by
    intro S
    induction S using Finset.induction_on_max with
    | empty => exact one_mem _
    | insert m s hm ih =>
      have hms : Disjoint s {m} := by
        rw [Finset.disjoint_singleton_right]; exact fun h => lt_irrefl _ (hm m h)
      have hsign : sign s {m} = 1 := Finset.prod_eq_one fun i hi => by
        rw [Finset.prod_singleton, swapSign, ite_eq_right (not_lt_of_gt (hm i hi))]
      have h : e (insert m s) = e s * e {m} := by
        rw [e_mul_e, hsign, hms.symmDiff_eq_sup, Finset.sup_eq_union, Finset.union_comm,
          ← Finset.insert_eq]
        simp
      rw [h, e_singleton, ← ofClifford_ι]
      exact mul_mem ih ⟨_, rfl⟩
  intro A
  have hA : A = ∑ S, A S • e S := by
    ext T
    have happ : (∑ S, A S • e S) T = ∑ S, (A S • e S) T := Finset.sum_apply T _ _
    rw [happ, Finset.sum_eq_single T]
    · simp [e]
    · intro S _ hS; simp [e, hS.symm]
    · simp
  have : A ∈ (ofClifford (n := n)).range := by
    rw [hA]; exact sum_mem fun S _ => Subalgebra.smul_mem _ (hblade S) _
  exact this

/-- **𝒢ₙ is Mathlib's Clifford algebra of `ℝⁿ`**: the map is onto, and both have dimension `2ⁿ`. -/
theorem ofClifford_bijective : Function.Bijective (ofClifford (n := n)) := by
  let b : Module.Basis (Finset (Fin n)) ℝ (CliffordAlgebra (Q n)) :=
    (Pi.basisFun ℝ (Fin n)).ExteriorAlgebra.map (CliffordAlgebra.equivExterior (Q n)).symm
  have : FiniteDimensional ℝ (CliffordAlgebra (Q n)) := Module.Finite.of_basis b
  have : FiniteDimensional ℝ (Gn n) := inferInstanceAs (FiniteDimensional ℝ (Blade n → ℝ))
  have hdim : Module.finrank ℝ (CliffordAlgebra (Q n)) = Module.finrank ℝ (Gn n) := by
    rw [Module.finrank_eq_card_basis b]
    exact (Module.finrank_fintype_fun_eq_card ℝ (η := Blade n)).symm
  refine ⟨?_, ofClifford_surjective⟩
  exact (LinearMap.injective_iff_surjective_of_finrank_eq_finrank hdim
    (f := (ofClifford (n := n)).toLinearMap)).mpr ofClifford_surjective

/-! ## 10. The wedge of any number of vectors: volume is base times height -/

/-- The **grade involution** `A^`: a sign on every odd grade. -/
noncomputable def involute (A : Gn n) : Gn n := fun S => (-1) ^ S.card * A S

/-- Wedge a multivector with a vector `v`, `A∧v = ½(A*v + v*A^)`: the grade-raising part of `A*v`
    (`wedgeVec_eq_outer` proves it is Hestenes' outer product). -/
noncomputable def wedgeVec (A v : Gn n) : Gn n := (1 / 2 : ℝ) • (A * v + v * involute A)

/-- The wedge of a list of vectors, `a₁∧…∧aₖ` (the last vector first in the list). -/
noncomputable def wedgeList : List (Gn n) → Gn n
  | [] => 1
  | v :: vs => wedgeVec (wedgeList vs) v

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
theorem involute_vec {v : Gn n} (hv : IsVector v) : involute v = -v := by
  ext S; by_cases hS : S.card = 1 <;> simp [involute, hS, hv S]

theorem mul_add_mul_swap {u v : Gn n} (hu : IsVector u) (hv : IsVector v) :
    u * v + v * u = (2 * dot u v) • 1 := by
  have h := dot_is_sym_part hu hv
  rw [mul_smul, ← h, smul_smul]; norm_num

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
    have h1 : outer A v = ∑ r ∈ range (n + 1), gradePart (r + 1) (gradePart r A * v) := by
      refine Finset.sum_congr rfl fun r _ => ?_
      rcases Nat.eq_zero_or_pos n with rfl | hn
      · have hv0 : v = 0 := by ext S; exact hv S (by simp [Subsingleton.elim S ∅])
        simp [hv0]
      · rw [Finset.sum_eq_single 1]
        · simp [gradePart_vec hv]
        · intro s _ hs; simp [gradePart_vec hv, hs]
        · intro h; simp at h; omega
    have happ : (∑ r ∈ range (n + 1), gradePart (r + 1) (gradePart r A * v)) C
        = ∑ r ∈ range (n + 1), gradePart (r + 1) (gradePart r A * v) C := Finset.sum_apply C _ _
    rw [h1, happ]
    refine Finset.sum_congr rfl fun r _ => ?_
    by_cases h : C.card = r + 1
    · simp only [gradePart, h, ite_true, mul_apply]
      exact Finset.sum_congr rfl fun S _ => by split <;> simp
    · simp [gradePart, h]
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
  have h1 : A * u * v + A * v * u = (2 * dot u v) • A := by
    rw [mul_assoc, mul_assoc, ← mul_add, mul_add_mul_swap hu hv]; simp
  have h2 : v * (u * A) + u * (v * A) = (2 * dot u v) • A := by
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
      rw [hperp a (by simp), mul_zero, zero_smul, add_comm] at h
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

/-- The plain-number part does not care about the order of two factors. -/
theorem scalar_mul_comm (A B : Gn n) : (A * B) ∅ = (B * A) ∅ := by
  simp only [mul_apply]
  refine Finset.sum_congr rfl fun S _ => ?_
  have h : S ∆ ∅ = S := symmDiff_bot S
  rw [h]; ring

/-- Multiplying ANY multivector by a vector multiplies the magnitudes. -/
theorem magnitude_mul_vec (A : Gn n) {r : Gn n} (hr : IsVector r) :
    magnitude (A * r) = magnitude A * magnitude r := by
  have h : normSq (A * r) = normSq A * normSq r := by
    calc normSq (A * r) = (r * (reverse A * A * r)) ∅ := by
          rw [normSq, reverse_mul, reverse_vec hr]; simp only [mul_assoc]
      _ = (reverse A * A * (r * r)) ∅ := by rw [scalar_mul_comm]; simp only [mul_assoc]
      _ = normSq A * normSq r := by rw [vec_mul_self hr]; simp [normSq, mul_comm]
  rw [magnitude, h, Real.sqrt_mul (normSq_nonneg A)]; rfl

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

end GnPrototype

#print axioms GnPrototype.magnitude_wedgeList_cons
#print axioms GnPrototype.magnitude_wedge_eq_magnitude_mul_sin
#print axioms GnPrototype.dot_eq_magnitude_mul_cos
#print axioms GnPrototype.existsUnique_angle
#print axioms GnPrototype.isAngleBetween_iff_angle
#print axioms GnPrototype.ofClifford_bijective
#print axioms GnPrototype.toG3_mul
