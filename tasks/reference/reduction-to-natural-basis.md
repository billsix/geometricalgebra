# Reduction to the natural basis (frame reduction) — a construction theme

*Durable knowledge. States what the theme IS and why it's sound; the work that
introduced it is recorded in `tasks/archive/2026/10/04/reduce-to-natural-basis.md`
(archived 2026-10-04).*

## What it is

**Reduction to the natural basis** (synonym: *frame reduction*) computes or justifies a
hard operation by three steps:

1. **Rotate** the figure into a convenient ("standard") frame — typically so one vector
   lands on a coordinate axis (`e₁`) or in a coordinate plane (`e₁₂`).
2. **Do the easy version** there, using only operations already trusted in that frame (a
   2D projection, a known 90° rotation, reading off a coordinate).
3. **Rotate the result back** by the inverse rotation.

It is the geometric-algebra form of the classic "put one side on an axis, WLOG" move a
student meets for angles and conics. The primary/canonical definitions in gacalc stay
the Hestenes-derived ones (`project = (A·B)B⁻¹`, etc.); the natural-basis versions are
**deliberate duplicates** that build understanding and cross-check the canonical
formula.

## The rotations are ELEMENTARY plane rotations — NOT versors (this is the whole point)

The rotate-to-natural-basis step uses **elementary coordinate-plane rotations** — the
high-school 2D rotation `(x, y) ↦ (x * cos(θ) − y * sin(θ), x * sin(θ) + y * cos(θ))`
applied to one coordinate plane at a time, leaving the perpendicular component alone
("break the vector into its components, rotate the plane, add the axis component back").
It does **not** use versors or the geometric-product sandwich `R * x * R⁻¹`.

This matters: a versor **is** a geometric product, so rotating with a versor and then
"bootstrapping" the geometric product from projection/rejection would be **circular**.
An elementary plane rotation is trusted from precalculus, independently of the GA
product, so the bootstrap is genuinely non-circular. (An earlier draft used versors
because that machinery already existed in the Lean tree; the maintainer corrected it —
2026-09-30.)

## Naming and the prime convention

The theme is "reduction to the natural basis." The derived-operation variants carry an
**`NB` / `_nb` suffix** in both languages — Lean `projectNB` / `rejectNB` (with
`alignNB` / `unalignNB`), Python `project_nb` / `reject_nb` — the stand-in for a prime
(`'` is not a legal Python identifier character, and primed Lean names read badly inside
`simp only` lists). The intent is the prime of the matrix-math proof
`multivariate-math/proofs/crossproduct.tex`, which primes the successively transformed
vectors (`a'`, `a''`, `b''`, …): "the same object, reached by the derived route." The
elementary plane rotations themselves are `rotXY` / `rotXZ` / `rotYZ`. (The theme was
informally called "bootstrapping" during design; that term was dropped. The naming note
originally said Lean would use primes; the suffix was chosen when the Lean definitions
were written, 2026-10-04.)

## Base case, then general case (William Emerison Six <billsix@gmail.com>, 2026-11-16)

Reduction to the natural basis has the shape of a recursion. The **base case** is the
operation on an argument where it is trivial to state. The **general case** rotates the
problem into that position, applies the base case, and rotates back. Without the base
case the general operation cannot be defined, so the book states the base case first,
with its own formula.

| Operation | Base case (stated directly) | General case (built on it) |
| -- | -- | -- |
| 2D rotation | `R_{π/2}(x) = (−x₂, x₁)` (`g2` `rotate_90_degrees`; Lean `rot90`); later version `R_{π/2}(x) = x * e₁₂` (Lean `rot90_eq_mul_e12`) | `R_θ(x) = cos(θ) * x + sin(θ) * R_{π/2}(x)` (`g2` `Vector.rotate`) |
| 2D projection | `proj_{e₁}(x) = x₁ * e₁` | `proj_a = (R_a^{e₁})⁻¹ ∘ proj_{e₁} ∘ R_a^{e₁}` (Lean `projectNB`) |
| 2D rejection | `rej_{e₁}(x) = x₂ * e₂` | `rej_a = (R_a^{e₁})⁻¹ ∘ rej_{e₁} ∘ R_a^{e₁}` (Lean `rejectNB`) |
| 3D projection / rejection | onto the `e₁` axis | rotate `a` onto `e₁` with `rotXY` / `rotXZ`, apply the base case, rotate back |
| general rotation | the elementary plane rotations `rotXY` / `rotXZ` / `rotYZ` | `transforms.projection_rotation`, defined from project / reject |

