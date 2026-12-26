# Generator: medium fixes, and tests for the emitters that have none

**Status:** approved 2026-12-26; not started

**Priority:** 5

**Difficulty:** 6

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.3 F16

## BLUF

`tools/gen_specialized.py` has several medium faults and most of its emitters have no
test, which is how the mixed-dimension bug went unseen. Done means the faults are fixed,
each named emitter has a test, and `make check-generated` passes.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- `Versor.sandwich`'s fallback returns `G`, not the operand's type it is annotated with;
  `Versor.zero().sandwich(v)` raises a bare `ZeroDivisionError`.
- The `__rmul__` fallback computes `self * lhs` for a non-number (dormant; carried from
  the 2026-11-08 review).
- The generator discards ruff's result (`check=False`, output dropped) and only warns
  when ruff is missing.
- Twelve unannotated locals per generated module (`rhs`, `plane`, `d`) come from the
  templates; the shared `check_local_annotations.py` of
  github.com/billsix/runClaudeInContainer lists them.
- Generated docstring examples break project rules (a bare blade as a value, a symbolic
  coefficient not through `from_real`); three nested functions in g2's
  `rotate_90_degrees` have no docstring; `Odd`'s class docstring names the wrong algebra
  in every dimension but one.
- `generate_graded_type` is 1,625 lines; `main()` nests `generate_constants`,
  `generate_quarter_turn` and `inject_method_docstrings`, so no test can import them.
- Untested: `dispatch_method`, `product_overload_stubs`, `eq_method`,
  `class_header_stmts`, `inject_region_markers`, `inject_method_docstrings`,
  `selected_dims`, and nine more.
- `Scalar.from_blade_dict` is in
  `tasks/graded-value-with-higher-dimension-operand-drops-blades.md`; do that task
  first.
- Read first: `tasks/reference/code-generator-architecture.md`,
  `generated-product-typing.md`; never edit `g1.py` … by hand.

## Plan

1. Lift the three nested generators to module level and test them.
2. Tests for the untested emitters, comparing emitted AST with expected source.
3. Fix the fallbacks, the ruff step (fail when ruff fails or is absent), the templates'
   annotations and the docstring examples.
4. Regenerate; `make check-generated`; `make test-all-dims` once.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
