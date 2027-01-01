import GacalcProofs.G3
import GacalcProofs.G2
import GacalcProofs.NaturalBasis2D
import GacalcProofs.Projection3D

/-! # Reduction to the natural basis — elementary plane rotations, no versors

    "Reduction to the natural basis" (a.k.a. *frame reduction*) computes a hard operation by rotating
    the figure into a convenient frame, doing the easy version there, and rotating the result back —
    the method in the maintainer's matrix-math proof `multivariate-math/proofs/crossproduct.tex`
    (rotate `a` onto the x-axis by composing plane rotations, apply the same rotations to `b`, compute
    with trusted 2D steps, then apply the inverse rotations).

    **The rotations here are ELEMENTARY coordinate-plane rotations, built as procedures on a vector's
    components — deliberately NOT versors / the geometric-product sandwich.** A plane rotation
    `rotXY c s` takes the two in-plane components `(v.c1, v.c2)`, rotates them by `(cos(θ) = c, sin(θ) = s)`,
    and leaves the perpendicular component `v.c3` (and the scalar/bivector parts) untouched — the
    high-school "break the vector into its components, rotate the plane, add the axis part back"
    operation. Using a versor here would be **circular**: a versor is itself a geometric product, and
    the point of the natural basis is to *bootstrap* the geometric product from projection/rejection
    using only operations trusted independently of it (precalculus 2D rotation).

    We prove each plane rotation is linear and **preserves the dot product** (when `c² + s² = 1`),
    hence **projection and rejection are equivariant** under it: `project (R a) (R b) = R (project a b)`.
    That is exactly what makes "rotate onto `e₁`, project, rotate back" valid. Composing
    `rotXY` then `rotXZ` with the `(cos, sin)` read off `b`'s own coordinates sends `b` to `|b|*e₁`
    (on the natural basis), where the projection is elementary. See
    `tasks/reference/reduction-to-natural-basis.md`. -/
namespace GacalcProofs.G3

/-! ### Elementary coordinate-plane rotations (procedures on the components) -/

/-- Rotate the e₁,e₂ (xy-plane) components of a vector by `(cos(θ) = c, sin(θ) = s)`, leaving e₃ and the
    scalar/bivector/pseudoscalar parts untouched. As in Python (`naturalbasis.py`), the pair is
    copied into a 𝒢₂ vector, rotated there by the 2D `rotPlane` (the blend `c*v + s*rot90 v`,
    `GacalcProofs.G2.rotPlane_vec_eq_blend`), and written back — no matrices, no versors. -/
noncomputable def rotXY (c s : ℝ) (v : G3) : G3 :=
  let r := GacalcProofs.G2.rotPlane c s (GacalcProofs.G2.vec v.c1 v.c2)
  ⟨v.s, r.c1, r.c2, v.c3, v.c12, v.c13, v.c23, v.c123⟩

/-- Rotate the e₁,e₃ (xz-plane) components by `(cos(θ) = c, sin(θ) = s)`, leaving e₂ and the other parts:
    the pair `(v.c1, v.c3)` is rotated in 𝒢₂ and written back. -/
noncomputable def rotXZ (c s : ℝ) (v : G3) : G3 :=
  let r := GacalcProofs.G2.rotPlane c s (GacalcProofs.G2.vec v.c1 v.c3)
  ⟨v.s, r.c1, v.c2, r.c2, v.c12, v.c13, v.c23, v.c123⟩

/-- `rotXY` in components: the 2D rotation formulas on `(v.c1, v.c2)`. -/
theorem rotXY_apply (c s : ℝ) (v : G3) :
    rotXY c s v = ⟨v.s, c * v.c1 - s * v.c2, s * v.c1 + c * v.c2, v.c3, v.c12, v.c13, v.c23, v.c123⟩ :=
  rfl

/-- `rotXZ` in components: the 2D rotation formulas on `(v.c1, v.c3)`. -/
theorem rotXZ_apply (c s : ℝ) (v : G3) :
    rotXZ c s v = ⟨v.s, c * v.c1 - s * v.c3, v.c2, s * v.c1 + c * v.c3, v.c12, v.c13, v.c23, v.c123⟩ :=
  rfl

