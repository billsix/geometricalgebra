import GacalcProofs.G2
import GacalcProofs.Projection2D

/-! # Reduction to the natural basis in 𝒢₂ — a SINGLE elementary plane rotation, no versors

    The 2D case of "reduction to the natural basis" (a.k.a. *frame reduction*): compute the projection
    of one vector onto another by rotating the figure into a convenient frame, doing the easy version
    there, and rotating back — the method in the maintainer's matrix-math proof
    `multivariate-math/proofs/crossproduct.tex`.

    **In 2D the whole picture lives in one plane, so a SINGLE elementary plane rotation does it** —
    there is no third coordinate to fold down, so the two-rotation (`rotXY` then `rotXZ`) composition of
    the 𝒢₃ `NaturalBasis.lean` collapses to one `rotPlane`. This is the version the book presents
    first (`book/docs/proof-projection.rst`); the 𝒢₃ file is the 3D step-up.

    **The rotation here is an ELEMENTARY plane rotation, built as a procedure on the vector's components
    — deliberately NOT a versor / the geometric-product sandwich.** `rotPlane c s` takes the two
    components `(v.c1, v.c2)`, rotates them by `(cos(θ) = c, sin(θ) = s)`, and leaves the scalar/bivector parts
    untouched — the precalculus "rotate the coordinate pair" operation. Using a versor here would be
    **circular**: a versor is itself a geometric product, and the point of the natural basis is to
    *bootstrap* the geometric product from projection/rejection using only operations trusted
    independently of it. The `(cos, sin)` are read straight off `b`'s own coordinates
    (`c = b₁/|b|`, `s = −b₂/|b|`) — no inverse trig, no angle named.

    We prove the plane rotation is linear and **preserves the dot product** (when `c² + s² = 1`), hence
    **projection and rejection are equivariant** under it, so "rotate `b` onto the x-axis, read off the
    x-component, rotate back" IS the Hestenes projection: `projectNB a b = project b a`
    (`projectNB_eq_project`) and `rejectNB a b = reject b a` (`rejectNB_eq_reject`). Pythagoras for the
    two parts (`magnitudeSquared_eq_project_add_reject`) is here too. See
    `tasks/reference/reduction-to-natural-basis.md`. -/
namespace GacalcProofs.G2

/-! ### The elementary plane rotation (a procedure on the components) -/

/-- Rotate the `(e₁, e₂)` components of a 𝒢₂ vector by `(cos(θ) = c, sin(θ) = s)`, leaving the scalar and
    bivector parts untouched: `(x, y) ↦ (c x − s y, s x + c y)`. No matrices, no versors — it just
    recombines the components. (The 2D twin of `GacalcProofs.G3.rotXY`; in 2D there is only one plane,
    so this one rotation is the whole alignment.) -/
noncomputable def rotPlane (c s : ℝ) (v : G2) : G2 :=
  ⟨v.s, c * v.c1 - s * v.c2, s * v.c1 + c * v.c2, v.c12⟩

/-- The **quarter turn** of a vector's components, `(x, y) ↦ (−y, x)`: Python's
    `g2.Vector.rotate_90_degrees()`. It is the base case of rotation (the book's
    `eq-bootstrap-quarter-turn`), stated as a coordinate swap so it needs no product. On a vector it
    equals the product `v*e₁₂` (`rot90_eq_mul_e12`). It keeps only the vector part, so it is meant
    for vectors. -/
noncomputable def rot90 (v : G2) : G2 := vec (-v.c2) v.c1

/-- **The quarter turn is a product:** for a vector `v`, `rot90 v = v*e₁₂` (the book's
    `eq-bootstrap-quarter-turn-product`). Multiplying by the unit bivector `e₁₂` on the right turns a
    vector a quarter turn. -/
theorem rot90_eq_mul_e12 {v : G2} (hv : IsVector v) : rot90 v = mul v e_12 := by
  obtain ⟨hvs, hv12⟩ := hv
  simp only [rot90, vec, mul_table, e_12, hvs, hv12]
  ext <;> simp only <;> ring

