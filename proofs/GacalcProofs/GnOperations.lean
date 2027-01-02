import GacalcProofs.GnG2G3
import GacalcProofs.Reflect

/-! # The inverse, projection, rejection, reflection, sandwich and dual, for any dimension

    Each is defined on `Gn n` by the formula of the book, from operations `Gn.lean` has. Then come
    the results for vectors that need no coordinates, the bridges to `G1.lean`, `G2.lean`,
    `G3.lean` and the files built on them, and last the coordinate formulas for `n = 2` and
    `n = 3`. The argument order is that of `G2` and `G3`: what is projected onto, rejected from or
    reflected across comes first. -/

open Finset
open scoped symmDiff

namespace GacalcProofs

namespace Gn

variable {n : ℕ}

/-! ## 1. The definitions -/

/-- The inverse `A⁻¹ = Ã / |A|²` (H&S p. 18) of a blade or a versor with `|A|² ≠ 0`: Python's
    `inverse`. For a general mixed-grade `A` this formula is not an inverse. -/
noncomputable def inverse (A : Gn n) : Gn n := (1 / magnitudeSquared A) • reverse A

/-- The versor sandwich `R*A*R⁻¹`: Python's `sandwich`. -/
noncomputable def sandwich (R A : Gn n) : Gn n := R * A * inverse R

/-- The rotor sandwich `R*A*R̃`, the rotation by a rotor `R` (`R*R̃ = 1`) written with the reverse
    and no division. For a rotor it is `sandwich` (`G2.sandwich_eq_rotorSandwich_of_isRotor`). Its
    coordinate forms are `G2.rotorSandwich` and `G3.rotorSandwich` (`toG2_rotorSandwich`,
    `toG3_rotorSandwich`). -/
noncomputable def rotorSandwich (R A : Gn n) : Gn n := R * A * reverse R

/-- The highest grade present in `A`, and 0 for `A = 0`: Python's `max_grade`. Of a blade it is the
    grade. Its coordinate forms are `G2.maxGrade` and `G3.maxGrade` (`toG2_maxGrade`,
    `toG3_maxGrade`). -/
noncomputable def maxGrade (A : Gn n) : ℕ := univ.sup fun S : Blade n => if A S = 0 then 0 else S.card

/-- **The projection of `A` onto the blade `B`** (H&S p. 18), grade by grade: the scalar part is kept
    (eq. 2.9b); the part of grade `r` goes to `(⟨A⟩_r·B)*B⁻¹` when `r` is at most the grade of `B`
    (eq. 2.9c); a part of higher grade than `B` has nothing inside it and goes to 0. Python's
    `project`. For a vector `A` all of it is `(A·B)*B⁻¹` (`project_of_isVector`). Written with the left
    contraction it needs no cases, `(A⌋B)*B⁻¹` (`project_eq_leftContraction_mul_inverse`). -/
noncomputable def project (onto A : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1),
    if r = 0 then rVectorPart 0 A
    else if r ≤ maxGrade onto then inner (rVectorPart r A) onto * inverse onto
    else 0

/-- The rejection of a vector `A` from the blade `B`, `(A∧B)*B⁻¹` (H&S p. 18): Python's `reject`,
    which takes a vector and nothing else. The book states it for a vector, so that is what the
    theorems about it are about. -/
noncomputable def reject (awayFrom A : Gn n) : Gn n := outer A awayFrom * inverse awayFrom

/-- The reflection of a vector `A` across the blade `B`: the part inside is kept, the part outside
    is turned around. Python's `reflect`, which takes a vector and nothing else. -/
noncomputable def reflect (across A : Gn n) : Gn n := project across A - reject across A

/-- The dual `A*I⁻¹`, `I` the unit pseudoscalar: Python's `dual`. It takes grade `r` to grade
    `n − r`. -/
noncomputable def dual (A : Gn n) : Gn n := A * inverse I

/-- The scalar part `⟨A⟩₀`: the coefficient on the empty blade. gacalc's `scalar_part`; in
    `G1.lean`, `G2.lean` and `G3.lean` it is the field `.s` (`toG1_scalarPart`, `toG2_scalarPart`,
    `toG3_scalarPart`). -/
noncomputable def scalarPart (A : Gn n) : ℝ := A ∅

/-- The scalar product is the scalar part of the product (H&S eq. 1.44). -/
theorem scalarProduct_eq_scalarPart_mul (A B : Gn n) : scalarProduct A B = scalarPart (A * B) := rfl

/-- The even part `A⁺ = ⟨A⟩₀ + ⟨A⟩₂ + …`: the sum of the even-grade parts. gacalc's `even_part`;
    its coordinate forms are `G2.evenPart` and `G3.evenPart` (`toG2_evenPart`, `toG3_evenPart`). -/
noncomputable def evenPart (A : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1), if Even r then rVectorPart r A else 0

/-- The odd part `A⁻ = ⟨A⟩₁ + ⟨A⟩₃ + …`: the sum of the odd-grade parts. gacalc's `odd_part`; its
    coordinate forms are `G2.oddPart` and `G3.oddPart` (`toG2_oddPart`, `toG3_oddPart`). -/
noncomputable def oddPart (A : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1), if Even r then 0 else rVectorPart r A

/-- `R` is **even**: it is its own even part. In 𝒢₂ and 𝒢₃ every nonzero even multivector is a versor
    (a product of vectors), which is why its coordinate forms are named `G2.IsEvenVersor` and
    `G3.IsEvenVersor` (`isEven_iff_isEvenVersor_toG2`, `isEven_iff_isEvenVersor_toG3`). From 𝒢₄ on it
    need not be: `1 + e₁₂₃₄` is even, and it is not a product of vectors. -/
def IsEven (R : Gn n) : Prop := evenPart R = R

/-- `R` is a **rotor**: even, with `R*R̃ = 1`, and its sandwich `R*v*R̃` takes vectors to vectors. In
    𝒢₂ and 𝒢₃ the last condition holds for every even `R`, and `R*R̃ = 1` says no more than `|R| = 1`,
    so `G2.IsRotor` and `G3.IsRotor` ask for an even `R` of magnitude 1
    (`isRotor_iff_isRotor_toG2`, `isRotor_iff_isRotor_toG3`). -/
def IsRotor (R : Gn n) : Prop :=
  IsEven R ∧ R * reverse R = 1 ∧ ∀ v : Gn n, IsVector v → IsVector (rotorSandwich R v)

/-- `normalize A = A/|A|`: `A` rescaled to magnitude 1. gacalc's `normalize`; its coordinate forms
    are `G2.normalize` and `G3.normalize` (`toG2_normalize`, `toG3_normalize`). -/
noncomputable def normalize (A : Gn n) : Gn n := (1 / magnitude A) • A

/-- The area of the parallelogram on `a` and `b`: `|a∧b|`. gacalc's `measure.area`; its coordinate
    forms are `G2.area` and `G3.area` (`toG2_area`, `toG3_area`). -/
noncomputable def area (a b : Gn n) : ℝ := magnitude (outer a b)

/-- The volume of the parallelepiped on `a`, `b` and `c`: `|a∧b∧c|`. gacalc's `measure.volume`; its
    coordinate form is `G3.volume` (`toG3_volume`). -/
noncomputable def volume (a b c : Gn n) : ℝ := magnitude (outer (outer a b) c)

/-- The signed area of two vectors of 𝒢₂: the coefficient of `a∧b` on the unit pseudoscalar.
    gacalc's `measure.signed_area`; its coordinate form is `G2.signedArea` (`toG2_signedArea`). -/
noncomputable def signedArea (a b : Gn 2) : ℝ := outer a b univ

/-- The signed volume of three vectors of 𝒢₃: the coefficient of `a∧b∧c` on the unit pseudoscalar.
    gacalc's `measure.signed_volume`; its coordinate form is `G3.signedVolume`
    (`toG3_signedVolume`). -/
noncomputable def signedVolume (a b c : Gn 3) : ℝ := outer (outer a b) c univ

/-- The cross product of 𝒢₃: the dual of the outer product, `(a∧b)*I⁻¹`. gacalc's
    `vectorcalc.cross`; its coordinate form is `G3.cross` (`toG3_cross`). -/
noncomputable def cross (a b : Gn 3) : Gn 3 := dual (outer a b)

/-- The vector halfway between `a` and `b`: `h = |b|*a + |a|*b`, which makes equal angles with
    both. gacalc's `halfway_vector`; its coordinate forms are `G2.halfwayVector` and `G3.halfwayVector`
    (`toG2_halfwayVector`, `toG3_halfwayVector`). -/
noncomputable def halfwayVector (a b : Gn n) : Gn n := magnitude b • a + magnitude a • b

/-- The unit vector halfway between `a` and `b`. gacalc's `halfway_vector_normalized`; its
    coordinate forms are `G2.halfwayVectorNormalized` and `G3.halfwayVectorNormalized`
    (`toG2_halfwayVectorNormalized`, `toG3_halfwayVectorNormalized`). -/
