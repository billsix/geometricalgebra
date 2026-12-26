# g4 and g5 ship in the wheel with no gate run over them

**Status:** proposed — needs go-ahead

**Priority:** 3

**Difficulty:** 3

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §6.1 F6

## BLUF

`make dist` generates g1 to g5 and builds the wheel; the tests for g4 and g5 run only in
`make test-all-dims`, which no CI job and no release target calls, and three test files
skip their higher-dimension cases silently when the modules are absent. Done means a
release cannot be built without those tests having run, and a skipped dimension is
visible.

## Context

- `tests/test_sandwich_grades.py` (`HIGH_MODULES`), `tests/test_conformance.py` and
  `tests/test_odd.py` build their g4/g5 cases only when the modules import.
- `make test-all-dims` and `dist` are in the `Makefile`
  (`git grep -n "^test-all-dims\|^dist" Makefile`); the workflows are
  `.github/workflows/checks.yml` and `lean.yml`.
- `make test-all-dims` takes about 1.5 hours
  (`tasks/reference/generated-algebra-generation-cost.md`).
- The graded-with-higher-dimension bug
  (`tasks/graded-value-with-higher-dimension-operand-drops-blades.md`) is the kind of
  fault this gate would catch.

## Plan

1. Decide the gate (question 1).
2. Make the three test files report a skip by name (`pytest.skip` with a reason, or a
   parametrized case marked skipped) so a missing dimension shows in the summary.
3. Wire the chosen gate into `dist` and `release`; document it in `CLAUDE.md` and
   `README.md`.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Open questions

1. Should `make dist` run `make test-all-dims` first (about 1.5 hours, the agent's
   recommendation for `release` only), or a lighter check that g4 and g5 import and pass
   the three files' own cases (the agent's recommendation for `dist`)?