What follows from the shape:

- **Same name, different argument.** In the book, the base case is the operation's own
  name applied to the special argument (`R_{π/2}(x)`, `proj_{e₁}(x)`), never a new
  letter such as `P` or `Q`. The rule is in `tasks/reference/book-outline.md`
  ("Pedagogical principles").
- **The base case is stated, not derived from the general case.** Its formula stands on
  its own ("keep the first coordinate" is `x₁ * e₁`), so the general case can cite it
  without circularity. Once both exist, checking that the general case reduces to the
  base case at the special argument is a consistency check, not the base case's
  justification. That check is Lean's `project_onto_x_axis` (`NaturalBasis2D.lean`,
  `NaturalBasis.lean`).
- **Each case is a labeled equation**, and the general case cites the base case with
  `` :eq:`label`  ``, as every use of a named operation cites its version.
- **Code names are not book names.** Python and Lean need distinct identifiers for the
  base case, the general case and each method (`rotate_90_degrees` and `rotate`; `proj`
  and `projectNB`, the `NB` suffix of "Naming and the prime convention" above). In the
  book these are one operation under one name, told apart by argument and equation
  label.

## The archetype (the pattern to imitate)

`multivariate-math/proofs/crossproduct.tex` (hand-written LaTeX, not code) derives the
cross product exactly this way: rotate `a` onto the `e₁` axis by composing plane
rotations, apply the **same** rotation to `b`, compute with trusted 2D steps in the
aligned frame, compose the **inverse** rotations to bring the result back, and rescale.
The 2D/3D building blocks (`Rotate2D90`, `Rotate3DToXY`, …) are in
`multivariatebasics.tex`.

## Why it is sound (and not circular)

The method is valid because **projection and rejection commute with a plane rotation**
(are rotation-equivariant). This is machine-checked in
`proofs/GacalcProofs/NaturalBasis.lean`:

- `project_rotXY_equivariant` / `project_rotXZ_equivariant`:
  `proj (R a) (R b) = R (proj a b)` for vectors `a`, `b` and a plane rotation `R`
  (`rotXY`/`rotXZ`, when `cos²(θ) + sin²(θ) = 1`, proved via `rotXY_preserves_dot`).
- `vecReject_rotXY_equivariant`: the same for the vector rejection `b − proj_a b`.

Equivariance is exactly the statement "doing it in the rotated frame and rotating back =
doing it in place," so you may **WLOG** rotate `b` to a coordinate axis, compute, and
rotate back. The explicit alignment `rotate_b_to_e1` composes `rotXY` (zeroing `b_y`)
then `rotXZ` (zeroing `b_z`) to send `b` to `|b| * e₁` — onto the natural basis — with
the `(cos, sin)` read off `b`'s coordinates. In that frame projecting onto `|b| * e₁` is
"keep the x-component" (`project_onto_x_axis`), no product needed — which is what makes
the derived route genuinely elementary, not a rotated copy of the Hestenes formula.

