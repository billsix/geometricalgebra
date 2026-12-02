# Better figures for projection and rejection in space: a grid on the plane, axes seen through it

**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>) · **Done:**
2026-11-29

**Followed:**
`tasks/archive/2026/11/29/reference-notebooks-per-operation-replace-cheat-sheets.md`,
whose pilot notebook drew the figures this task improved.

## The request (2026-11-29, paraphrased)

Looking at the pilot reference notebook, the maintainer said the generated images,
especially the 3D projection and rejection ones, could be better: "maybe draw a
coordinate system on the plane or something, maybe make the plane partially
transparent". Both were suggestions.

## What was done

- **`plane_grid(a, b, extent=2)`** in `src/gacalc/epixscene/frame_scene.py`: the plane
  of two vectors as a filled parallelogram reaching `extent` steps of each either side
  of the origin, ruled with a line at every whole step of `a` and of `b`, the two
  through the origin heavier. A point of the plane is read off as so many `a` plus so
  many `b`. The grid colour is `PLANE_GRID`.
- **`hidden_axes()`** in the same module: the three axes of `scene_3d` again, dashed,
  drawn after a patch. **ePiX has no opacity** (its Python package has no alpha or
  transparency setting; checked in `/opt/epix-src/python/epix/_epix.pyi` in the image),
  so a see-through plane is done by drawing order: the patch, then the stretch of each
  axis it covers as dashes. `scene_3d`'s axis heads became the module constant
  `_AXIS_HEADS_3D` so both draw the same axes.
- **A right-angle mark** where the rejection meets the plane, with `right_angle`.
- **Used in** `notebooks/reference-projection-rejection.py` (`fig_space_plane`) and in
  the teaching companion `notebooks/projection-rejection-3d.py` (`fig_plane`), which now
  also labels `p` and `q`.
- **Plot values changed in both notebooks** so the projection lands on a grid crossing:
  `p = (1, 0.5, 0)`, `q = (0, 1, 0.5)` and the projected vector `(1.25, 1, 1.5)`, whose
  projection is exactly `p + q`. With `p` along `e_1`, as the companion had it, the
  arrow and its label sat on the axis and the plane hid nothing.
- **`fig_space_vector`** (a vector onto a vector, reference notebook): the projection is
  drawn first and wider, with `p` over it, so both show when the projection is longer
  than `p`.

## Not done

The prebuilt figures `book/figures/epix/proj3d_overview.py`, `proj3d_e12.py`,
`proj3d_e23.py` and `proj3d_e31.py`, and the other space notebooks
(`notebooks/dual-3d.py`, `notebooks/reflection-3d.py`), were left as they are: whether
they get the grid is the maintainer's call. The camera is still the one shared `CAMERA`;
the `e_2` axis runs close under a vector in some figures.

## Verification

Each figure was looked at as rendered by the notebook. `entrypoint/format.sh`,
`pyright notebooks/` and `pytest -m "not slow"` passed in the container (2026-11-29).
The book build with these figures is recorded in
`tasks/archive/2026/11/29/reference-notebooks-per-operation-replace-cheat-sheets.md`.
