# The g4 and g5 tests run before a release is built

**Completed:** 2026-12-27, on branch `ten-task-batch-2026-12-27`.

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.1 F6

## What was wrong

`make dist` generated g1 to g5 and built the wheel; the tests for g4 and g5 ran only in
`make test-all-dims`, which no CI job and no release target called. Three test files
(`tests/test_sandwich_grades.py`, `tests/test_conformance.py`, `tests/test_odd.py`)
built their g4/g5 cases only when the modules imported, and said nothing when they did
not.

## Decision

`make dist` runs a light check; `make release` needs the full `make test-all-dims`
(William Emerison Six <billsix@gmail.com>, 2026-12-27; the agent's recommendation,
accepted). `dist` is run often and for rehearsals; the full gate, about 1.5 hours,
belongs where a version becomes permanent on PyPI.

## What was done

- **A skipped dimension is visible.** `tests/_helpers.py` has `release_only_modules()`
  (the three files build their g4/g5 cases from it, in place of three copies of a
  `try`/`import` loop) and `require_release_only_dimension(n)`. Each file has
  `test_release_only_dimension_was_tested`, parametrized over 4 and 5: a skip with the
  reason when `gacalc.g<n>` is not generated, a failure when the environment variable
  `GACALC_REQUIRE_DIMS` names `n`.
- **`make dist`** runs those three files with `GACALC_REQUIRE_DIMS=4,5` after generating
  and before `python -m build` (3 seconds with g4 and g5 present). `upload` and
  `upload-test` depend on `dist`, so they get it too.
- **`make release`** has a new first prerequisite, `require-test-all-dims`: it fails
  unless `output/test-all-dims.passed` holds this tree's identity (the commit, and a
  hash of `git diff HEAD`). `make test-all-dims` writes `running` there at its start and
  the identity after the suite passes, and sets `GACALC_REQUIRE_DIMS=4,5` for its run.
- `README.md` ("𝒢₄ and 𝒢₅ are release-only") and `CLAUDE.md` (Dev workflow) say so.

## Checks

- With g4 and g5 present: the three files, 200 passed. With the modules made to look
  absent: the helper skips, and fails under `GACALC_REQUIRE_DIMS=4,5`.
- `make require-test-all-dims` on a tree with no stamp exits nonzero with the message.
- Not run: `make dist` and `make release` themselves (a release build is the
  maintainer's). `make test-all-dims` runs once for the branch; its result is in the
  merge request.
