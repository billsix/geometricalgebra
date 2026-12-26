# The reference-notebook identity tests do not cover every page

**Status:** approved 2026-12-26; not started

**Priority:** 4

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §6.1, §3.5 F11

## BLUF

`CLAUDE.md` says every form a reference notebook states is asserted in
`tests/test_reference_notebook_identities.py`. There are 18 reference notebooks and 13
test functions, and eight cells demonstrate by cancellation inside the notebooks, which
the rule forbids. Done means every stated form has an assertion, the eight cells are
gone from the notebooks, and the claim in `CLAUDE.md` is true.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- No test function for: angle-area-volume, even-odd-parts, grade-projection, inverse,
  scaling-translation. Partly covered: reverse, magnitude, rotation, reflection,
  projection-rejection, dual, exponential; only the first reciprocal vector; one of five
  contraction forms. `scalar_product` has no call site in `tests/`.
- The eight cancellation cells: `notebooks/reference-rotation.py` (near 162, 222, 230,
  251), `reference-dot-product.py:170`, `reference-wedge-product.py:101`,
  `reference-cross-product.py:137`, `reference-scalar-product-contractions.py:127`. The
  rule's grep looks for `show_equal` and `show_mult`, so a bare subtraction passes it.
- Six lines say "(proof: to be written)" in five reference notebooks
  (`git grep -n "proof: to be written" -- notebooks`);
  `tasks/open-task-backlog-reconcile.md` opens a task for them.
- The rules: `tasks/reference/demo-and-book-notebooks.md`; symbolic tests use general
  symbols, not `positive=True`, unless the identity needs it.
- `tasks/fix-false-statements-on-reader-pages.md` corrects three reference notebooks; do
  it first, so the tests assert the corrected forms.

## Plan

1. List every stated form per notebook (read each page) in the test file's module
   docstring, so a missing one is visible.
2. Add an assertion per form, numeric and symbolic.
3. Move each of the eight cells' checks into the tests and delete the cells; extend the
   rule's grep to catch a displayed difference.
4. Re-run the reference notebooks.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
- A reference notebook's code builds a rotation with the factories; the trigonometric
  form stays in its Markdown as the stated form, and the tests assert that the factory's
  result equals it. (The agent's call: the question was put without a recommendation.)