**Each plane rotation is the book's 2-D rotation on a copied coordinate pair.**
`rotXY`/`rotXZ`/`rotYZ` copy their plane's two coordinates into a 𝒢₂ vector, rotate it
there with `rotPlane`, and write the pair back, the third coordinate untouched (as
modelviewprojection's `rotate_x`/`rotate_y`/`rotate_z` once built 3-D rotation from its
2-D `rotate`). The 2-D rotation is the blend of `book/docs/proof-rotate.rst`'s
`eq-rotate-formula`, `cos * v + sin * v.rotate_90_degrees()` (Lean
`rotPlane_vec_eq_blend`, with the coordinate quarter turn `rot90`); Python's public
`naturalbasis.rotation_from_to(from_vector, to_vector)` reads `cos` and `sin` off the
two vectors as in `book/docs/proof-rotate-from-a-to-b.rst`, so no angle is computed, and
returns an `InvertibleFunction` whose inverse is the rotation back (the book's
$R\_{\\vec{\\mathbf{a}}}^{\\vec{\\mathbf{e}}\_1}$ and its inverse;
`notebooks/proof-projection.py` uses it). The copy-rotate-write-back step is the public
`naturalbasis.in_plane(rotation, first, second, v)`, which `project_nb`/`reject_nb` and
the 3D book notebooks (`proof-cross.py`, `proof-projection-3d.py`) share. The quarter
turn is `g2.Vector.rotate_90_degrees()`, whose body swaps coordinates,
`(x, y) -> (-y, x)`; it is not multiplication by `e₁₂`, which would make the bootstrap
use the geometric product.

**The `e₃` axis.** When `b` lies along `e₃` its xy shadow is the zero vector, and the
first rotation is from zero to zero, the identity (the zero-vector rule every rotation
factory follows: `MultiVectorBase.require_rotation_endpoints`). In Lean, `xyCos`/`xySin`
give `(1, 0)` there. So `project_nb`/`reject_nb` and `projectNB_eq_project` cover every
nonzero `b`; only `b = 0` is an error.

**Non-circular:** the rotations are elementary (precalculus), not the GA product. So one
may then *define* the dot and wedge — and hence the vector geometric product
`ab = a·b + a∧b` — from `project`/`reject`, because `a = a∥ + a⊥` with `a∥` ∥ `b` (⟹
`a∥b = a·b`, scalar) and `a⊥` ⊥ `b` (⟹ `a⊥b = a∧b`, bivector). The canonical Hestenes
formula is proven to agree, so the derived route is trusted for matching it, not
assumed. This yields the grade-1×grade-1 product; the arbitrary-multivector product
needs bilinear extension.

## The full bootstrap arc

Reduction to the natural basis is not a one-off trick — it is the **non-circular
foundation** gacalc's whole rotation/geometry stack builds on, bottom-up:

1. **Three elementary coordinate-plane rotations** — `rotXY`, `rotXZ`, `rotYZ` — are the
   base. Each is the high-school 2-D rotation applied to one coordinate plane (recombine
   two components, leave the third), trusted from precalculus and **independent of the
   geometric product** (not a versor, not the vector→vector "MVP rotate").
2. **From them, via reduction to the natural basis, the GA operations are derived.**
   Rotate the figure into the standard frame, do the elementary version there, and — for
   a *vector* result — rotate it back by the inverse rotations (a *scalar* result is
   rotation-invariant, so it needs no rotate-back). This yields project, reject, the
   geometric product `ab = a·b + a∧b`, and dot/wedge — each proved equal to its
   canonical (Hestenes) form — and the cross product, now assembled: reduce BOTH vectors
   to the `e₁e₂` plane, cross there (a pure `e₃` vector `(0,0,|a|·b₂')`,
   `cross_reduced`), and rotate back equals the canonical `cross a b`
   (`cross_via_reduction` / `cross_via_reduction_of_vectors`, with the equivariance
   engine `cross_reduceToPlane_equivariant` and the round-trip
   `cross_eq_unreduce_cross_reduce`, in `proofs/GacalcProofs/CrossNaturalBasis.lean`;
   book page `proof-cross.rst` + notebook `proof-cross.py`).
