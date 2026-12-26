# The 2D notebook: x in the upper right until the projection section ends

**Status:** done 2026-12-26, staged; move to the archive once committed

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**The decision changed.** The notebook's shared plot value `x` had been moved to
quadrant II, `(-3, 2)`, for every figure
(`tasks/archive/2026/12/26/everything-in-2d-fixes.md`). The maintainer now wants the
vectors in the upper right quadrant until the projection section ends, and four pictures
of the projection onto `e_1`, with `x` starting in each quadrant, to show that the
projection and the rejection behave like cosine and sine.

## What was done

In `notebooks/everything-in-2d.py`:

- `x` starts as `(2, 3)`.
- "Rotate from a to b" rebinds it to `(1, 4)`, used to the end of "Project onto a,
  reject from a".
- "Reflect across a" rebinds it to `(-3, 2)`, so every later figure is as before.
- The projection onto `e_1` is drawn in all four quadrants, with a passage saying that
  the two parts are `|x| * cos(θ) * e_1` and `|x| * sin(θ) * e_2`.

## Decisions (the agent's)

1. `(1, 4)` for the rotation and projection figures: with `(2, 3)` the turned `x'` lies
   4° from the dashed `a`, and with `(1, 3)` the projection of `x` onto `a` is `a`
   itself. `(1, 4)` throughout made the `e_1` figures narrow, their labels overlapping.
2. The four quadrants are on the projection onto `e_1`, where the signs are those of
   cosine and sine; onto `a` they would be measured from `a`.
3. Quadrant II after the projection section, the value those figures were checked with.

## Checks

The format gate passed, every cell ran, and the changed figures were looked at.
