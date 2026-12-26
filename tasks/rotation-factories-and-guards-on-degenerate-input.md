# Rotation factories and guards disagree or fail on degenerate input

**Status:** approved 2026-12-26; not started

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2 F15

## BLUF

The rotation factories answer anti-parallel input four different ways, and four other
functions fail or mislead on edge input. Done means one documented behaviour per case,
raised from a guard with a message, and tests that pin it.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- Anti-parallel vectors: `projection_rotation` raises `ValueError`; `versor_rotation`
  and `rotor_from_vectors` raise a bare `ZeroDivisionError`; `versor_from_vectors`
  returns the zero versor. With two unsigned symbols on one axis `projection_rotation`
  raises "opposite directions" though that is undecided.
- `ComposableFunction.__rmatmul__` (`src/gacalc/functions.py`): `3 @ identity()` raises
  `RecursionError`.
- `project_nb` / `reject_nb` (`src/gacalc/naturalbasis.py`) have no dimension guard: a
  4D input silently loses `e_4`; a 2D input dies unpacking.
- `normalize` on a lazy value whose coefficient is a hidden zero returns `nan` after
  `simplified()`, against its docstring (`src/gacalc/base.py`).
- `scale_non_uniform` puts a sympy `Float` into all-float input
  (`src/gacalc/transforms.py`).
- No test pins any of these (§6.2). Guards: `@validation_guard`, raised by the code that
  finds the fault (`tasks/reference/python-coding-standard-gacalc.md`); the factories:
  `tasks/reference/transform-and-composable-function-layer.md` and
  `unit-bivector-and-rotors.md` (its line 62 names the wrong exception).

## Plan

1. Tests first for each case.
2. One guard for anti-parallel input shared by the four factories (`ValueError`, naming
   the two vectors).
3. Return `NotImplemented` from `__rmatmul__` for a non-function; add the dimension
   guard; make `normalize` raise on a zero it can detect; keep floats in
   `scale_non_uniform`.
4. Correct the two reference docs. `CHANGELOG.md`: Fixed.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
