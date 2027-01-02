# `show_equal` displays nothing when neither side can be printed

**Status:** approved (William Emerison Six <billsix@gmail.com>, 2027-01-01), not
started; after `tasks/archive/2027/01/01/lean-audit-g1-g2-g3-against-gn.md`

**Priority:** 3

**Difficulty:** 2

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26 ("make a follow
up task for those ... don't start the work").

**Source:** `tasks/archive/2026/12/26/equality-chains-readable-layout.md`, "What was
found".

## BLUF

Six `show_equal` calls put an empty equation on the page: the reader sees a blank where
the sentence above promised an equality. Decide what such a call should show, make
`show_equal` do it, and fix the six cells. Done means no `show_equal` call in
`notebooks/` displays an empty string, and a test holds that.

## Context

- The code: `equality_chain_latex` in `src/gacalc/nbdisplay.py`. A value whose LaTeX is
  longer than `_LONGEST_STEP` (four lines), or holds a fraction part wider than a line,
  is "not printable" (`_fits`): it is still checked equal to the first value, and "its
  name stands for it". When a call passes two such values and no name, the list of steps
  is empty and `" = ".join([])` is `""`.

- The six calls, found by running every notebook (the method is in the source task):

  - `notebooks/angle-in-any-dimension.py` line 117,
    `show_equal(hypotenuse_squared, legs_squared)` (eight symbols, four dimensions);
  - `notebooks/defining-g2.py`, `show_equal((B * C) * D, B * (C * D))`;
  - `notebooks/displayg3.py` 210;
  - `notebooks/everything-in-2d.py`, two calls under the half-angle versor:
    `show_equal(R * x * R.reverse(), G.from_real(h.magnitude_squared()) * rotation)` and
    `show_equal((h * reflection * h.inverse()).simplified(), sandwich)`;
  - `notebooks/reflection-3d.py` 279.

  Line numbers are as of commit `929085d8`; find a call again by its arguments (the 2D
  notebook's two are given by their arguments, since that file has grown since).

- To list them again: the source task's `collect_chains.py` recorded each call's
  display, and an empty one has `"latex": [""]`. That script was deleted when its task
  was archived;
  `git show 929085d8:tasks/adhoc/equality-chains-readable-layout/collect_chains.py`
  brings it back.

- `equality_chain_latex` already raises when the two ends print alike and neither end is
  a name (`tasks/reference/equality-chain-layout.md`, "Names"). That check does not
  reach these six: a value too wide to print is never compared by its text.

- The rule for what a chain shows: `CLAUDE.md`, "Book: one name per operation", and
  `tasks/reference/book-notebook-teaching-style.md`, item 14.

## Plan

1. Read each of the six cells and the Markdown above it: what does the reader expect to
   see?
2. Make `equality_chain_latex` refuse an empty chain. The agent's recommendation: raise
   `ValueError` ("neither side can be printed: name both sides"), since an empty display
   teaches nothing and the notebook's author is the one who can name the sides. The
   alternative is to print the names with `(too long to print)` between them.
3. In each of the six cells, name both sides, so the display reads
   `left name = right name` and the check still runs; or, where a shorter form of the
   value exists, show that.
4. A test in `tests/test_equality_chain.py` for the refused case, and a doctest.
5. Run every notebook that calls `show_equal`; the format gate, `make test`,
   `make check-notebooks`, `make docs`.

## Decisions

1. **An empty chain raises `ValueError`,** as the plan recommends. The maintainer
   approved fixing the six cells on 2027-01-01 without choosing between raising and
   printing `(too long to print)`; the recommendation is taken, and it is his to
   overrule.