/-- `rotXY` pulls out scalars (linearity). -/
theorem rotXY_smul (c s k : ℝ) (v : G3) : rotXY c s (smul k v) = smul k (rotXY c s v) := by
  simp only [rotXY_apply, smul]; ext <;> ring

/-- `rotXY` distributes over subtraction (linearity). -/
theorem rotXY_sub (c s : ℝ) (u v : G3) : rotXY c s (sub u v) = sub (rotXY c s u) (rotXY c s v) := by
  simp only [rotXY_apply, sub]; ext <;> ring

/-- `rotXZ` pulls out scalars (linearity). -/
theorem rotXZ_smul (c s k : ℝ) (v : G3) : rotXZ c s (smul k v) = smul k (rotXZ c s v) := by
  simp only [rotXZ_apply, smul]; ext <;> ring

/-- The xy-plane rotation of a vector is a vector: it recombines two of the vector components
    and leaves every other part as it was. -/
theorem isVector_rotXY {v : G3} (hv : IsVector v) (c s : ℝ) : IsVector (rotXY c s v) := hv

/-- The xz-plane rotation of a vector is a vector. -/
theorem isVector_rotXZ {v : G3} (hv : IsVector v) (c s : ℝ) : IsVector (rotXZ c s v) := hv

/-- **`rotXY` preserves the dot product** when `c² + s² = 1` (it is a rotation): the cross terms
    cancel and `(c²+s²)` scales the in-plane part back to itself. -/
theorem rotXY_preserves_dot (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) {u v : G3}
    (hu : IsVector u) (hv : IsVector v) :
    (dot (rotXY c s u) (rotXY c s v)).s = (dot u v).s := by
  rw [dot_s_vec (isVector_rotXY hu c s) (isVector_rotXY hv c s), dot_s_vec hu hv]
  simp only [scalarProduct, rotXY_apply, mul_table]
  linear_combination (u.c1 * v.c1 + u.c2 * v.c2) * hcs

/-- **`rotXZ` preserves the dot product** when `c² + s² = 1`. -/
theorem rotXZ_preserves_dot (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) {u v : G3}
    (hu : IsVector u) (hv : IsVector v) :
    (dot (rotXZ c s u) (rotXZ c s v)).s = (dot u v).s := by
  rw [dot_s_vec (isVector_rotXZ hu c s) (isVector_rotXZ hv c s), dot_s_vec hu hv]
  simp only [scalarProduct, rotXZ_apply, mul_table]
  linear_combination (u.c1 * v.c1 + u.c3 * v.c3) * hcs

/-! ### Projection and rejection are equivariant under a plane rotation

    For vectors `project a b = (b·a / a·a)*a` (`project_vec_eq`), and a plane rotation is linear and preserves the dot, so both the
    scalar coefficient and the direction `a` transform the same way — the projection commutes with the
    rotation. This is the justification of "rotate onto `e₁`, project, rotate back": the
    answer is the same whether you project in place or in the rotated frame and rotate back. -/

/-- **Projection is equivariant under the xy-plane rotation:** `project (R a) (R b) = R (project a b)`
    for vectors `a`, `b` and `R = rotXY c s` with `c² + s² = 1`. -/
theorem project_rotXY_equivariant (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) {a b : G3} (ha : IsVector a)
    (hb : IsVector b) : project (rotXY c s a) (rotXY c s b) = rotXY c s (project a b) := by
  rw [project_vec_eq (isVector_rotXY ha c s) (isVector_rotXY hb c s), project_vec_eq ha hb, rotXY_smul,
    rotXY_preserves_dot c s hcs hb ha, rotXY_preserves_dot c s hcs ha ha]

/-- **Projection is equivariant under the xz-plane rotation**, for vectors. -/
theorem project_rotXZ_equivariant (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) {a b : G3} (ha : IsVector a)
    (hb : IsVector b) : project (rotXZ c s a) (rotXZ c s b) = rotXZ c s (project a b) := by
  rw [project_vec_eq (isVector_rotXZ ha c s) (isVector_rotXZ hb c s), project_vec_eq ha hb, rotXZ_smul,
    rotXZ_preserves_dot c s hcs hb ha, rotXZ_preserves_dot c s hcs ha ha]

