# Prepare the gacalc 0.2.0 release

**Completed:** 2026-12-22 (William Emerison Six <billsix@gmail.com>; prepared overnight,
not tagged or published)

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

## What was done

The release commit (`Release 0.2.0: version bump and changelog`) bumped `pyproject.toml`
from 0.1.1 to 0.2.0 and promoted `[Unreleased]` to `## [0.2.0] — 2026-12-22`, with a
summary paragraph naming the changes a caller is most likely to hit. It was made for
github.com/billsix/Programming3DComputerGraphics
`tasks/check-gacalc-g-from-real-returns-scalar.md`, which is blocked on a gacalc release
carrying `G.from_real` returning `Scalar` (commit `7d17ff3f`); that project was left
unchanged, at the maintainer's request.

- **0.2.0, not 0.1.2:** the release carries breaking changes (`G.from_real`'s return
  type, `symbolic_multivector`'s symbol names, `Odd_3` renamed `Odd`, the
  `float_close_to_zero` default, tightened validation); before 1.0, breaking means
  `0.Y.0`.
- **The changelog was reconciled against the public surface since 0.1.1** with a
  one-shot script (`removed_public_names.py`, run from a scratch directory and not
  committed) that compared the public top-level and method names of every tracked
  `src/gacalc` module at `591b7938` (the 0.1.1 release commit) with the tree. It found
  four names the changelog did not mention: the 2026-11-25 naming-and-scope sweep
  (`552ce368`) had nested `gacalc.gl.cayley_gl.gui_button` and
  `rectangular_prism_lines`, `gacalc.gl.grapher2d.build_basis_shaft` and the deprecated
  `gacalc.nbplotutils.generategridlines` into their one caller. A `### Removed` entry
  records them as breaking. No project of the maintainer's imports them
  (Programming3DComputerGraphics keeps its own `generategridlines`). Names under
  `gacalc.gl._pipeline` are private and were left out. The script did not compare
  signatures or the generated modules; their changes are the generator's, already in the
  changelog.

## Verification

- `tools/check_changelog.py` passes; `CHANGELOG.md` is mdformat-clean (only the new
  lines were rewrapped).
- `make ci-local FULL=1` on the release commit: PASS `checks.yml:format`, `test`,
  `generated`, `notebooks`, and `lean.yml:lean`, the job GitHub runs on `v*` tags.
  Caveat: in a git worktree the container's Markdown format step cannot run git, so the
  changed Markdown was checked with mdformat by name.

## What was left to the maintainer

The steps handed over were: merge `release-0.2.0`, then on the host: `make dist`,
optionally `make upload-test`, then `make release` (build, upload, tag `v0.2.0`), and
push the tag on its own (`git push github v0.2.0`; a push of more than three tags starts
no workflow). After 0.2.0 is on PyPI, Programming3DComputerGraphics's blocked task can
be rechecked.

As of 2026-12-26 the repository has no `v0.2.0` tag (0.3.0 is tagged); that is
`tasks/archive/2026/12/31/tag-0.2.0-or-correct-the-changelog.md`.
