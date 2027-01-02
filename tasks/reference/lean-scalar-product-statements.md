# Lean: where a statement says `scalarProduct`, and where `dot`

**As of:** 2027-01-02. The rule, and the links a proof uses to pass between the two, are
in `tasks/reference/lean-ga-proof-architecture.md` ("Dot or scalar product in a
statement about two vectors"). This document records how the statements stand under it.
The investigation that began it, when 177 theorems said `scalarProduct`, with a table of
each: `tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`.

**No theorem of `proofs/GacalcProofs/` compares the scalar product of two vectors with
zero, or makes a multivector of it again, except the theorems that link the two
products:**

| Algebra | Links |
| -- | -- |
| `G1` | `dot_vec`, `dot_eq_zero_iff`, `dot_ne_zero_iff` |
| `G2`, `G3` | `inner_vec`, `dot_vec`, `dot_eq_zero_iff`, `dot_ne_zero_iff`, `scalarProduct_eq_rVectorPart_zero` |
| `Gn` | `inner_vec`, `dot_vec`, `dot_eq_zero_iff` |

Everywhere else the number is `scalarProduct a b` and the multivector is `dot a b`. The
form `(dot a b).s` is left in one theorem of each of `G1`, `G2` and `G3`, `dot_s_vec`,
which says that it is the scalar product.

**Hypotheses.** `cosine_vec` asks only that its first operand is a vector, in `G2`, `G3`
and `Gn`: a vector is its own reverse, and the second operand is not reversed. The
theorems that a rotation preserves the number (`rotPlane_preserves_dot`,
`rotXY_preserves_dot`, `rotXZ_preserves_dot`) ask for no vector at all. The peel's
`_eq_coordinate` theorems ask it of the frame's vectors and not of the multivector they
peel.