/-- The **vector rejection** (perpendicular component) `b − proj_a b`. For a vector `a` with
    `a·a ≠ 0` this equals the Hestenes rejection `(b∧a)a⁻¹` (`reject_vec_eq`). -/
noncomputable def vecReject (a b : G3) : G3 := sub b (project a b)

/-- **Rejection is equivariant under the xy-plane rotation**, for vectors (from
    `project_rotXY_equivariant` and `rotXY_sub`). Together with the projection lemma this covers Pass-1
    (project + reject). -/
theorem vecReject_rotXY_equivariant (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) {a b : G3} (ha : IsVector a)
    (hb : IsVector b) : vecReject (rotXY c s a) (rotXY c s b) = rotXY c s (vecReject a b) := by
  simp only [vecReject]
  rw [rotXY_sub, project_rotXY_equivariant c s hcs ha hb]

/-! ### The geometric product of vectors, reconstructed from projection + rejection

    The maintainer's claim (confirmed): once you have `project`/`reject` you can build the geometric
    product of two vectors, because `a = a∥ + a⊥` relative to `b` gives `ab = a·b + a∧b`. Here we do
    it with `a` as the reference vector: `a b = a (proj_a b) + a (b − proj_a b)`, the parallel part
    contributing the scalar `a·b` and the perpendicular part the bivector `a∧b`. The wedge half is
    already `mul_reject_eq_wedge`; this adds the dot half and the reassembly. **Versor-free** — it uses
    only `project`, `mul`, and the elementary product identities. -/

-- twin: GacalcProofs.G3.mul_project_eq_dot
/-- **The projection recovers the dot** (object form): `a (proj_a b) = (b·a)·1` for a vector `a`
    (`|a|² ≠ 0`) and a vector `b`; the same statement as the 𝒢₂ `mul_project_eq_dot`. -/
theorem mul_project_eq_dot {a b : G3} (ha_isv : IsVector a) (hb_isv : IsVector b) (ha : magnitudeSquared a ≠ 0) :
    mul a (project a b) = dot b a := by
  rw [dot_vec hb_isv ha_isv]
  have hdaa : scalarProduct a a ≠ 0 := by
    rw [← dot_s_vec ha_isv ha_isv, dot_self_vec_eq_magnitudeSquared ha_isv]; exact ha
  rw [project_vec_eq ha_isv hb_isv, dot_s_vec hb_isv ha_isv, dot_s_vec ha_isv ha_isv, GacalcProofs.G3.mul_smul, mul_vec_self ha_isv, ← dot_self_vec_eq_magnitudeSquared ha_isv, dot_s_vec ha_isv ha_isv]
  simp only [smul, scalar, zero]
  ext <;> field_simp <;> ring

-- twin: GacalcProofs.G3.mul_eq_project_dot_add_reject_wedge
/-- **The geometric product of two vectors, from projection + rejection:** `a b = (a·b)*1 + a∧b`,
    assembled as `a (proj_a b) + a (b − proj_a b)`. The payoff of the theme: the vector geometric
    product is built from `project`/`reject` (for `|a|² ≠ 0`). -/
