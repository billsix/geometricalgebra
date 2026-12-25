# `frame-qr-2d` calls `Q` a rotation, which fails for a clockwise frame

**Status:** proposed — needs go-ahead

**Priority:** 7

**Difficulty:** 2

## BLUF

`notebooks/frame-qr-2d.py` says the `Q` of its QR factoring is a rotation. By reasoning,
not yet by a run, that holds only when the frame is counterclockwise; for a clockwise
frame its `Q` also flips. Done means the claim is checked with a clockwise frame, and
the notebook (and `book/docs/` page, if it says the same) either states the condition or
builds `Q` so that it is always a rotation.

## Context

- Found 2026-12-25 while writing the QR section of `notebooks/everything-in-2d.py`
  (record: `tasks/everything-in-2d-notebook.md`, to be archived under
  `tasks/archive/2026/12/25/`).
- `frame-qr-2d.py` takes `Q`'s columns as the unit vectors of the orthogonal set,
  `u_2 = w_2 / |w_2|`, where `w_2` is the rejection of the second frame vector from the
  first. For a clockwise frame the rejection points clockwise of `u_1`, so the pair
  `u_1`, `u_2` is a rotation followed by a flip.
- `everything-in-2d.py` avoids this: its `Q` is the rotation from `e_1` to `a`, so `u_2`
  is the quarter turn of `u_1`, and the sign stays in the corner of `R` (the signed
  height). Its text notes that `Frame.orthonormal_vectors()[1]` is the negative of that
  `u_2` for a clockwise frame.
- The plot values of `frame-qr-2d.py` are counterclockwise, so nothing shows today.

## First step

Run `frame-qr-2d.py` with a clockwise frame (exchange its two frame vectors) and look at
whether `Q` keeps orientation: the wedge of its two columns is `+1 * e_12` for a
rotation and `-1 * e_12` for a flip.

## Open questions

1. If the run confirms it, should the notebook (a) say "a rotation when the frame is
   counterclockwise, a rotation and a flip otherwise", or (b) build `Q` as the rotation
   from `e_1` to the first frame vector, as `everything-in-2d.py` does? The agent
   recommends (a) for the notebook, since `Frame.orthonormal_vectors()` is what it
   documents and that follows the rejection.
