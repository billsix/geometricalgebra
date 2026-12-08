# Move the notebooks' figure code into helper modules

**Status:** done (2026-12-08)

Every live figure in `notebooks/` is now one call to a function in the notebook's own
module under `src/gacalc/epixscene/figures/`, and the drawing that notebooks repeated is
shared. The convention is in `tasks/reference/demo-and-book-notebooks.md` ("Figure
modules").

## Decisions (the agent's, under the maintainer's "use your discretion")

William Emerison Six <billsix@gmail.com> asked for this on 2026-12-08 ("the user of the
notebook just wants to plot stuff in pre-canned ways") and told the agent to answer its
own questions:

1. **One module per notebook, in `src/gacalc/epixscene/figures/`**, rather than beside
   the notebooks: the book executes converted copies in `book/docs/notebooks/`, where a
   sibling import would not resolve, and under `epixscene` the modules keep its import
   boundary and its conftest skip.
2. **A figure function takes the notebook's gacalc values and its plot `values`**, all
   by keyword, and returns the `PendingFigure`. The math stays in the notebook: a value
   that is part of the lesson is computed there and passed in, and a number computed
   only for a label is computed in the module.
3. **The bar was byte-identical figures**: the eepic of every figure, hashed before and
   after.
4. **Shared code goes where its users are.** Steps used across themes are in the package
   itself (`point_at`, `point_of`, `tex`, `SPACE_LOWER_LEFT`/`SPACE_UPPER_RIGHT`).
   Drawing shared within one theme is in a private module (`_projection`, `_rotation`,
   `_frames`, `_basics`). Near-duplicates that differ in draw order, offsets or a label
   (for example the 2D projection-and-rejection block, and the plane figures of `dual`
   and `reference-dual`) were left separate, since sharing them would mean parameters
   for each difference.
5. CC0 module headers, like the rest of `epixscene`, plus a `CHANGELOG.md` line.

## What was done

The one-shot scripts named below are in this record's work commit; the archive commit
removed them.

- Fingerprinted all 65 notebooks: 175 figures in 53 notebooks
  (`tasks/adhoc/notebook-figure-helpers/figure_fingerprints.py`; baseline in
  `data/fingerprints-before.json`).
- Converted `reflection` by hand as the pattern. Four parallel agents converted the
  other 50, grouped by theme (projection, rotation, frames, basics), each checking its
  batch's fingerprints.
- Merged the steps that more than one batch had repeated into the package
  (`tasks/adhoc/notebook-figure-helpers/consolidate.py`): `point_of` (43 copies of
  `point(coordinates=list(v))`), `tex`, and the 3D frame that two modules each defined.
- The notebooks lost 3,715 lines and gained 396. Frame bounds that were fixed drawing
  choices became module constants; bounds a notebook's plot-values cell defines stay
  there. In `relative-graph-paper` the Markdown cell that introduced its local `draw`
  helper went with the helper.

## Verification

- All 175 figures hash the same as a fresh run of the unchanged notebooks, every
  notebook in one process. Run alone, `relative-graph-paper` hashed differently from its
  all-notebooks run, before and after alike; the cause was not traced.
- `entrypoint/format.sh` (ruff, ty, the ePiX keyword and prose-width checks),
  `basedpyright notebooks` (0 errors), `tools/check_annotations.py --full` (only the
  INVAR row `displaygraded` already had) and `pytest -m "not slow"` (1474 passed) were
  all clean.
- Not checked: the notebooks opened in JupyterLab, or the book built with `make docs`.