/-- **An output along `e₁`, turned a quarter turn, points along `e₂`** (the book's
    `eq-turned-output`, `book/docs/plotting-a-table.rst`). `y` is a genuine scalar, the output's
    number. -/
theorem rot90_smul_e1 (y : ℝ) : rot90 (smul y e_1) = smul y e_2 := by
  simp only [rot90, vec, smul, e_1, e_2]
  ext <;> simp only <;> ring

-- twin: GacalcProofs.G2.plotted_point_eq_rot90
/-- **A table's point, by turning the output** (the book's `eq-plotted-point`): the input `x*e₁`
    plus the quarter turn of its output `y*e₁` is `x*e₁ + y*e₂`, the point `(x, y)` on graph
    paper. -/
theorem plotted_point_eq_rot90 (x y : ℝ) :
    add (smul x e_1) (rot90 (smul y e_1)) = add (smul x e_1) (smul y e_2) := by
  rw [rot90_smul_e1]

/-- **An output along `e₁`, multiplied on the right by `e₁*e₂`, points along `e₂`:** `(y*e₁)*(e₁*e₂) = y*e₂`. The two equal unit
    vectors side by side multiply to `1`. `y` is a genuine scalar, the output's number. -/
theorem smul_e1_mul_e12 (y : ℝ) : mul (smul y e_1) e_12 = smul y e_2 := by
  simp only [mul_table, smul, e_1, e_2, e_12]
  ext <;> simp only <;> ring

-- twin: GacalcProofs.G2.plotted_point_eq
/-- **A table's point, with the turn as a product** (the book's `eq-plotted-point-product`): the
    input `x*e₁` plus its output `y*e₁` multiplied on the right by `e₁*e₂` is `x*e₁ + y*e₂`, the point `(x, y)` on
    graph paper. -/
theorem plotted_point_eq (x y : ℝ) :
    add (smul x e_1) (mul (smul y e_1) e_12) = add (smul x e_1) (smul y e_2) := by
  rw [smul_e1_mul_e12]

/-- **The side matters:** multiplying the output on the left, `(e₁*e₂)*(y*e₁)`, turns it the other way,
    to `(−y)*e₂`, so the plotted graph comes out upside down. -/
theorem e12_mul_smul_e1 (y : ℝ) : mul e_12 (smul y e_1) = smul (-y) e_2 := by
  simp only [mul_table, smul, e_1, e_2, e_12]
  ext <;> simp only <;> ring

