# Tests: helpers with none, tests that cannot fail, and slow cases without the mark

**Status:** approved 2026-12-26; not started

**Priority:** 6

**Difficulty:** 5

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §6.2, §6.3 F26 F27

## BLUF

Whole modules a reader's page depends on have no test, a few tests cannot fail for the
property they name, and five heavy cases run in the everyday suite. Done means the gaps
below have tests, the weak tests are made to fail when the property breaks, and the
heavy cases carry the `slow` mark.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- No tests: `nbdisplay.show_equal` beyond the chain layout (41 notebooks use it) and two
  `at_values` overloads; `epixscene` beyond the import boundary, and the lean CI image
  drops its doctests; `gl.cayley_gl` and `_pipeline`; `validation_guard`,
  `describe_caller`. Conformance has no row for `normalize`, `magnitude`, `cosine`,
  `abs_sin`, `sandwich`, `scalar_product`.
- Cannot fail: `tests/test_bivector_rotation.py` (near 104), `test_isclose.py:28-33`,
  `test_focus_to_matrix.py:58-61` (no assert).
- The oracle is built with the operation under test:
  `test_line_to_line_projection.py:65`, `test_line_to_line_rejection.py:65`,
  `test_line_and_plane.py:118`.
- "Symbolic proof" over positive symbols only: `test_graded.py` (near 379),
  `test_rotor_from_vectors.py`.
- Reproduced in the container on 2026-12-26
  (`pytest tests/test_frame.py --durations=6`): five unmarked `gn-3d-symbolic` cases
  take 29, 27, 19, 12 and 9 seconds; the file takes 110 seconds of the everyday suite.
- Low: Lean names in prose with no `twin:` line, duplicated helpers (`is_zero`,
  `assert_same`, `tolerant`), 13 history comments.
- Doctests are the default for a plain value assert
  (github.com/billsix/runClaudeInContainer `tasks/reference/doctests-by-default.md`);
  slow marks and `CI_LOCAL_SLOW_PATHS` are described in `CLAUDE.md`.
- `nbplotutils` is removed
  (`tasks/archive/2026/12/26/remove-dead-subtraction-display-code.md`).

## Plan

1. Mark the five cases `slow`; confirm `tests/test_frame.py` is in
   `CI_LOCAL_SLOW_PATHS`; record the suite's time before and after.
2. Fix each weak test by first breaking the property and watching the test pass.
3. Independent oracles for the three projection tests (coordinates worked by hand).
4. Tests for `show_equal`'s display, the scene helpers' emitted commands and the
   conformance rows.
5. Move shared helpers to `tests/conftest.py`; add the `twin:` lines.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