noncomputable def halfwayVectorNormalized (a b : Gn n) : Gn n := normalize (halfwayVector a b)

/-- The versor taking `fromV` toward `toV`: `R = toV*fromV + |fromV|*|toV|`. gacalc's
    `versor_from_vectors`; its coordinate forms are `G2.versorFromVectors` and
    `G3.versorFromVectors` (`toG2_versorFromVectors`, `toG3_versorFromVectors`). -/
noncomputable def versorFromVectors (fromV toV : Gn n) : Gn n :=
  toV * fromV + (magnitude fromV * magnitude toV) • 1

/-- The rotor taking `a` toward `b`: the versor of the two, normalized. gacalc's
    `rotor_from_vectors`; its coordinate forms are `G2.rotorFromVectors` and `G3.rotorFromVectors`
    (`toG2_rotorFromVectors`, `toG3_rotorFromVectors`). -/
noncomputable def rotorFromVectors (a b : Gn n) : Gn n := normalize (versorFromVectors a b)

/-- The **left contraction** `A ⌋ B` (Taylor 2021 p. 103): `⟨⟨A⟩_r*⟨B⟩_s⟩_(s−r)` summed over the
    grades with `r ≤ s`; a part of larger grade cannot be contracted out of one of smaller grade.
    Unlike Hestenes' inner product it keeps the terms with a grade 0. gacalc's `left_contraction`;
    its coordinate forms are `G2.leftContraction` and `G3.leftContraction`
    (`toG2_leftContraction`, `toG3_leftContraction`). -/
noncomputable def leftContraction (A B : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1), ∑ s ∈ range (n + 1),
    if r ≤ s then rVectorPart (s - r) (rVectorPart r A * rVectorPart s B) else 0

/-- The **right contraction** `A ⌊ B` (Taylor 2021 p. 103): `⟨⟨A⟩_r*⟨B⟩_s⟩_(r−s)` summed over the
    grades with `s ≤ r`. gacalc's `right_contraction`; its coordinate forms are
    `G2.rightContraction` and `G3.rightContraction` (`toG2_rightContraction`,
    `toG3_rightContraction`). -/
noncomputable def rightContraction (A B : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1), ∑ s ∈ range (n + 1),
    if s ≤ r then rVectorPart (r - s) (rVectorPart r A * rVectorPart s B) else 0

/-- The outer product of a list, from the left: `a₁∧a₂∧…∧aₖ`, and `1` for no factors. gacalc
    folds `^` over a list the same way (`frame.all_wedged_except_the_kth`). -/
noncomputable def outerList : List (Gn n) → Gn n
  | [] => 1
  | v :: vs => vs.foldl outer v

/-- **The reciprocal frame** (H&S p. 28, eq. 3.7): the `k`-th reciprocal vector of a frame,
    `aᵏ = (−1)^(k−1)*(a₁∧…∧ǎₖ∧…∧aₙ)*(a₁∧…∧aₙ)⁻¹`, the outer product of the others times the inverse
    of the outer product of all. Here `k` counts from 0, so the sign is `(−1)^k`. gacalc's
    `reciprocal_frame`; its coordinate forms are `G2.recip1`, `G2.recip2` and `G3.recip1`,
    `G3.recip2`, `G3.recip3` (`toG2_recip1` and its four companions). -/
noncomputable def reciprocalVector (vs : List (Gn n)) (k : ℕ) : Gn n :=
  ((-1 : ℝ) ^ k) • (outerList (vs.eraseIdx k) * inverse (outerList vs))

/-- The map of a frame `a₁, …, aₙ` of 𝒢ₙ: `f(x) = Σ (x∗eᵢ)*aᵢ`, which sends `eᵢ` to `aᵢ`. The
    forward map of gacalc's `Frame.to_invertible_function`; its coordinate forms are `G2.frameMap`
    and `G3.frameMap` (`toG2_frameMap`, `toG3_frameMap`). -/
noncomputable def frameMap (a : Fin n → Gn n) (x : Gn n) : Gn n :=
  ∑ i, scalarProduct x (e {i}) • a i

/-- The inverse of the map of a frame, by the reciprocal frame: `g(y) = Σ (aⁱ∗y)*eᵢ`. gacalc's
    `InverseMethod.RECIPROCAL`; its coordinate forms are `G2.invReciprocal` and `G3.invReciprocal`
    (`toG2_invReciprocal`, `toG3_invReciprocal`). -/
noncomputable def invReciprocal (a : Fin n → Gn n) (y : Gn n) : Gn n :=
  ∑ i : Fin n, scalarProduct (reciprocalVector (List.ofFn a) i) y • e {i}

/-- **The orthogonal frame, one vector at a time** (H&S p. 27): keep the first vector, reject it out of
    every later one, and do the same to what is left. gacalc's `make_orthogonal_frame`. Of two vectors
    it is `a₁` and the rejection of `a₂` from `a₁`, of three also the rejection of `a₃` from the two
    (`toG2_orthogonalFrame`, `toG3_orthogonalFrame`). -/
noncomputable def orthogonalFrame : List (Gn n) → List (Gn n)
  | [] => []
  | v :: rest => v :: orthogonalFrame (rest.map (reject v))
termination_by vs => vs.length
decreasing_by simp

/-- **The `k`-th vector of the orthogonal frame, in one step:** the `k`-th vector of the frame with the
    span of all the earlier ones rejected, `k` counted from 0; the first vector is kept. This is the
    `w_k` of gacalc's peel inverse. In 𝒢₃ rejecting the span and rejecting one vector at a time agree
    (`G3.reject_reject_eq_reject_wedge`). -/
noncomputable def orthogonalVector (vs : List (Gn n)) : ℕ → Gn n
  | 0 => vs.getD 0 0
  | k + 1 => reject (outerList (vs.take (k + 1))) (vs.getD (k + 1) 0)

/-- **Hestenes' form of the orthogonal frame** (H&S p. 27, eqs. 3.1 and 3.2): with `Aₖ = a₁∧…∧aₖ`, the
    vector `cₖ = Ãₖ₋₁*Aₖ`, here with `k` counted from 0. It has the direction of `orthogonalVector` and
    is `|Aₖ₋₁|²` times as long (`G2.hestenes_second`, `G3.hestenes_second`, `G3.hestenes_third`).
    gacalc's `make_orthogonal_frame_hestenes`. -/
noncomputable def orthogonalVectorHestenes (vs : List (Gn n)) (k : ℕ) : Gn n :=
  reverse (outerList (vs.take k)) * outerList (vs.take (k + 1))

/-- Hestenes' form with the inverse in place of the reverse, `cₖ = Aₖ₋₁⁻¹*Aₖ`: the length is right too
    (`G2.hestenes_inverse_second`, `G3.hestenes_inverse_second`, `G3.hestenes_inverse_third`).
    gacalc's `make_orthogonal_frame_hestenes_inverse`. -/
noncomputable def orthogonalVectorHestenesInverse (vs : List (Gn n)) (k : ℕ) : Gn n :=
  inverse (outerList (vs.take k)) * outerList (vs.take (k + 1))

/-- **The coordinates of `y` in the first `k` vectors of a frame, by peeling:** the last of the
    orthogonal vectors, `w`, is perpendicular to every earlier frame vector, so the last coordinate is
    `x = (w∗y)/|w|²`; take `x*aₖ` away from `y` and read the others the same way. -/
noncomputable def peelCoordinates (vs : List (Gn n)) : ℕ → Gn n → List ℝ
  | 0, _ => []
  | k + 1, y =>
    let x : ℝ := scalarProduct (orthogonalVector vs k) y / magnitudeSquared (orthogonalVector vs k)
    peelCoordinates vs k (y - x • vs.getD k 0) ++ [x]

/-- The inverse of the map of a frame, by peeling: `Σ xᵢ*eᵢ` with the `xᵢ` of `peelCoordinates`.
    gacalc's `InverseMethod.PEEL`; its coordinate forms are `G2.invPeel` and `G3.invPeel`
    (`toG2_invPeel`, `toG3_invPeel`). -/
noncomputable def invPeel (a : Fin n → Gn n) (y : Gn n) : Gn n :=
  ∑ i : Fin n, (peelCoordinates (List.ofFn a) n y).getD i 0 • e {i}

/-- **The exponential of a blade of negative square** (a bivector, or the pseudoscalar of 𝒢₃):
    `cos(|A|) + sin(|A|)*Â`, written `cos(|A|) + (sin(|A|)/|A|)*A`. gacalc's `exp` computes this
    for such a blade and raises for a blade of positive square. Its coordinate forms are
    `G2.expBivector` and `G3.expBivectorGeneral` (`toG2_expBlade`, `toG3_expBlade`). -/
