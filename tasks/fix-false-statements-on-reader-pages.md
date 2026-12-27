# False statements and mislabeled chains on reader pages

**Status:** approved, not started (decision recorded 2026-12-27)

**Priority:** 3

**Difficulty:** 4

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.3 F7

## BLUF

Seven notebooks and two book pages say something false to the reader, and three
notebooks print the wrong name beside an equality chain. Each is listed below with what
is wrong. Done means each is corrected, the notebooks re-run, and where a statement can
be checked a chain checks it.

## Start here (cold start)

- Nothing of this task is started: no code, test or page has changed for it.
- Branch off `master` (which holds the 2026-12-26 review batch and the fixes for
  follow-ups F2, F4, F5 and F8), commit unsigned (`git commit --no-gpg-sign`), run the
  format gate before each commit, and `make ci-local` before asking for the merge.
- Run project code in the container: `make shell-exec EXPOSE_PORT= CMD="..."`. The
  everyday tests are `make shell-exec EXPOSE_PORT= CMD='pytest -m "not slow" -q'` (2245
  passed, 2 skipped on 2026-12-27).
- `make ci-local` leaves a lean image tagged `gacalc:latest`. Tag the full image first
  (`podman tag localhost/gacalc:latest localhost/gacalc:full-before-ci-local`) and tag
  it back afterwards, or ePiX and Lean are missing from later runs.
- The gate tools are pinned in `constraints.txt` (`ty` 1.5.0, `ruff` 0.17.8, `pytest`
  9.2.0).
- The line numbers in Context are from commit `302dcd8a` and have moved (the 2026-12-26
  batch edited many notebooks): find each item by its quoted text with `git grep -n`.
- Re-run a notebook in the container; a notebook's header must match what JupyterLab
  saves, or running it leaves a diff (`tasks/reference/demo-and-book-notebooks.md`).
- `show_equal` raises when both ends print alike and neither is named, and lays long
  chains out by `tasks/reference/equality-chain-layout.md`; a chain taller than a PDF
  page fails `make docs`.
- `book/docs/defining-g2.rst` uses "versor" in its figure's alt text, its list of kinds,
  the parenthesis "(Some books use "versor" for a product ...)" and the paragraph on the
  kind of a product; read all four before editing.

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
- `notebooks/displaymv.py:460`: a chain labeled `B^{-1} * (B * a)` that equals 1; the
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

Mislabeled chains (from commit `4a07aa52`, the conversion to `show_equal`):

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
2. Search the other `show_equal` calls converted in `4a07aa52` for the same mislabeling
   (`git show 4a07aa52 --stat`, then read each `show_equal` label against its
   arguments).
3. Re-run every touched notebook. Gates: the format gate, `make test`,
   `make check-notebooks`, and `make docs` where a book page or figure changed;
   `make ci-local` before the merge request.

## Decisions

1. **`book/docs/defining-g2.rst` keeps "versor" for a scalar plus a bivector, and the
   sentence that this agrees with "a product of vectors" in the plane goes.** (William
   Emerison Six <billsix@gmail.com>, 2026-12-27; the agent's recommendation, accepted.)
   - If the page still needs to mention the other usage, say only what is true: other
     books call any product of invertible vectors a versor, and in the plane this page's
     versors are the products of an even number of vectors.
   - Why: every other page and the library (`versor_rotation`, the `Versor` class) use
     the word this way; renaming the even elements would touch the whole book.

## Open questions

None.
