# Replace the generated `Scalar` constructor with `G.from_real`

**Done:** 2026-12-07 (branch `match-defaults-and-scalar-real`); created 2026-12-04 by
William Emerison Six <billsix@gmail.com>, decisions of the same day

**Related:** `tasks/reference/pyright-sympy-coefficient-typing.md` (updated),
`tasks/reference/scalar-vs-real-naming.md`; downstream:
github.com/billsix/Programming3DComputerGraphics
`tasks/check-gacalc-g-from-real-returns-scalar.md` (blocked on a gacalc release)

## What was asked

The maintainer prefers `G.from_real(x)` to the generated `Scalar(x)`. Decisions: the
grade-0 type `Scalar` stays and only the way code builds a value changes (1); the full
class keeps its name `G` (2); `G.from_real(s_1) * e_1` must stay typed `Vector`, or the
task stops (3); the generator gives each `G` its own `from_real` returning that module's
`Scalar`, a breaking change flagged in the CHANGELOG (4).

## What was done

- **Generator** (`tools/gen_specialized.py`, `full_from_real_def`): each `G` of g1–g5
  gets `from_real(cls, real: Real) -> Scalar` with a docstring example, its `def` line
  carrying `# ty: ignore[incompatible-method-override]` like the graded types'
  `one() -> Scalar`. The full class's widening of a real `rhs` in `__add__`/`__sub__`
  now builds `G.from_blade_dict({(): rhs})`, keeping the class.
- **Decision 3 checked first:** basedpyright and ty both type `G.from_real(s_1) * e_1`
  as `Vector` and `G.from_real(3)` as `Scalar`.
- **Library sites that must keep a `G`** (`src/gacalc/base.py`): `one()`, the
  real-operand arms of `__mul__`/`__rmul__`, the versor builder's `product + scale`, and
  `_coerce` now call `from_blade_dict({(): x})`. A run-time probe showed `G.one()` would
  otherwise become a `Scalar`; it stays a `G`.
- **Sweep:** `Scalar(x)` and `Scalar.from_real(x)` (bare, `g2.`/`g3.`/`module.`
  qualified) became `G.from_real(x)` in 355 lines of 56 files (`src`, `tests`,
  `tools/gen_specialized.py`'s docstrings, `notebooks`; the book's `.rst` had none), by
  `tasks/adhoc/scalar-to-from-real-in-generated-code/scalar_to_from_real.py`
  (idempotent, second run no change; discovery `discover.sh`, snapshot
  `data/sites-before.txt`; all three removed at archive, in git history). It added `G`
  to each import line of `Scalar` in a file with a bare rewrite, and `ruff check --fix`
  dropped the `Scalar` imports left unused. `Scalar(coeff_scalar=…)`, the keyword
  constructor and the repr, stayed.
- **Docs:** the `CLAUDE.md` coefficient rule, the typing reference doc, the teaching
  mentions in `high-school-geometry-objects.md`, `type-annotation-exemptions.md`,
  `symbolic-equality.md` and `generated-docstrings.md`, and a BREAKING `[Unreleased]`
  CHANGELOG entry.

## Verification

In the container, 2026-12-07: `make format` clean (ruff; ty over `src` with the
generated g1–g3, `tests`, `tools`, `notebooks`, `examples`); `pytest -m "not slow"` 1452
passed, 3 skipped; `basedpyright notebooks/` 0 errors; `make check-regions` OK; the slow
tests run in `make ci-local`'s `test-full` before the merge request.
