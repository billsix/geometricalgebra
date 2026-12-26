# Float predicates compare against zero with an absolute tolerance

**Status:** proposed — needs go-ahead

**Priority:** 3

**Difficulty:** 3

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.1 F3

## BLUF

With float input, `(1e-3 * g2.e_1).is_orthogonal_to(1e-3 * g2.e_1)` is `True`, and a
frame of two vectors of length 0.003 is rejected as dependent. Three predicates test a
product against 0 with `atol=1e-5`, which ignores the operands' size. Done means the
tests are relative to the operands' lengths, in one helper, with tests at small and
large scales.

## Context

- Reproduced in the container on 2026-12-26:
  - `(1e-3 * g2.e_1).is_orthogonal_to(1e-3 * g2.e_1)` → `True`;
  - `(1e-3 * g2.e_1).is_parallel_to(1e-3 * g2.e_2)` → `True`;
  - `frame.is_frame([0.003 * g3.e_1, 0.003 * g3.e_2])` → `False`, and `Frame` of the two
    raises "dependent".
- The code: `is_orthogonal_to` and `is_parallel_to` in `src/gacalc/base.py`, and
  `are_linearly_independent` in `src/gacalc/frame.py` (`git grep -n "atol" src/gacalc`).
  Exact (sympy) input is right and must stay exact.
- How gacalc treats floats against symbols: `tasks/reference/numeric-symbolic-mode.md`
  and `tasks/reference/symbolic-equality.md`.

## Plan

1. Failing tests first: each predicate at scales 1e-6, 1 and 1e6, true and false cases.
2. One helper: "is this product negligible beside the product of the operands'
   magnitudes", with a relative tolerance; a zero operand is handled explicitly.
3. Use it in the three places. State the rule in each docstring.
4. `CHANGELOG.md`: Fixed (a predicate's answer changes for small or large floats).

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Open questions

1. What should the predicates answer for a zero vector with float input: orthogonal and
   parallel to everything (today's answer, and the agent's recommendation), or raise?
