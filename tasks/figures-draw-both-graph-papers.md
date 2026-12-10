# Figures draw the standard graph paper and the relative graph paper a vector implies

**Status:** ready — questions answered 2026-12-10; starts after `tasks/function-notation-back-to-subscript-constants.md`; needs go-ahead to implement

**Priority:** 5

**Difficulty:** 6

**Created:** 2026-12-10 (William Emerison Six <billsix@gmail.com>)

## BLUF

Wherever it is reasonable in a figure about vectors, draw the grid lines of both
coordinate systems in play: the standard graph paper of `e_1` and `e_2`, and the
relative graph paper that the figure's vector implies (steps of `a` and of `a` turned a
quarter). The book's idea is relative graph paper, and most figures show only one sheet
or none. Figures where a second sheet adds nothing, such as vector addition, keep what
they have. Done means: a reference doc states when and how both sheets are drawn, one
shared helper draws them, every figure has been surveyed and either redrawn or listed
as an exception with its reason, and the book builds.

## The request (2026-12-10, the maintainer's words)

> make a new task in geometricalgebra, that whenever reasonable with vectors, draw the
> grid lines for the coordinate system that is implicitly there for both. perhaps make
> a reference document for this as part of the task. This won't apply for things like
> showing vector addition. but for many many contexts, it's good to show it for both,
> because the whole idea is relative graph paper

## Context (read first)

- **The idea in the book:** `book/docs/relative-graph-paper.rst` (a function carries
  the sheet of graph paper; a point keeps its coordinates on the carried sheet) and
  `book/docs/rotation-graph-paper.rst`; companion `notebooks/relative-graph-paper.py`.
- **Figure rules today:** `tasks/reference/book-and-docs-pipeline.md`, "Figure
  conventions" (right-angle squares, label colour matches its line, the `#f2f2f2`
  background, keyword arguments). Figure modules: one per notebook in
  `src/gacalc/epixscene/figures/` (56 files); the book's prebuilt figures:
  `book/figures/epix/*.py` (57 files).
- **Grid helpers that exist now, each with its own look** (none is the shared rule):
  - `scene2d.grid(lower_left, upper_right, offset=…)`: the standard grid, optionally
    slid by `offset` (3 users).
  - `paper_scene.paper_scene(…)`: faint gray standard paper and axes, plus
    `paper_scene.carried_paper(mapped, …)`: the carried sheet in brown
    (`_CARRIED_GRID`), with its two unit arrows (2 users).
  - `frame_scene.plane_grid(a, b, extent)`: a filled parallelogram ruled in steps of
    `a` and `b` (4 users); `frame_scene.coordinate_grid(a, b, low, high)`: lines only,
    for 3D (10 users).
  - `line_scene.graph_paper_scene`: the one school graph of `y = m * x + b` in
    `one-dimension`, which `tasks/reference/function-notation.md` rule 9 exempts.
- **Depends on `tasks/function-notation-back-to-subscript-constants.md`:** both
  touch figure modules and labels. Doing this one after it avoids redrawing labels
  twice (decision 6).

## Decisions

All 2026-12-10, William Emerison Six <billsix@gmail.com>, who took the agent's
recommendation on each question ("your recommendations to all").

1. **"Both" is the standard `e_1`/`e_2` sheet plus the relative sheet the figure's
   vector implies.** For `proj(x; a)` (`proj_a(x)` after the notation task): the gray
   standard grid plus a grid in steps of `a` and of `a` turned a quarter, on which the
   projection is read off as the first coordinate.
2. **The relative sheet steps by the vector itself, `a`, not `â`**, as `plane_grid` and
   `carried_paper` already do, so a coordinate on it is "so many `a`"
   (`transforms.coordinate_along`).
3. **Only the constant's sheet is drawn** when two vectors each imply one (`R_a^b`, `x`
   and `a` in a reflection): the subscript vector after the notation task. A figure
   carries at most two grids. A frame's sheet is its own vectors.
4. **2D figures only.** 3D figures keep `coordinate_grid` on the floor, and get a
   relative plane only where a figure already draws one.
5. **Colours: standard sheet faint gray, relative sheet brown**, as `paper_scene` draws
   them, defined once in `scene2d` and used everywhere.
6. **Sequenced after `tasks/function-notation-back-to-subscript-constants.md`**, so
   figure labels change once. Not `blocked`: the order is a priority choice within our
   control.

## Plan

1. **Survey.** List every 2D figure (figure modules and `book/figures/epix/`) by
   `git grep` for the scene entry points, saved as
   `tasks/adhoc/figures-draw-both-graph-papers/discover.sh` with the worklog under
   `data/`. Classify each: (a) draw both sheets, naming the vector that defines the
   relative one; (b) exception, with the reason (vector addition, number lines, Venn
   diagrams, …); (c) already right. Put the table in this task for the maintainer to
   look over before anything is redrawn.
2. **Reference doc** `tasks/reference/figure-graph-paper.md`: when both sheets are
   drawn, which vector defines the relative sheet for each operation (projection and
   rejection: the constant `a`; rotation `R_a^b`: the subscript `a`; a frame: its
   own vectors), the colours and line weights, the exceptions and why. Point to it
   from "Figure conventions" in `tasks/reference/book-and-docs-pipeline.md` and from
   the `CLAUDE.md` ePiX bullet.
3. **One helper** in `src/gacalc/epixscene/scene2d.py` that draws the relative sheet of
   a vector (or of two vectors, for a frame) clipped to the figure's box; the standard
   sheet stays `grid`. Fold `paper_scene.carried_paper`'s grid and
   `frame_scene.plane_grid`'s lines onto it where the look is meant to be the same.
4. **Redraw** the (a) figures, one figure module at a time; render and look at each.
5. **Gates** via `make shell-exec`: the format steps (keyword check, prose width),
   pyright over `notebooks/`, the tests, `make docs` with its overflow check; look at
   the changed PNGs and PDF pages.
6. Done-record, archive.