noncomputable def expBlade (A : Gn n) : Gn n :=
  Real.cos (magnitude A) • 1 + (Real.sin (magnitude A) / magnitude A) • A

/-- The unit bivector of the plane through `a` and `b`: `i = (a∧b)/|a∧b|`. gacalc's `cls.i(a, b)`;
    its coordinate form is `G3.unitPlane` (`toG3_unitPlane`). -/
noncomputable def unitPlane (a b : Gn n) : Gn n := normalize (outer a b)

/-- **The half-angle rotor** of the angle `θ` in the plane of the unit bivector `i`:
    `R = cos(θ/2) − sin(θ/2)*i`, the rotor that gacalc's `plane_rotation` and `bivector_rotation`
    build. Its coordinate form is `G3.planeRotor` (`toG3_planeRotor`). -/
noncomputable def planeRotor (θ : ℝ) (i : Gn n) : Gn n :=
  Real.cos (θ / 2) • 1 + (-Real.sin (θ / 2)) • i

/-- **The rotation that takes the direction of `f` to that of `t`**, from projection and rejection:
    the part of `v` in the plane `f∧t` is multiplied by the two unit vectors, and the part outside is
    kept. gacalc's `projection_rotation`; its coordinate forms are `G2.projRotation` and
    `G3.projRotation` (`toG2_projRotation`, `toG3_projRotation`). -/
noncomputable def projRotation (f t v : Gn n) : Gn n :=
  project (outer f t) v * normalize f * normalize t + reject (outer f t) v

/-- The projection of `c` onto the plane of `a` and `b` in 𝒢₃, by the plane's normal: `c` less its
    projection onto `dual (a∧b)`. Its coordinate form is `G3.project_plane`
    (`toG3_project_plane`), which equals the projection onto the blade `a∧b`
    (`G3.project_plane_eq_project`). -/
noncomputable def project_plane (a b c : Gn 3) : Gn 3 := c - project (dual (outer a b)) c

/-! ## 2. For vectors, without coordinates -/

/-- An `r`-vector is its own grade-`r` part, and its other grade parts are 0. -/
theorem rVectorPart_of_isRVector {r : ℕ} {A : Gn n} (hA : IsRVector r A) (k : ℕ) :
    rVectorPart k A = if k = r then A else 0 := by
  ext S
  by_cases hk : k = r
  · subst hk
    by_cases hS : S.card = k <;> simp [rVectorPart, hS, hA S]
  · by_cases hS : S.card = k
    · simp [rVectorPart, hS, hk, hA S (by omega)]
    · simp [rVectorPart, hS, hk]

/-- A grade part above the highest grade is 0. -/
theorem rVectorPart_of_maxGrade_lt {r : ℕ} {A : Gn n} (h : maxGrade A < r) : rVectorPart r A = 0 := by
  ext S
  by_cases hS : S.card = r
  · by_cases hAS : A S = 0
    · simp [rVectorPart, hAS]
    · have hle : (if A S = 0 then 0 else S.card) ≤ maxGrade A :=
        Finset.le_sup (f := fun S : Blade n => if A S = 0 then 0 else S.card) (Finset.mem_univ S)
      rw [ite_eq_right hAS] at hle
      omega
  · simp [rVectorPart, hS]

/-- The inner product with a multivector that has no part above grade 0 is 0. -/
theorem inner_of_maxGrade_eq_zero (A : Gn n) {B : Gn n} (h : maxGrade B = 0) : inner A B = 0 := by
  refine Finset.sum_eq_zero fun r _ => Finset.sum_eq_zero fun s _ => ?_
  by_cases hs : s = 0
  · simp [hs]
  · simp [rVectorPart_of_maxGrade_lt (show maxGrade B < s by omega)]

/-- The inner product of 0 is 0. -/
theorem zero_inner (B : Gn n) : inner 0 B = 0 := by simp [inner]

/-- An `r`-vector with `r` above the dimension is 0. -/
theorem eq_zero_of_isRVector_of_lt {r : ℕ} {A : Gn n} (hA : IsRVector r A) (h : n < r) : A = 0 := by
  ext S
  have hS : S.card ≤ n := by simpa using Finset.card_le_univ S
  exact hA S (by omega)

/-- **The projection of an `r`-vector** is one of Hestenes' three cases (H&S eqs. 2.9a to 2.9c). -/
theorem project_of_isRVector {r : ℕ} {A : Gn n} (hA : IsRVector r A) (B : Gn n) :
    project B A = if r = 0 then A else if r ≤ maxGrade B then inner A B * inverse B else 0 := by
  rw [project, Finset.sum_eq_single r]
  · by_cases hr : r = 0
    · subst hr; simp [rVectorPart_of_isRVector hA]
    · simp [rVectorPart_of_isRVector hA, hr]
  · intro k _ hk
    by_cases hk0 : k = 0
    · subst hk0; simp [rVectorPart_of_isRVector hA, hk]
    · simp [rVectorPart_of_isRVector hA, hk, hk0, zero_inner]
  · intro hr
    have h0 : A = 0 := eq_zero_of_isRVector_of_lt hA (by simp at hr; omega)
    simp [h0, zero_inner]

/-- **The projection of a vector is `(a·B)*B⁻¹`** (H&S eq. 2.9c). `B` may be anything: when it has no
    part above grade 0 both sides are 0. -/
theorem project_of_isVector {a : Gn n} (ha : IsVector a) (B : Gn n) :
    project B a = inner a B * inverse B := by
  rw [project_of_isRVector (r := 1) ha B, ite_eq_right one_ne_zero]
  by_cases hB : 1 ≤ maxGrade B
  · rw [ite_eq_left hB]
  · rw [ite_eq_right hB, inner_of_maxGrade_eq_zero a (by omega), zero_mul]

/-- A multivector is the sum of its grade parts, so a sum over grades of one of them picks it out:
    the highest grade of a nonzero `s`-vector is `s`. -/
theorem maxGrade_of_isRVector {s : ℕ} {B : Gn n} (hB : IsRVector s B) (h0 : B ≠ 0) : maxGrade B = s := by
  apply le_antisymm
  · refine Finset.sup_le fun S _ => ?_
    by_cases hS : S.card = s
    · split_ifs <;> omega
    · simp [hB S hS]
  · obtain ⟨S, hS⟩ : ∃ S, B S ≠ 0 := by
      by_contra h
      exact h0 (funext fun S => not_not.mp fun hS => h ⟨S, hS⟩)
    have hc : S.card = s := not_not.mp fun hne => hS (hB S hne)
    have hle : (if B S = 0 then 0 else S.card) ≤ maxGrade B :=
      Finset.le_sup (f := fun S : Blade n => if B S = 0 then 0 else S.card) (Finset.mem_univ S)
    rwa [ite_eq_right hS, hc] at hle

/-- **The projection with no cases:** `P_B(A) = (A⌋B)*B⁻¹`, for a `B` of one grade that `B⁻¹` inverts
    (every nonzero blade). The left contraction keeps the scalar part and drops the grades above that
    of `B` by itself. -/
theorem project_eq_leftContraction_mul_inverse {s : ℕ} (A : Gn n) {B : Gn n} (hB : IsRVector s B)
    (hinv : B * inverse B = 1) : project B A = leftContraction A B * inverse B := by
  have h0 : B ≠ 0 := by
    rintro rfl
    rw [zero_mul] at hinv
    have h := congrFun hinv (∅ : Blade n)
    simp [one_apply] at h
  have hs : s ≤ n := by
    by_contra h
    exact h0 (eq_zero_of_isRVector_of_lt hB (by omega))
  rw [project, leftContraction, Finset.sum_mul, maxGrade_of_isRVector hB h0]
  refine Finset.sum_congr rfl fun r _ => ?_
  rw [Finset.sum_eq_single s (fun k _ hk => by simp [rVectorPart_of_isRVector hB, hk])
    (fun h => absurd (Finset.mem_range.mpr (by omega)) h), rVectorPart_of_isRVector hB, ite_eq_left rfl]
  by_cases hr : r = 0
  · subst hr
    have hscalar : rVectorPart 0 A = scalarPart A • (1 : Gn n) := by
      ext S; by_cases hS : S = ∅ <;> simp [rVectorPart, scalarPart, one_apply, hS]
    rw [ite_eq_left rfl, ite_eq_left (Nat.zero_le s), hscalar, smul_mul_assoc, one_mul, Nat.sub_zero,
      rVectorPart_smul, rVectorPart_of_isRVector hB, ite_eq_left rfl, smul_mul_assoc, hinv]
  · rw [ite_eq_right hr]
    by_cases hrs : r ≤ s
    · rw [ite_eq_left hrs, ite_eq_left hrs]
      congr 1
      have hAr : IsRVector r (rVectorPart r A) := fun S hS => by simp [rVectorPart, hS]
      rw [inner, Finset.sum_eq_single r, Finset.sum_eq_single s]
      · simp [rVectorPart_of_isRVector hB, rVectorPart_of_isRVector hAr, hr,
          show s ≠ 0 by omega, max_eq_right hrs, min_eq_left hrs]
      · intro k _ hk; simp [rVectorPart_of_isRVector hB, hk]
      · intro h; exact absurd (Finset.mem_range.mpr (by omega)) h
      · intro k _ hk; simp [rVectorPart_of_isRVector hAr, hk]
      · intro h; exact absurd (Finset.mem_range.mpr (by omega)) h
    · rw [ite_eq_right hrs, ite_eq_right hrs, zero_mul]