theorem mul_eq_project_dot_add_reject_wedge {a b : G3} (ha_isv : IsVector a) (hb_isv : IsVector b)
    (ha : magnitudeSquared a ≠ 0) :
    mul a b = add (dot b a) (wedge a b) := by
  rw [dot_vec hb_isv ha_isv]
  rw [eq_vec_of_isVector ha_isv, eq_vec_of_isVector hb_isv]
  have ha' : magnitudeSquared (vec a.c1 a.c2 a.c3) ≠ 0 := by rw [← eq_vec_of_isVector ha_isv]; exact ha
  have hsplit : mul (vec a.c1 a.c2 a.c3) (vec b.c1 b.c2 b.c3)
      = add (mul (vec a.c1 a.c2 a.c3) (project (vec a.c1 a.c2 a.c3) (vec b.c1 b.c2 b.c3)))
            (mul (vec a.c1 a.c2 a.c3)
                 (sub (vec b.c1 b.c2 b.c3) (project (vec a.c1 a.c2 a.c3) (vec b.c1 b.c2 b.c3)))) := by
    rw [← GacalcProofs.G3.mul_add]
    congr 1
    ext <;> simp only [add, sub] <;> ring
  rw [hsplit, mul_project_eq_dot (isVector_vec a.c1 a.c2 a.c3) (isVector_vec b.c1 b.c2 b.c3) ha', dot_vec (isVector_vec b.c1 b.c2 b.c3) (isVector_vec a.c1 a.c2 a.c3),
      mul_reject_eq_wedge (isVector_vec a.c1 a.c2 a.c3) (isVector_vec b.c1 b.c2 b.c3) ha']

/-! ### The explicit alignment: rotate `b` onto the x-axis by composing plane rotations

    The concrete alignment the maintainer described (as in `crossproduct.tex`): compose the
    xy-plane rotation that zeroes `b₂` with the xz-plane rotation that zeroes `b₃`, sending `b` to
    `|b|*e₁`. The `(cos, sin)` are read off `b`'s own coordinates. Stated with `k = √(b₁²+b₂²)` and
    `m = |b| = √(b₁²+b₂²+b₃²)` supplied via their squares, so the arithmetic is `ring`/`field_simp`;
    `rotate_b_to_e1_magnitude` then instantiates them as the actual magnitudes. -/

/-- **Step 1 — swing `b`'s xy-part onto the x-axis:** `rotXY (b₁/k) (−b₂/k)` sends `(b₁, b₂, b₃)` to
    `(k, 0, b₃)`, where `k = √(b₁²+b₂²)` (`k ≠ 0`, `k² = b₁²+b₂²`). -/
theorem rotXY_aligns_xy (b1 b2 b3 k : ℝ) (hk : k ≠ 0) (hk2 : k ^ 2 = b1 ^ 2 + b2 ^ 2) :
    rotXY (b1 / k) (-b2 / k) (vec b1 b2 b3) = vec k 0 b3 := by
  simp only [rotXY_apply, vec]
  ext
  · rfl
  · field_simp; linear_combination -hk2
  · field_simp; ring
  · rfl
  · rfl
  · rfl
  · rfl
  · rfl

/-- **Step 2 — swing `(k, 0, b₃)` onto the x-axis:** `rotXZ (k/m) (−b₃/m)` sends `(k, 0, b₃)` to
    `(m, 0, 0)`, where `m = √(k²+b₃²)` (`m ≠ 0`, `m² = k²+b₃²`). -/
theorem rotXZ_aligns_xz (k b3 m : ℝ) (hm : m ≠ 0) (hm2 : m ^ 2 = k ^ 2 + b3 ^ 2) :
    rotXZ (k / m) (-b3 / m) (vec k 0 b3) = vec m 0 0 := by
  simp only [rotXZ_apply, vec]
  ext
  · rfl
  · field_simp; linear_combination -hm2
  · rfl
  · field_simp; ring
  · rfl
  · rfl
  · rfl
  · rfl

/-- **`b` rotates onto the x-axis:** composing the two plane rotations sends `b` to `|b|*e₁ =
    vec m 0 0` (`m = |b|`). The elementary, versor-free natural-basis alignment. -/
theorem rotate_b_to_e1 (b1 b2 b3 k m : ℝ) (hk : k ≠ 0) (hm : m ≠ 0)
    (hk2 : k ^ 2 = b1 ^ 2 + b2 ^ 2) (hm2 : m ^ 2 = b1 ^ 2 + b2 ^ 2 + b3 ^ 2) :
    rotXZ (k / m) (-b3 / m) (rotXY (b1 / k) (-b2 / k) (vec b1 b2 b3)) = vec m 0 0 := by
  rw [rotXY_aligns_xy b1 b2 b3 k hk hk2,
      rotXZ_aligns_xz k b3 m hm (by rw [hm2, hk2])]

/-- **`b` rotates onto the x-axis, entirely in `magnitude` terms** — the instantiated form of
    `rotate_b_to_e1` with `k = |b's xy-part| = magnitude (vec b₁ b₂ 0)` and `m = |b| =
    magnitude (vec b₁ b₂ b₃)`. Both `(cos, sin)` and the target `|b|*e₁` read as actual magnitudes
    (no raw `√(…)` or coordinate sums): `b's xy-part` swings onto the x-axis, then the residual `b₃`
    is rotated in. The square hypotheses `k² = b₁²+b₂²` and `m² = b₁²+b₂²+b₃²` are just the two
    `magnitude² = magnitudeSquared` facts (`Real.sq_sqrt` + `magnitudeSquared_vec`). -/
theorem rotate_b_to_e1_magnitude (b1 b2 b3 : ℝ)
    (hk : magnitude (vec b1 b2 0) ≠ 0) (hb : magnitude (vec b1 b2 b3) ≠ 0) :
    rotXZ (magnitude (vec b1 b2 0) / magnitude (vec b1 b2 b3))
          (-b3 / magnitude (vec b1 b2 b3))
      (rotXY (b1 / magnitude (vec b1 b2 0)) (-b2 / magnitude (vec b1 b2 0))
        (vec b1 b2 b3))
      = smul (magnitude (vec b1 b2 b3)) (vec 1 0 0) := by
  have hk2 : magnitude (vec b1 b2 0) ^ 2 = b1 ^ 2 + b2 ^ 2 := by
    rw [magnitude, Real.sq_sqrt (by rw [magnitudeSquared_vec]; positivity), magnitudeSquared_vec]; ring
  have hm2 : magnitude (vec b1 b2 b3) ^ 2 = b1 ^ 2 + b2 ^ 2 + b3 ^ 2 := by
    rw [magnitude, Real.sq_sqrt (by rw [magnitudeSquared_vec]; positivity), magnitudeSquared_vec]
  rw [rotate_b_to_e1 b1 b2 b3 _ _ hk hb hk2 hm2]
  simp only [vec, smul]; ext <;> ring

/-! ### The natural-basis projection equals the Hestenes projection

    Python `naturalbasis.project_nb a b` (`_project_via_natural_basis`): align `b` to the
    x-axis with `rotXY (b₁/k) (−b₂/k)` then `rotXZ (k/m) (−b₃/m)` (`k = |b's xy-part|`, `m = |b|`),
    apply the same to `a`, **keep the aligned `a`'s x-component** (projection onto the x-axis is the
    elementary "read off a coordinate" step — no product, `project_onto_x_axis`), and rotate back (negate
    each sine, reverse the order). In the aligned frame that x-component IS the Hestenes projection onto
    `|b|*e₁`; the two rotations preserve the dot and are projection-equivariant, and each is undone by
    its negated-sine twin — so the whole procedure IS `project b a`. This is the single theorem `CLAUDE.md`
    and the Python docstring promise. On the `e₃` axis (`k = 0`) the first rotation is from zero to zero,
    the identity (`xyCos`/`xySin`), so the theorem needs only `b ≠ 0`, as in Python. -/

