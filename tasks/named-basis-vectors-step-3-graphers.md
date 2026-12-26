# Named basis vectors, step 3: the graphers

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 3

**Part of:** `tasks/named-basis-vectors.md`

**Depends on:** step 1.

## BLUF

`gacalc.gl.grapher2d` and `grapher3d` label their axes with the current names. Done
means naming `e_1` changes the axis label, and with no names set they still read `x`,
`y`, `z`.

## Plan

1. Replace the `draw("x", …)` calls: `e_1` names `x`, `e_2` names `y`, `e_3` names `z`.
   In `grapher3d`, `y` is drawn along GL's z.
2. Check on a real display (the labels need `texExpToPng`).