-- chain
/-- The inverse of a vector is the vector divided by its squared length. -/
theorem inverse_vec {a : Gn n} (ha : IsVector a) : inverse a = (1 / magnitudeSquared a) • a := by
  calc inverse a
    -- the definition
    _ = (1 / magnitudeSquared a) • reverse a := rfl
    -- a vector is its own reverse
    _ = (1 / magnitudeSquared a) • a := by rw [reverse_vec ha]

-- chain
/-- **A vector times its inverse is 1.** -/
theorem mul_inverse_vec {a : Gn n} (ha : IsVector a) (h : magnitudeSquared a ≠ 0) : a * inverse a = 1 := by
  calc a * inverse a
    -- the inverse of a vector, above
    _ = a * ((1 / magnitudeSquared a) • a) := by rw [inverse_vec ha]
    -- the number moves to the front
    _ = (1 / magnitudeSquared a) • (a * a) := mul_smul_comm _ _ _
    -- the square of a vector is its squared length
    _ = (1 / magnitudeSquared a) • (magnitudeSquared a • (1 : Gn n)) := by rw [vec_mul_self ha]
    -- two multiples in a row are one
    _ = (1 / magnitudeSquared a * magnitudeSquared a) • (1 : Gn n) := smul_smul _ _ _
    -- a number times its reciprocal is 1
    _ = (1 : ℝ) • (1 : Gn n) := by rw [one_div_mul_cancel h]
    -- 1 times a multivector is itself
    _ = 1 := one_smul _ _

-- twin: GacalcProofs.Gn.project_vec
-- chain
/-- **The projection of a vector on a vector**, from `(b·a)*a⁻¹` to `(b·a / |a|²)*a`. -/
theorem project_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    project a b = (scalarProduct b a / magnitudeSquared a) • a := by
  calc project a b
    -- the projection of a vector, above
    _ = inner b a * inverse a := project_of_isVector hb a
    -- the inner product of two vectors is a number
    _ = scalarProduct b a • 1 * inverse a := by rw [inner_vec hb ha]
    -- the inverse of a vector, above
    _ = scalarProduct b a • 1 * ((1 / magnitudeSquared a) • a) := by rw [inverse_vec ha]
    -- numbers move to the front
    _ = (scalarProduct b a * (1 / magnitudeSquared a)) • (1 * a) := smul_mul_smul_comm _ _ _ _
    -- 1 times a vector is the vector
    _ = (scalarProduct b a * (1 / magnitudeSquared a)) • a := by rw [one_mul]
    -- multiplying by a reciprocal is dividing
    _ = (scalarProduct b a / magnitudeSquared a) • a := by rw [mul_one_div]

-- twin: GacalcProofs.Gn.project_add_reject
-- chain
/-- **A vector is its projection plus its rejection**: `b = b*(a*a⁻¹)`, and `b*a` is the inner
    product plus the outer one. -/
theorem project_add_reject {a b : Gn n} (ha : IsVector a) (hb : IsVector b) (h : magnitudeSquared a ≠ 0) :
    project a b + reject a b = b := by
  calc project a b + reject a b
    -- the projection of a vector, above
    _ = inner b a * inverse a + reject a b := by rw [project_of_isVector hb a]
    -- the definition of the rejection
    _ = inner b a * inverse a + outer b a * inverse a := rfl
    -- the product distributes, read from right to left
    _ = (inner b a + outer b a) * inverse a := by rw [← add_mul]
    -- the inner product is the dot product, and the outer product the wedge
    _ = (dot b a + wedge b a) * inverse a := rfl
    -- which add up to the product
    _ = b * a * inverse a := by rw [← mul_eq_dot_add_wedge hb ha]
    -- the product is associative
    _ = b * (a * inverse a) := mul_assoc _ _ _
    -- a vector times its inverse is 1, above
    _ = b * 1 := by rw [mul_inverse_vec ha h]
    -- a multivector times 1 is itself
    _ = b := mul_one _

/-- … so the rejection is what the projection leaves. -/
theorem reject_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) (h : magnitudeSquared a ≠ 0) :
    reject a b = b - (scalarProduct b a / magnitudeSquared a) • a := by
  rw [← project_vec ha hb]; exact eq_sub_of_add_eq' (project_add_reject ha hb h)

-- twin: GacalcProofs.Gn.reflect_vec
-- chain
/-- **The reflection of a vector across a vector** is twice the projection minus the vector. -/
theorem reflect_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) (h : magnitudeSquared a ≠ 0) :
    reflect a b = (2 * (scalarProduct b a / magnitudeSquared a)) • a - b := by
  calc reflect a b
    -- the definition
    _ = project a b - reject a b := rfl
    -- the projection and the rejection of a vector, above
    _ = (scalarProduct b a / magnitudeSquared a) • a - (b - (scalarProduct b a / magnitudeSquared a) • a) := by
        rw [project_vec ha hb, reject_vec ha hb h]
    -- collect (module: the vector-space laws)
    _ = (2 * (scalarProduct b a / magnitudeSquared a)) • a - b := by module

-- chain
/-- Two vectors multiplied in the other order: the inner product keeps its sign and the outer
    product changes it. -/