/-- A plane rotation is undone by the one with the opposite sine (`s' = −s`), when `c² + s² = 1`. -/
theorem rotXY_inv (c s s' : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (h : s' + s = 0) (v : G3) :
    rotXY c s' (rotXY c s v) = v := by
  ext
  · rfl
  · show c * (c * v.c1 - s * v.c2) - s' * (s * v.c1 + c * v.c2) = v.c1
    linear_combination v.c1 * hcs - (s * v.c1 + c * v.c2) * h
  · show s' * (c * v.c1 - s * v.c2) + c * (s * v.c1 + c * v.c2) = v.c2
    linear_combination v.c2 * hcs + (c * v.c1 - s * v.c2) * h
  · rfl
  · rfl
  · rfl
  · rfl
  · rfl

theorem rotXZ_inv (c s s' : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (h : s' + s = 0) (v : G3) :
    rotXZ c s' (rotXZ c s v) = v := by
  ext
  · rfl
  · show c * (c * v.c1 - s * v.c3) - s' * (s * v.c1 + c * v.c3) = v.c1
    linear_combination v.c1 * hcs - (s * v.c1 + c * v.c3) * h
  · rfl
  · show s' * (c * v.c1 - s * v.c3) + c * (s * v.c1 + c * v.c3) = v.c3
    linear_combination v.c3 * hcs + (c * v.c1 - s * v.c3) * h
  · rfl
  · rfl
  · rfl
  · rfl

