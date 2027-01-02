# Abstract algebra in the Lean proofs: what is used, and where

**As of:** 2027-01-02, commit `c6303c9b`. The counts come from a text search of
`proofs/GacalcProofs/` (`tasks/adhoc/book-abstract-algebra-tutorial/discover.sh`, in git
history once its task is archived); the places named below were read.

**In one paragraph.** The proofs use four structures: an abelian group (addition), a
ring (addition and a product), a vector space over the real numbers (which Mathlib calls
a module), and the three together, an algebra over the real numbers. They name them only
on `Gn`. `G1`, `G2` and `G3` prove the same laws one at a time, as theorems with the
laws' usual names, and name no structure. A group under multiplication is used and never
named. Ideals, quotients, normal subgroups and Galois theory do not appear.

## Each notion

The verdict is a proposal: **teach** on the tutorial's first page, teach on its
**second** page, beside the proofs, **mention** in a sentence, or leave it **out**.

| Notion | Where the proofs use it | An example from this algebra | Verdict |
| -- | -- | -- | -- |
| The laws one at a time: associative, commutative, distributive, identity, opposite | `add_comm`, `add_assoc`, `add_zero`, `add_neg_cancel`, `mul_assoc`, `one_mul`, `mul_one`, `mul_add`, `add_mul` in `G1.lean`, `G2.lean`, `G3.lean` | `(A * B) * C = A * (B * C)`, but `e_1 * e_2 = -e_2 * e_1` | teach |
| Abelian group | the instance `AddCommGroup (Gn n)` in `Gn.lean`; the tactic `abel` (24 uses in 6 files) | the multivectors under `+` | teach |
| Ring, not commutative | the instance `Ring (Gn n)` in `Gn.lean`; the tactic `noncomm_ring` (4 in 3) | the multivectors of the plane | teach |
| Commutative ring, and field | the real numbers, under the tactics `ring` (626 in 40 files), `linear_combination` (77 in 18) and `field_simp` (146 in 25) | the coordinates of a multivector; the multivectors of one dimension commute (`G1.mul_comm`) | teach |
| A product of nonzero elements can be 0 | stated in no proof file; it is why an inverse needs a hypothesis | `(1 + e_1) * (1 - e_1) = 0` | teach |
| Vector space (Mathlib: `Module ℝ`) | the instance `Module ℝ (Gn n)` in `Gn.lean`; the tactic `module` (36 in 10); `smul_mul`, `smul_smul`, `one_smul` in `G1` to `G3` | a number times a multivector | second |
| Algebra over the real numbers | the instance `Algebra ℝ (Gn n)` in `Gn.lean` | numbers pull out of a product: `(k * A) * B = k * (A * B)` | second |
| Span, subspace | `Submodule.span` in `GnWedgeList.lean` (the height of one vector over others) | the plane of two vectors | second |
| Basis, dimension | `Module.Basis` and `finrank` in `GnMathlibBridge.lean` | 2ⁿ blades | second |
| Linear map | `vecLinear` in `GnMathlibBridge.lean` | coordinates to the vector they name | second |
| Homomorphism of algebras, one to one and onto | `ofClifford`, `ofClifford_bijective` in `GnMathlibBridge.lean` | Mathlib's Clifford algebra is this one | second |
| Group under multiplication | never named. `G3.inverse_mul` (the inverse of a product) and `G3.sandwich_comp` (two sandwiches are one) in `Sandwich.lean` | the nonzero even versors, and the rotations they make | second |
| Quadratic form | `Q` in `GnMathlibBridge.lean` | `x₁² + … + xₙ²` | mention |
| Ideal, quotient, normal subgroup, permutation group | nowhere |  | out |

## Facts worth keeping straight

- **`ring` works on coordinates, not on multivectors.** It proves equalities in a
  commutative ring, and the product of multivectors is not commutative. In `G1`, `G2`
  and `G3` a proof first splits an equality of multivectors into one of real numbers for
  each blade (`ext`), and `ring` closes those. On `Gn`, `noncomm_ring`, `abel` and
  `module` work on the multivectors themselves, because `Gn` is declared to be a ring
  and a module.
- **`abel` in `G1` to `G3` is about real numbers too:** after the product is written out
  in coordinates, each side is a sum of the same terms in another order.
- **A module is a vector space here.** Mathlib says module for any ring of numbers; over
  a field, such as the real numbers, the two words mean the same.

## Open textbooks

| Book | License | What it covers of the above |
| -- | -- | -- |
| Judson, *Abstract Algebra: Theory and Applications* ([site](https://judsonbooks.org/abstract-algebra-theory-and-applications/), [source](https://github.com/twjudson/aata)) | GNU Free Documentation License | groups, rings, fields, vector spaces, subspaces, homomorphisms. Modules only in a Sage exercise, and no algebra over a field |
| Ernst, *An Inquiry-Based Approach to Abstract Algebra* ([source](https://github.com/dcernst/IBL-AbstractAlgebra)) | Creative Commons Attribution-ShareAlike 4.0 | a first semester, by problems; only its license and description were read |
| Goodman, *Algebra: Abstract and Concrete* ([site](https://homepage.divms.uiowa.edu/~goodman/algebrabook.dir/algebrabook.html)) | free for personal use, all rights reserved: **not open** | covers modules, by its description |

**Judson is the one to cite.** It covers every notion of the first page, each section
has its own web address, and github.com/billsix/impo builds it. Its outline is
`tasks/sources/judson-aata.toml`. "An algebra over the real numbers" is in none of the
open books looked at, so the second page has to define it in a sentence: a ring that is
also a vector space, in which numbers pull out of products.
