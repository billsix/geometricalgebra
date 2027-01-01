# Lean: projection and rejection, from swapping orthogonal vectors

**Status:** proposed — needs go-ahead (asked for by William Emerison Six
<billsix@gmail.com>, 2027-01-01)

**Priority:** 5

**Difficulty:** 6

**Created:** 2027-01-01

**Depends on:** milestone 4 of
`tasks/archive/2027/01/01/lean-audit-g1-g2-g3-against-gn.md`, which changes the
definition of `project` that this is about (reached: `19da869f`)

## BLUF

Prove in Lean, for `Gn`, `G2` and `G3`, that swapping two adjacent vectors in a product
of orthogonal vectors changes its sign and nothing else. From that one fact prove what
`project` and `reject` do: the part of a vector inside the space of a blade comes back
from `(a·B)*B⁻¹` unchanged, the part perpendicular to it comes back from `(a∧B)*B⁻¹`,
and each formula sends the other part to 0. Done means those theorems as step-by-step
chains in the three algebras, with the Lean gate passing.

## Context

**The argument,** as the maintainer gave it. Let `B = b₁*b₂*…*bₖ` be a product of
orthogonal vectors, none of them zero, so that each pair anticommutes.

1. **Swap.** For orthogonal `u` and `v`, `u*v = −v*u`. So in a product of orthogonal
   vectors any two adjacent ones may be exchanged for a minus sign.
2. **The part inside.** Write it as `a∥ = c₁*b₁ + … + cₖ*bₖ`. In `bᵢ*B`, move the `bᵢ`
   of `B` to the front, one swap at a time; it meets its equal, and `bᵢ*bᵢ = |bᵢ|²` is a
   number. What is left is a product of `k − 1` vectors. So `a∥*B` goes down a grade: it
   is all inner product, `a∥*B = a∥·B` and `a∥∧B = 0`.
3. **The part outside.** `a⊥` is orthogonal to every `bᵢ`, so `a⊥*B` is a product of
   `k + 1` orthogonal vectors. It goes up a grade: `a⊥*B = a⊥∧B` and `a⊥·B = 0`.
4. **Back again.** Multiplying by `B⁻¹` cancels `B`, since the product is associative:
   `(a∥*B)*B⁻¹ = a∥` and `(a⊥*B)*B⁻¹ = a⊥`. With steps 2 and 3,
   `project B a = (a·B)*B⁻¹ = a∥` and `reject B a = (a∧B)*B⁻¹ = a⊥`.

One wording to keep straight in the chains: it is `bᵢ*bᵢ` that becomes a number. The
whole product `a∥*B` is a number only for `k = 1`, the projection on a line; for a plane
it is a vector of the plane.

**What exists already** (names checked on 2027-01-01):

- **The swap of two vectors:** `G2.vec_anticomm_perp` (`G2.lean`) and
  `G3.vec_anticomm_perp` (`G3.lean`), for two vectors with `dot u v = zero`. `Gn` has
  `Gn.mul_add_mul_swap` (`Gn.lean`), `u*v + v*u = 2*(u·v)`, from which it follows; the
  swap itself is only a `have` inside `Gn.perp_mul_wedgeList` (`GnWedgeList.lean`). What
  is missing is the swap inside a longer product.
- **A perpendicular vector passing a whole wedge:** `Gn.perp_mul_wedgeList`, the sign
  for each factor, by induction on the list. It is step 3's engine, and the model for
  step 2.
- **The split `a = a∥ + a⊥`:** `Gn.exists_span_add_perp` (`GnWedgeList.lean`), with `a∥`
  in the span of the list.
- **The formula for a vector:** `project_of_isVector`, `project B a = (a·B)*B⁻¹`, in
  `Gn`, `G2` and `G3`. `project` itself is Hestenes' three cases by grade, so a chain
  here starts with that theorem.
- **Projection plus rejection:** `Gn.project_add_reject` for a vector on a vector,
  `G3.project_add_reject` (`Projection3D.lean`) for a vector and a plane. Both add the
  two formulas up; neither shows what each does to each part.

Read first: `CLAUDE.md`, "What the Lean proofs are for";
`tasks/reference/lean-one-step-proof-chains.md` (the shape of a chain);
`tasks/reference/dot-wedge-projection-rejection.md`.

## Milestones

The check of each is `make shell-exec CMD="bash proofs/check.sh"` (`[lean] OK`, exit 0)
and `python tools/check_one_step_proofs.py` (no fault).

1. **The swap:** `Gn.vec_anticomm_perp`, and the swap of two adjacent orthogonal vectors
   inside a product, `x*u*v*y = −(x*v*u*y)`, in `Gn`, `G2` and `G3`.
2. **A line, in `G2` and `G3`:** `project` and `reject` on one vector, for the part
   along it and the part perpendicular to it.
3. **A plane `B = b₁*b₂`, in `G2` and `G3`.** In 𝒢₂ every vector is in the plane, so
   `reject` gives 0; in 𝒢₃ both parts are there.
4. **Any number of orthogonal vectors, in `Gn`:** the two parts by induction on the
   list, then `project` and `reject`, with the results of milestones 2 and 3 as its
   cases.
5. **One voice:** this document as a done-record, and the reference documents read
   through.

## Open questions

1. `B` is given as a product of orthogonal vectors, as in the argument above. Should a
   plane given as `a∧b`, with `a` and `b` not orthogonal, be covered as well, by first
   replacing `b` with its rejection from `a` (which leaves `a∧b` unchanged,
   `G3.wedge_reject`)? The recommendation is yes, as one more theorem after milestone 3:
   it is how the library's callers write a plane.
2. Should a book page carry this argument? The recommendation is yes, as a task of its
   own once the chains exist.