theorem mul_eq_inner_sub_outer {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    a * b = inner b a - outer b a := by
  calc a * b
    -- the product of two vectors is their dot product and their wedge
    _ = dot a b + wedge a b := mul_eq_dot_add_wedge ha hb
    -- the dot product of two vectors is their scalar product, as a scalar
    _ = scalarProduct a b • 1 + wedge a b := by rw [dot_vec ha hb]
    -- the number does not care about the order
    _ = scalarProduct b a • 1 + wedge a b := by rw [scalarProduct_comm a b]
    -- the wedge changes sign
    _ = scalarProduct b a • 1 + -wedge b a := by rw [wedge_antisymm hb ha]
    -- the wedge is the outer product
    _ = scalarProduct b a • 1 + -outer b a := rfl
    -- on two vectors the scalar product is the inner product
    _ = inner b a + -outer b a := by rw [inner_vec hb ha]
    -- adding a negative is subtracting
    _ = inner b a - outer b a := (sub_eq_add_neg _ _).symm

-- chain
/-- **The sandwich `a*b*a⁻¹` by a vector is the reflection across it.** -/
theorem sandwich_vec {a b : Gn n} (ha : IsVector a) (hb : IsVector b) :
    sandwich a b = reflect a b := by
  calc sandwich a b
    -- the definition
    _ = a * b * inverse a := rfl
    -- the product in the other order, above
    _ = (inner b a - outer b a) * inverse a := by rw [mul_eq_inner_sub_outer ha hb]
    -- the product distributes over a difference
    _ = inner b a * inverse a - outer b a * inverse a := sub_mul _ _ _
    -- the projection of a vector, above
    _ = project a b - outer b a * inverse a := by rw [project_of_isVector hb a]
    -- the definitions of the rejection and the reflection
    _ = reflect a b := rfl

/-- The reverse of a basis blade is the blade with a sign. -/
theorem reverse_e (S : Blade n) : reverse (e S) = (sign S S : ℝ) • e S := by
  ext T; by_cases hT : T = S
  · subst hT; simp [reverse]
  · simp [reverse, e, hT]

/-- A basis blade has squared length 1. -/
theorem magnitudeSquared_e (S : Blade n) : magnitudeSquared (e S) = 1 := by
  rw [magnitudeSquared_eq_sum, Finset.sum_eq_single S] <;> simp +contextual [e]

/-! ## 3. Across to `G1` -/

-- chain
/-- The inverse crosses to `G1`. -/
theorem toG1_inverse (A : Gn 1) : toG1 (inverse A) = G1.inverse (toG1 A) := by
  calc toG1 (inverse A)
    -- the definition, and a multiple becomes one of `G1.lean`
    _ = G1.smul (1 / magnitudeSquared A) (toG1 (reverse A)) := rfl
    -- so do the squared length and the reverse
    _ = G1.smul (1 / G1.magnitudeSquared (toG1 A)) (G1.reverse (toG1 A)) := by
        rw [toG1_magnitudeSquared, toG1_reverse]
    -- which is the definition there
    _ = G1.inverse (toG1 A) := rfl

/-- The unit pseudoscalar is the same blade. -/
theorem toG1_I : toG1 (I : Gn 1) = G1.I := by
  rw [I, show (univ : Blade 1) = {0} from by decide, toG1_e1]; rfl

/-- `I⁻¹` in `G1.lean` is the inverse of `I`. -/
theorem toG1_inverse_I : toG1 (inverse (I : Gn 1)) = G1.I_inv := by
  rw [toG1_inverse, toG1_I]
  ext <;> simp [G1.inverse, G1.magnitudeSquared, G1.reverse_table, G1.mul_table, G1.smul, G1.I, G1.e_1, G1.I_inv]

/-- The dual crosses to `G1`. -/
theorem toG1_dual (A : Gn 1) : toG1 (dual A) = G1.dual (toG1 A) := by
  rw [dual, toG1_mul, toG1_inverse_I]; rfl

/-! ## 4. Across to `G2` -/

-- chain
/-- The inverse crosses to `G2`. -/
theorem toG2_inverse (A : Gn 2) : toG2 (inverse A) = G2.inverse (toG2 A) := by
  calc toG2 (inverse A)
    -- the definition, and a multiple becomes one of `G2.lean`
    _ = G2.smul (1 / magnitudeSquared A) (toG2 (reverse A)) := rfl
    -- so do the squared length and the reverse
    _ = G2.smul (1 / G2.magnitudeSquared (toG2 A)) (G2.reverse (toG2 A)) := by
        rw [toG2_magnitudeSquared, toG2_reverse]
    -- which is the definition there
    _ = G2.inverse (toG2 A) := rfl

/-- The unit pseudoscalar is the same blade. -/
theorem toG2_I : toG2 (I : Gn 2) = G2.I := by
  rw [I, show (univ : Blade 2) = {0, 1} from by decide, toG2_e12]; rfl

/-- `I⁻¹` in `G2.lean` is the inverse of `I`. -/
theorem toG2_inverse_I : toG2 (inverse (I : Gn 2)) = G2.I_inv := by
  rw [toG2_inverse, toG2_I]
  ext <;> simp [G2.inverse, G2.magnitudeSquared, G2.reverse_table, G2.mul_table, G2.smul, G2.I, G2.e_12, G2.I_inv]

/-- The dual crosses to `G2`. -/
theorem toG2_dual (A : Gn 2) : toG2 (dual A) = G2.dual (toG2 A) := by
  rw [dual, toG2_mul, toG2_inverse_I]; rfl

/-- The sandwich crosses to `G2`, for any two multivectors. -/
theorem toG2_sandwich (R A : Gn 2) : toG2 (sandwich R A) = G2.sandwich (toG2 R) (toG2 A) := by
  rw [sandwich, toG2_mul, toG2_mul, toG2_inverse]; rfl

/-- The rejection crosses to `G2`, for any two multivectors. -/
theorem toG2_reject (B A : Gn 2) : toG2 (reject B A) = G2.reject (toG2 B) (toG2 A) := by
  rw [reject, toG2_mul, toG2_outer, toG2_inverse]; rfl

/-- The highest grade present is the same number in `G2`. -/
theorem toG2_maxGrade (A : Gn 2) : G2.maxGrade (toG2 A) = maxGrade A := by
  rw [maxGrade, univ_blade2, G2.maxGrade]
  simp only [Finset.sup_insert, Finset.sup_singleton, toG2]
  simp only [show (∅ : Blade 2).card = 0 from by decide,
    show ({0} : Blade 2).card = 1 from by decide,
    show ({1} : Blade 2).card = 1 from by decide,
    show ({0, 1} : Blade 2).card = 2 from by decide]
  by_cases h0 : A ({0} : Blade 2) = 0 <;>
  by_cases h1 : A ({1} : Blade 2) = 0 <;>
  by_cases h01 : A ({0, 1} : Blade 2) = 0 <;>
  simp [h0, h1, h01]

/-- A choice between two multivectors crosses to the same choice in `G2`. -/
theorem toG2_ite (p : Prop) [Decidable p] (A B : Gn 2) :
    toG2 (if p then A else B) = if p then toG2 A else toG2 B := apply_ite toG2 p A B

-- chain
/-- The projection crosses to `G2.project`, for all multivectors: Hestenes' three cases in both. -/
theorem toG2_project (a b : Gn 2) :
    toG2 (project a b) = G2.project (toG2 a) (toG2 b) := by
  calc toG2 (project a b)
    -- the definition at `n = 2`, a sum over the grades
    _ = toG2 (∑ r ∈ range 3, if r = 0 then rVectorPart 0 b
          else if r ≤ maxGrade a then inner (rVectorPart r b) a * inverse a else 0) := rfl
    -- the sum, written out
    _ = toG2 ((if 0 = 0 then rVectorPart 0 b
            else if 0 ≤ maxGrade a then inner (rVectorPart 0 b) a * inverse a else 0)
          + (if 1 = 0 then rVectorPart 0 b
            else if 1 ≤ maxGrade a then inner (rVectorPart 1 b) a * inverse a else 0)
          + (if 2 = 0 then rVectorPart 0 b
            else if 2 ≤ maxGrade a then inner (rVectorPart 2 b) a * inverse a else 0)) := by
        rw [sum_range_three]
    -- grade 0 is the first case, and no other grade is
    _ = toG2 (rVectorPart 0 b
          + (if 1 ≤ maxGrade a then inner (rVectorPart 1 b) a * inverse a else 0)
          + (if 2 ≤ maxGrade a then inner (rVectorPart 2 b) a * inverse a else 0)) := rfl
    -- sums, grade parts, products and the highest grade become those of `G2.lean`
    _ = G2.add (G2.add (G2.rVectorPart 0 (toG2 b))
          (if 1 ≤ G2.maxGrade (toG2 a) then
            G2.mul (G2.inner (G2.rVectorPart 1 (toG2 b)) (toG2 a)) (G2.inverse (toG2 a)) else G2.zero))
          (if 2 ≤ G2.maxGrade (toG2 a) then
            G2.mul (G2.inner (G2.rVectorPart 2 (toG2 b)) (toG2 a)) (G2.inverse (toG2 a)) else G2.zero) := by
        simp only [toG2_add, toG2_ite, toG2_rVectorPart, toG2_mul, toG2_inner, toG2_inverse,
          toG2_zero, toG2_maxGrade]
    -- the same sum, grouped from the right
    _ = G2.add (G2.rVectorPart 0 (toG2 b))
          (G2.add (if 1 ≤ G2.maxGrade (toG2 a) then
            G2.mul (G2.inner (G2.rVectorPart 1 (toG2 b)) (toG2 a)) (G2.inverse (toG2 a)) else G2.zero)
          (if 2 ≤ G2.maxGrade (toG2 a) then
            G2.mul (G2.inner (G2.rVectorPart 2 (toG2 b)) (toG2 a)) (G2.inverse (toG2 a)) else G2.zero)) := by
        rw [G2.add_assoc]
    -- which is the definition in `G2.lean`
    _ = G2.project (toG2 a) (toG2 b) := rfl

/-- The reflection crosses to `G2.reflect`, for all multivectors: the projection less the
    rejection, in both. -/
theorem toG2_reflect (a b : Gn 2) :
    toG2 (reflect a b) = G2.reflect (toG2 a) (toG2 b) := by
  rw [reflect, toG2_sub, toG2_project, toG2_reject]; rfl

/-! ## 5. Across to `G3` -/

-- chain
/-- The inverse crosses to `G3`. -/
theorem toG3_inverse (A : Gn 3) : toG3 (inverse A) = G3.inverse (toG3 A) := by
  calc toG3 (inverse A)
    -- the definition, and a multiple becomes one of `G3.lean`
    _ = G3.smul (1 / magnitudeSquared A) (toG3 (reverse A)) := rfl
    -- so do the squared length and the reverse
    _ = G3.smul (1 / G3.magnitudeSquared (toG3 A)) (G3.reverse (toG3 A)) := by
        rw [toG3_magnitudeSquared, toG3_reverse]
    -- which is the definition there
    _ = G3.inverse (toG3 A) := rfl

/-- The unit pseudoscalar is the same blade. -/
theorem toG3_I : toG3 (I : Gn 3) = G3.I := by
  rw [I, show (univ : Blade 3) = {0, 1, 2} from by decide, toG3_e123]; rfl

/-- `I⁻¹` in `G3.lean` is the inverse of `I`. -/
theorem toG3_inverse_I : toG3 (inverse (I : Gn 3)) = G3.I_inv := by
  rw [toG3_inverse, toG3_I]
  ext <;> simp [G3.inverse, G3.magnitudeSquared, G3.reverse_table, G3.mul_table, G3.smul, G3.I, G3.e_123, G3.I_inv]

/-- The dual crosses to `G3`. -/
theorem toG3_dual (A : Gn 3) : toG3 (dual A) = G3.dual (toG3 A) := by
  rw [dual, toG3_mul, toG3_inverse_I]; rfl

/-- The sandwich crosses to `G3`, for any two multivectors. -/
theorem toG3_sandwich (R A : Gn 3) : toG3 (sandwich R A) = G3.sandwich (toG3 R) (toG3 A) := by
  rw [sandwich, toG3_mul, toG3_mul, toG3_inverse]; rfl

/-- The rejection crosses to `G3`, for any two multivectors. -/
theorem toG3_reject (B A : Gn 3) : toG3 (reject B A) = G3.reject (toG3 B) (toG3 A) := by
  rw [reject, toG3_mul, toG3_outer, toG3_inverse]; rfl

/-- The highest grade present is the same number in `G3`. -/
theorem toG3_maxGrade (A : Gn 3) : G3.maxGrade (toG3 A) = maxGrade A := by
  rw [maxGrade, univ_blade3, G3.maxGrade]
  simp only [Finset.sup_insert, Finset.sup_singleton, toG3]
  simp only [show (∅ : Blade 3).card = 0 from by decide,
    show ({0} : Blade 3).card = 1 from by decide,
    show ({1} : Blade 3).card = 1 from by decide,
    show ({2} : Blade 3).card = 1 from by decide,
    show ({0, 1} : Blade 3).card = 2 from by decide,
    show ({0, 2} : Blade 3).card = 2 from by decide,
    show ({1, 2} : Blade 3).card = 2 from by decide,
    show ({0, 1, 2} : Blade 3).card = 3 from by decide]
  by_cases h0 : A ({0} : Blade 3) = 0 <;>
  by_cases h1 : A ({1} : Blade 3) = 0 <;>
  by_cases h2 : A ({2} : Blade 3) = 0 <;>
  by_cases h01 : A ({0, 1} : Blade 3) = 0 <;>
  by_cases h02 : A ({0, 2} : Blade 3) = 0 <;>
  by_cases h12 : A ({1, 2} : Blade 3) = 0 <;>
  by_cases h012 : A ({0, 1, 2} : Blade 3) = 0 <;>
  simp [h0, h1, h2, h01, h02, h12, h012]

/-- A choice between two multivectors crosses to the same choice in `G3`. -/
theorem toG3_ite (p : Prop) [Decidable p] (A B : Gn 3) :
    toG3 (if p then A else B) = if p then toG3 A else toG3 B := apply_ite toG3 p A B

-- chain
/-- The projection crosses to `G3.project`, for all multivectors: Hestenes' three cases in both. -/
theorem toG3_project (a b : Gn 3) :
    toG3 (project a b) = G3.project (toG3 a) (toG3 b) := by
  calc toG3 (project a b)
    -- the definition at `n = 3`, a sum over the grades
    _ = toG3 (∑ r ∈ range 4, if r = 0 then rVectorPart 0 b
          else if r ≤ maxGrade a then inner (rVectorPart r b) a * inverse a else 0) := rfl
    -- the sum, written out
    _ = toG3 ((if 0 = 0 then rVectorPart 0 b
            else if 0 ≤ maxGrade a then inner (rVectorPart 0 b) a * inverse a else 0)
          + (if 1 = 0 then rVectorPart 0 b
            else if 1 ≤ maxGrade a then inner (rVectorPart 1 b) a * inverse a else 0)
          + (if 2 = 0 then rVectorPart 0 b
            else if 2 ≤ maxGrade a then inner (rVectorPart 2 b) a * inverse a else 0)
          + (if 3 = 0 then rVectorPart 0 b
            else if 3 ≤ maxGrade a then inner (rVectorPart 3 b) a * inverse a else 0)) := by
        rw [sum_range_four]
    -- grade 0 is the first case, and no other grade is
    _ = toG3 (rVectorPart 0 b
          + (if 1 ≤ maxGrade a then inner (rVectorPart 1 b) a * inverse a else 0)
          + (if 2 ≤ maxGrade a then inner (rVectorPart 2 b) a * inverse a else 0)
          + (if 3 ≤ maxGrade a then inner (rVectorPart 3 b) a * inverse a else 0)) := rfl
    -- sums, grade parts, products and the highest grade become those of `G3.lean`
    _ = G3.add (G3.add (G3.add (G3.rVectorPart 0 (toG3 b))
          (if 1 ≤ G3.maxGrade (toG3 a) then
            G3.mul (G3.inner (G3.rVectorPart 1 (toG3 b)) (toG3 a)) (G3.inverse (toG3 a)) else G3.zero))
          (if 2 ≤ G3.maxGrade (toG3 a) then
            G3.mul (G3.inner (G3.rVectorPart 2 (toG3 b)) (toG3 a)) (G3.inverse (toG3 a)) else G3.zero))
          (if 3 ≤ G3.maxGrade (toG3 a) then
            G3.mul (G3.inner (G3.rVectorPart 3 (toG3 b)) (toG3 a)) (G3.inverse (toG3 a)) else G3.zero) := by
        simp only [toG3_add, toG3_ite, toG3_rVectorPart, toG3_mul, toG3_inner, toG3_inverse,
          toG3_zero, toG3_maxGrade]
    -- the same sum as a list: how its terms are grouped does not matter, and a list ends
    -- by adding 0
    _ = G3.sum [
          G3.rVectorPart 0 (toG3 b),
          if 1 ≤ G3.maxGrade (toG3 a) then
            G3.mul (G3.inner (G3.rVectorPart 1 (toG3 b)) (toG3 a)) (G3.inverse (toG3 a)) else G3.zero,
          if 2 ≤ G3.maxGrade (toG3 a) then
            G3.mul (G3.inner (G3.rVectorPart 2 (toG3 b)) (toG3 a)) (G3.inverse (toG3 a)) else G3.zero,
          if 3 ≤ G3.maxGrade (toG3 a) then
            G3.mul (G3.inner (G3.rVectorPart 3 (toG3 b)) (toG3 a)) (G3.inverse (toG3 a)) else G3.zero] := by
        simp only [G3.sum_cons, G3.sum_nil, G3.add_assoc, G3.add_zero]
    -- which is the definition in `G3.lean`
    _ = G3.project (toG3 a) (toG3 b) := rfl

/-- The reflection crosses to `G3.reflect`, for all multivectors: the projection less the
    rejection, in both. -/
theorem toG3_reflect (a b : Gn 3) :
    toG3 (reflect a b) = G3.reflect (toG3 a) (toG3 b) := by
  rw [reflect, toG3_sub, toG3_project, toG3_reject]; rfl

/-! ## 6. Coordinates at `n = 2` -/

namespace Dim2

/-! The basis blades times the unit pseudoscalar, and its inverse. -/

theorem e1_mul_e12 : e₁ * e₁₂ = e₂ := by
  rw [e_mul_e, show sign ({0} : Blade 2) {0, 1} = 1 from by decide,
    show ({0} : Blade 2) ∆ {0, 1} = {1} from by decide]; norm_num
theorem e2_mul_e12 : e₂ * e₁₂ = -e₁ := by
  rw [e_mul_e, show sign ({1} : Blade 2) {0, 1} = -1 from by decide,
    show ({1} : Blade 2) ∆ {0, 1} = {0} from by decide]; norm_num
theorem inverse_I : inverse (I : Gn 2) = -e₁₂ := by
  rw [inverse, I, magnitudeSquared_e, reverse_e, show (univ : Blade 2) = {0, 1} from by decide,
    show sign ({0, 1} : Blade 2) {0, 1} = -1 from by decide]; norm_num

-- chain
/-- The squared length of a vector in coordinates. -/
theorem magnitudeSquared_coords {a : Gn 2} (ha : IsVector a) :
    magnitudeSquared a = a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2) := by
  calc magnitudeSquared a
    -- the squared length of a vector is its scalar product with itself
    _ = scalarProduct a a := (scalarProduct_self ha).symm
    -- the scalar product in coordinates
    _ = a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2) := scalarProduct_coords ha ha

