# Dot and wedge are the parallel/perpendicular faces of the geometric product

**Created:** 2026-08-03 (work record:
`tasks/archive/2026/08/03/verify-dot-wedge-as-projection-rejection-products.md`)

**What this is:** a settled, book-ready result with its proof and its computational
verification. This is the **archetype "box/unbox" result** the pedagogy survey names
(see `tasks/reference/openstax-math-pedagogy.md` §10 rec. 3 and §11): prove it once, box
it, then treat `ab = a·b + a∧b` as the settled decomposition and build
projection/reflection/versors on top without reopening it.

## The result (boxed theorem)

For two vectors `a`, `b` with `b ≠ 0`, split `a` relative to `b` into its **projection**
(the part parallel to `b`) and its **rejection** (the part perpendicular to `b`):

```
a_∥ = proj_b(a) = (a·b) b⁻¹        a_⊥ = rej_b(a) = (a∧b) b⁻¹
```

so that `a = a_∥ + a_⊥`. Then the geometric product of each part with `b` isolates one
term of the geometric product:

```
a_∥ b = a·b        (the dot product — a scalar)
a_⊥ b = a∧b        (the wedge product — a bivector)
```

Equivalently: **the dot product is the projection's geometric product with `b`; the
wedge product is the rejection's.** Adding them recovers `ab = a·b + a∧b`.

### The left-multiplied form (the 2D bootstrap's)

The book's Part III states the same fact with the vector projected onto on the **left**,
as `a · b = a * proj_a(b)` and `a ∧ b = a * rej_a(b)`
(`book/docs/bootstrap-product.rst`, `eq-bootstrap-dot-wedge-proj-rej`; Lean
`mul_project_eq_dot` / `mul_reject_eq_wedge` in `proofs/GacalcProofs/Bootstrap2D.lean`).
It is the boxed theorem with the names exchanged: `proj_b(a) * b = a · b` becomes
`proj_a(b) * a = b · a`, and a vector along `a` commutes with `a`. For the wedge the
side matters. `a * rej_a(b) = a ∧ b`, while `rej_a(b) * a = b ∧ a`, because a vector
across `a` anticommutes with `a`. That is also why the mirror `b * rej_b(a)` is
`−(a ∧ b)` (`mul_reject_antisymm`) while the dot's mirror is unchanged
(`mul_project_symm`).

### The same for a plane, and for any number of orthogonal vectors

The theorem is the case of one vector. For a product `B = b₁ b₂ … bₖ` of orthogonal
vectors, none of them zero, and `a = a_∥ + a_⊥` with `a_∥` in their span:

```
a_∥ B = a·B        (down a grade)
a_⊥ B = a∧B        (up a grade)
```

The reason is one fact, that two adjacent orthogonal vectors may be exchanged for a
minus sign. In `bᵢ B` the `bᵢ` of `B` moves to the front and meets its equal, and
`bᵢ bᵢ = |bᵢ|²` is a number, so `k − 1` vectors are left. In `a_⊥ B` nothing meets its
equal, so there are `k + 1`. Multiplying by `B⁻¹` then returns each part. Lean:
`proofs/GacalcProofs/GnOrthogonalProducts.lean` (any `k`) and `OrthogonalProducts.lean`
(a line and a plane, in 𝒢₂ and 𝒢₃).

## Proof (unboxed, skippable)

Two facts about the geometric product of vectors, both from `uv = u·v + u∧v`:

1. **Parallel ⇒ zero wedge.** If `u ∥ b`, the two span no oriented area, so `u∧b = 0`
   and therefore `u b = u·b` (a scalar).
2. **Perpendicular ⇒ zero dot.** If `u ⊥ b`, then `u·b = |u| * |b| * cos(θ) = 0`, so
   `u b = u∧b` (a bivector).

Both `·` and `∧` are bilinear, so they distribute over the split `a = a_∥ + a_⊥`:

- `a_∥` is parallel to `b` (it is the scalar multiple `(a·b)b⁻¹ = (a·b/|b|²) b` of `b`),
  so by fact 1, `a_∥ b = a_∥·b`. Distributing the dot:
  `a·b = (a_∥ + a_⊥)·b = a_∥·b + a_⊥·b`, and `a_⊥·b = 0` because `a_⊥ ⊥ b`. Hence
  `a_∥ b = a_∥·b = a·b`. ∎
- `a_⊥` is perpendicular to `b`, so by fact 2, `a_⊥ b = a_⊥∧b`. Distributing the wedge:
  `a∧b = (a_∥ + a_⊥)∧b = a_∥∧b + a_⊥∧b`, and `a_∥∧b = 0` because `a_∥ ∥ b`. Hence
  `a_⊥ b = a_⊥∧b = a∧b`. ∎

Summing the two identities: `a_∥ b + a_⊥ b = (a_∥ + a_⊥) b = a b`, which matches
`a·b + a∧b`. The split of `a` into parallel/perpendicular parts *is* the split of `ab`
into scalar/bivector parts.

(That `proj_b(a)` and `rej_b(a)` genuinely produce the parallel and perpendicular parts
is the same identity read the other way:
`a = a b b⁻¹ = (a·b + a∧b) b⁻¹ = (a·b)b⁻¹ + (a∧b)b⁻¹`, i.e. `a = a_∥ + a_⊥`, with the
first term a multiple of `b` and the second orthogonal to it.)

## Computational verification

Verified in gacalc (`github.com/billsix/geometricalgebra`) — see
`tests/test_dot_wedge_projection_split.py`, using the library's own `Gn.project` /
`Gn.reject`, geometric product `*`, `dot`, and `wedge`:

- **Symbolic, exact** — over fully general 2D vectors (`a = a₁ * e₁ + a₂ * e₂`,
  `b = b₁ * e₁ + b₂ * e₂`) and 3D vectors, on the eager-simplifying `Gn` reference with
  `==`. All four identities (`a_∥ b = a·b`, `a_⊥ b = a∧b`, `a_∥ + a_⊥ = a`,
  `a_∥ b + a_⊥ b = ab = a·b + a∧b`) hold as symbolic equalities.
- **Numeric, tolerant** — 100 random float vectors per dimension (2D and 3D), seed
  `20260803`, compared with the float-tolerant `isclose` (`rel_tol = abs_tol = 1e-9`).
  All trials pass.

Run: `PYTHONPATH=src python -m pytest tests/test_dot_wedge_projection_split.py -q` (or
`make test`, which regenerates the specialized modules first).

## How the book should use this

Per `tasks/reference/openstax-math-pedagogy.md` §11: box the theorem above, put the
proof in skippable "Proof" text ending in ∎, and from then on invoke `ab = a·b + a∧b`
**by name** — never re-derive the component grind. This is the levels-of-abstraction
lesson delivered by the box/unbox grammar: the dot product is one proven face of the
geometric product, and the reader may use it without looking inside.

**Read in the bootstrap direction, this is the link that builds the product.** This doc
proves the identity product-first (`a∥ b = a·b`, `a⊥ b = a∧b`, assuming the product).
Read the other way, it is exactly the step that lets **project/reject** — themselves
derived from the three elementary plane rotations via reduction to the natural basis —
*construct* the geometric product `ab = a·b + a∧b` non-circularly. See the bootstrap arc
in `tasks/reference/reduction-to-natural-basis.md` (3 plane rotations → project/reject →
product → general rotation).
