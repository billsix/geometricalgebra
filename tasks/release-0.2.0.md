# Prepare the gacalc 0.2.0 release

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2026-12-22,
overnight batch)

**Priority:** 3

**Difficulty:** 2

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

## BLUF

Stage the next gacalc release for the maintainer to tag and publish: bump
`pyproject.toml` to 0.2.0 and promote `[Unreleased]` to `## [0.2.0] — 2026-12-22`. Done
means the release commit exists on branch `release-0.2.0`, the changelog covers every
public name removed since 0.1.1, and `make ci-local FULL=1` (which includes the Lean job
GitHub runs on `v*` tags) passes. Tagging and publishing (`make release`) stay the
maintainer's.

## Context

- Why now: github.com/billsix/Programming3DComputerGraphics
  `tasks/check-gacalc-g-from-real-returns-scalar.md` is blocked on a gacalc release
  carrying `G.from_real` returning `Scalar` (commit `7d17ff3f`, archived task
  `tasks/archive/2026/12/04/scalar-to-from-real-in-generated-code.md`). PyPI's newest is
  0.1.1, the version that project pins.
- Why 0.2.0, not 0.1.2: `[Unreleased]` holds breaking changes (`G.from_real`'s return
  type, the `symbolic_multivector` symbol names, `Odd_3` renamed `Odd`, the
  `float_close_to_zero` default, tightened validation); pre-1.0, breaking means `0.Y.0`.
- The procedure the 0.1.1 release followed: commit `591b7938` (bump + promote, a
  one-paragraph summary under the version heading); `CLAUDE.md` "make dist → make
  upload-test → make release"; `tools/check_changelog.py` checks the version has a
  heading.

## Plan

1. Reconcile the changelog against the public surface since 0.1.1:
   `tasks/adhoc/release-0.2.0/removed_public_names.py 591b7938` lists public names gone
   from the tracked modules.
2. The release commit: version bump, promote `[Unreleased]`, a summary paragraph.
3. `make ci-local FULL=1`.

## Open questions

None (the maintainer asked for this release to be made ready, 2026-12-22).
