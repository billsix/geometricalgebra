# Checks that pass without looking

**Status:** approved 2026-12-26; not started

**Priority:** 4

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.2, §5.3 F17

## BLUF

Five project checks can report success without having examined what they exist to
examine. Done means each fails on a planted fault, shown by a test or a recorded run.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- `tools/check_math_overflow.py`: its pattern misses overfull lines reported "in
  alignment" or "while \\output is active", and overflow inside a `longtable`.
- `tools/find_hand_built_symbolic.py`: scans nothing and exits 0 when run from another
  directory; skips a file with a syntax error; does not see symbols imported from
  `gacalc.gn` or a sum written with aliases.
- `tools/check_doc_regions.py`: top level of `src/gacalc` only, and never that a page
  names a region that exists. The shared `check_sphinx_regions.py` of
  github.com/billsix/runClaudeInContainer is not vendored.
- `proofs/check.sh` does not gate `set_option`: a proof file could switch a linter off.
  Two uses exist and are fine (`proofs/GacalcProofs/ReciprocalFrame3D.lean`).
- `tools/render_epix_figures.py`: a misspelled figure name renders nothing and exits 0
  (reproduced in the container, 2026-12-26); a failed figure leaves its old output in
  place.
- Not here: the proof-graph check is `tasks/wire-proof-graph-check-into-make-docs.md`;
  the figure keyword gate is `tasks/epix-keyword-check-scans-figure-modules.md`; the
  generator's ruff step is `tasks/generator-medium-fixes-and-tests.md`.
- `tools/check_annotations.py` and `check_lean_arch_doc_names.py` are reports by design;
  the second is named `check_`.
- A check script runs every step and fails if any failed
  (github.com/billsix/runClaudeInContainer `tasks/reference/shell-and-gate-scripts.md`).

## Plan

1. For each check, plant the fault it should catch and watch it pass (the failing case).
2. Fix: wider overflow patterns; repo-root-relative roots and a nonzero exit on an
   unreadable file; vendor `check_sphinx_regions.py`; an allowlist of `set_option` lines
   in `proofs/check.sh`; an unknown figure name is an error.
3. Add a small test per tool under `tests/` where the tool is importable.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
