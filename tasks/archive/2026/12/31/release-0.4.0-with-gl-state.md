# Release gacalc 0.4.0, the first with `gacalc.gl.gl_state`

**Completed:** 2026-12-31. The tag `v0.4.0` is on commit `59c15169`.

William Emerison Six <billsix@gmail.com> made the release: he set the version, ran
`make test-all-dims` and `make release`, and pushed the branch and the tag to both
remotes. The agent promoted `[Unreleased]` in `CHANGELOG.md` to `[0.4.0]`. PyPI serves
the wheel and the sdist, and on GitHub the checks and the Lean proofs passed on the tag.

- **Why 0.4.0:** the project is before 1.0 and the release has two breaking entries.
  `gacalc.gl.grapher3d` plots in a right-handed system, and `gacalc.gl` leaves no
  program, mesh or texture current after it draws.
- **Why it waited** for the branch `lean-chains-from-gn-to-coordinates`: the maintainer
  wanted one release to carry both.
- **The consumers** were moved to 0.4.0 the same day, each on a branch of its own:
  Programming3DComputerGraphics, towersofhanoi, OpenGLSuperbibleV4Code and
  CodeTheClassics, all under github.com/billsix. The version alone needed no source
  change in any of them. PyOpenGL moved from 3.1.10 to 4.0.0 with it, the version gacalc
  is tested with.
