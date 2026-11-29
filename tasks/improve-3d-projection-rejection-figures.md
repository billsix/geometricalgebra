# Better figures for projection and rejection in space: a grid on the plane, a see-through plane

**Status:** proposed — needs go-ahead
**Priority:** 5
**Difficulty:** 4
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)
**Follows:** `tasks/reference-notebooks-per-operation-replace-cheat-sheets.md` (its pilot notebook drew the
figures this task improves)

## BLUF

The figures of projection and rejection in space are hard to read as three-dimensional: the plane is a flat
opaque patch, and nothing on it shows where the projection lands. Draw a coordinate system on the plane (grid
lines along the two vectors that span it) and make the plane partly transparent, or draw what it hides so the
effect is the same. Done = the space figures of the reference notebook and of the teaching notebook read
clearly in the HTML and the PDF, the change is in the shared scene helpers where it can be, and
`make format`, `make check-notebooks`, `make test` and `make docs` pass.

## Context (read first)

- **The request (2026-11-29, paraphrased).** Looking at the pilot reference notebook, the maintainer said the
  generated images, especially the 3D projection and rejection ones, could be better: "maybe draw a
  coordinate system on the plane or something, maybe make the plane partially transparent". Both are
  suggestions, not requirements.
- **The figures.** In `notebooks/reference-projection-rejection.py`: `fig_space_vector` (a vector onto a
  vector) and `fig_space_plane` (a vector onto the plane of `p` and `q`). `fig_space_plane` copies the scene
  of `fig_plane` in `notebooks/projection-rejection-3d.py`, the teaching page's companion, so that figure has
  the same faults. The prebuilt figures of the same subject are `book/figures/epix/proj3d_overview.py`,
  `proj3d_e12.py`, `proj3d_e23.py` and `proj3d_e31.py`.
- **The helpers.** `src/gacalc/epixscene/frame_scene.py`: `scene_3d` (camera at `CAMERA`, three axis arrows,
  the basis vectors drawn last), `patch` (a filled polygon in `PLANE_FILL`, opaque), `arrow`, `line`, `note`,
  `right_angle`. `src/gacalc/epixscene/paper_scene.py` draws relative graph paper in the plane; whether any
  of it serves a plane in space is unchecked.
- **What is wrong today, from looking at the pilot's figures.**
  - The plane is one flat colour, so its tilt is carried only by its outline.
  - The patch hides the part of the axes behind it, and ePiX draws in call order, with no depth sorting: the
    green projection arrow lies in the plane but reads as floating above it.
  - Nothing ties the projection to the plane's own vectors: a reader cannot see that it is some amount of `p`
    plus some amount of `q`.
  - In `fig_space_vector` the `e_2` axis runs almost under the arrow of `v`, and the long `e_1` axis sets the
    figure's width.
- **Rules that apply.** Every ePiX argument by keyword; a label has the colour of what it labels; every ePiX
  figure has the opaque `#f2f2f2` background; numbers in a figure are computed from the plot values, never
  typed (`CLAUDE.md`, "ePiX in the image"; `tasks/reference/book-and-docs-pipeline.md`, "ePiX figures";
  `tasks/reference/book-notebook-teaching-style.md`).

## Ideas to try

1. **A grid on the plane:** lines parallel to `p` and to `q` at whole steps, like the book's relative graph
   paper, clipped to the patch. The projection's foot then sits at readable coordinates in the plane.
2. **A see-through plane.** Whether ePiX can fill with an opacity is unchecked (its source is at
   `/opt/epix-src` in the image; the Python package is epix-mirror, github.com/billsix/epix-mirror). If it
   cannot, get the same effect by drawing order: the patch first, then the hidden parts of the axes and
   vectors over it, dashed or lighter.
3. **A drop line and a right-angle mark** where the rejection meets the plane, as the plane figure already
   has for a vector onto a vector.
4. **Camera and bounds chosen per figure**, so no axis runs under a vector.

## Plan

1. Check what ePiX offers for opacity and for clipping lines to a polygon.
2. Try the ideas on `fig_space_plane` in the reference notebook; look at each result in the HTML and the PDF.
3. Move what works into `frame_scene.py` (a `plane_grid` helper, an option on `patch`), and use it in
   `notebooks/projection-rejection-3d.py` too.
4. Decide with the maintainer whether the prebuilt `proj3d_*` figures and the other space notebooks
   (`notebooks/dual-3d.py`, `notebooks/reflection-3d.py`) get the same treatment.

## Open questions

None block starting. Step 4's scope is a question for the maintainer once the first figure is improved.
