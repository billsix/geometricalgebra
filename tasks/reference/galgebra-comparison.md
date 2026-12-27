# galgebra and gacalc: what each has

**Reference document**, updated in place. galgebra (github.com/pygae/galgebra) is the
mature symbolic geometric-algebra library for Python, built on sympy. This table says
which of its capabilities gacalc has, read from gacalc's source on 2026-12-26 and from
galgebra 0.6.0's on 2026-07-20. It is a map for deciding what to build, not a list of
work: an item becomes work only as a task under `tasks/`.

The 400-line research this table was cut from (a module-by-module reading of galgebra
0.6.0 and a survey of other libraries) is in this file's git history, dated 2026-07-20.

| Capability | galgebra | gacalc |
| -- | -- | -- |
| Symbolic and numeric coefficients in one code path | symbolic (sympy) | both; `Real = int \| float \| sympy.Expr` |
| Metric signature | any metric tensor, so spacetime, conformal and projective algebras | Euclidean only, `e_i * e_i = 1`; `CLAUDE.md`, known issue 1 |
| Geometric, wedge and inner products | yes | yes: `*`, `^`, `inner_product`, `dot` |
| Left and right contraction | yes | yes: `<`, `>` (`tasks/reference/contraction-and-dot-definitions.md`) |
| Commutator, anticommutator | yes: `>>`, `<<` | no |
| Reverse | yes | yes |
| Grade involution, Clifford conjugate | no | no (Lean only, in `proofs/GacalcProofs/GeneralInverse.lean`) |
| Even and odd parts, grade projection | yes | yes: `even_part`, `odd_part`, `r_vector_part` |
| Inverse | when `A * A` or `A * reverse(A)` is a scalar | blades and versors; the general 𝒢₂/𝒢₃ form is proved in Lean and undecided for Python (`tasks/general-inverse-in-python-decision.md`) |
| Division | yes | yes: `A / B` |
| Exponential | yes | yes, of a scalar or a blade that squares negative: `exp` |
| Logarithm | no general one | no |
| Dual | yes, several conventions | yes: `dual`, one convention |
| Reciprocal frames | yes | yes: `frame.reciprocal_frame`, `Frame` (`tasks/reference/frames-qr-and-reciprocal-frames.md`) |
| A plane or rotor built from two vectors | no | yes: `versor_from_vectors`, `rotor_from_vectors`, `i(a, b)` |
| Rotations and other maps as composable, invertible functions | no | yes: `gacalc.transforms`, `gacalc.functions` |
| General linear maps and outermorphisms (determinant, adjoint) | yes: `lt.py` | no; `to_matrix` writes a function as a matrix |
| Geometric calculus (the gradient, directional derivatives) | yes: `dop.py` | no |
| Curvilinear coordinates and submanifolds | yes: `Sm` | no |
| Meet, join, incidence | no | no; needs a projective or conformal model, so a metric signature first |
| LaTeX output | yes, with its own printer | yes: `_repr_latex_`, `show_equal`, `show_mult` |
| Code-generated classes per dimension | no | yes: `g1` to `g5`, typed by grade |
| Machine-checked proofs of its identities | no | yes: `proofs/` (Lean 4, Mathlib) |

Two rows decide the most. A metric signature is the architectural one: without it there
is no spacetime, projective or conformal algebra, and no meet or join. Outermorphisms
are the largest addition that stays Euclidean.