/-- `k = |b's xy-part| = magnitude (vec b₁ b₂ 0)` — the first natural-basis magnitude. -/
noncomputable def xyMagnitude (b : G3) : ℝ := magnitude (vec b.c1 b.c2 0)

/-- The cosine of the first (xy) alignment, `b₁/k`. When `b` lies along `e₃` its xy shadow is zero
    (`k = 0`) and the rotation from zero to zero is the identity, cosine `1` (Python
    `_rotation_from_to`). -/
noncomputable def xyCos (b : G3) : ℝ := if xyMagnitude b = 0 then 1 else b.c1 / xyMagnitude b

/-- The sine of the first (xy) alignment, `−b₂/k`; `0` (the identity) when the xy shadow is zero. -/
noncomputable def xySin (b : G3) : ℝ := if xyMagnitude b = 0 then 0 else -b.c2 / xyMagnitude b

/-- **Align to the x-axis** (Python `align`): `rotXY (b₁/k) (−b₂/k)` then `rotXZ (k/m) (−b₃/m)`,
    with the `(cos, sin)` read off `b`'s own coordinates, applied to any `v`. -/
noncomputable def alignNB (b v : G3) : G3 :=
  rotXZ (xyMagnitude b / magnitude b) (-b.c3 / magnitude b) (rotXY (xyCos b) (xySin b) v)

/-- **Rotate back** (Python `rotate_back`): negate each sine, apply in the reverse order. -/
noncomputable def unalignNB (b v : G3) : G3 :=
  rotXY (xyCos b) (-xySin b) (rotXZ (xyMagnitude b / magnitude b) (b.c3 / magnitude b) v)

/-- **Projection onto the x-axis is "keep the x-component":** `project (m*e₁) v = (v₁, 0, 0)` for a
    vector `v` and `m ≠ 0` — the elementary step done along `e₁`, where no product is
    needed to project. -/
theorem project_onto_x_axis (m : ℝ) (hm : m ≠ 0) {v : G3} (hv : IsVector v) : project (vec m 0 0) v = vec v.c1 0 0 := by
  rw [project_vec_eq (isVector_vec m 0 0) hv, dot_s_vec hv (isVector_vec m 0 0), dot_s_vec (isVector_vec m 0 0) (isVector_vec m 0 0)]
  simp only [scalarProduct, mul_table, smul, vec]
  ext <;> field_simp <;> ring

/-- **Natural-basis projection** (Python `naturalbasis.project_nb a b`): align, keep the
    aligned `a`'s x-component (the elementary projection onto the x-axis), rotate back. -/
noncomputable def projectNB (a b : G3) : G3 := unalignNB b (vec (alignNB b a).c1 0 0)

/-- **Natural-basis rejection** (Python `naturalbasis.reject_nb a b = a − project_nb a b`). -/
noncomputable def rejectNB (a b : G3) : G3 := sub a (projectNB a b)

/-- `k² = b₁² + b₂²`. -/
theorem xyMagnitude_sq (b : G3) : xyMagnitude b ^ 2 = b.c1 ^ 2 + b.c2 ^ 2 := by
  rw [xyMagnitude, magnitude, Real.sq_sqrt (by rw [magnitudeSquared_vec]; positivity), magnitudeSquared_vec]; ring

/-- `m² = |b|² = b₁² + b₂² + b₃²` for a vector `b`. -/
theorem magnitude_sq_of_isVector {b : G3} (hbv : IsVector b) :
    magnitude b ^ 2 = b.c1 ^ 2 + b.c2 ^ 2 + b.c3 ^ 2 := by
  have hnb : magnitudeSquared b = b.c1 ^ 2 + b.c2 ^ 2 + b.c3 ^ 2 := by
    conv_lhs => rw [eq_vec_of_isVector hbv]
    exact magnitudeSquared_vec b.c1 b.c2 b.c3
  rw [magnitude, Real.sq_sqrt (by rw [hnb]; positivity), hnb]

