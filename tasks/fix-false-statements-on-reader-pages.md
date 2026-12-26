# False statements and mislabelled chains on reader pages

**Status:** proposed — needs go-ahead

**Priority:** 3

**Difficulty:** 4

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.3 F7

## BLUF

Seven notebooks and two book pages say something false to the reader, and three
notebooks print the wrong name beside an equality chain. Each is listed below with what
is wrong. Done means each is corrected, the notebooks re-run, and where a statement can
be checked a chain checks it.

## Context

Every item was verified by reading the cited cell on 2026-12-26; line numbers are as of
commit `302dcd8a`, so find each by its text.

False statements:

- `notebooks/canonical-form.py:153`: "It equals 5/6", two cells after "That decimal is
  not 5/6"; the cell prints a nonzero difference.
- `notebooks/levels-of-abstraction.py:237`: the signed sine written as the wedge dotted
  with the unit of area, over the lengths. That is minus the sine.
- `notebooks/levels-of-abstraction.py:220-225`: "The fundamental identity" compares a
  versor with the sum of its own grade parts, which cannot fail.
- `notebooks/displaymv.py:460`: a chain labelled `B^{-1} * (B * a)` that equals 1; the
  value computed is `B_inverse * B_ab`.
- `notebooks/reference-reciprocal-frame.py:98`: the first reciprocal vector's formula
  sits under the second.
- `notebooks/reference-geometric-product.py:79`: "is the other basis vector" above a
  cell that prints `-e_1`.
- `notebooks/displayg2.py:58-60`, `displayg3.py:60-62`: "every value in this notebook is
  a G"; the vectors are graded `Vector`s.
- `notebooks/reference-magnitude.py:177`, `reference-angle-area-volume.py:200`: "Each
  squared number is the area of its shadow" (it is the area squared).
- `book/docs/rotate.rst`: says its companion runs
  `versor_rotation(from_vector=a, to_vector=b)`; `notebooks/rotate.py` calls
  `naturalbasis.rotation_from_to(a, b)`.
- `book/docs/defining-g2.rst`: defines a versor as a scalar plus a bivector and says
  that agrees with "a product of vectors" in the plane; it agrees only for an even
  number of factors.

Mislabelled chains (from commit `4a07aa52`, the conversion to `show_equal`):

- `notebooks/orthogonal.py:111`: prints "the turn · x = 0" for `a.dot(a_turned)`;
- `notebooks/product-from-projection.py:153, 171`: "a times x", "a times y" where no `x`
  or `y` exists;
- `notebooks/proof-reciprocal-frame.py:565, 586`: `v^1`, `v^3` for the reciprocals of
  the frame `b`.

Rules: `tasks/reference/book-notebook-teaching-style.md`; reference notebooks state and
do not demonstrate (`tasks/reference/demo-and-book-notebooks.md`), and
`tests/test_reference_notebook_identities.py` asserts what they state.

## Plan

1. Fix each item; for a reference notebook, add the corrected form to
   `tests/test_reference_notebook_identities.py`.
2. Search the other `show_equal` calls converted in `4a07aa52` for the same mislabelling
   (`git show 4a07aa52 --stat`, then read each `show_equal` label against its
   arguments).
3. Re-run every touched notebook. Gates: the format gate, `make test`,
   `make check-notebooks`, and `make docs` where a book page or figure changed;
   `make ci-local` before the merge request.

## Open questions

1. `book/docs/defining-g2.rst`: keep "versor" for a scalar plus a bivector and drop the
   sentence that it agrees with "a product of vectors" (the agent's recommendation), or
   use another word for the even elements?
