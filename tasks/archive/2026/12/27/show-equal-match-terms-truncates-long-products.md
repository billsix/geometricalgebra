# `show_equal(match_terms=True)` prints a truncated side for a long product

**Completed:** 2026-12-27

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.1 F4

## What was done

The maintainer asked for the work on 2026-12-27 ("make a branch, do the work").

- `_uncombined_terms` in `src/gacalc/nbdisplay.py` returned the terms it had when a
  product passed `_MOST_TERMS` (24), so the terms no longer summed to the expression and
  `show_equal(match_terms=True)` printed part of a side. It now returns the product
  whole, as one term, so its result always sums to its argument.
- A matched display of such a product therefore shows it unexpanded, with no numbered
  partners. The plan's other route, falling back to the unmatched chain, was not needed.
- Tests: `test_matched_terms_of_a_long_product_keep_every_symbol` in
  `tests/test_equality_chain.py` (six binomials, twelve symbols) and a doctest.
- `CHANGELOG.md`: Fixed.

## Checks

`pytest -m "not slow"`: 2245 passed, 2 skipped. The format gate passed. The two
notebooks that pass `match_terms=True` (`displaymv.py`, `displayproofs.py`) hold no
product that long, so their output is the same; they were not re-run.

## Not done

Names are still assigned to sides by count (the review's §4.2); that belongs to
`tasks/show-equal-displays-nothing.md`.