-- chain
/-- The number that multiplies `a` in the projection on `a`, in coordinates. -/
theorem projection_coefficient {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    scalarProduct b a / magnitudeSquared a
      = (b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2)) / (a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2)) := by
  calc scalarProduct b a / magnitudeSquared a
    -- the scalar product in coordinates
    _ = (b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2)) / magnitudeSquared a := by rw [scalarProduct_coords hb ha]
    -- the squared length in coordinates
    _ = (b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2)) / (a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2)) := by
        rw [magnitudeSquared_coords ha]

-- chain
/-- **The projection of `b` on `a` in coordinates.** -/
theorem project_coords {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    project a b = ((b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2))
        / (a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2))) • (a ({0} : Blade 2) • e₁ + a ({1} : Blade 2) • e₂) := by
  calc project a b
    -- the projection of a vector on a vector
    _ = (scalarProduct b a / magnitudeSquared a) • a := project_vec ha hb
    -- the number in front in coordinates, above
    _ = ((b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2))
        / (a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2))) • a := by rw [projection_coefficient ha hb]
    -- a vector in coordinates
    _ = ((b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2))
        / (a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2))) • (a ({0} : Blade 2) • e₁ + a ({1} : Blade 2) • e₂) := by
        rw [← vector_eq_coords ha]