3. **Then a GENERAL rotation can be defined from project/reject** — which are themselves
   derived from the three plane rotations in step 1. The Python
   `transforms.projection_rotation` (rotate "from vec1 to vec2") is exactly this: a
   general rotation built from projection, no geometric product presupposed. The arc
   closes: **3 plane rotations → project/reject (+ product/cross/dot/wedge) → general
   rotation**, nothing circular (elementary rotations, not the product or a versor, sit
   underneath).

**One reduce-to-2-D tool, many operations, a uniform 3 rotations.** Bringing *both* 3-D
vectors into the e₁ * e₂ plane takes 3 rotations (one vector onto `e₁`, the other swung
into the plane), after which *every* operation is elementary 2-D. This uniform
3-rotation reduction is the general tool — the maintainer's deliberate choice to run
everything through one mechanism. A given operation may need fewer: **project/reject
minimally need only 2 rotations** (the target vector on an axis — the `rotate_b_to_e1`
form proved below). The 3rd rotation is what makes the frame fully 2-D for operations
that need *both* vectors reduced (e.g. the cross product); it is not a requirement of
project/reject.

### The 2D bootstrap in the book

The book's last part, "Part III — The 2D Bootstrap" (`book/docs/index.rst`), runs the 2D
arc end to end in six short pages, proofs and little prose, each with a sympy notebook
(`notebooks/bootstrap-*.py`) and the Lean theorems cited by name:

