# `show_equal(match_terms=True)` prints a truncated side for a long product

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 2

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.1 F4

## BLUF

For a product whose expansion passes the term limit, `_uncombined_terms` returns early
and `match_terms=True` prints what it has: 32 of 64 terms for six binomials, with two of
the symbols missing from the left side. A displayed equation that is false. Done means
the display is complete or the call refuses, with a test.

## Context

- The code: `_uncombined_terms` and `_matched_sides` in `src/gacalc/nbdisplay.py`; the
  limit is `_MOST_TERMS`. Reproduced in the container on 2026-12-26.
- No notebook passes a product that long today, so nothing on a page is wrong yet.
- The display rules: `tasks/reference/equality-chain-layout.md`.
- `tasks/show-equal-displays-nothing.md` is the neighbouring open task in the same
  function family; doing the two together saves a notebook re-run.
- The review also notes `match_terms=True` assigns names by count (§4.2).

## Plan

1. A failing test in `tests/test_equality_chain.py`: six binomials, every symbol appears
   on the matched side.
2. When the expansion passes the limit, fall back to the unmatched display (the agent's
   recommendation) so nothing false is printed; `_matched_sides` checks the term count.
3. Re-run the notebooks that pass `match_terms=True` and compare their output.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.
