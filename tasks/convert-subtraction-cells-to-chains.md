# Convert the remaining `left − right = 0` cells to equality chains

**Status:** approved 2026-12-26; not started

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.5 F12

## BLUF

The rule of 2026-12-26 says a check is a chain of equalities. 31 cells in 9 companion
notebooks and 17 in 6 explorations still display a difference that is 0. Done means none
remains, each chain's ends are named where they print alike, and the notebooks run.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- The cells are listed by file and line in §3.5. Find them again with a search for a
  subtraction displayed as the last expression of a cell; the method used for the 260
  chains is in `tasks/archive/2026/12/26/equality-chains-readable-layout.md`.
- `show_equal` and its layout: `tasks/reference/equality-chain-layout.md`. It raises
  when both ends print alike and neither is named.
- Two sentences describe checks wrongly: `notebooks/vector-addition.py:38` ("Each check
  is a chain of equalities", with none) and `notebooks/everything-in-2d.py:33` ("the two
  sides subtracted").
- `tasks/show-equal-displays-nothing.md` and
  `tasks/show-equal-match-terms-truncates-long-products.md` change `show_equal`; do them
  first so the notebooks are re-run once.
- Reference notebooks are not part of this: their cancellation cells go to tests
  (`tasks/reference-notebook-identities-tests-cover-every-page.md`).

## Plan

1. Save the discovery command and its output under
   `tasks/adhoc/convert-subtraction-cells-to-chains/`.
2. Convert each cell by hand, reading the Markdown above it for the names.
3. Fix the two sentences.
4. Re-run all 15 notebooks and read each new chain's rendered form.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
