# Move the figure helpers that are not about geometric algebra into ePiX

**Status:** proposed — needs go-ahead (the maintainer asked for the task, not the work:
"we are not going to do the work today"; William Emerison Six <billsix@gmail.com>,
2026-12-25)

**Priority:** 6

**Difficulty:** 5

## BLUF

`src/gacalc/epixscene/` holds drawing helpers that take plain points and know nothing
about gacalc. They would serve any ePiX figure, so they belong in ePiX's Python package
(github.com/billsix/epix-mirror, `python/epix/`). Done means: each helper the maintainer
approves is in epix-mirror with a test or sample, gacalc's `EPIX_COMMIT` points at that
commit, gacalc's modules import the helper from `epix` instead of defining it, and every
figure the book and the notebooks draw is unchanged.

## Context

- gacalc draws every figure with ePiX, built in the image from the commit pinned by the
  Dockerfile's `EPIX_COMMIT` ARG. `CLAUDE.md` ("ePiX in the image") describes the pin
  and how to move it.
- The helpers are in `src/gacalc/epixscene/`: `scene2d.py`, `frame_scene.py`,
  `bootstrap_live.py`, `line_scene.py`, `paper_scene.py`, `venn_scene.py`, `scene3d.py`.
  Per-notebook figure functions are in `src/gacalc/epixscene/figures/` and are not
  candidates: they draw one notebook's scenes.
- ePiX's Python package already has `figure`, `figure_around`, `fit_bounds`, `animate`,
  `right_angle`, `arc_arrow`, `masklabel`, `label_mask`, `font_size` and the mark types
  (`python/epix/figure.py`, `python/epix/_epix.pyi`). A helper that only repeats one of
  these is replaced by a call, not moved.
- This task came out of `tasks/archive/2026/12/25/everything-in-2d-notebook.md` (the 2D
  notebook), whose last part asked which plotting code should leave the notebook.

## Candidates

A lead for each, from reading the modules' function lists and docstrings on 2026-12-25.
None is verified as movable yet: the first step of the work is to read each body and
confirm it uses no gacalc type.

Likely to move (plain points in, ePiX calls out):

- `frame_scene.arrow` and `dashed_arrow`: an arrow with a label in the arrow's color,
  and the label color set back to black afterwards.
- `frame_scene.note`: a label in a given color, the color set back afterwards.
- `frame_scene.line` and `patch`: a plain line and a light-filled polygon.
- `frame_scene.angle_mark`, `turn_mark` and `equal_turns`: a filled sector for an angle;
  a signed turn with an arrowhead; several equal turns at stepped radii.
- `scene2d.grid` and `relative_grid` (with `_clipped`): graph paper clipped to the
  figure's box, and a second sheet along any direction.
- `bootstrap_live.scene_around`: a figure sized to fit a list of points. ePiX has
  `figure_around`; check whether `scene_around` adds anything but gacalc's axes and
  basis-vector labels.
- `frame_scene.right_angle`: ePiX has `right_angle(loc, leg1, leg2, scale)`. Check
  whether gacalc's version (2D and 3D, legs given as directions) can become a call.
- The small masked label written for the 2D notebook's rotation grid
  (`src/gacalc/epixscene/figures/everything_in_2d.py`, `_addresses`): set the font size,
  mask and color, draw, and set them back.

Gaps in ePiX itself that a helper works around, to fix at the source instead:

- `epix.dot` and `epix.circ` draw in black whatever the pen color is (found while
  drawing the rotation grid: the turned points could not be blue, so the originals are
  rings and the images dots).
- `epix.label_mask` takes a `Color`, and the figure background is given to
  `epix.figure(background=...)` as a hex string, so a masked label has to repeat the
  background as `epix.rgb(...)`.
- The label mask color is one setting for the whole figure, applied when the figure is
  written: setting it for one label changes every masked label, the basis vectors'
  included, and `epix.label_mask()` with no argument sets white, not "no mask".

Not candidates:

- `frame_scene.point` / `figures.point_at`: they turn a gacalc vector into an ePiX
  point.
- `line_scene.py`, `paper_scene.py`: they import `MultiVectorBase` and
  `ComposableFunction`; their subject is gacalc's values and functions.
- `scene2d.vector`, `leg`, `polar`, `unit_circle`, `basis_vectors`: check each; some
  encode the book's own color roles and labels (`\vec{\mathbf{e}}_1`).

## Open questions

1. Which of the "likely to move" helpers does the maintainer want in ePiX? The agent
   recommends the arrows, `note`, the three angle marks and the two graph papers, and
   deciding `scene_around` and `right_angle` after reading them against ePiX's own.
2. Should the color roles (`BLUE`, `GREEN`, `PURPLE`, `RED`, the fills) move with them,
   or stay in gacalc and be passed in? The agent recommends they stay: they are the
   book's convention, not ePiX's.
3. Should the two gaps in ePiX be fixed in this task or in their own epix-mirror tasks?
   The agent recommends their own tasks there, since each changes ePiX's C++ or
   bindings.

## Plan (after the answers)

1. Read each approved helper's body; drop any that uses a gacalc type.
2. In epix-mirror: add the helpers to `python/epix/` with a test or a sample each, and a
   changelog entry.
3. In gacalc: move `EPIX_COMMIT`, replace each definition with an import from `epix`,
   keep the old names importable from `gacalc.epixscene` so no figure file changes.
4. Rebuild the image, run `make test`, `make check-notebooks` and `make docs`, and
   compare a sample of figures before and after.
