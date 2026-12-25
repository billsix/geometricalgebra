# Release gacalc 0.3.0

**Status:** done 2026-12-25 (published by William Emerison Six <billsix@gmail.com>)

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

gacalc 0.3.0 went to PyPI on 2026-12-25, tagged `v0.3.0` on the merge of the branch
`release-0.3.0`. It carried one library change: `StandardObjects.draw_mesh` uses the
scene's own frustum (`tasks/archive/2026/12/24/draw-mesh-uses-the-frustum.md`).

It was 0.3.0 and not 0.2.1 because a default changed: a scene with the default 16/9
frustum is drawn differently, and before 1.0 a breaking change moves the minor number.

## Checks

- `make ci-local FULL=1` passed every job, the slow tests and the Lean job included. It
  ran on the commit before the changelog was dated; only that date and this task changed
  after it.
- PyPI listed 0.3.0 with a wheel and a source archive. The wheel's
  `gacalc/gl/cayley_gl.py` was identical to the tagged source, and it held the generated
  `g4.py` and `g5.py`.

## What followed

- github.com/billsix/Programming3DComputerGraphics can now move to 0.3.0: its
  `tasks/remove-the-draw-mesh-workaround.md`.
- The `v0.2.0` tag was still missing on GitHub on 2026-12-25. The source published as
  0.2.0 matches `bf8ed639`.
