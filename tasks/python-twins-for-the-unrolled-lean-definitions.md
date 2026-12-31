# Python twins for the Lean theorems about the unrolled definitions

**Status:** approved (William Emerison Six <billsix@gmail.com>, 2026-12-31), not
started; done on the Lean branch, after the Lean tasks

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-31

## BLUF

The Lean now defines `wedge`, `inner` and `reverse` in `G1`, `G2` and `G3` as Hestenes'
formula with the grades filled in, and proves each equal to its coordinates. None of
those theorems has its symbolic-Python twin, the second of the three forms `CLAUDE.md`
asks of every result. Write one test per theorem in `tests/test_lean_twins.py`, each
computing the same identity with symbolic coefficients and carrying the same `twin:`
comment as the Lean. Done when every theorem in the table has a twin test that passes in
`make test`, and `git grep 'twin: GacalcProofs.G2.inner_table'` finds both sides.

## Context

- **The rule:** `CLAUDE.md`, "Every piece of math comes in three forms", and
  `tasks/reference/lean-python-notebook-workflow.md` (the `twin:` convention; "verify,
  don't derive").
- **The model:** `tests/test_lean_twins.py`. Each test has
  `# twin: <qualified Lean name>` above it, and the Lean theorem has the same comment
  above it.
- **Why they are missing:** the Lean work of 2026-12-31
  (`tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`, and the
  inner-product task archived the same day) changed no Python, and its record lists the
  twins as not done.
- **The third form, the page,** is another task:
  `tasks/book-pages-for-chains-from-gn-to-coordinates.md` and
  `tasks/book-geometric-product-by-grades-then-distribution.md`. A twin test here is the
  check a page's notebook will repeat with `show_equal`; do not write notebooks in this
  task.
- **Python operations:** `r_vector_part(r)`, `^`, `inner_product` (and its spelling
  `dot`), `scalar_product`, `reverse` (`src/gacalc/base.py`). A symbolic element comes
  from a constructor (`Gn.symbolic_multivector`, the generated modules'
  `symbolic_vector`; check which the generated `G` has before writing a hand-built one,
  which `make format` rejects).

## The theorems (read 2026-12-31; check the names in the Lean files before writing)

| Lean theorem, in each of `G1`, `G2`, `G3` | What the twin test computes |
| -- | -- |
| `wedge_table` | the sum over `r`, `s` of `(A_r * B_s).r_vector_part(r + s)` equals `A ^ B` |
| `inner_table` | the sum over `r`, `s ≥ 1` of `(A_r * B_s).r_vector_part(abs(r - s))` equals `A.inner_product(B)` |
| `inner_vec` | for two vectors, `a.dot(b)` is the scalar `a.scalar_product(b)` |
| `reverse_table` | the signed sum of the grade parts equals `A.reverse()` |
| `inner_vb_eq_inner` (`G3` only, `Projection3D.lean`) | for a vector and a bivector, the vector part of `a * B` equals `a.inner_product(B)` |

`A_r` is `A.r_vector_part(r)`, with `A` and `B` general symbolic elements.

**Later theorems join the table as they are written** (each task says where): the sum of
the grade parts and the expanded product
(`tasks/archive/2026/12/31/lean-chain-shared-links.md`), and `mul_table` and the
distributive laws (`tasks/archive/2026/12/31/lean-mul-as-the-sum-over-basis-blades.md`).
Whoever finishes one of those tasks adds its rows here, or its twins directly.

## Milestones

1. **`G2`:** the four twin tests, parametrized or one each, with the `twin:` comment on
   both sides. Check: `make test`; each `git grep 'twin: GacalcProofs.G2.<name>'` finds
   one Lean line and one test.
2. **`G3` and `G1`:** the same, with `inner_vb_eq_inner`. Mark a case `slow` if it takes
   over 10 s in the container (`CLAUDE.md`, "Dev workflow").
3. **Documents:** the coverage table in `tasks/reference/lean-ga-proof-architecture.md`
   if it lists twins; `tasks/reference/lean-python-notebook-workflow.md` if the
   convention gained anything.
4. **One voice,** then the archive move.
