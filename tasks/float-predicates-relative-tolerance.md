# Float predicates compare against zero with an absolute tolerance

**Status:** approved, not started (decision recorded 2026-12-27)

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

## Start here (cold start)

- Nothing of this task is started: no code, test or page has changed for it.
- Branch off `master` (which holds the 2026-12-26 review batch and the fixes for
  follow-ups F2, F4, F5 and F8), commit unsigned (`git commit --no-gpg-sign`), run the
  format gate before each commit, and `make ci-local` before asking for the merge.
- Run project code in the container: `make shell-exec EXPOSE_PORT= CMD="..."`. The
  everyday tests are `make shell-exec EXPOSE_PORT= CMD='pytest -m "not slow" -q'` (2245
  passed, 2 skipped on 2026-12-27).
- `make ci-local` leaves a lean image tagged `gacalc:latest`. Tag the full image first
  (`podman tag localhost/gacalc:latest localhost/gacalc:full-before-ci-local`) and tag
  it back afterwards, or ePiX and Lean are missing from later runs.
- The gate tools are pinned in `constraints.txt` (`ty` 1.5.0, `ruff` 0.17.8, `pytest`
  9.2.0).
- Read first: `is_orthogonal_to` and `is_parallel_to` in `src/gacalc/base.py`, and
  `are_linearly_independent` in `src/gacalc/frame.py`. Each calls
  `np.isclose(..., 0.0, rtol=1e-5, atol=1e-5)`; against 0 the relative part is nothing,
  so only `atol` acts.
- Today's zero-vector behavior differs by predicate, so read each before writing tests:
  `is_orthogonal_to` raises `ValueError` ("orthogonality (the angle) is undefined for
  the zero vector") when an operand **equals** the zero of its type. Decision 1 is about
  a float operand that is zero or negligibly small and reaches the tolerance test.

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

## Decisions

1. **A zero vector with float input keeps today's answer; the predicates do not start
   raising for it.** The relative test must not divide by a zero magnitude: when either
   operand's magnitude is zero, the helper answers as the code does today for that
   predicate. (William Emerison Six <billsix@gmail.com>, 2026-12-27; the agent's
   recommendation, accepted.)
   - Why: the task changes how small and large floats compare, and should not also
     change what a zero operand does; an existing `ValueError` for an exact zero stays
     as it is.
   - Write a test that pins today's answer for a float zero operand in each of the three
     predicates **before** changing the code, so the helper cannot move it.

## Open questions

None.
