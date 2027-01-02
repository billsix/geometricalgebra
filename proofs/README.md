# gacalc Lean proofs

Machine-checked proofs of the mathematics behind gacalc's geometric-algebra derivations,
in **Lean 4** on **Mathlib**. These are an independent check of the *math* (a second
oracle alongside the Python test suite) — they do **not** verify the Python
implementation.

- **Build + verify:** `make lean` from the repo root (runs `proofs/check.sh` in the
  container). It runs three steps:

  - `lake build --wfail` (any warning fails the build);
  - a quick `sorry`/`admit` source grep;
  - the axioms gate, `scripts/CheckAxioms.lean`, which fails if any `GacalcProofs.*`
    declaration rests on an axiom other than `propext`, `Classical.choice` and
    `Quot.sound`.

  Needs an image built with `USE_LEAN=1` (the default full image).

- **Toolchain / deps:** pinned in `lean-toolchain` (Lean `v4.34.1`) and
  `lake-manifest.json` (the exact Mathlib revision). `.lake/` is build output + the
  fetched Mathlib — gitignored, never committed.

- **What's here** (44 modules under `GacalcProofs/`, grouped; every file is 𝒢₂+𝒢₃ unless
  noted):

  - *Algebras:* `G1.lean` (𝒢₁ for teaching: `I² = +1`, commutative, every vector pair
    parallel so `u*v = u·v`), `G2.lean`, `G3.lean` — coordinate structs; the product
    `mul` (the sum over every pair of basis blades, its terms the output of
    `tools/derive_lean_algebra.py`); `wedge`, `inner` (with `dot`, the same operation)
    and `reverse`, each Hestenes' formula with the grades written out; below each of the
    four a `_table` theorem that proves its coordinate form; the basis blades as genuine
    elements with their multiplication table, `I² = −1`, `scalarProduct` (the scalar
    part of the product, Python's `scalar_product`), `dual = A*I⁻¹`,
    `magnitudeSquared`/`magnitude`, the **algebra laws stated with each algebra**
    (associativity, two-sided distributivity, identity, scalar laws, ⊥ vectors
    anticommute), the grade predicates `IsVector`/`IsBivector`/`IsTrivector`;
    `Lagrange.lean` (the real-number Lagrange identity 2D/3D); `GradeProjection.lean`
    (`evenPart`/`oddPart` and the laws of the grade part `rVectorPart`, idempotent +
    complete; `rVectorPart` itself is defined in each algebra's file, above `wedge`,
    which is the sum over grades written out); `Contractions.lean` (Taylor's left/right
    contraction, grade 0 included, vs Hestenes — 𝒢₃).
  - *Angles and trig:* `Rotation2D.lean` (2D from sin/cos: the product enacts rotation
    one-sided by the full-angle `fullAngleRotor`, unit-vector product = that rotor of
    the angle; the half-angle `rotor` sandwich `R v R̃`, proven equal to the one-sided
    form and to gacalc's inverse sandwich); `Trig.lean` (`cosine`/`absSin`,
    `cos² + sin² = 1`, both preserved by the sandwich); `TrigEquiv.lean` (angle-form
    equivalences, signed sine in 2D); `StudentTrigForms.lean` (the student-facing
    cosine/sine corollaries of the dot/wedge facts); `RightTriangle.lean` (the defined
    cosine and sine are the right triangle's: `proj_a b` reaches `|b|*cos(θ)`,
    `sin(θ) = |reject_a b|/|b|`, area is base times height and volume base area times
    height, the bisector makes equal angles, and in an orthogonal frame the coordinates
    are projections).
  - *Versors and rotation:* `Versor2D.lean` / `Rotation3D.lean` (angle-free versor from
    two vectors: bisector `h`, `R = b * a + |a| * |b|`, `R * a = |a| * h`);
    `Sandwich.lean` (`inverse`, `sandwich`, `IsEvenVersor` (even, any magnitude) and
    `IsRotor` (unit versor: `R⁻¹ = R̃`, so `sandwich R v = R v R̃`); `R*R̃ = |R|²*1`;
    the reverse-sandwich scalings of dot/magnitudeSquared/wedge for ANY multivector; the
    sandwich is an isometry — dot, length, wedge, hence angles; carries `a` to `b`;
    fixes its own plane bivector and normal; rotations compose by multiplying versors;
    reverse is an anti-automorphism; blade inverses); `Exp.lean` (the closed-form
    bivector exponential is a rotor, `IsRotor`); `RotateFromTo2D.lean` (𝒢₂: the book's
    rotation from the direction of `a` to the direction of `b`, built from cosine and
    sine read off the two vectors, with no angle named); `Bootstrap2D.lean` (𝒢₂: the
    book's Part III through the product — `proj_a b = (b·a)*a⁻¹`, `a*proj_a b = a·b`,
    `a*rej_a b = a∧b`, and the rotation from `a` to `b` as `v*(â*b̂)`); `Rotor.lean`
    (the versor chain re-done with the reverse sandwich:
    `rotorFromVectors = normalize ∘ versorFromVectors` is a rotor, the bridge
    `(R/|R|) v (R/|R|)~ = R v R⁻¹` for every `R`, hence the rotor sandwich =
    `projRotation`, carries `a` to `b`, isometry; Lagrange gives
    `|versorFromVectors a b|² = 2*|a|*|b|*(|a|*|b| + a·b)`; 2D coda: the from-vectors
    rotor of two unit directions IS the half-angle `rotor θ`); `PlaneRotation3D.lean`
    (𝒢₃: the half-angle rotor `planeRotor θ i = cos(θ/2) − sin(θ/2)*i` of a unit
    bivector is a rotor and `R v R̃ = v⊥ + cos θ·v∥ + sin θ·(v ⌋ i)` — the perpendicular
    part fixed, the in-plane part rotated by θ, orientation included; corollaries
    `cosine (R v R̃) v = cos θ` for in-plane `v`, the normal fixed — what
    `plane_rotation`/`bivector_rotation` do).
  - *Projection, rejection, reflection:* `Projection2D.lean` / `Projection3D.lean`
    (Hestenes `project`/`reject`/`project` of a vector onto a vector or (3D) a bivector;
    rejection ⊥; the wedge sees only the rejection; `project + reject = id`;
    `project_plane = project`; Pythagoras for the two parts, 𝒢₂'s in
    `NaturalBasis2D.lean`); `Reflect.lean` (across a vector: `reflect` = projection
    minus rejection `= d*v*d⁻¹`, in 𝒢₂ also rotate, flip, rotate back; in a plane: minus
    the reflection across its normal, and `B*x*B⁻¹ = n*x*n⁻¹`; all isometries).
  - *The natural basis (the non-circular bootstrap):* `NaturalBasis.lean` (elementary
    plane rotations `rotXY`/`rotXZ`, NOT versors; preserve dot; proj/reject equivariant;
    align `b` to `e₁`; the product from projection; `projectNB`/`rejectNB` = Python
    `project_nb`/`reject_nb` — align, keep the x-component, unalign — proven equal to
    `project`/`reject`); `CrossNaturalBasis.lean` (`rotYZ`, `reduceToPlane`, cross
    equivariance, the reduced-frame evaluations); `ProjectionRotation3D.lean` /
    `ProjectionRotation2D.lean` (`projRotation` = Python
    `transforms.projection_rotation`: carries from→to, ⊥ fixed, isometry, and equals the
    versor sandwich); `NaturalBasis2D.lean` (the 2D version, one elementary plane
    rotation `rotPlane`: the quarter turn `rot90` is the product `v*e₁₂`,
    `projectNB`/`rejectNB` equal `project`/`reject`).
  - *Cross, measures, predicates:* `Cross.lean` (`cross = dual (a∧b)`, anticommutative,
    ⊥ both, scalar triple = signed volume — 𝒢₃); `Measures.lean` (area/volume, `|a∧b|²`
    Lagrange form, `|a∧b∧c|² = signedVolume²`); `Predicates2D.lean` /
    `Predicates3D.lean` (dual ⊥; `a·b = 0 ⟺ ab = a∧b`; `a ∧ b = 0 ⟺ b = k*a` for
    `a ≠ 0`, `wedge_eq_zero_iff_parallel`); `GeneralInverse.lean` (the general 𝒢₂/𝒢₃
    inverse through the grade involution and the Clifford conjugate, Hitzer–Sangwine;
    equals the blade/versor inverse on a 𝒢₂ vector).
  - *High-school geometry objects:* `GeometryObjects2D.lean` (the midpoint `(a + b)/2`
    is the segment `a + t*(b − a)` at `t = ½` and cuts it into equal halves; a
    triangle's sides sum to zero; the midsegment is `½*(c − b)`; a quadrilateral is a
    parallelogram iff its diagonals share a midpoint; the surveyor's area formula
    `(b − a) ∧ (c − a) = a∧b + b∧c + c∧a`; the perpendicular bisector is the set of
    points equally far from both ends — the book page
    `book/docs/geometry-from-vectors.rst`).
  - *Volume change:* `VolumeChange2D.lean` (a slide keeps a side vector; a stretch of
    the axes `S_{m₁, m₂}` multiplies a wedge by `m₁ * m₂`, an even stretch by `m * m` —
    the results `notebooks/preview-moving-a-triangle.py` shows with numbers; twins in
    `tests/test_volume_change.py`).
  - *Every dimension:* `Gn.lean` (𝒢ₙ for any `n`: a multivector is its coefficients on
    the sets of indices, the product is by symmetric difference with a sign; a ring,
    `I² = (−1)^(n choose 2)`, reverse, grade parts, and for vectors the dot and wedge
    with `a*b = a·b + a∧b`); `GnAngle.lean` (the angle between two vectors defined by a
    right triangle, then `a·b = |a|*|b|*cos(θ)` and `|a∧b| = |a|*|b|*sin(θ)` as
    theorems, and exactly one such angle exists — the book page
    `book/docs/angle-in-any-dimension.rst`); `GnWedgeList.lean` (the wedge of `k`
    vectors: base times height, and the height always exists);
    `GnOrthogonalProducts.lean` (projection and rejection on a product of orthogonal
    vectors, from swapping two of them; `OrthogonalProducts.lean` is the same for a line
    and a plane in 𝒢₂ and 𝒢₃); `GnG2G3.lean` (at `n = 1, 2, 3` it is `G1`/`G2`/`G3`, and
    `Trig.lean`'s cosine and sine are the triangle angle's); `GnOperations.lean` (the
    inverse, projection, rejection, reflection, sandwich and dual for any `n`);
    `GnMathlibBridge.lean` (the triangle angle is Mathlib's `angle`, and 𝒢ₙ is Mathlib's
    `CliffordAlgebra`).
  - *Bridges to Mathlib:* `MathlibBridge.lean` — the from-scratch objects ARE the
    standard ones: `scalarProduct` is `inner` on `EuclideanSpace` (so `real_inner_comm`
    and Cauchy–Schwarz apply: `abs_dot_le_magnitude_mul`), the wedge is the `2×2`
    determinant / the three minors, the dual of the 3D wedge is `crossProduct`, the
    signed volume is `Matrix.det`, and `rot θ` (and the 2D rotor sandwich) is
    `Orientation.rotation θ` on ℂ (`toC` reads a 𝒢₂ vector's `c1`/`c2`). The basis
    blades are modelled as algebra *elements* (as in Mathlib `CliffordAlgebra` / pygae
    lean-ga), not real fields — see `tasks/reference/lean-for-gacalc.md`. What each
    Python method maps to, and what is NOT covered (general grades, `prefix_blades`, the
    transform factories), is in `tasks/reference/lean-ga-proof-architecture.md` (the
    coverage map). `frame.py` is covered for n = 2 and 3
    (`ReciprocalFrame2D.lean`/`ReciprocalFrame3D.lean`): the reciprocal frame, `Frame`'s
    two inverses, the rejection orthogonalization and its coefficient table, the
    Hestenes closed form, and three-vector independence. The 2026-10-04 corpus review is
    the dated record `tasks/review/2026/10/04/lean-proof-corpus-review.md`.

- **What's open:** whether Python adopts the general multivector inverse
  (`tasks/general-inverse-in-python-decision.md`). The original program
  (`tasks/archive/2026/10/04/investigate-lean-proofs-for-ga.md`) is complete.

Beginner orientation to Lean and how proofs/reuse work:
`tasks/reference/lean-for-gacalc.md`.
