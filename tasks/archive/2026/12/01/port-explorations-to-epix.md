# Port the explorations' matplotlib plots to ePiX

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task to port
the explorations to epix", and "if we made any changes to the labels to support
matplotlib, those changes can be reconsidered to change back in that task")

## What was done

The five explorations that still drew with matplotlib through `gacalc.nbplotutils` now
draw live ePiX figures, so every figure in the book is ePiX. This replaced the
2026-10-06 decision that the two coexist
(`tasks/archive/2026/10/07/epix-plot-integration.md`);
`tasks/reference/book-and-docs-pipeline.md` and `CLAUDE.md` say so.

| Notebook | Was | Now |
| -- | -- | -- |
| `displaymv.py`, `displayg3.py` | `plot_multivector` | `line_scene.multivector_lines(value=…)`: one number line per blade, a blue dot at a number and a purple dot at a seeded random spot for a symbol, the multivector as caption |
| `displaygraded.py` | `create_graphs` / `create_graphs_3d` with `draw_vectors`, `draw_bivector`, `draw_angle` | `bootstrap_live.scene_around` (2D) and `frame_scene.scene_3d` with three local helpers over `frame_scene.arrow`, `patch`, `angle_mark` |
| `displaytransforms.py`, `displayg2transforms.py` | `create_graphs`, `create_basis`, `create_x_and_y`, `create_unit_circle`, the `draw_*_triangle` helpers, `set_title` | `paper_scene.paper_scene` and `carried_paper` (the carried grid, unit arrows and isosceles triangle), `carried_circle`, `labelled_triangle`, with the function's label as caption |

New shared helpers (all by keyword, typed, CC0): `line_scene.multivector_lines`;
`paper_scene.mapping_of` (a gacalc function as the `Mapping` `carried_paper` takes),
`carried_circle`, `labelled_triangle`, `ISOSCELES`; and
`frame_scene.scene_3d(camera=…)`, used for `displaygraded`'s 3D figure so the dual of
`u ∧ v` is seen side on, as the matplotlib figure's elevation 20°, azimuth 0 showed it.
The prose that named matplotlib's colours (blue and pink, green and yellow) names the
ePiX ones. `displayrotations.py` imports `show_mult` from `gacalc.nbdisplay`.

**Undone for matplotlib** (the maintainer's request): `nbplotutils.mathtext_title`,
added the same night only because matplotlib's mathtext has no `\Box`, and its 11 calls
are gone. The labels themselves were never changed for matplotlib. No other
matplotlib-only workaround was found (`git grep -n -E 'mathtext|□' -- notebooks src`).

**`nbplotutils`** is deprecated (Decisions, item 1): `CHANGELOG.md` `[Unreleased]`
"Deprecated", and its module docstring. `tests/test_nbplotutils.py` still passes;
deleting the module is for a later version.

**Found on the way:** a `frame_scene.scene_2d` box more than about 3 units each side
does not render: at 1.2 in per unit the page is too large for Ghostscript
(`figure not rendered: elaps`). Recorded in `tasks/reference/book-and-docs-pipeline.md`;
the larger figures use `scene_around`, which fixes the width. And
`tools/check_epix_keywords.py` now exempts `zip`, `enumerate` and `abs` (positional-only
builtins) beside `min`/`max`; the helpers pass every other argument by keyword.

Gates, in the image: `make format`'s steps clean (lean image), pyright over `notebooks/`
0 errors, `make test` 1441 passed, the ePiX scene tests passed, each of the five
notebooks executed from source with every figure rendered (4, 5, 7, 10 and 13 figures),
and `make docs` built the book with no figure failing to render. The figures were looked
at.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-01: "your recommendation to all")

1. `gacalc.nbplotutils` is deprecated now and deleted in a later version.
2. Running a cell again is enough interactivity; no widgets.
3. `plot_multivector`'s picture keeps its shape, one number line per blade.
