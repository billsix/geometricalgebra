# Pages and notebooks that use an idea before the book introduces it

**Status:** approved 2026-12-26; not started

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.2 F14

## BLUF

A few pages use the dot product, the product-based projection or a later page's result
before the teaching order allows, and some cite the wrong page for where an idea came
from. Done means each site uses only what precedes it, or the order doc records an
accepted exception.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- `notebooks/proof-projection.py` (near 131, 252) writes `x · a / |a|` and
  `(x · a) * a^{-1}` in the construction's narrative, before the dot product exists.
- LEAD, to confirm by reading the code: `notebooks/bootstrap-product.py` (near 122, 174,
  181\) and `bootstrap-rotation-from-projection.py:155` call `.projected_onto` /
  `.rejected_away_from`, which compute through the product, the subject of Step 5, not
  Step 2's rotation construction (`gacalc.naturalbasis`).
- `book/docs/proof-rotate.rst` says "The next chapter, geometric-product"; the next page
  is `proof-rotate-from-a-to-b`.
- Wrong page cited: `notebooks/dual.py:254`, `defining-g2.py:345`,
  `orthogonal.py:93, 116`.
- Not here: `plotting-a-table`'s dot product and `orthogonal.rst`'s credit are in
  `tasks/book-plot-a-table-after-the-quarter-turn.md`;
  `tasks/angle-in-space-used-before-its-page.md` is the same kind of finding in Part II.
- The order: `tasks/reference/teaching-order-and-dependencies.md`; the bootstrap's rule
  of using only earlier steps: `CLAUDE.md`.

## Plan

1. Confirm the bootstrap LEAD; if true, switch those cells to the `naturalbasis`
   construction and compare outputs.
2. Reword `proof-projection.py` without the dot product.
3. Fix the four citations and the "next chapter" sentence.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
