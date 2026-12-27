# g4 and g5 ship in the wheel with no gate run over them

**Status:** approved, not started (decision recorded 2026-12-27)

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
- Read first, in the `Makefile`: `test-all-dims`, `dist` (it generates g1 to g5 with
  `GACALC_DIMS=$(ALL_DIMS)` and then runs `python -m build`), `upload`, `upload-test`
  and `release` (each has `dist` as its prerequisite).
- The three test files build their higher-dimension cases from a `try: import_module`
  loop: `HIGH_MODULES` in `tests/test_sandwich_grades.py`, `MODULES` in
  `tests/test_conformance.py` and `ODD_MODULES` in `tests/test_odd.py`.
- `src/gacalc/g4.py` and `g5.py` are gitignored and absent from a normal tree; `dist`
  leaves them behind, and then the everyday tests pick them up.
- PyPI upload stays in the container: `upload`, `upload-test` and `release` may mount
  `~/.pypirc` and pass `TWINE_PASSWORD` (the maintainer's recorded exception,
  2026-12-26). No `git push` credential enters a container.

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

1. The gate is decided: see Decisions.
2. Make the three test files report a skip by name (`pytest.skip` with a reason, or a
   parametrized case marked skipped) so a missing dimension shows in the summary.
3. Wire the chosen gate into `dist` and `release`; document it in `CLAUDE.md` and
   `README.md`.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

1. **`make dist` runs a light check; `make release` runs the full
   `make test-all-dims`.** (William Emerison Six <billsix@gmail.com>, 2026-12-27; the
   agent's recommendation, accepted.)
   - `dist`: after generating g1 to g5 and before `python -m build`, import `gacalc.g4`
     and `gacalc.g5` and run the three files above (`tests/test_sandwich_grades.py`,
     `tests/test_conformance.py`, `tests/test_odd.py`), failing the build on any failure
     or on a g4/g5 case reported as skipped.
   - `release`: `make test-all-dims` must have passed on the tree being released. Wire
     it as a prerequisite or as a guard that refuses to upload without it; `upload` and
     `upload-test` keep the light check only, so a rehearsal does not cost 1.5 hours.
   - Why: `dist` is run often and for rehearsals; the full gate belongs where a version
     becomes permanent on PyPI.

## Open questions

None.
