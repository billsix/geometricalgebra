# Lean: the dual, inverse, projection, rejection, reflection and sandwich in `Gn`

**Done:** 2026-12-31, on branch `lean-chains-from-gn-to-coordinates` (approved in
direction by William Emerison Six <billsix@gmail.com>, 2026-12-31)

**Part of:** `tasks/archive/2026/12/31/lean-chains-from-gn-to-coordinates.md`, step 7

**Source:** `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
"Decisions", answer 6

## What was done

Six operations that `G2` and `G3` had and `Gn` did not are defined in
`proofs/GacalcProofs/GnOperations.lean`, each by the formula Python uses:

| Operation | Definition | For vectors, any `n` |
| -- | -- | -- |
| `inverse A` | `Ã / \|A\|²` | `a⁻¹ = a / \|a\|²`; `a*a⁻¹ = 1` |
| `project B A` | `(A·B)*B⁻¹` | `(b·a / \|a\|²)*a` |
| `reject B A` | `(A∧B)*B⁻¹` | what the projection leaves |
| `reflect B A` | projection minus rejection | twice the projection minus the vector |
| `sandwich R A` | `R*A*R⁻¹` | by a vector, the reflection across it |
| `dual A` | `A*I⁻¹` | — |

Each crosses to `G2` and `G3` (the inverse and the dual to `G1` too), and at `n = 2` and
`n = 3` the projection, rejection, reflection and dual have chains to coordinates. At
`n = 3` the dual of the outer product of two vectors comes out as the cross product.

**What is not there:** a coordinate chain for the sandwich by a versor (its result is
the rotation formula, which `Sandwich.lean` and `Rotation3D.lean` reach in their own
way), and a chain for the inverse of a versor.

**The open question** was whether the `G2` and `G3` definitions should be rewritten as
the general formulas. The recommendation was to leave them until some operations were
done, and the agent left all of them; nothing here depends on the answer. It moved, with
what was learned, to
`tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md`.

The proof gate went from 1592 declarations to 1658. No existing definition or statement
changed.

## Milestones

1. The definitions, bridges and chains: `d7e200c3`. The plan had one commit for each
   operation; they built together in one file at the first attempt, so there was one.
2. This record, and the reference documents in one voice.
