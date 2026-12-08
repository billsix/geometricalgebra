# Move the notebooks' figure code into helper modules

**Status:** in progress (2026-12-08)

**Priority:** 4

**Difficulty:** 7

## BLUF

The notebooks under `notebooks/` build their live ePiX figures inline: each figure cell
turns symbolic results into plot points with `at_values`, opens a scene, and draws
arrows, notes and right angles (142 figure cells in 50 notebooks, 227 copies of
`point(coordinates=list(at_values(v, values)))`). A reader wants the math and a picture,
not the drawing code. Done means every figure cell is one call to a pre-canned figure
function in a helper module, the drawing duplicated across notebooks is shared, and
every notebook draws exactly the same figures as before (byte-identical eepic).

## Context

- Requested by William Emerison Six <billsix@gmail.com>, 2026-12-08: "the user of the
  notebook just wants to plot stuff in pre-canned ways. If there is duplication to
  extract into functions, great; if not, just extract those helpers to clean up the
  notebooks." He told the agent to answer its own open questions.
- The existing drawing layer is `src/gacalc/epixscene/` (`frame_scene`,
  `bootstrap_live`, `scene2d`, `scene3d`, `line_scene`, `paper_scene`, `venn_scene`;
  CC0; imported only where ePiX is installed, `tests/test_epixscene_import_boundary.py`;
  skipped by the root `conftest.py` without ePiX). `frame_scene` deliberately takes
  plain coordinates, never gacalc objects.
- Notebook and book conventions: `tasks/reference/demo-and-book-notebooks.md`,
  `tasks/reference/book-notebook-teaching-style.md`, `tasks/reference/book-and-docs-pipeline.md`
  ("Figure conventions"), and `CLAUDE.md` (every argument by keyword in figure code,
  label colour = element colour, every binding typed).

## Decisions (the agent's, under the maintainer's "use your discretion", 2026-12-08)

1. **Where the helpers live: `src/gacalc/epixscene/figures/`, one module per notebook**
   (`notebooks/reflection-3d.py` → `gacalc.epixscene.figures.reflection_3d`). Not
   modules beside the notebooks: the book executes converted copies in
   `book/docs/notebooks/`, where a sibling import would not resolve, while the package
   is importable everywhere the notebooks run. Under `epixscene` they keep the import
   boundary and the conftest skip.
2. **What a figure function takes: the notebook's gacalc values plus its plot `values`**,
   all by keyword, and it returns the `PendingFigure`. Turning a symbolic value into a
   plot point happens inside the helper, so the notebook keeps all of the math and only
   the drawing moves. `frame_scene` keeps taking plain coordinates; the new modules sit
   on top of it.
3. **The notebook's figure cell becomes one call**, `figures.given(x=x, a=a,
   values=values)`, with the module imported as `figures`. The Markdown above it, which
   says what the figure shows, stays; the plot values stay in the notebook, so "change
   them and rerun" still works.
4. **Shared code:** `point_at(value=…, values=…)` (in `gacalc.epixscene.figures`)
   replaces the 227 copies of `point(coordinates=list(at_values(…)))`. Any other drawing
   that turns out to repeat across notebooks goes into the existing `epixscene` module
   it belongs to; the rest stays in the notebook's own figure module.
5. **All notebooks with figures, the reference notebooks included.** Notebooks with no
   figure code are untouched.
6. **The bar is byte-identical figures:**
   `tasks/adhoc/notebook-figure-helpers/figure_fingerprints.py` hashes the eepic source of
   every figure each notebook draws, in order; the hashes before and after must match.
7. CC0 headers on the new modules, like the rest of `epixscene`; a `CHANGELOG.md` line.

## Plan

1. Fingerprint every notebook's figures on the unchanged tree.
2. Add `gacalc.epixscene.figures` with `point_at`; convert one notebook as the pattern.
3. Convert the rest, in batches, checking each batch's fingerprints.
4. Gates: `format.sh`, `basedpyright notebooks/`, `tools/check_epix_keywords.py`,
   `tools/check_annotations.py`, the test suite.
5. Record the convention in `tasks/reference/demo-and-book-notebooks.md` and `CLAUDE.md`.

## Open questions

None — answered by the agent above, as the maintainer asked.