-- chain
/-- **The rejection of `b` from `a` in coordinates**, with `k = b·a / |a|²`. -/
theorem reject_coords {a b : Gn 2} (ha : IsVector a) (hb : IsVector b)
    (h : magnitudeSquared a ≠ 0) {k : ℝ}
    (hk : k = (b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2))
      / (a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2))) :
    reject a b = (b ({0} : Blade 2) - k * a ({0} : Blade 2)) • e₁
        + (b ({1} : Blade 2) - k * a ({1} : Blade 2)) • e₂ := by
  calc reject a b
    -- the rejection is what the projection leaves
    _ = b - (scalarProduct b a / magnitudeSquared a) • a := reject_vec ha hb h
    -- the number `b·a / |a|²` in coordinates
    _ = b - ((b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2)) / (a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2))) • a := by
        rw [projection_coefficient ha hb]
    -- which is `k`
    _ = b - k • a := by rw [← hk]
    -- the two vectors in coordinates
    _ = (b ({0} : Blade 2) • e₁ + b ({1} : Blade 2) • e₂)
          - k • (a ({0} : Blade 2) • e₁ + a ({1} : Blade 2) • e₂) := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- collect the terms on each basis vector (module: the vector-space laws)
    _ = (b ({0} : Blade 2) - k * a ({0} : Blade 2)) • e₁
        + (b ({1} : Blade 2) - k * a ({1} : Blade 2)) • e₂ := by module

-- chain
/-- **The reflection of `b` across `a` in coordinates**, with `k = b·a / |a|²`. -/
theorem reflect_coords {a b : Gn 2} (ha : IsVector a) (hb : IsVector b)
    (h : magnitudeSquared a ≠ 0) {k : ℝ}
    (hk : k = (b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2))
      / (a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2))) :
    reflect a b = (2 * k * a ({0} : Blade 2) - b ({0} : Blade 2)) • e₁
        + (2 * k * a ({1} : Blade 2) - b ({1} : Blade 2)) • e₂ := by
  calc reflect a b
    -- the reflection is twice the projection minus the vector
    _ = (2 * (scalarProduct b a / magnitudeSquared a)) • a - b := reflect_vec ha hb h
    -- the number `b·a / |a|²` in coordinates
    _ = (2 * ((b ({0} : Blade 2) * a ({0} : Blade 2) + b ({1} : Blade 2) * a ({1} : Blade 2)) / (a ({0} : Blade 2) * a ({0} : Blade 2) + a ({1} : Blade 2) * a ({1} : Blade 2)))) • a - b := by
        rw [projection_coefficient ha hb]
    -- which is `k`
    _ = (2 * k) • a - b := by rw [← hk]
    -- the two vectors in coordinates
    _ = (2 * k) • (a ({0} : Blade 2) • e₁ + a ({1} : Blade 2) • e₂)
          - (b ({0} : Blade 2) • e₁ + b ({1} : Blade 2) • e₂) := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- collect the terms on each basis vector (module: the vector-space laws)
    _ = (2 * k * a ({0} : Blade 2) - b ({0} : Blade 2)) • e₁
        + (2 * k * a ({1} : Blade 2) - b ({1} : Blade 2)) • e₂ := by module

-- chain
/-- The dual of a vector of the plane is the vector turned a quarter turn, `(x, y) ↦ (y, −x)`. -/
theorem dual_coords {a : Gn 2} (ha : IsVector a) :
    dual a =
      (-a ({0} : Blade 2)) • e₂
        + a ({1} : Blade 2) • e₁ := by
  calc dual a
    -- the definition
    _ = a * inverse I := rfl
    -- `I⁻¹` is `−I`
    _ = a * -e₁₂ := by rw [inverse_I]
    -- a vector in coordinates
    _ = (a ({0} : Blade 2) • e₁
        + a ({1} : Blade 2) • e₂) * -e₁₂ := by
        rw [← vector_eq_coords ha]
    -- the minus sign moves to the front
    _ = -((a ({0} : Blade 2) • e₁
        + a ({1} : Blade 2) • e₂) * e₁₂) := mul_neg _ _
    -- the product distributes over the sum
    _ = -(a ({0} : Blade 2) • e₁ * e₁₂
        + a ({1} : Blade 2) • e₂ * e₁₂) := by
        rw [add_mul]
    -- numbers move to the front
    _ = -(a ({0} : Blade 2) • (e₁ * e₁₂)
        + a ({1} : Blade 2) • (e₂ * e₁₂)) := by
        simp only [smul_mul_assoc]
    -- each basis blade times `e₁₂`
    _ = -(a ({0} : Blade 2) • e₂
        + a ({1} : Blade 2) • -e₁) := by
        rw [e1_mul_e12, e2_mul_e12]
    -- collect (module: the vector-space laws)
    _ = (-a ({0} : Blade 2)) • e₂
        + a ({1} : Blade 2) • e₁ := by module

end Dim2

/-! ## 7. Coordinates at `n = 3` -/

namespace Dim3

/-! The basis blades times the unit pseudoscalar, and its inverse. -/

theorem e1_mul_e123 : e₁ * e₁₂₃ = e₂₃ := by
  rw [e_mul_e, show sign ({0} : Blade 3) {0, 1, 2} = 1 from by decide,
    show ({0} : Blade 3) ∆ {0, 1, 2} = {1, 2} from by decide]; norm_num
theorem e2_mul_e123 : e₂ * e₁₂₃ = -e₁₃ := by
  rw [e_mul_e, show sign ({1} : Blade 3) {0, 1, 2} = -1 from by decide,
    show ({1} : Blade 3) ∆ {0, 1, 2} = {0, 2} from by decide]; norm_num
theorem e3_mul_e123 : e₃ * e₁₂₃ = e₁₂ := by
  rw [e_mul_e, show sign ({2} : Blade 3) {0, 1, 2} = 1 from by decide,
    show ({2} : Blade 3) ∆ {0, 1, 2} = {0, 1} from by decide]; norm_num
theorem e12_mul_e123 : e₁₂ * e₁₂₃ = -e₃ := by
  rw [e_mul_e, show sign ({0, 1} : Blade 3) {0, 1, 2} = -1 from by decide,
    show ({0, 1} : Blade 3) ∆ {0, 1, 2} = {2} from by decide]; norm_num
theorem e13_mul_e123 : e₁₃ * e₁₂₃ = e₂ := by
  rw [e_mul_e, show sign ({0, 2} : Blade 3) {0, 1, 2} = 1 from by decide,
    show ({0, 2} : Blade 3) ∆ {0, 1, 2} = {1} from by decide]; norm_num
theorem e23_mul_e123 : e₂₃ * e₁₂₃ = -e₁ := by
  rw [e_mul_e, show sign ({1, 2} : Blade 3) {0, 1, 2} = -1 from by decide,
    show ({1, 2} : Blade 3) ∆ {0, 1, 2} = {0} from by decide]; norm_num
theorem inverse_I : inverse (I : Gn 3) = -e₁₂₃ := by
  rw [inverse, I, magnitudeSquared_e, reverse_e, show (univ : Blade 3) = {0, 1, 2} from by decide,
    show sign ({0, 1, 2} : Blade 3) {0, 1, 2} = -1 from by decide]; norm_num

-- chain
/-- The squared length of a vector in coordinates. -/
theorem magnitudeSquared_coords {a : Gn 3} (ha : IsVector a) :
    magnitudeSquared a = a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3) := by
  calc magnitudeSquared a
    -- the squared length of a vector is its scalar product with itself
    _ = scalarProduct a a := (scalarProduct_self ha).symm
    -- the scalar product in coordinates
    _ = a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3) := scalarProduct_coords ha ha

-- chain
/-- The number that multiplies `a` in the projection on `a`, in coordinates. -/
theorem projection_coefficient {a b : Gn 3} (ha : IsVector a) (hb : IsVector b) :
    scalarProduct b a / magnitudeSquared a
      = (b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3)) / (a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3)) := by
  calc scalarProduct b a / magnitudeSquared a
    -- the scalar product in coordinates
    _ = (b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3)) / magnitudeSquared a := by rw [scalarProduct_coords hb ha]
    -- the squared length in coordinates
    _ = (b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3)) / (a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3)) := by
        rw [magnitudeSquared_coords ha]

