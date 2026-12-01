# Port the explorations' matplotlib plots to ePiX

**Status:** proposed — needs go-ahead, and answers to the open questions
**Priority:** 6
**Difficulty:** 6
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task to port the explorations to epix")

## BLUF

The book's companion notebooks draw with ePiX (47 notebooks import `gacalc.epixscene`), but five of the Part IV
explorations still draw with matplotlib through `gacalc.nbplotutils`. That split goes back to the 2026-10-06 decision
"coexist, not replace" (`tasks/archive/2026/10/07/epix-plot-integration.md`; `tasks/reference/book-and-docs-pipeline.md`),
made when ePiX was new. This task replaces it: every plot in those notebooks becomes a live ePiX figure, drawn with
`gacalc.epixscene` helpers, so the whole book has one figure style and one LaTeX renderer. Done = no notebook imports
matplotlib or the drawing helpers of `nbplotutils`, the open questions are answered, and `make check-notebooks`,
`make test` and `make docs` pass.

## Context

Read first: `tasks/reference/book-and-docs-pipeline.md` ("ePiX figures", "Figure conventions"),
`tasks/reference/demo-and-book-notebooks.md`, `src/gacalc/epixscene/` (`scene2d`, `scene3d`, `frame_scene`,
`bootstrap_live`, `line_scene`, `paper_scene`), and a notebook that already draws live, `notebooks/frame-qr-2d.py`.
`CLAUDE.md`'s ePiX rules apply: every argument by keyword (`tools/check_epix_keywords.py`), every binding typed, a
label's colour matches what it labels, every right angle marked, the `#f2f2f2` background.

**What uses matplotlib** (counted 2026-12-01):

| Notebook | `nbplotutils` drawing calls | What it draws |
|---|---|---|
| `notebooks/displaytransforms.py` | 34 (plus 6 `axes.` calls) | translate, scale and rotate on graph paper, each titled with the function's label; step-by-step compositions |
| `notebooks/displayg2transforms.py` | 32 (plus 6 `axes.` calls) | the same, with 𝒢₂'s specialized classes |
| `notebooks/displaygraded.py` | 19 | vectors and bivectors in 2D and 3D (`create_graphs`, `create_graphs_3d`, `draw_vectors`, `draw_bivector`) |
| `notebooks/displaymv.py` | 3 | `plot_multivector`: a multivector as a stack of number lines, one per blade |
| `notebooks/displayg3.py` | 4 | `plot_multivector` |

`notebooks/displayrotations.py` imports only `show_mult`, which is display, not plotting (`nbdisplay`).

**The matplotlib side:** `src/gacalc/nbplotutils.py` (`create_graphs`, `create_graphs_3d`,
`create_basis`, `create_unit_circle`, `create_x_and_y`, `draw_*`, `plot_multivector`, `sine`, `mathtext_title`; 913 lines),
`tests/test_nbplotutils.py`, and the `notebooks` extra in `pyproject.toml` (`matplotlib`, `matplotlib-inline`). It
re-exports `nbdisplay`'s helpers. `nbplotutils` is a public module; Programming3DComputerGraphics keeps its own copy
(`programming3dcomputergraphics.util.nbplotutils`) and does not import gacalc's.

**Titles.** The transform explorations title each plot with the function's label. matplotlib's mathtext cannot draw
`\Box`, so `nbplotutils.mathtext_title` swaps in `□` (added by `tasks/archive/2026/12/01/composition-captions-use-function-notation.md`).
ePiX labels go through LaTeX, so a ported figure takes the label as it is, as `notebooks/relative-graph-paper.py` does
with `paper_scene(caption=function._repr_latex_())`.

**Undo what was done for matplotlib** (William Emerison Six <billsix@gmail.com>, 2026-12-01: "if we made any changes to
the labels to support matplotlib, those changes can be reconsidered to change back in that task"). The labels themselves
were not changed for matplotlib: `function_label` writes `\Box`, as the book does. The one accommodation is
`nbplotutils.mathtext_title`, called by the 11 `axes.set_title(...)` lines of `displaytransforms` and
`displayg2transforms`. Once those plots are ePiX, remove the calls and the helper (step 4). Look for any other
matplotlib-only workaround in the notebooks at the same time (`git grep -n -E 'mathtext|□' -- notebooks src`), and
remove it too.

## Plan

1. [ ] Answer the open questions.
2. [ ] For each matplotlib helper a notebook uses, find the `epixscene` helper that already does it, or write one (in
   the module it belongs to, CC0 header, by keyword, typed, with a test that runs where `epix` is installed).
   Likely new: a number-line stack for `plot_multivector` (`line_scene` has number lines), and a 3D bivector patch if
   `scene3d`/`frame_scene` lack one.
3. [ ] Port the notebooks one at a time, smallest first: `displayg3`, `displaymv`, `displaygraded`, `displaytransforms`,
   `displayg2transforms`. Each figure keeps what it shows; look at each rendered figure against the old one.
4. [ ] Remove `mathtext_title` and its calls, and any other matplotlib-only workaround found (Context, "Undo what was
   done for matplotlib"). Do what question 1 decides with `nbplotutils`, its test and the `notebooks` extra;
   `CHANGELOG.md`, `[Unreleased]`.
5. [ ] Update `CLAUDE.md` (the `nbplotutils.py` bullet, the ePiX "coexists" sentence) and
   `tasks/reference/book-and-docs-pipeline.md` (the 2026-10-06 decision, now replaced, with the date and this task).
6. [ ] Gates: `make format`, `make check-notebooks`, `make test`, `make docs` (look at the explorations' pages).

## Open questions

1. What happens to `gacalc.nbplotutils` once no notebook uses it: (a) delete it, its test and the matplotlib extra,
   a breaking change for anyone importing it; (b) keep it as it is, unused by the book; or (c) keep it, mark it
   deprecated in `CHANGELOG.md`, and delete it in a later version? *(Recommend (c): it is public API, and nothing in
   your own repositories imports it.)*
2. Are the explorations still meant to be run interactively in JupyterLab, with figures that change when a reader edits
   a value? Live ePiX figures redraw when the cell is run again, as `frame-qr-2d` does, but are not interactive widgets.
   *(Recommend yes, run-the-cell-again is enough; none of the five uses a widget today.)*
3. Should `plot_multivector`'s picture, one number line per blade, keep its shape in ePiX, or be replaced by a picture
   of the multivector's parts (arrows for the vector part, a patch for the bivector part)? *(Recommend keep the shape:
   `displaymv` teaches it as "a stack of number lines".)*
