# Angle arcs: radius 1 from the corner, and an arrowhead in the direction of the turn

**Status:** open — questions answered 2026-12-09, ready to implement

**Priority:** 4

**Difficulty:** 3

**Created:** 2026-12-09 (William Emerison Six <billsix@gmail.com>)

## BLUF

Check every figure that draws an angle arc, in the notebooks and in the book. Make two
rules hold everywhere:

1. The arc sits 1 unit from the angle's corner, or `0.8 *` the shorter side when that is
   closer (see Decisions).
2. Where the order of the two sides matters (a rotation, a wedge, any turn from one
   vector to the other), the arc ends in an arrowhead that points in the direction of
   the turn. Where order does not matter (the dot product's θ), there is no arrowhead.

The maintainer noticed that the e₁ → e₂ quarter-turn figure breaks both: its arc looked
2 or more units out, with no arrow. "Done" means three things:

- Every arc-drawing call site is listed in this doc with its fix or its written
  exemption.
- The figures are regenerated.
- The intended figure changes show up in the fingerprints, and nothing else changes.

## Context

There are three arc helpers. All three are in `src/gacalc/epixscene/`:

- `frame_scene.py` `angle_mark(first, second, text, radius, turn, corner, label_at)`.
  This draws a purple filled sector plus its arc. `radius` defaults to
  `0.3 * min(|first|, |second|)`, not 1. The arrowhead is drawn only when `turn=True`.
  It has 20 call sites under `src/gacalc/epixscene/`, plus some in `book/figures/epix/`.
  These calls leave `turn` unset, so they draw no arrow:

  - `figures/reference_dot_product.py` (θ of the dot product)
  - `figures/displaygraded.py` `angle()`, used by `quarter_turn()`: e₁ → rotated,
    `radius=0.6`
  - `figures/product_from_projection.py` `triangle()` passes `turn=True` over several
    lines, so a one-line grep misreads it. Check each call by reading it.

- `scene2d.py` `wedge(start, finish, text, radius=0.33)`. This draws a filled wedge at
  the origin. It has no arrowhead option at all. Its one caller is `line_scene.py`
  `turn_picture()`, which passes `radius=0.4 * length`. In turn,
  `figures/plotting_a_table.py` `turn()` calls `turn_picture()`, with the output at 2
  along e₁ turned onto e₂. That figure is in `notebooks/plotting-a-table.py`. With
  outputs of 5 or more the arc lands at radius 2 or more, with no arrow. **This is
  probably the figure the maintainer remembered**, though that is not confirmed.
  `displaygraded.quarter_turn` is the other candidate.

- Book-only figures in `book/figures/epix/`. These files may draw arcs themselves rather
  than through the helpers above:

  - `_bootstrap_scene.py`, `_graphpaper_scene.py`, `_rotation_scene.py`
  - `boot_*.py`
  - `geom_angle.py`
  - `rotate1.py`–`rotate9.py`, `rotate_ab_*.py`, `rotate_goal.py`
  - `sp2.py`

  These file names came from a grep for `angle_mark|wedge(|math.cos|epix.arc|ellipse`,
  so some hits are not arcs. Read each one.

Out of scope: right-angle square markers (`right_angle`, `right_angle_marker`). The
quarter-turn figures in `bootstrap_rotation.py` and `bootstrap_product.py` draw squares,
not arcs.

Read first:

- `tasks/reference/demo-and-book-notebooks.md`, section "Figure modules". It covers how
  the notebook figures are laid out and verified.
- `tasks/reference/book-and-docs-pipeline.md`, for how the book figures render.

## Plan

1. Discovery. Save `tasks/adhoc/angle-arcs-radius-one-and-direction-arrow/discover.sh`,
   a `git grep` over `src/gacalc/epixscene` and `book/figures/epix` that finds arc
   drawing. Log its hits in `data/`. Then read each hit and record it in the table
   below: the figure, its current radius, whether it has an arrow, and the fix.
2. Helpers.
   - `angle_mark`: default `radius` to `min(1, 0.8 * shorter side)`. Keep `turn` as the
     switch for the arrowhead, and set it at each call site by the order rule in
     Decisions 2.
   - `scene2d.wedge`: give it the same radius default and an arrowhead option at
     `finish`. `turn_picture`'s quarter turn sets it, since it is a turn from e₁ to e₂.
   - Remove explicit radii that contradict the rule (`displaygraded` `0.6`,
     `turn_picture` `0.4 * length`). Exempt the rest only with a written reason in the
     code.
   - Decide each call site's arrow by reading what the figure shows, not by the helper
     it calls. Record the reason in the table's "Fix" column (for example "order
     matters: rotation x → r(x; θ)" or "order does not matter: dot product").
3. Regenerate the notebook figures and the book figures. Compare fingerprints before and
   after. The changed set must equal the table's "fix" rows. Look at each changed
   figure, including in a light/dark render if the book has one.
4. Gates: `make format`, pytest (including the doctests), and the notebooks job. Then
   `make ci-local` before asking to merge.

## Call sites

(to fill in during step 1)

| File / figure | Radius now | Arrow now | Fix |
| -- | -- | -- | -- |

## Decisions

Answered by William Emerison Six <billsix@gmail.com>, 2026-12-09.

1. **Radius when a side is shorter than 1:** `min(1, 0.8 * shorter side)`, so the arc
   always stays on the two arrows.
2. **Arrowhead:** only where the order of the two sides matters. An arc in a context
   where order does not matter gets no arrowhead; the dot product's θ
   (`figures/reference_dot_product.py`, where a · b = b · a) is one example. An arc
   whose order matters (a rotation, a wedge, a turn from one vector to another) gets an
   arrowhead pointing in the direction of the turn.
