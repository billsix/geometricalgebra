# The 2D notebook: x in quadrant 1 first, rebound where it crowds

**Status:** proposed — needs go-ahead

**Priority:** 3

**Difficulty:** 2

## BLUF

Changing the shared plot value `x` to `(-3, 2)` for the whole of
`notebooks/everything-in-2d.py` spoiled the early pictures (William Emerison Six
<billsix@gmail.com>, 2026-12-26). Start with `x` in quadrant 1 again, `(2, 3)`, and
rebind the plot values where that value starts to crowd. Done means the rebinding is
built and every figure after it has been looked at.

## Context

The plot values only draw: the vectors stay symbolic, so a later cell `values = [...]`
changes the pictures below it and nothing else. The shadows and half-turn figures
already have their own values and do not depend on this.

## What was tried

Every figure was rendered with `x` as `(2, 3)`, `(-3, 2)`, `(3, -2)` and `(-1, 4)`
(`output/x-study/`, gitignored; the render script is `output/x-study/render.py`).

With `(2, 3)`:

- Up to "Rotate by an angle" the pictures read well, better than with `(-3, 2)`.
- From "Rotate from a to b" they crowd: `x'` lands 3° from the dashed `a` (turn 1 and
  the projection's turned figure), and `x` runs close to `b` in the two-mirrors and
  sandwich figures.

Past that point:

| `x` | what it does |
| -- | -- |
| `(3, -2)` | `x'` and `a` far apart; projection onto `a` long and forwards |
| `(-3, 2)` | as clear, but the projection points backwards along `a`'s line |
| `(-1, 4)` | projection short, its label on `e_1` |

With `(3, -2)` two labels sit on the `e_1` axis, the result in turn 3 and `R * x * R^-1`
in the sandwich figure; both need their label moved.

## Plan

1. The first `values` cell gets `x = (2, 3)`.
2. A `values` cell at the head of "Rotate from a to b" rebinds `x`, with one line of
   prose saying that the pictures now use another `x` so the vectors stay apart.
3. Move the two labels, render every figure from there on, and look at each.

## Open questions

1. Rebind to `(3, -2)`, in quadrant 4 (recommended), or to `(-3, 2)`, in quadrant 2?