| Page | Step | Lean |
| -- | -- | -- |
| `bootstrap-rotation.rst` | the base case first, the quarter turn `R_{π/2}(x) = (−x₂, x₁)` (`eq-bootstrap-quarter-turn`); then rotation from precalculus, `cos(θ) * v + sin(θ) * R_{π/2}(v)` | `NaturalBasis2D` `rot90`, `rotPlane_vec_eq_blend`; `Rotation2D` `rot_vec`/`rot_magnitudeSquared`/`rot_add` |
| `bootstrap-projection.rst` | base cases `proj_{e₁}(x) = x₁ * e₁`, `rej_{e₁}(x) = x₂ * e₂`; then `proj_a(x)`, `rej_a(x)` = rotate `a` to the `e₁` axis, apply the base case, rotate back | `NaturalBasis2D` `project_onto_x_axis`/`reject_onto_x_axis` (base cases), `projectNB_eq_project`/`rejectNB_eq_reject`/`project_rotPlane_equivariant` (stated `a` onto `b`) |
| `bootstrap-rotation-from-projection.rst` | the rotation from `a` to `b` of **every** `v`, one triangle drawn twice: `b` measured against `a` gives `cos(θ)`, `sin(θ)`; the same triangle on `v` is `y = cos(θ) * x + sin(θ) * R_{π/2}(x)`; equals `(R_b^{e₁})⁻¹ ∘ R_a^{e₁}`; only directions matter | `Bootstrap2D` `rotPlane_fromTo_eq_rotateFromToProj`, `rotateFromToProj_eq_unalign_align`/`_preserves_dot`/`_smul_smul`/`_normalize`; `RotateFromTo2D` `bprime_coords`/`rotateFromTo_collapse` |
| `bootstrap-product.rst` | `a * b = \|a\| * (b'₁ + b'₂ * e₁₂)`, with `b'` = `b` measured with `a` rotated onto `e₁` (Step 2); then, as results, `a · b = a * proj_a(b)`, `a ∧ b = a * rej_a(b)`, and the mirrors `b * proj_b(a) = a · b`, `b * rej_b(a) = −(a ∧ b)` | `NaturalBasis2D` `mul_eq_magnitude_smul_alignNB`; `G2` `mul_eq_dot_add_wedge`; `Bootstrap2D` `mul_project_eq_dot`/`mul_reject_eq_wedge`/`mul_eq_mul_project_add_mul_reject`/`mul_project_symm`/`mul_reject_antisymm` |
| `bootstrap-projection-from-product.rst` | second versions `proj_a(x) = (x·a) * a⁻¹`, `rej_a(x) = (x∧a) * a⁻¹`, each shown equal to Step 2's | `Bootstrap2D` `project_eq_dot_mul_inverse` |
| `bootstrap-rotation-from-product.rst` | `v * (â * b̂)` first (equals Step 3's map), then the sandwich `R * v * R⁻¹`, and why they agree | `Bootstrap2D` `rotPlane_fromTo_eq_vec_mul`/`rotateFromToProj_eq_vec_mul`; `ProjectionRotation2D` `projRotation_eq_sandwich` |

Design rules (William Emerison Six <billsix@gmail.com>, 2026-11-15):

- **Placement:** a top-level part at the end of the book. It duplicates material from
  the slower Part I chapters on purpose.

- **Granularity:** one page and one notebook per step.

- **Direction:** everything goes from `a` to `b`.

  - Step 2 projects `x` onto `a` (rotate `a` onto the `e₁` axis).
  - Step 5's projection is `(x·a) * a⁻¹`.
  - Step 2's figures are Part I's `nb2`–`nb5`: with the input named `x` the two parts
    show the same pictures.

- **Step 3** defines the rotation from `a` to `b` for **every** `v`, as one right
  triangle drawn twice:

  - on `a`: `b` measured against `a` gives `cos(θ)`, `sin(θ)` without naming `θ`;
  - on `v`: `y = cos(θ) * x + sin(θ) * R_{π/2}(x)`, with `θ` marked between `x` and `y`.

  `b` has no part in the second triangle. The composition `(R_b^{e₁})⁻¹ ∘ R_a^{e₁}` is
  shown as the same map. Lean's `rotateFromToProj` writes the map through `v`'s
  coordinates with `a` rotated onto `e₁` rebuilt along `b`, and
  `rotPlane_fromTo_eq_rotateFromToProj` ties it to the page.

- **Names (2026-11-16):** projection and rejection are `proj_a(x)` and `rej_a(x)` in
  every version, never `P`. Each version is a labeled equation, and each use cites it:
  Step 2's base cases `eq-bootstrap-projection-base`, definition
  `eq-bootstrap-projection-definition`, formulas `eq-bootstrap-projection` /
  `eq-bootstrap-rejection`; Step 5's `eq-bootstrap-projection-product` /
  `eq-bootstrap-rejection-product`; Step 4's results `eq-bootstrap-dot-wedge-proj-rej` /
  `eq-bootstrap-dot-wedge-mirror`. The quarter turn is `eq-bootstrap-quarter-turn` (Step
  1, the base case) and `eq-bootstrap-quarter-turn-product` (Step 4, `v * e₁₂`, which
  Steps 5 and 6 cite). These rules come from `tasks/reference/book-outline.md`
  ("Pedagogical principles") and "Base case, then general case" above.

- **Rotation through the product:** both forms, the one-sided `v * (â * b̂)` first, then
  the sandwich.

- **Figures:** ePiX (`book/figures/epix/boot_*.py`).

- **Lean:** every page cites its theorems. New ones only where a step had none
  (`proofs/GacalcProofs/Bootstrap2D.lean`).

What was tried and dropped: `tasks/archive/2026/12/10/bare-2d-bootstrap-pages.md`
(closed 2026-12-10; a later iteration reopens it).

## What is proven

The whole arc is machine-checked across six Lean files, all gate-verified (`make lean`
green, `sorry`-free).

**Base — elementary plane rotations, equivariance, and the product**
(`NaturalBasis.lean`):

- The plane rotations `rotXY`/`rotXZ` (procedures on the components), their linearity
  (`rotXY_smul`/`rotXY_sub`/`rotXZ_smul`) and orthogonality
  (`rotXY_preserves_dot`/`rotXZ_preserves_dot`, when `cos²(θ) + sin²(θ) = 1`).
- Equivariance — the justification: `project_rotXY_equivariant`,
  `project_rotXZ_equivariant`, `vecReject_rotXY_equivariant`.
- Explicit alignment: `rotXY_aligns_xy` (`b ↦ (k,0,b₃)`), `rotXZ_aligns_xz`
  (`(k,0,b₃) ↦ (m,0,0)`), `rotate_b_to_e1` (the composite `b ↦ |b| * e₁`, with `k`,`m`
  supplied via their squares) and `rotate_b_to_e1_magnitude` (the same stated with the
  actual magnitudes `k = |b's xy-part|`, `m = |b|`).
- The product from projection/rejection: `mul_project_eq_dot` (`a (proj_a b) = (b·a)·1`)
  and `mul_eq_project_dot_add_reject_wedge` (`a b = (a·b) * 1 + a∧b`) — "project+reject
  build the product," versor-free.
- **The derived route equals the canonical one, as one theorem:** `projectNB a b`
  (`alignNB` — the two rotations with `(cos, sin)` read off `b`, `xyMagnitude` — then
  keep the aligned `a`'s x-component, then `unalignNB`) satisfies `projectNB_eq_project`
  (`= proj b a`, for a vector `a` and any nonzero vector `b`, the `e₃` axis included),
  via `project_onto_x_axis` (`proj (m·e₁) v = (v₁,0,0)`), `alignNB_self`
  (`alignNB b b = |b| * e₁`), the equivariance lemmas, and the inverses
  `rotXY_inv`/`rotXZ_inv` (negated sine undoes a plane rotation).
  `rejectNB = a − projectNB` gives `rejectNB_eq_vecReject` and `rejectNB_eq_reject` (=
  Hestenes `reject b a` for vectors).
- The Python twin (`src/gacalc/naturalbasis.py`, `project_nb`/`reject_nb`) is the
  procedure `projectNB` transcribes — the same 2-D rotations on copied coordinate pairs,
  keep-the-x-component — and is asserted equal to canonical
  `projected_onto`/`rejected_away_from` in `tests/test_naturalbasis.py`.
- Supporting lemmas in their homes: `G3.mul_sub`, `Sandwich.sandwich_sub`.

**2D — the single-rotation base case** (`NaturalBasis2D.lean`): projection onto a vector
is intrinsically planar, so in 𝒢₂ a **single** elementary plane rotation does the whole
alignment (no `rotXZ` second plane — there is no third coordinate to fold down). This is
the version the book presents **first** (`book/docs/proof-projection.rst`), the 𝒢₃ file
above being the 3D step-up. One rotation `rotPlane c s` (procedure on the `(c1, c2)`
components) with `rotPlane_smul`/`rotPlane_sub` (linearity), `rotPlane_preserves_dot`
(orthogonality, `cos²(θ) + sin²(θ) = 1`), `project_rotPlane_equivariant` /
`vecReject_rotPlane_equivariant` (the justification), `rotPlane_aligns` (`b ↦ |b| * e₁`,
`(cos,sin) = (b₁/|b|, −b₂/|b|)` read off `b`), `rotPlane_inv` (negated sine undoes it),
and `project_onto_x_axis` (`proj (m·e₁) v = (v₁,0)`). The derived route equals the
canonical one as one theorem: `projectNB a b` (`alignNB` → keep the aligned `a`'s
x-component → `unalignNB`) satisfies **`projectNB_eq_project`** (`= proj b a`, for a
vector `a` and a nonzero vector `b`), with `rejectNB = a − projectNB` giving
`rejectNB_eq_vecReject` and **`rejectNB_eq_reject`** (= Hestenes `reject b a` for
vectors, via the division-free structural `reject_vec_eq`). The Python
`naturalbasis.project_nb`/`reject_nb` remain 𝒢₃-only; the 2D case is shown directly
against `g2`'s `projected_onto` in the companion notebook (a genuine 𝒢₂ `project_nb` is
deferred with the rest of the 3D/code work).

**2D — rotate from direction `a` to direction `b`** (`RotateFromTo2D.lean`, the book's
`proof-rotate-from-a-to-b.rst`): the same natural-basis idea applied to *rotation* —
align `a` to `e₁` with `rotPlane`, rotate to `b' = R_a^{e₁}(b)` in that frame (cos/sin
read off `b'`), un-align. `rotPlane_comp` (rotPlane composition = angle addition), its
corollary `rotPlane_comm` (plane rotations commute; angle form `Rotation2D.rot_comm`),
and `rotPlane_conj_collapse` (conjugation by a unit `(cos, sin)` leaves the middle
rotation unchanged) give the **collapse**: the 3-step sandwich equals its middle
rotation (`rotateFromTo_collapse`), a single
`rotPlane ((a·b)/(|a| * |b|)) ((a∧b)/(|a| * |b|))` — the cos/sin of the `a→b` angle as
coordinate formulas, no angle named. Applied to `a` it lands on `(|a|/|b|) * b`
(`rotateFromTo_carries`). The dot and the 2D wedge fall out as the two numerators. This
is the natural-basis version; the angle-free geometric-product version (`â b̂` *is* the
rotor) is the later payoff, written up in `book/docs/rotation-from-vectors.rst`
(`tasks/archive/2026/10/19/book-rotation-from-vectors-no-angle.md`).

**The uniform 3-rotation tool** (`CrossNaturalBasis.lean`): `rotYZ` (the third plane
rotation, e₂ * e₃ about `e₁`) + its toolkit (`rotYZ_apply`/`rotYZ_vec`/`rotYZ_fixes_e1`/
`rotYZ_aligns_yz`/`rotYZ_inv`, the `rotXY_vec`/`rotXZ_vec` companions, and
`isVector_rotYZ`; `isVector_rotXY` and `isVector_rotXZ` are in `NaturalBasis.lean`);
`reduceToPlane` (`rotYZ ∘ rotXZ ∘ rotXY`) with `reduceToPlane_a_on_e1` (`a ↦ |a| * e₁`)
and `reduceToPlane_b_in_plane` (reduced `b` has `.c3 = 0` — so **both** vectors are in
the e₁ * e₂ plane); equivariance of the cross product under all three rotations
(`cross_rotXY/XZ/YZ_equivariant`, and for the whole reduction
`cross_reduceToPlane_equivariant`); the elementary 2-D evaluation in the reduced frame,
`cross_reduced` (`cross (|a| * e₁) (b₁,b₂,0) = (0,0,|a| * b₂)`); and the way back,
`unreduceToPlane` with `unreduceToPlane_reduceToPlane`, ending in `cross_via_reduction`.
The file proves the reduction for the cross product only: projection and rejection are
reduced in `NaturalBasis.lean` with two rotations (`project_rotXY_equivariant`,
`project_rotXZ_equivariant`, `vecReject_rotXY_equivariant`).

**Step 3 — the general rotation from project/reject** (`ProjectionRotation3D.lean`):
`projRotation f t v = (project_{f∧t} v)·f̂·t̂ + reject_{f∧t} v` (mirrors the Python
`transforms.projection_rotation`) — defined from project/reject + the product (itself
from project/reject), so non-circular; no versor. It carries from→to
(`projRotation_carries_from_to`, `projRotation f t f = (|f|/|t|) * t`) and fixes the ⊥
part (`projRotation_perp`), closing the arc. Its two deep properties:

- **Isometry** (`projRotation_isometry`,
  `magnitudeSquared (projRotation f t v) = magnitudeSquared v`, for nondegenerate `f`,
  `t`). `magnitude² = magnitudeSquared` (`magnitudeSquared_mul_vec`,
  `|Ma|² = |a|² * |M|²`) squares away every `1/√(magnitudeSquared f·magnitudeSquared t)`
  once the two unit scalars are pulled out of the in-plane term as one
  `smul (1/(|f| * |t|))`, and the in-plane×⊥ cross term is killed structurally by
  orthogonality (`inplane_perp_reject`, `project_perp_reject_of_isBivector`), not by
  `ring` — no Lagrange needed. Scaffold: `magnitudeSquared_add` (polarization),
  `magnitudeSquared_add_of_orthogonal` (Pythagoras), `magnitudeSquared_mul_vec`,
  `inplane_perp_reject`, `project_perp_reject_of_isBivector`, `plane_pythagorean`
  (`|project|²+|reject|² = |v|²`, on `project_add_reject`).
- **Route-equivalence** (`projRotation_eq_sandwich`,
  `projRotation f t v = sandwich (versorFromVectors f t) v` — route P = route V, the
  Python docstring's "both agree", for `f`, `t` not antiparallel). The √ never appears:
  the scalar part `|f| * |t| * 1` of `R = t * f + |f| * |t|` is pulled out abstractly
  via `R * R⁻¹ = 1` rather than expanded, so every identity reduces to a √-free rational
  core about the bivector `t∧f`. Three structural lemmas carry it:
  `versor_mul_project_eq` (in-plane `P` anticommutes, `R P = P R̃`),
  `versor_mul_reject_comm` (the ⊥ part commutes, so the sandwich fixes it), and
  `normalize_mul_versor_eq_reverse` (`f̂ t̂ = R̃ * R⁻¹`, from the bisector identities
  `t̂ R = h`, `f̂ h = R̃` in `Rotation3D.lean`).

**2D specialization — the degenerate base case** (`ProjectionRotation2D.lean`): the same
`projRotation` and the identical triple (`projRotation_carries_from_to` /
`projRotation_isometry` / `projRotation_eq_sandwich`) in 𝒢₂. There the `f∧t` plane
**is** the whole space, so `reject_{f∧t} v = 0` (`reject_plane_eq_zero`) and the
rotation collapses to the pure rotor action `v·f̂·t̂` (`projRotation_eq_vec_mul`) — the
3D construction's degenerate base case, side by side with it. The same structural
√-handling applies: the one √-bearing identity stays confined to `key_reverse_sq`
(`|f| * |t| * R̃² = |R|² * (f t)`, closed by `linear_combination` against
`(|f| * |t|)² = |f|² * |t|²`). The 2D theorems take the plane hypothesis
`magnitudeSquared (f∧t) ≠ 0`, as the 3D ones do, and the isometry comes straight from
`magnitudeSquared_mul_three_vec` + unit `f̂`/`t̂`, independent of route-equivalence.

**Cross-product capstone — done** (2026-10-22, `cross_via_reduction` in
`proofs/GacalcProofs/CrossNaturalBasis.lean`, all three forms: Lean + symbolic-Python
notebook + book page). The maintainer's voice pass on the drafted book pages and
notebooks, `proof-cross` included, is the open task
`tasks/proof-projection-book-voice-pass.md`.

## Where it belongs

Lean first (it certifies the equivalence), then the "Geometry 2" book (`book/docs/`, the
reduce-to- coordinates exemplar — proof pages in separate `.rst`, calculations in the
companion notebooks), then optionally duplicate suffixed definitions in the code. See
`tasks/archive/2026/10/04/reduce-to-natural-basis.md` for the decision log and the
harvested per-subsystem ideas list.

## See also

- `tasks/reference/lean-ga-proof-architecture.md` — the sandwich/projection lemmas this
  builds on.
- `tasks/archive/2026/11/19/notebook-dot-wedge-projection-demo.md`,
  `tasks/reference/dot-wedge-projection-rejection.md` — the related "dot = projected
  product, wedge = rejected" result.
- `tasks/archive/2026/10/04/lean-proof-rotation-from-scratch.md` (archived) — the
  **other route to a general rotation**: the versor sandwich `R * v * R⁻¹`. It is
  **product-based** (a versor *is* a geometric product), so it is NOT a bootstrap of the
  product — complementary to, and contrasted with, route P here (general rotation from
  project/reject, which presupposes no product). Both reduce 3-D to 2-D; only the
  coordinate-frame route is non-circular as a foundation.
- `tasks/reference/unit-bivector-and-rotors.md` — rotors as the general rotation (the
  versor / route-V view).
