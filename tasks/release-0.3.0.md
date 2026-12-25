# Release gacalc 0.3.0

**Status:** prepared 2026-12-24 — waiting for the maintainer to publish

**Priority:** 5

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

The version and the changelog are ready on the branch `release-0.3.0`. Done = 0.3.0 is
on PyPI, its tag `v0.3.0` is on GitHub, and the consumer's task has been started.

## Context

- The release carries one change: `StandardObjects.draw_mesh` uses the scene's own
  frustum (`tasks/archive/2026/12/24/draw-mesh-uses-the-frustum.md`). Under `src/`, only
  `src/gacalc/gl/cayley_gl.py` differs from 0.2.0.
- It is 0.3.0 and not 0.2.1 because a default changed: a scene with the default 16/9
  frustum is drawn differently, and before 1.0 a breaking change moves the minor number.
- github.com/billsix/Programming3DComputerGraphics waits for it, in
  `tasks/remove-the-draw-mesh-workaround.md`. Nothing is broken there meanwhile.

## Steps

An agent can do 1 to 3. The maintainer does the rest, on the host.

1. If `master` moved since 2026-12-24, merge it into `release-0.3.0`. Move anything new
   under `[Unreleased]` in `CHANGELOG.md` into the `[0.3.0]` section, and check that
   section against `git diff bf8ed639 -- src` (the source published as 0.2.0).
2. The `[0.3.0]` heading in `CHANGELOG.md` is dated 2026-12-25. If `make release` runs
   on another day, correct the date first; no check compares them.
3. Run `make ci-local FULL=1`, which includes the slow tests and the Lean job. GitHub
   runs the Lean job on the tag.
4. Merge `release-0.3.0` into `master`, and push `master`.
5. Optional: rehearse with `make upload-test`, which needs a TestPyPI token.
6. `make release` builds, uploads to PyPI and creates the tag `v0.3.0`. The build
   generates g4 and g5, about an hour and a half. PyPI never accepts the same version
   twice, so steps 1 to 4 come first.
7. `git push github v0.3.0`, by itself: a push of more than three tags starts no
   workflow. The message that `make release` prints names `origin`, which is not GitHub.
8. Check that `curl -s https://pypi.org/pypi/gacalc/json | jq -r .info.version` prints
   0.3.0. Then archive this task, and start the one in Programming3DComputerGraphics.

## Also owed: the 0.2.0 tag

As of 2026-12-24 this checkout has no `v0.2.0`; look on GitHub before making it. The
source on PyPI matches `bf8ed639`, not the later `master`:
`git tag v0.2.0 bf8ed639 && git push github v0.2.0`. Pushing it runs the Lean job.
