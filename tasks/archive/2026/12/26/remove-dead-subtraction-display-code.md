# The subtraction display and `gacalc.nbplotutils` removed

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26, who also decided that `nbplotutils` goes
in the next release, which is already a breaking one.

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2, §4.3, §9.2 F15

## Removed

- **From `src/gacalc/nbdisplay.py`:** `show_cancellation`, `show_difference`,
  `cancellation_latex` and the three helpers only they used (`_common_denominator`,
  `_paired_line`, `_difference_latex`), with `LONGEST_CANCELLATION_LINE`. A call graph
  of the module chose them: everything not reachable from the functions that stay. No
  file under `src`, `tests`, `notebooks`, `book`, `examples` or `tools` named any of
  them. The module docstring describes `show_equal`.
- **`src/gacalc/nbplotutils.py` and `tests/test_nbplotutils.py`**, and the module's
  entry in `book/docs/api.rst`.
- **From the `notebooks` extra:** matplotlib, matplotlib-inline and pandas. Nothing else
  imports them; the extra is IPython and jupytext.

`CHANGELOG.md` `[Unreleased]` has both removals under "Removed", marked breaking.

## Docs brought in line

`CLAUDE.md` (module layout), and in `tasks/reference/`: `book-and-docs-pipeline.md`,
`design-decisions.md` (the `savefig` lesson went with the code it was about),
`blade-dict-interchange.md`, `numeric-symbolic-mode.md`, `openstax-math-pedagogy.md`,
`lean-python-notebook-workflow.md`, `python-coding-standard-gacalc.md` and
`type-annotation-exemptions.md` (its nine `Any` rows are gone; the count is 95 rows in
25 files). One docstring in `base.py` pointed at `nbplotutils.sine` and now names
`gacalc.g2.Vector.sine`.

## Left as it is

- `constraints.txt` still pins matplotlib and what only it needs. The file is written by
  `make update-pins`, which also moves every other pin; a pin for a package nobody asks
  for installs nothing. The next `make update-pins` drops the lines.
- `entrypoint/01-install-base.sh` still installs `python3-pandas` from dnf. Nothing
  imports pandas; taking it out changes what the image ships, which is the maintainer's
  decision.

## Checked

In the container: `ruff check` clean, `pytest -m "not slow"` 2137 passed and 2 skipped
(eight fewer than before, the removed file's tests), `basedpyright notebooks/` 0 errors,
the format gate passed. `make docs` was not run here (one `api.rst` entry removed); the
image used still had matplotlib installed, so the first proof that nothing needs it is
the fresh image `make ci-local` builds.
