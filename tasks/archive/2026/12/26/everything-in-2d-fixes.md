# Fixes to the 2D notebook's figures and steps

Ten fixes to `notebooks/everything-in-2d.py` and its figures, asked for and decided by
William Emerison Six <billsix@gmail.com> (2026-12-26), built the same day.

## What was done

- `a` and `b` each got a figure where they first appear; the plot values moved above
  them.
- The multiples of `a` got a second picture, a relative number line from -3 to 3.
- `f(x) = 2 * x` was drawn on the sheet of `a` and `b`, with `p = 2 * a + 1 * b` and its
  image counted on it.
- The subtraction figure got an `a - b` label on the dashed arrow and an arrow `-1 * b`
  from the tip of `a` to the tip of the difference. It is now the notebook's own
  `figures.difference`; `vector-addition.py` keeps its own.
- The `1.0 *`: the inverses of `uniform_scale` and `scale_non_uniform` divide as number
  division does (`tests/test_transforms_exact_inverse.py`).
- The rotation from `a` to `b` became three turns, each with its figure, as on
  `book/docs/proof-rotate-from-a-to-b.rst`. The two-turn composition went. "Two
  rotations give the same result in either order" moved after the three turns.
- The reflection got a second picture, `2 * proj_a(x) - x`, tagged with its Lean twin
  `GacalcProofs.G2.reflectVec_eq`.
- The crowded figures got other values (below).

## Choices that differ from what was decided

- The shared `x` is `(-3, 2)`, not the agreed `(-1, 3)`: with `a = (2, 1)` the latter is
  almost perpendicular to `a`, so every projection onto `a` was a stub with its label on
  `e_1`. With `(-3, 2)` the projection points backwards along `a`'s line.
- The shadows figure got its own values, `a = (3, 1)`, `b = (1, 3)`, `x = (3, 0)`.
- The half-turn figure's own values are `a = (2, 1)`, `b = (-3, 2)`, `x = (-2, -1)`.

## What the three turns needed

The second turn is `R_{e_1}^{b'}`, and `b'` carries a nested root in its length. The
notebook's `rotation_from_e_1` factors the squared length before the root, so `b'` shows
the length of `b` and the checks reduce to zero.

## Verified

Every cell of the notebook ran in the container, each `show_difference` asserted to be
zero; all 78 figures were rendered to PNG and looked at; `entrypoint/format.sh` passed.
Not run: `make ci-local` (the maintainer: not needed for notebook work).
