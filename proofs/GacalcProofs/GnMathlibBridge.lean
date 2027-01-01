import GacalcProofs.GnAngle

/-! # 𝒢ₙ and Mathlib: the same angle, the same algebra

    Two checks that the from-scratch `Gn n` is the standard object, in the spirit of
    `MathlibBridge.lean` for 𝒢₂ and 𝒢₃.

    * The angle of the right triangle (`IsAngleBetween`) is Mathlib's
      `InnerProductGeometry.angle` (`isAngleBetween_iff_angle`).
    * `Gn n` is Mathlib's `CliffordAlgebra` of `ℝⁿ` with `|x|² = x₁² + … + xₙ²`
      (`ofClifford_bijective`). -/

open Finset
open scoped symmDiff

namespace GacalcProofs

namespace Gn

variable {n : ℕ}

/-! ## Mathlib's angle -/

theorem magnitude_vec (x : EuclideanSpace ℝ (Fin n)) : magnitude (vec x) = ‖x‖ := by
  rw [magnitude, magnitudeSquared_vec, EuclideanSpace.norm_eq]; simp

/-- **The triangle's angle is Mathlib's angle**, so a theorem about either is about the other. -/
theorem isAngleBetween_iff_angle {x y : EuclideanSpace ℝ (Fin n)} (hx : x ≠ 0) (hy : y ≠ 0)
    (θ : ℝ) : IsAngleBetween θ (vec x) (vec y) ↔ θ = InnerProductGeometry.angle x y := by
  have hx0 : vec x ≠ 0 := fun h => hx (by ext i; simpa using congrFun h {i})
  have hy0 : vec y ≠ 0 := fun h => hy (by ext i; simpa using congrFun h {i})
  obtain ⟨φ, hφ, huniq⟩ := existsUnique_angle (isVector_vec x) (isVector_vec y) hx0 hy0
  have hang : φ = InnerProductGeometry.angle x y := by
    have h1 := scalarProduct_eq_magnitude_mul_cos (isVector_vec x) hx0 hφ
    rw [magnitude_vec, magnitude_vec, scalarProduct_vec] at h1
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

/-! ## The map from Mathlib's `CliffordAlgebra` -/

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
    rw [vec_mul_self (isVector_vec x), magnitudeSquared_vec, Algebra.algebraMap_eq_smul_one]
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

end Gn

end GacalcProofs