-- chain
/-- **The projection of `b` on `a` in coordinates.** -/
theorem project_coords {a b : Gn 3} (ha : IsVector a) (hb : IsVector b) :
    project a b = ((b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3))
        / (a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3))) • (a ({0} : Blade 3) • e₁ + a ({1} : Blade 3) • e₂ + a ({2} : Blade 3) • e₃) := by
  calc project a b
    -- the projection of a vector on a vector
    _ = (scalarProduct b a / magnitudeSquared a) • a := project_vec ha hb
    -- the number in front in coordinates, above
    _ = ((b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3))
        / (a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3))) • a := by rw [projection_coefficient ha hb]
    -- a vector in coordinates
    _ = ((b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3))
        / (a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3))) • (a ({0} : Blade 3) • e₁ + a ({1} : Blade 3) • e₂ + a ({2} : Blade 3) • e₃) := by
        rw [← vector_eq_coords ha]

-- chain
/-- **The rejection of `b` from `a` in coordinates**, with `k = b·a / |a|²`. -/
theorem reject_coords {a b : Gn 3} (ha : IsVector a) (hb : IsVector b)
    (h : magnitudeSquared a ≠ 0) {k : ℝ}
    (hk : k = (b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3))
      / (a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3))) :
    reject a b = (b ({0} : Blade 3) - k * a ({0} : Blade 3)) • e₁
        + (b ({1} : Blade 3) - k * a ({1} : Blade 3)) • e₂
        + (b ({2} : Blade 3) - k * a ({2} : Blade 3)) • e₃ := by
  calc reject a b
    -- the rejection is what the projection leaves
    _ = b - (scalarProduct b a / magnitudeSquared a) • a := reject_vec ha hb h
    -- the number `b·a / |a|²` in coordinates
    _ = b - ((b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3)) / (a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3))) • a := by
        rw [projection_coefficient ha hb]
    -- which is `k`
    _ = b - k • a := by rw [← hk]
    -- the two vectors in coordinates
    _ = (b ({0} : Blade 3) • e₁ + b ({1} : Blade 3) • e₂ + b ({2} : Blade 3) • e₃)
          - k • (a ({0} : Blade 3) • e₁ + a ({1} : Blade 3) • e₂ + a ({2} : Blade 3) • e₃) := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- collect the terms on each basis vector (module: the vector-space laws)
    _ = (b ({0} : Blade 3) - k * a ({0} : Blade 3)) • e₁
        + (b ({1} : Blade 3) - k * a ({1} : Blade 3)) • e₂
        + (b ({2} : Blade 3) - k * a ({2} : Blade 3)) • e₃ := by module

-- chain
/-- **The reflection of `b` across `a` in coordinates**, with `k = b·a / |a|²`. -/
theorem reflect_coords {a b : Gn 3} (ha : IsVector a) (hb : IsVector b)
    (h : magnitudeSquared a ≠ 0) {k : ℝ}
    (hk : k = (b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3))
      / (a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3))) :
    reflect a b = (2 * k * a ({0} : Blade 3) - b ({0} : Blade 3)) • e₁
        + (2 * k * a ({1} : Blade 3) - b ({1} : Blade 3)) • e₂
        + (2 * k * a ({2} : Blade 3) - b ({2} : Blade 3)) • e₃ := by
  calc reflect a b
    -- the reflection is twice the projection minus the vector
    _ = (2 * (scalarProduct b a / magnitudeSquared a)) • a - b := reflect_vec ha hb h
    -- the number `b·a / |a|²` in coordinates
    _ = (2 * ((b ({0} : Blade 3) * a ({0} : Blade 3) + b ({1} : Blade 3) * a ({1} : Blade 3) + b ({2} : Blade 3) * a ({2} : Blade 3)) / (a ({0} : Blade 3) * a ({0} : Blade 3) + a ({1} : Blade 3) * a ({1} : Blade 3) + a ({2} : Blade 3) * a ({2} : Blade 3)))) • a - b := by
        rw [projection_coefficient ha hb]
    -- which is `k`
    _ = (2 * k) • a - b := by rw [← hk]
    -- the two vectors in coordinates
    _ = (2 * k) • (a ({0} : Blade 3) • e₁ + a ({1} : Blade 3) • e₂ + a ({2} : Blade 3) • e₃)
          - (b ({0} : Blade 3) • e₁ + b ({1} : Blade 3) • e₂ + b ({2} : Blade 3) • e₃) := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- collect the terms on each basis vector (module: the vector-space laws)
    _ = (2 * k * a ({0} : Blade 3) - b ({0} : Blade 3)) • e₁
        + (2 * k * a ({1} : Blade 3) - b ({1} : Blade 3)) • e₂
        + (2 * k * a ({2} : Blade 3) - b ({2} : Blade 3)) • e₃ := by module

-- chain
/-- The dual of a vector of space is the plane perpendicular to it. -/
theorem dual_coords {a : Gn 3} (ha : IsVector a) :
    dual a =
      (-a ({0} : Blade 3)) • e₂₃
        + a ({1} : Blade 3) • e₁₃
        + (-a ({2} : Blade 3)) • e₁₂ := by
  calc dual a
    -- the definition
    _ = a * inverse I := rfl
    -- `I⁻¹` is `−I`
    _ = a * -e₁₂₃ := by rw [inverse_I]
    -- a vector in coordinates
    _ = (a ({0} : Blade 3) • e₁
        + a ({1} : Blade 3) • e₂
        + a ({2} : Blade 3) • e₃) * -e₁₂₃ := by
        rw [← vector_eq_coords ha]
    -- the minus sign moves to the front
    _ = -((a ({0} : Blade 3) • e₁
        + a ({1} : Blade 3) • e₂
        + a ({2} : Blade 3) • e₃) * e₁₂₃) := mul_neg _ _
    -- the product distributes over the sum
    _ = -(a ({0} : Blade 3) • e₁ * e₁₂₃
        + a ({1} : Blade 3) • e₂ * e₁₂₃
        + a ({2} : Blade 3) • e₃ * e₁₂₃) := by
        rw [add_mul, add_mul]
    -- numbers move to the front
    _ = -(a ({0} : Blade 3) • (e₁ * e₁₂₃)
        + a ({1} : Blade 3) • (e₂ * e₁₂₃)
        + a ({2} : Blade 3) • (e₃ * e₁₂₃)) := by
        simp only [smul_mul_assoc]
    -- each basis blade times `e₁₂₃`
    _ = -(a ({0} : Blade 3) • e₂₃
        + a ({1} : Blade 3) • -e₁₃
        + a ({2} : Blade 3) • e₁₂) := by
        rw [e1_mul_e123, e2_mul_e123, e3_mul_e123]
    -- collect (module: the vector-space laws)
    _ = (-a ({0} : Blade 3)) • e₂₃
        + a ({1} : Blade 3) • e₁₃
        + (-a ({2} : Blade 3)) • e₁₂ := by module

-- twin: GacalcProofs.Gn.Dim3.dual_outer_coords
-- chain
/-- **The dual of the outer product of two vectors is the cross product**, in coordinates. -/
theorem dual_outer_coords {a b : Gn 3} (ha : IsVector a) (hb : IsVector b) :
    dual (outer a b) =
      (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • e₁
        + (a ({2} : Blade 3) * b ({0} : Blade 3) - a ({0} : Blade 3) * b ({2} : Blade 3)) • e₂
        + (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • e₃ := by
  calc dual (outer a b)
    -- the definition
    _ = (outer a b) * inverse I := rfl
    -- `I⁻¹` is `−I`
    _ = (outer a b) * -e₁₂₃ := by rw [inverse_I]
    -- the outer product of two vectors in coordinates
    _ = ((a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • e₁₂
        + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) • e₁₃
        + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • e₂₃) * -e₁₂₃ := by
        rw [outer_vec_coords ha hb]
    -- the minus sign moves to the front
    _ = -(((a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • e₁₂
        + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) • e₁₃
        + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • e₂₃) * e₁₂₃) := mul_neg _ _
    -- the product distributes over the sum
    _ = -((a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • e₁₂ * e₁₂₃
        + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) • e₁₃ * e₁₂₃
        + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • e₂₃ * e₁₂₃) := by
        rw [add_mul, add_mul]
    -- numbers move to the front
    _ = -((a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • (e₁₂ * e₁₂₃)
        + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) • (e₁₃ * e₁₂₃)
        + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • (e₂₃ * e₁₂₃)) := by
        simp only [smul_mul_assoc]
    -- each basis blade times `e₁₂₃`
    _ = -((a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • -e₃
        + (a ({0} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({0} : Blade 3)) • e₂
        + (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • -e₁) := by
        rw [e12_mul_e123, e13_mul_e123, e23_mul_e123]
    -- collect (module: the vector-space laws)
    _ = (a ({1} : Blade 3) * b ({2} : Blade 3) - a ({2} : Blade 3) * b ({1} : Blade 3)) • e₁
        + (a ({2} : Blade 3) * b ({0} : Blade 3) - a ({0} : Blade 3) * b ({2} : Blade 3)) • e₂
        + (a ({0} : Blade 3) * b ({1} : Blade 3) - a ({1} : Blade 3) * b ({0} : Blade 3)) • e₃ := by module

end Dim3

end Gn

end GacalcProofs
