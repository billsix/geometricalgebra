# Lean: the links from `dot` to `scalarProduct`, and the missing `isVector_` theorems

**Done:** 2027-01-01, on branch
`lean-dot-or-scalar-product-and-proj-as-the-general-formula` (go-ahead: William Emerison
Six <billsix@gmail.com>, 2027-01-01)

**Source:**
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`;
`tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a statement
about two vectors"

## What was done

A statement about two vectors is written with `dot`, and its proof reaches the number
through a link and needs both operands to be vectors. This task added what those proofs
call. No existing statement changed.

**The three links,** in `G1.lean`, `G2.lean` and `G3.lean`, below `inner_vec`:

| Theorem | Statement, for two vectors |
| -- | -- |
| `dot_vec` | `dot a b = scalar (scalarProduct a b)` (`smul (scalarProduct a b) one` in `G1`, which has no `scalar` constructor) |
| `dot_s_vec` | `(dot a b).s = scalarProduct a b` |
| `dot_eq_zero_iff` | `dot a b = zero ↔ scalarProduct a b = 0` |

**The `isVector_` theorems** of the six vector-valued operations that had none, each
beside its operation:

| Theorem | Where | Hypotheses |
| -- | -- | -- |
| `isVector_reject` | `NaturalBasis2D.lean`, `Projection3D.lean` (beside `reject_vec_eq`, which it uses) | both vectors, `normSq a ≠ 0` |
| `isVector_proj_plane` | `Projection3D.lean` | three vectors |
| `isVector_comb` | `ReciprocalFrame3D.lean` | three vectors |
| `isVector_segmentMidpoint` | `GeometryObjects2D.lean` | two vectors |
| `isVector_rotateFromToProj` | `Bootstrap2D.lean` | `b` a vector; `a` and `v` may be anything |
| `isVector_rotorSandwich` | `Rotor.lean`, in `G2` and `G3` | `R` a rotor, `v` a vector |

`G2` also gained `sandwich_evenVersor_vec_isVector`, which `G3` had.

**The inline derivations.** Five proofs that derived "the rejection is a vector" inline
(`normSq_eq_proj_add_reject` and `normSq_reflectVec` in both algebras,
`area_eq_base_mul_height` in `G3`) call `isVector_reject`. Two stay inline in
`ReciprocalFrame3D.lean`: each goes through the coordinate form of the rejection
(`reject_line_vec`), which the proof uses on its next line. The rejection of a vector
from a plane (`reject (wedge f t) v`, derived once in `ProjectionRotation3D.lean`) has
no theorem: `isVector_reject` is for a vector rejected from a vector.

The classifier of the restatement task counts the nine new link theorems as links, so
its total went from 168 to 177.

## Milestones

The check of each was `make shell-exec CMD="bash proofs/check.sh"`: `[lean] OK`, exit 0
(1689 declarations pass the axioms gate).

1. **The three links** in `G1`, `G2` and `G3`.
2. **The `isVector_` theorems.**
3. **The inline derivations use them.** Milestones 1 to 3 are one commit, `5e8d900e`:
   each was a few lines, and the library was built after each.
4. **Documents:** the section named above says the links exist and that every
   vector-valued operation has its theorem; the table
   `tasks/reference/lean-scalar-product-statements.md` was regenerated. Check: the
   format gate and `python tools/check_lean_arch_doc_names.py`, both exit 0. Commit:
   `4c7f9b4b`.
5. **One voice:** this document as a done-record. Commit: VOICE_COMMIT.
