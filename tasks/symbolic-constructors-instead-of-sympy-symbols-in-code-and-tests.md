# Docstrings, tests and tools: build symbolic vectors with `G.symbolic_<type>(prefix)`

**Done:** 2026-12-07 (overnight batch, branch `overnight-2026-12-07`); created
2026-12-04 by William Emerison Six <billsix@gmail.com>, go-ahead 2026-12-06

**Related:**
`tasks/archive/2026/11/29/symbolic-constructor-to-replace-repeated-symbol-setup-in-notebooks.md`
(the constructors),
`tasks/archive/2026/11/30/symbolic-constructors-sweep-the-teaching-notebooks.md` (the
notebook sweep, whose rule this task reused)

## What was asked

Docstring examples, tests and some code declared coordinate symbols with
`sympy.symbols(...)` and assembled a vector by hand where the generated constructor
`G.symbolic_vector(prefix="a")` (and its siblings per graded type) does it in one call.
Move every place that declares symbols only to build a multivector; keep the symbols
that are genuine scalars.

## The rule

The notebook sweep's: a hand-built value moves to the constructor when none of its
coordinate symbols appears on another line of code. A symbol that also appears in the
expected value (`== (a_1 + b_1) * e_1 + …`, a printed `a_1*b_2 - a_2*b_1`) or in a
second construction keeps the long form. `Gn` has no generated constructors, so every
`Gn` value stays. A symbol with an assumption the constructor does not give (`positive`)
stays, since the constructor's symbols are only `real` and the assumption can decide a
simplification.

## What was done

- **`src/gacalc/measure.py`:** the symbolic examples of `content`, `area`, `signed_area`
  (𝒢₂) and `signed_volume` (𝒢₃) build `a`, `b`, `c` with `G.symbolic_vector`. The
  constructor's symbols are real, so the unsigned area now prints as
  `Abs(a_1*b_2 - a_2*b_1)` instead of `sqrt((a_1*b_2 - a_2*b_1)**2)`. The `content`
  docstring's paragraph that held an orphaned `= 2 that` line was rewrapped.
- **`tools/gen_specialized.py`:** the generated `projected_onto`, `rejected_away_from`
  and (𝒢₂) `reflected_across` examples build `a` and `b` with `G.symbolic_vector`; `k`
  stays a plain symbol.
- **Tests:** `test_exp.py`, `test_frame_class.py` (the graded frames' symbolic inputs),
  `test_numeric_magnitude.py` (two), `test_odd.py` (the vector, and the versor through
  `G.symbolic_versor`), `test_signed_sine.py` (the Lagrange-identity test),
  `test_standardposition.py` (two), `test_vectorcalc.py` (the triple-product test).
  `test_line_to_line_generated.py` lost its own `symbolic_vector(module, n, prefix)`
  helper for `module.G.symbolic_vector(prefix=...)`, and with it the `n` column of its
  cases (the ids now come from the module name).
- **Kept, by the rule:** the rest of `src` (`base.py`'s four, `nbdisplay.py`'s seven,
  `transforms.py`'s five, `functions.py`, `gn.py`, `vectorcalc.py`: genuine scalars,
  `Gn` values, or symbols in the expected value); in `tests`, every `Gn` value
  (`test_dot_wedge_projection_split.py`, `test_frame.py`, `test_line_and_plane.py`,
  `test_line_to_line_projection.py`, `test_line_to_line_rejection.py`, the
  `test_measure.py` `Gn` test), the symbols reused in an expected value
  (`test_measure.py`'s module-level vectors, `test_graded.py`, `test_plane_rotation.py`,
  `test_signed_sine.py`'s first test, `test_vectorcalc.py`'s closed-form test), the
  `positive` symbols of `test_rotor_from_vectors.py` and `test_graded.py`, and the
  scalars of `test_conformance.py`, `test_matrix_template.py`,
  `test_symbolic_equality.py` and `test_versor_extraction.py`; in the generator, the
  examples whose symbols appear in the expected value (𝒢₁ `projected_onto`,
  `rotate_90_degrees`, `rotate`).
- **Notebooks, rechecked:** no change. The rule, applied again to every notebook after
  `1ca928d4` renamed their symbols, found only the notebooks the sweep excluded on
  purpose, two scalar pairs (`p`, `q`), `displayvectorcalc.py` (its vectors are built
  from `i, j, k`, the names it teaches) and `relative-graph-paper.py` (its first vector
  mirrors the long formula written in the Markdown cell above it).
- **`base.py` and `frame.py`** were not edited. The maintainer asked that they be left
  alone during this batch, because of two Emacs autosave files (`#base.py#`,
  `#frame.py#`); none of their symbol declarations needed to change anyway.

## Verification

In the container (`make shell-exec`), 2026-12-07: the touched test files and the
`measure.py`, `g1.py`-`g3.py` and generator doctests, slow cases included, all passed
(605) once the two `Abs(...)` outputs were updated; the everyday suite (`-m "not slow"`)
1449 passed, 3 skipped; `make format` clean; `tools/check_annotations.py` reports
nothing in a touched file but the generator's 12 existing ENUM/ALIAS rows.
