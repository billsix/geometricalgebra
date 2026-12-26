# The reference-notebook identity tests cover every page

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §6.1, §3.5 F11

`CLAUDE.md` says every form a reference notebook states is asserted in
`tests/test_reference_notebook_identities.py`. Five of the 18 notebooks had no test,
seven were partly covered, and eight cells showed a sum or a difference coming to zero,
which a reference page must not do.

## What changed

- **Tests.** The file went from 14 tests to 29. New: angle, area and volume; even and
  odd parts; grade projection; the inverse of each kind of value; scaling and
  translation; "the order matters" (four sign changes); the reverse, the magnitude and
  the dual of each kind; the rotation's versor and half-angle rotor against the
  factories; the exponential's two stated forms; every reciprocal vector and its dot
  products; the scalar product and the contractions; the projection and rejection
  formulas; reflection in a plane. `scalar_product` now has call sites in `tests/`. The
  whole file runs in about 5 s.
- **Notebooks.** The eight cells are gone: four in `notebooks/reference-rotation.py` and
  one each in `reference-dot-product.py`, `reference-wedge-product.py`,
  `reference-cross-product.py` and `reference-scalar-product-contractions.py`. Each
  sentence now states the result and the test asserts it.
- **Rotations in code.** `reference-rotation.py` built two versors by trigonometry. Its
  code now calls `plane_rotation(g3.e_1, g3.e_2)(theta)`; the forms
  `cos(θ) + sin(θ) * e_1 * e_2` and `cos(θ/2) − sin(θ/2) * e_1 * e_2` stay in the
  Markdown, and the tests build them and compare (the maintainer's decision).
- **The rule is checked.** The file's last test fails when a reference notebook calls
  `show_equal` or `show_mult`, or introduces a cell with "Their sum:" or "The difference
  between". `tasks/reference/demo-and-book-notebooks.md` says so.

## Checked

The five edited notebooks run start to finish in the container (`jupytext --execute`);
the test file passes; the format gate passed.

## Not done

- The assertions are symbolic only; none repeats a form with numbers.
- The module docstring does not list every stated form; each assertion's comment names
  the heading it guards.
- `tasks/fix-false-statements-on-reader-pages.md` (not yet approved) corrects sentences
  in three reference notebooks. The tests here assert what gacalc computes, so they do
  not depend on those sentences.
- Seven "(proof: to be written)" sentences remain:
  `tasks/prove-the-reference-notebook-identities-marked-to-be-written.md`, whose count
  was corrected from six here (one is split across two lines and a search for the whole
  phrase misses it).
