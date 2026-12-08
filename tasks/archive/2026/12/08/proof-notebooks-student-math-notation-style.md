# Every proof page gets a student-followable notebook (done)

**Completed:** 2026-12-08. Standing preference of William Emerison Six
<billsix@gmail.com> (2026-10-29): every proof has a companion Python notebook a student
can read, print and check off, where Python only drives the math and the output is
ordinary math notation, step by step.

## What was done

- **The style** had already been settled and applied to the existing proof notebooks by
  `tasks/archive/2026/11/16/book-notebooks-teaching-style-sweep.md` (standard:
  `tasks/reference/book-notebook-teaching-style.md`); the method (Lean checks the
  notebooks, `twin:` tags, verify-don't-derive) is
  `tasks/reference/lean-python-notebook-workflow.md`. This task kept only the backfill.
- **The backfill:** `notebooks/proof-rotate.py`, the companion of
  `book/docs/proof-rotate.rst`, the one proof page without a notebook. It follows the
  chapter with symbolic `x_1, x_2, θ`: the direction `û = (x_1/|x|, x_2/|x|)` and its
  quarter turn `ŵ` read off the coordinates (no angle β), both checked to be unit; the
  rotated direction `cos(θ) * û + sin(θ) * ŵ`, scaled back by `|x|`; the length check
  (the chapter's similar triangles); and the result against the blend formula
  `eq-rotate-formula`, tagged `twin: GacalcProofs.rot_eq_blend` (the Lean theorem
  already carried the tag with no Python partner). Two live ePiX figures. It is in
  `book/docs/rotate.rst`'s toctree and `notebooks/README.md`, and `proof-rotate.rst`
  links it.
- **Helpers:** `show(*values)` and `kind(value)` moved from `notebooks/displaygraded.py`
  into `gacalc.nbdisplay` (with a doctest and a `CHANGELOG.md` entry); the product table
  and cancellation display were already there.
- **The standing rule** — every book proof page has a companion notebook of the same
  name — was written into `CLAUDE.md` ("Every piece of math comes in three forms") and
  `tasks/reference/lean-python-notebook-workflow.md` ("Every proof page has a
  notebook").

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-08)

1. **Granularity: one notebook per book proof page**, not per Lean file (32 files, many
   of them supporting lemmas). The book has six proof pages; five already had notebooks.
2. **Upgrade the existing notebooks in place** — already done by the 2026-11-16 sweep.
3. **Lift the shared helpers into an importable module** — `gacalc.nbdisplay`.

## Verification

The notebook was run in the gacalc image with a display-capturing runner: every
`show_difference` prints `= 0`, both figures render (checked by eye). `ruff`, `ty`,
`tools/check_notebook_prose_width.py` and `tools/check_annotations.py` report nothing
for the changed files; `nbdisplay`'s doctests pass; `displaygraded.py` still runs.
