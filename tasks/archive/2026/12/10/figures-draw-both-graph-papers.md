# Figures draw the standard graph paper and the relative graph paper a vector implies

**Done:** 2026-12-10, in the overnight batch the maintainer (William Emerison Six
<billsix@gmail.com>) authorized that day. **Priority:** 5. **Difficulty:** 6.

## The request (2026-12-10, the maintainer's words)

> make a new task in geometricalgebra, that whenever reasonable with vectors, draw the
> grid lines for the coordinate system that is implicitly there for both. perhaps make a
> reference document for this as part of the task. This won't apply for things like
> showing vector addition. but for many many contexts, it's good to show it for both,
> because the whole idea is relative graph paper

## What was done

- **One helper**, `scene2d.relative_grid(lower_left, upper_right, along, across=None)`:
  the lines of the sheet stepped by `along` and `across` (by default `along` turned a
  quarter), each clipped to the figure's box (Liang-Barsky, `scene2d._clipped`), the two
  lines through the origin twice as heavy, in `scene2d.RELATIVE_GRID` (brown).
  `paper_scene`'s carried sheet now uses that colour. `scene2d.unit_circle_scene`,
  `frame_scene.scene_2d` and `bootstrap_live.scene_around` take `relative_along` /
  `relative_across` and draw the sheet over the standard grid.
- **Survey and redraw**: a one-shot `discover.sh` (removed at archive) listed 66 scene
  calls (worklog `data/scenes.txt`); the idempotent codemod `add_relative_sheet.py`
  (also removed) gave 35 live-figure calls and 14 book figures their relative sheet:
  projection, rejection and reflection figures on `a`; product figures on their first
  vector; rotation figures on `x` (or on `a`, for `R_a^b`); the reciprocal-frame figures
  on the frame's two vectors. The per-figure table and every exception with its reason
  (vector addition, number lines, Venn diagrams, the school graph of `y = m * x + b`, 3D
  figures, figures that already carry a sheet) are in the new reference doc
  `tasks/reference/figure-graph-paper.md`, linked from
  `tasks/reference/book-and-docs-pipeline.md` ("Figure conventions") and the `CLAUDE.md`
  ePiX bullet.

## Decisions (the maintainer's, before the work)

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
6. **Sequenced after
   `tasks/archive/2026/12/10/function-notation-back-to-subscript-constants.md`**, so
   figure labels change once. Not `blocked`: the order is a priority choice within our
   control.

Taken by the agent during the work (logged for review):

- **No survey review stop.** The plan asked to show the survey table before redrawing;
  the maintainer was away and had said to log decisions and keep going, so the figures
  were redrawn and the table went into the reference doc instead.
- **`frame_scene.plane_grid` was not folded onto the helper**: it is a filled
  parallelogram (a different look on purpose, used where the figure is about the
  parallelogram itself); only the colour of `paper_scene`'s carried sheet was unified.
- **A rotation's sheet is `x`'s** where a figure turns `x` by an angle (`R_θ(x)` has no
  vector constant), so the reader sees the turned point keep its place on `x`'s sheet.
- **The relative sheet is not drawn under vector sums or under figures whose subject is
  the standard coordinates** (the exception list in the reference doc).

## Verification

- `entrypoint/format.sh` (ruff, ty, the keyword and prose-width checks, mdformat) clean.
- `pytest -m "not slow"`: 1474 passed. `make check-notebooks` (basedpyright): 0 errors.
- Book build (the host-built full image, `make -n docs` line): exit 0; overflow check
  passed (0 equations or tables more than 10pt too wide). The PDF log's ~93 U+007F
  missing-glyph lines were there at the same count after the notation task, so this work
  did not add them. Looked at: `proj1`, `sp5`, `rotate9` (book) and the live reflection
  and reciprocal-frame figures; the brown sheet lines up with `a` (and with `a_1`,
  `a_2`) and stays inside the box.
