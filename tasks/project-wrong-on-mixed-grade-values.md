# `project` returns zero for a mixed-grade value, and accepts a bad `onto`

**Completed:** 2026-12-27

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.1, §4.2 F2

## What was done

The maintainer asked for the work on 2026-12-27 ("make a branch, do the work").

- `project` in `src/gacalc/base.py` projects a value grade by grade and sums the parts,
  so it is linear over a value of several grades: `project(onto=e_1)(2 + 1 * e_1)` is
  `2 + 1 * e_1`, where it was zero. The result is built in the value's own type.
- `onto` is checked when the function is made: `TypeError` for something that is neither
  a multivector nor a sequence of them, `ValueError` for zero, a plain number or a value
  of several grades.
- `outer_product_of_vectors` calls `require_vectors`, so `project`, `reject` and
  `reflect` refuse an empty sequence or one holding a non-vector with a `ValueError`
  that names the caller.
- Tests: `tests/test_project_mixed_grades.py` (ten: `Gn` with numbers and symbols, g2,
  g3 onto a plane, and each bad `onto`), and a doctest on `project`.
- `CHANGELOG.md`: Fixed, with the new errors marked breaking.

## Checks

`pytest -m "not slow"`: 2245 passed, 2 skipped. The format gate passed.

## Not done

The tests were written with the fix, not run against the old code first; the old
behavior is the one the review reproduced on 2026-12-26.
