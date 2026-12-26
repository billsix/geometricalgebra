# A graded value combined with a higher-dimension operand drops blades

**Status:** proposed — needs go-ahead

**Priority:** 2

**Difficulty:** 4

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.1 F1

## BLUF

`(1 * g2.Vector.e_1) * Gn(e_3)` returns the zero `g2.G`, and `+` loses the `e_3` term: a
wrong answer with no error. The generated fallback for graded types coerces the other
operand to the dimension's full class, which discards blades it cannot hold. Done means
the mixed operations either give the right `Gn` value or raise, in both operand orders,
with tests.

## Context

- Reproduced in the project's container on 2026-12-26:
  - `(1 * g2.Vector.e_1) * Gn(e_3)` → zero `g2.G`; the reversed order → `Gn` holding
    `-e_13` (right);
  - `(1 * g2.Vector.e_1) + Gn(e_3)` → `g2.G(coeff_e_1=1)`; `g2.G.e_1 + Gn(e_3)` is
    right;
  - `g2.Scalar.from_real(2) * (1 * g3.Vector.e_3)` → zero.
- Cause: `tools/gen_specialized.py`, the `case _` arm of `dispatch_method`, with the
  coercion helper above it (find them with `git grep -n "def dispatch_method"`). The arm
  calls `G.from_blade_dict`, and `G.from_blade_dict({(3,): 9})` returns zero without
  raising. The full class's own fallback goes through `Gn`.
- The generated modules `src/gacalc/g1.py` … are never edited by hand: change the
  generator and regenerate (`CLAUDE.md`, the output → source mapping;
  `tasks/reference/code-generator-architecture.md`).
- `tests/test_generator.py` does not cover `dispatch_method`.
- A second, smaller hole on the same path: `g2.Scalar.from_blade_dict({(2, 1): 5})`
  returns `Scalar(0)` where `Vector` raises (the review's §5.3).

## Plan

1. Write the failing tests first: each graded type of g2 and g3 against a `Gn` value and
   against a graded value of the other dimension, for `+`, `-`, `*`, `^` and the dot, in
   both orders, compared with the same computation done wholly in `Gn`.
2. Change the fallback as question 1 decides; make `from_blade_dict` raise on a key the
   class cannot hold, in every generated class.
3. Regenerate; `make check-generated`.
4. `CHANGELOG.md` `[Unreleased]`: a Fixed entry (a result type changes for these mixes).

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.
`make test-all-dims` once, since the generator changed.

## Open questions

1. Should the mixed operation widen to `Gn`, as the full class `G` does (the agent's
   recommendation), or raise a `TypeError`?