/-- **Two quarter turns are a half turn:** for a vector `v`, `(v*(e₁*e₂))*(e₁*e₂) = −v`
    (the book's `(e₁*e₂)*(e₁*e₂) = −1`). -/
theorem mul_e12_twice {v : G2} (hv : IsVector v) : mul (mul v e_12) e_12 = neg v := by
  obtain ⟨hvs, hv12⟩ := hv
  simp only [mul_table, neg, e_12, hvs, hv12]
  ext <;> simp only <;> ring

/-- **`rotPlane` is the book's blend** (`eq-rotate-formula`, `book/docs/proof-rotate.rst`): on a vector,
    the rotation by `(cos(θ) = c, sin(θ) = s)` is `c*v + s*rot90 v`, the vector blended with its quarter
    turn. This is the form Python's `naturalbasis.py` computes. -/
theorem rotPlane_vec_eq_blend (c s x y : ℝ) :
    rotPlane c s (vec x y) = add (smul c (vec x y)) (smul s (rot90 (vec x y))) := by
  simp only [rotPlane, rot90, add, smul, vec]; ext <;> ring

/-- `rotPlane` pulls out scalars (linearity). -/
theorem rotPlane_smul (c s k : ℝ) (v : G2) : rotPlane c s (smul k v) = smul k (rotPlane c s v) := by
  simp only [rotPlane, smul]; ext <;> ring

/-- `rotPlane` distributes over subtraction (linearity). -/
theorem rotPlane_sub (c s : ℝ) (u v : G2) :
    rotPlane c s (sub u v) = sub (rotPlane c s u) (rotPlane c s v) := by
  simp only [rotPlane, sub]; ext <;> ring

/-- The plane rotation of a vector is a vector: it recombines the two vector components and leaves
    the scalar and bivector parts as they were. -/
theorem isVector_rotPlane (c s : ℝ) {v : G2} (hv : IsVector v) : IsVector (rotPlane c s v) := hv

/-- **`rotPlane` preserves the dot product** when `c² + s² = 1` (it is a rotation): the cross terms
    cancel and `(c²+s²)` scales the in-plane part back to itself. -/
theorem rotPlane_preserves_dot (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (u v : G2) :
    scalarProduct (rotPlane c s u) (rotPlane c s v) = scalarProduct u v := by
  simp only [scalarProduct, rotPlane, mul_table]
  linear_combination (u.c1 * v.c1 + u.c2 * v.c2) * hcs

/-! ### Projection and rejection are equivariant under the plane rotation

    For vectors `project a b = (b·a / a·a)*a` (`project_vec_eq`), and the plane rotation is linear and
    preserves the dot, so both the scalar coefficient and the direction `a` transform the same way:
    the projection commutes with the rotation. This is the justification of "rotate onto `e₁`,
    project, rotate back". -/

/-- **Projection is equivariant under the plane rotation:** `project (R a) (R b) = R (project a b)` for
    vectors `a`, `b` and `R = rotPlane c s` with `c² + s² = 1`. -/
theorem project_rotPlane_equivariant (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) {a b : G2} (ha : IsVector a)
    (hb : IsVector b) : project (rotPlane c s a) (rotPlane c s b) = rotPlane c s (project a b) := by
  rw [project_vec_eq (isVector_rotPlane c s ha) (isVector_rotPlane c s hb), project_vec_eq ha hb, rotPlane_smul,
    rotPlane_preserves_dot c s hcs _ _, rotPlane_preserves_dot c s hcs _ _]

/-- The **vector rejection** (perpendicular component) `b − proj_a b`. For a vector `a` with
    `a·a ≠ 0` this equals the Hestenes rejection `(b∧a)a⁻¹` (`reject_vec_eq`). -/
noncomputable def vecReject (a b : G2) : G2 := sub b (project a b)

/-- **Rejection is equivariant under the plane rotation**, for vectors (from
    `project_rotPlane_equivariant` and `rotPlane_sub`). -/
theorem vecReject_rotPlane_equivariant (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) {a b : G2} (ha : IsVector a)
    (hb : IsVector b) : vecReject (rotPlane c s a) (rotPlane c s b) = rotPlane c s (vecReject a b) := by
  simp only [vecReject]
  rw [rotPlane_sub, project_rotPlane_equivariant c s hcs ha hb]

/-! ### The explicit alignment: rotate `b` onto the x-axis with the single plane rotation

    The concrete 2D alignment: `rotPlane (b₁/m) (−b₂/m)` (with `m = |b|`, so the `(cos, sin)` is
    read off `b`'s coordinates) swings `b` onto `|b|*e₁`. One rotation — no second plane. -/

/-- **`b` rotates onto the x-axis:** `rotPlane (b₁/m) (−b₂/m)` sends `(b₁, b₂)` to `(m, 0)`, where
    `m = |b| = √(b₁²+b₂²)` (`m ≠ 0`, `m² = b₁²+b₂²`). The elementary, versor-free alignment. -/
theorem rotPlane_aligns (b1 b2 m : ℝ) (hm : m ≠ 0) (hm2 : m ^ 2 = b1 ^ 2 + b2 ^ 2) :
    rotPlane (b1 / m) (-b2 / m) (vec b1 b2) = vec m 0 := by
  simp only [rotPlane, vec]
  ext
  · rfl
  · field_simp; linear_combination -hm2
  · field_simp; ring
  · rfl

/-- The plane rotation is undone by the one with the opposite sine (`s' = −s`), when `c² + s² = 1`. -/
theorem rotPlane_inv (c s s' : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (h : s' + s = 0) (v : G2) :
    rotPlane c s' (rotPlane c s v) = v := by
  ext
  · rfl
  · show c * (c * v.c1 - s * v.c2) - s' * (s * v.c1 + c * v.c2) = v.c1
    linear_combination v.c1 * hcs - (s * v.c1 + c * v.c2) * h
  · show s' * (c * v.c1 - s * v.c2) + c * (s * v.c1 + c * v.c2) = v.c2
    linear_combination v.c2 * hcs + (c * v.c1 - s * v.c2) * h
  · rfl

/-- **Projection onto the x-axis is "keep the x-component":** `project (m*e₁) v = (v₁, 0)` for a
    vector `v` and `m ≠ 0` — the elementary step done along `e₁`, where no product is
    needed to project. -/
theorem project_onto_x_axis (m : ℝ) (hm : m ≠ 0) {v : G2} (hv : IsVector v) : project (vec m 0) v = vec v.c1 0 := by
  rw [project_vec_eq (isVector_vec m 0) hv]
  simp only [scalarProduct, mul_table, smul, vec]
  ext <;> field_simp <;> ring

/-- **Rejection from the x-axis is "keep the y-component":** `reject (m*e₁) v = (0, v₂)` for a
    vector `v` and `m ≠ 0`. The rejection twin of `project_onto_x_axis`: the base case of rejection, along
    `e₁`. -/
theorem reject_onto_x_axis (m : ℝ) (hm : m ≠ 0) {v : G2} (hv : IsVector v) :
    reject (vec m 0) v = vec 0 v.c2 := by
  obtain ⟨hvs, hv12⟩ := hv
  simp only [reject, inverse, magnitudeSquared, reverse_table, mul_table, wedge_table, smul, vec, hvs, hv12]
  ext <;> simp only <;> field_simp <;> ring

/-! ### The natural-basis projection equals the Hestenes projection

    `project_nb a b`: align `b` to the x-axis with `rotPlane (b₁/m) (−b₂/m)` (`m = |b|`), apply the same
    to `a`, **keep the aligned `a`'s x-component** (projection onto the x-axis is the elementary "read
    off a coordinate" step — no product, `project_onto_x_axis`), and rotate back (negate the sine). In the
    aligned frame that x-component IS the Hestenes projection onto `|b|*e₁`; the rotation preserves the
    dot and is projection-equivariant, and is undone by its negated-sine twin — so the whole procedure
    IS `project b a`. The degenerate `b = 0` case (`|b| = 0`) is excluded by hypothesis. -/

/-- **Align to the x-axis:** `rotPlane (b₁/|b|) (−b₂/|b|)`, the `(cos, sin)` read off `b`'s own
    coordinates, applied to any `v`. -/
noncomputable def alignNB (b v : G2) : G2 :=
  rotPlane (b.c1 / magnitude b) (-b.c2 / magnitude b) v

/-- **Rotate back:** negate the sine. -/
noncomputable def unalignNB (b v : G2) : G2 :=
  rotPlane (b.c1 / magnitude b) (b.c2 / magnitude b) v

/-- **Natural-basis projection** (`project_nb a b`): align, keep the aligned `a`'s x-component (the
    elementary projection onto the x-axis), rotate back. -/
noncomputable def projectNB (a b : G2) : G2 := unalignNB b (vec (alignNB b a).c1 0)

/-- **Natural-basis rejection** (`reject_nb a b = a − project_nb a b`). -/
noncomputable def rejectNB (a b : G2) : G2 := sub a (projectNB a b)

/-- `m² = |b|² = b₁² + b₂²` for a vector `b`. -/
theorem magnitude_sq_of_isVector {b : G2} (hbv : IsVector b) :
    magnitude b ^ 2 = b.c1 ^ 2 + b.c2 ^ 2 := by
  have hnb : magnitudeSquared b = b.c1 ^ 2 + b.c2 ^ 2 := by
    conv_lhs => rw [eq_vec_of_isVector hbv]
    exact magnitudeSquared_vec b.c1 b.c2
  rw [magnitude, Real.sq_sqrt (by rw [hnb]; positivity), hnb]

/-- The `(cos, sin)` read off `b` is a unit pair. -/
theorem cs_unit {b : G2} (hbv : IsVector b) (hb : magnitude b ≠ 0) :
    (b.c1 / magnitude b) ^ 2 + (-b.c2 / magnitude b) ^ 2 = 1 := by
  rw [div_pow, div_pow, neg_sq, ← add_div, ← magnitude_sq_of_isVector hbv]
  exact div_self (pow_ne_zero 2 hb)

/-- Rotating back undoes the alignment. -/
theorem unalignNB_alignNB {b : G2} (hbv : IsVector b) (hb : magnitude b ≠ 0) (v : G2) :
    unalignNB b (alignNB b v) = v := by
  simp only [unalignNB, alignNB]
  rw [rotPlane_inv _ _ _ (cs_unit hbv hb) (by ring)]

/-- **The alignment sends `b` itself to `|b|*e₁`** — `rotPlane_aligns` read through `alignNB`. -/
theorem alignNB_self {b : G2} (hbv : IsVector b) (hb : magnitude b ≠ 0) :
    alignNB b b = vec (magnitude b) 0 := by
  have h := rotPlane_aligns b.c1 b.c2 (magnitude b) hb (magnitude_sq_of_isVector hbv)
  have hb' : rotPlane (b.c1 / magnitude b) (-b.c2 / magnitude b) b
      = rotPlane (b.c1 / magnitude b) (-b.c2 / magnitude b) (vec b.c1 b.c2) := by
    rw [← eq_vec_of_isVector hbv]
  rw [alignNB, hb', h]

-- twin: GacalcProofs.G2.projectNB_eq_project
/-- **`project_nb = project`:** the natural-basis projection of `a` onto `b` is the Hestenes
    projection `project b a`, for a vector `a` and a nonzero vector `b` (`|b| ≠ 0`). In the
    aligned frame "keep the x-component" is `project (|b|*e₁)` (`project_onto_x_axis` + `alignNB_self`); then
    equivariance of `project` under the plane rotation, and undo it. -/
theorem projectNB_eq_project {b : G2} (hbv : IsVector b) (hb : magnitude b ≠ 0) {a : G2} (hav : IsVector a) :
    projectNB a b = project b a := by
  have hx : vec (alignNB b a).c1 0 = project (alignNB b b) (alignNB b a) := by
    rw [alignNB_self hbv hb,
      project_onto_x_axis (magnitude b) hb (show IsVector (alignNB b a) from isVector_rotPlane _ _ hav)]
  rw [projectNB, hx]
  simp only [alignNB, unalignNB]
  rw [project_rotPlane_equivariant _ _ (cs_unit hbv hb) hbv hav,
      rotPlane_inv _ _ _ (cs_unit hbv hb) (by ring)]

/-- **Hestenes rejection onto a vector equals the projection-complement** (coordinates): `(b∧a)a⁻¹ =
    b − proj_a b`, for `a·a ≠ 0`. Structural (Hestenes), division-free: `b∧a = ba − (b·a)·1`, so
    `(b∧a)a⁻¹ = b(a a⁻¹) − (b·a)a⁻¹ = b − proj_a b`. -/
theorem reject_vec_eq_coord (a1 a2 b1 b2 : ℝ) (ha : a1 ^ 2 + a2 ^ 2 ≠ 0) :
    reject (vec a1 a2) (vec b1 b2)
      = sub (vec b1 b2) (project (vec a1 a2) (vec b1 b2)) := by
  have hnorm : magnitudeSquared (vec a1 a2) = a1 ^ 2 + a2 ^ 2 := magnitudeSquared_vec a1 a2
  have hsplit : wedge (vec b1 b2) (vec a1 a2)
      = sub (mul (vec b1 b2) (vec a1 a2)) (scalar (scalarProduct (vec b1 b2) (vec a1 a2))) := by
    rw [mul_eq_dot_add_wedge (isVector_vec b1 b2) (isVector_vec a1 a2), dot_vec (isVector_vec b1 b2) (isVector_vec a1 a2)]
    simp only [sub, add, scalar]; ext <;> ring
  have hinv : mul (vec a1 a2) (inverse (vec a1 a2)) = one := by
    rw [inverse, reverse_vec, mul_smul, hnorm,
        show mul (vec a1 a2) (vec a1 a2) = smul (a1 ^ 2 + a2 ^ 2) one by
          simp only [mul_table, vec, smul, one]; ext <;> ring,
        smul_smul, one_div_mul_cancel ha, one_smul]
  rw [reject, hsplit, sub_mul, mul_assoc, hinv, mul_one, scalar_mul]
  congr 1
  rw [project_of_isVector (isVector_vec b1 b2), inner_vec (isVector_vec b1 b2) (isVector_vec a1 a2), scalar_mul]

/-- **Hestenes rejection onto a vector equals the projection-complement** (object form):
    `reject_a b = b − proj_a b`, for a nonzero vector `a` (`|a|² ≠ 0`) and a vector `b`. -/
theorem reject_vec_eq {a b : G2} (ha_isv : IsVector a) (hb_isv : IsVector b) (ha : magnitudeSquared a ≠ 0) :
    reject a b = sub b (project a b) := by
  have ha' : a.c1 ^ 2 + a.c2 ^ 2 ≠ 0 := by
    have hn : magnitudeSquared a = a.c1 ^ 2 + a.c2 ^ 2 := by
      conv_lhs => rw [eq_vec_of_isVector ha_isv]
      exact magnitudeSquared_vec a.c1 a.c2
    rwa [hn] at ha
  have h := reject_vec_eq_coord a.c1 a.c2 b.c1 b.c2 ha'
  rwa [← eq_vec_of_isVector ha_isv, ← eq_vec_of_isVector hb_isv] at h

/-- The rejection of a vector from a vector is a vector: the vector minus its projection
    (`reject_vec_eq`), for `|a|² ≠ 0`. -/
theorem isVector_reject {a b : G2} (ha : IsVector a) (hb : IsVector b) (han : magnitudeSquared a ≠ 0) :
    IsVector (reject a b) := by
  rw [reject_vec_eq ha hb han]; exact hb.sub (isVector_project ha hb)

/-- **The projection and the rejection meet at a right angle** (𝒢₂): `proj_a b · reject_a b = 0`, for
    vectors with `|a|² ≠ 0`. The projection is a number times `a`, and the rejection is ⊥ `a`. -/
theorem project_perp_reject {a b : G2} (ha : IsVector a) (hb : IsVector b) (han : magnitudeSquared a ≠ 0) :
    dot (project a b) (reject a b) = zero := by
  rw [dot_eq_zero_iff (isVector_project ha hb) (isVector_reject ha hb han)]
  have hdaa : scalarProduct a a ≠ 0 := by rw [dot_self_vec_eq_magnitudeSquared ha]; exact han
  rw [reject_vec_eq ha hb han, scalarProduct_comm]
  nth_rewrite 2 [project_vec_eq ha hb]
  rw [scalarProduct_smul_right, ((dot_eq_zero_iff (hb.sub (isVector_project ha hb)) ha).mp (reject_perp_dot ha hb ((dot_ne_zero_iff ha ha).mpr hdaa))), MulZeroClass.mul_zero]

-- twin: GacalcProofs.G2.magnitudeSquared_eq_project_add_reject
/-- **Pythagoras for the two parts of a vector** (𝒢₂; the book's `eq-pythagoras`):
    `|b|² = |proj_a b|² + |reject_a b|²`, for vectors with `|a|² ≠ 0`. The two parts are the legs of a
    right triangle (`project_perp_reject`) and `b` is their sum. -/
theorem magnitudeSquared_eq_project_add_reject {a b : G2} (ha : IsVector a) (hb : IsVector b)
    (han : magnitudeSquared a ≠ 0) : magnitudeSquared b = magnitudeSquared (project a b) + magnitudeSquared (reject a b) := by
  have hp : IsVector (project a b) := isVector_project ha hb
  have hr : IsVector (reject a b) := isVector_reject ha hb han
  have hsum : add (project a b) (reject a b) = b := by
    rw [reject_vec_eq ha hb han]; ext <;> simp only [add, sub] <;> ring
  rw [← magnitudeSquared_add_of_perp hp hr (project_perp_reject ha hb han), hsum]

/-- **`reject_nb = reject`:** the natural-basis rejection is the vector rejection `a − project b a`
    (`vecReject b a`), hence the Hestenes `reject b a` for vectors. -/
theorem rejectNB_eq_vecReject {b : G2} (hbv : IsVector b) (hb : magnitude b ≠ 0) {a : G2} (hav : IsVector a) :
    rejectNB a b = vecReject b a := by
  simp only [rejectNB, vecReject, projectNB_eq_project hbv hb hav]

theorem rejectNB_eq_reject {a b : G2} (hav : IsVector a) (hbv : IsVector b) (hb : magnitude b ≠ 0)
    (hbn : magnitudeSquared b ≠ 0) : rejectNB a b = reject b a := by
  rw [rejectNB_eq_vecReject hbv hb hav, vecReject, reject_vec_eq hbv hav hbn]

/-! ### The geometric product from projection and rejection -/

/-- **The product of two vectors, read off the natural basis:** rotate `b` onto the x-axis
    (`alignNB`), and let `a` land at `(x, y)`. Then `b*a = |b|*(x + y*e₁₂)`: the plain-number part is
    `|b|` times how far `a` reaches along `b` (its projection coordinate), and the `e₁₂` part is `|b|`
    times how far it reaches across `b` (its rejection coordinate). The book's
    `product-from-projection` page builds the product this way. -/
theorem mul_eq_magnitude_smul_alignNB {a b : G2} (hav : IsVector a) (hbv : IsVector b)
    (hb : magnitude b ≠ 0) :
    mul b a = smul (magnitude b) (add (scalar (alignNB b a).c1) (smul (alignNB b a).c2 e_12)) := by
  obtain ⟨has, ha12⟩ := hav
  obtain ⟨hbs, hb12⟩ := hbv
  ext <;> simp only [mul_table, alignNB, rotPlane, smul, add, scalar, e_12, has, ha12, hbs, hb12]
  · field_simp; ring
  · ring
  · ring
  · field_simp; ring

/-! ### The rejection as the book defines it: rotate, keep y, rotate back -/

/-- **The book's rejection:** align `b` onto the x-axis, keep everything of `a`'s image except its
    x-component (for a vector, its y-coordinate), and rotate back. `rejectNB` is the Python form
    `a − project_nb a b`; `rejectNB_eq_rotate_keep_rest` proves the two are the same. -/
noncomputable def rejectNBByRotation (a b : G2) : G2 :=
  unalignNB b (sub (alignNB b a) (vec (alignNB b a).c1 0))

/-- Rotating back distributes over subtraction (the plane rotation is linear). -/
theorem unalignNB_sub (b u w : G2) :
    unalignNB b (sub u w) = sub (unalignNB b u) (unalignNB b w) := by
  simp only [unalignNB, rotPlane, sub]; ext <;> ring

/-- **The two definitions of the rejection agree:** `a − project_nb a b` is the book's rotate / keep y /
    rotate back, because rotating back undoes the alignment of `a` and distributes over the
    subtraction. For any nonzero vector `b` and any `a`. -/
theorem rejectNB_eq_rotate_keep_rest {b : G2} (hbv : IsVector b) (hb : magnitude b ≠ 0) (a : G2) :
    rejectNB a b = rejectNBByRotation a b := by
  rw [rejectNBByRotation, unalignNB_sub, unalignNB_alignNB hbv hb]
  rfl

/-- **For a vector, what is kept is its y-coordinate:** the aligned image of a vector has no scalar or
    area part, so subtracting its x-component leaves `(0, y)`. -/
theorem rejectNBByRotation_eq_keep_y {a : G2} (ha : IsVector a) (b : G2) :
    rejectNBByRotation a b = unalignNB b (vec 0 (alignNB b a).c2) := by
  obtain ⟨has, ha12⟩ := ha
  have h : sub (alignNB b a) (vec (alignNB b a).c1 0) = vec 0 (alignNB b a).c2 := by
    simp only [alignNB, rotPlane, sub, vec, has, ha12]
    ext <;> ring
  rw [rejectNBByRotation, h]

end GacalcProofs.G2