/-- The xy `(cos, sin)` read off `b` is a unit pair (the identity's `(1, 0)` when the shadow is zero). -/
theorem cs_xy_unit (b : G3) : xyCos b ^ 2 + xySin b ^ 2 = 1 := by
  by_cases hk : xyMagnitude b = 0
  · simp [xyCos, xySin, hk]
  · simp only [xyCos, xySin, hk, ↓reduceIte]
    rw [div_pow, div_pow, neg_sq, ← add_div, ← xyMagnitude_sq]
    exact div_self (pow_ne_zero 2 hk)

/-- **Step 1 for any vector `b`:** the xy alignment sends `b` to `(k, 0, b₃)`. Off the `e₃` axis this is
    `rotXY_aligns_xy`; on it the shadow `(b₁, b₂)` is zero and the rotation is the identity. -/
theorem rotXY_aligns_xy_NB {b : G3} (hbv : IsVector b) :
    rotXY (xyCos b) (xySin b) b = vec (xyMagnitude b) 0 b.c3 := by
  have hb' : rotXY (xyCos b) (xySin b) b = rotXY (xyCos b) (xySin b) (vec b.c1 b.c2 b.c3) := by
    rw [← eq_vec_of_isVector hbv]
  rw [hb']
  by_cases hk : xyMagnitude b = 0
  · have hsq : b.c1 ^ 2 + b.c2 ^ 2 = 0 := by rw [← xyMagnitude_sq, hk]; ring
    have h1 : b.c1 = 0 := pow_eq_zero_iff (two_ne_zero) |>.mp
      (by linarith [sq_nonneg b.c1, sq_nonneg b.c2])
    have h2 : b.c2 = 0 := pow_eq_zero_iff (two_ne_zero) |>.mp
      (by linarith [sq_nonneg b.c1, sq_nonneg b.c2])
    simp only [xyCos, xySin, rotXY_apply, vec, h1, h2, hk, ↓reduceIte]
    ext <;> simp
  · simp only [xyCos, xySin, hk, ↓reduceIte]
    exact rotXY_aligns_xy b.c1 b.c2 b.c3 _ hk (xyMagnitude_sq b)

/-- The xz `(cos, sin)` read off `b` is a unit pair. -/
theorem cs_xz_unit {b : G3} (hbv : IsVector b) (hb : magnitude b ≠ 0) :
    (xyMagnitude b / magnitude b) ^ 2 + (-b.c3 / magnitude b) ^ 2 = 1 := by
  rw [div_pow, div_pow, neg_sq, ← add_div, xyMagnitude_sq, ← magnitude_sq_of_isVector hbv]
  exact div_self (pow_ne_zero 2 hb)

/-- Rotating back undoes the alignment. -/
theorem unalignNB_alignNB {b : G3} (hbv : IsVector b) (hb : magnitude b ≠ 0) (v : G3) :
    unalignNB b (alignNB b v) = v := by
  simp only [unalignNB, alignNB]
  rw [rotXZ_inv _ _ _ (cs_xz_unit hbv hb) (by ring), rotXY_inv _ _ _ (cs_xy_unit b) (by ring)]

/-- **The alignment sends `b` itself to `|b|*e₁`** — `rotate_b_to_e1` read through `alignNB`. -/
theorem alignNB_self {b : G3} (hbv : IsVector b) (hb : magnitude b ≠ 0) :
    alignNB b b = vec (magnitude b) 0 0 := by
  rw [alignNB, rotXY_aligns_xy_NB hbv,
    rotXZ_aligns_xz _ _ _ hb (by rw [magnitude_sq_of_isVector hbv, xyMagnitude_sq])]

-- twin: GacalcProofs.G3.projectNB_eq_project
/-- **`project_nb = project`:** the natural-basis projection of `a` onto `b` is the Hestenes
    projection `project b a`, for a vector `a` and any nonzero vector `b` (`|b| ≠ 0`), the `e₃` axis
    included. In the aligned frame "keep the x-component" is `project (|b|*e₁)`
    (`project_onto_x_axis` + `alignNB_self`); then equivariance of `project` under both plane rotations,
    and undo them. -/
theorem projectNB_eq_project {b : G3} (hbv : IsVector b) (hb : magnitude b ≠ 0) {a : G3} (hav : IsVector a) :
    projectNB a b = project b a := by
  have hx : vec (alignNB b a).c1 0 0 = project (alignNB b b) (alignNB b a) := by
    rw [alignNB_self hbv hb,
      project_onto_x_axis (magnitude b) hb (show IsVector (alignNB b a) from isVector_rotXZ (isVector_rotXY hav _ _) _ _)]
  rw [projectNB, hx]
  simp only [alignNB, unalignNB]
  rw [project_rotXZ_equivariant _ _ (cs_xz_unit hbv hb) (isVector_rotXY hbv _ _) (isVector_rotXY hav _ _),
      project_rotXY_equivariant _ _ (cs_xy_unit b) hbv hav,
      rotXZ_inv _ _ _ (cs_xz_unit hbv hb) (by ring), rotXY_inv _ _ _ (cs_xy_unit b) (by ring)]

/-- **`reject_nb = reject`:** the natural-basis rejection is the vector rejection
    `a − project b a` (`vecReject`), hence the Hestenes `reject b a` for vectors (`reject_vec_eq`). -/
theorem rejectNB_eq_vecReject {b : G3} (hbv : IsVector b) (hb : magnitude b ≠ 0) {a : G3} (hav : IsVector a) :
    rejectNB a b = vecReject b a := by
  simp only [rejectNB, vecReject, projectNB_eq_project hbv hb hav]

-- twin: GacalcProofs.G3.rejectNB_eq_reject
theorem rejectNB_eq_reject {a b : G3} (hav : IsVector a) (hbv : IsVector b)
    (hb : magnitude b ≠ 0) (hbn : magnitudeSquared b ≠ 0) : rejectNB a b = reject b a := by
  rw [rejectNB_eq_vecReject hbv hb hav, vecReject, reject_vec_eq hbv hav hbn]

/-! ### The rejection as the book defines it: rotate, keep what is off the x-axis, rotate back -/

/-- **The book's rejection:** align `b` onto the x-axis, keep everything of `a`'s image except its
    x-component (for a vector, its `(y, z)` part), and rotate back. `rejectNB` is the Python form
    `a − project_nb a b`; `rejectNB_eq_rotate_keep_rest` proves the two are the same. -/
noncomputable def rejectNBByRotation (a b : G3) : G3 :=
  unalignNB b (sub (alignNB b a) (vec (alignNB b a).c1 0 0))

/-- Rotating back distributes over subtraction (both elementary rotations are linear). -/
theorem unalignNB_sub (b u w : G3) :
    unalignNB b (sub u w) = sub (unalignNB b u) (unalignNB b w) := by
  simp only [unalignNB, rotXZ_apply, rotXY_apply, sub]; ext <;> ring

/-- **The two definitions of the rejection agree:** `a − project_nb a b` (Python's `reject_nb`) is the
    book's rotate / keep the rest / rotate back, because rotating back undoes the alignment of `a` and
    distributes over the subtraction. For any nonzero vector `b` and any `a`. -/
theorem rejectNB_eq_rotate_keep_rest {b : G3} (hbv : IsVector b) (hb : magnitude b ≠ 0) (a : G3) :
    rejectNB a b = rejectNBByRotation a b := by
  rw [rejectNBByRotation, unalignNB_sub, unalignNB_alignNB hbv hb]
  rfl

/-- **For a vector, what is kept is its `(y, z)` part:** the aligned image of a vector has no scalar,
    bivector or pseudoscalar part, so subtracting its x-component leaves `(0, y, z)`, the rejection's
    coordinates after the alignment. -/
theorem rejectNBByRotation_eq_keep_yz {a : G3} (ha : IsVector a) (b : G3) :
    rejectNBByRotation a b = unalignNB b (vec 0 (alignNB b a).c2 (alignNB b a).c3) := by
  obtain ⟨has, ha12, ha13, ha23, ha123⟩ := ha
  have h : sub (alignNB b a) (vec (alignNB b a).c1 0 0)
      = vec 0 (alignNB b a).c2 (alignNB b a).c3 := by
    simp only [alignNB, rotXZ_apply, rotXY_apply, sub, vec, has, ha12, ha13, ha23, ha123]
    ext <;> ring
  rw [rejectNBByRotation, h]

end GacalcProofs.G3
