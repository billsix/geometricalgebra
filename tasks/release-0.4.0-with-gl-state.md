# Release gacalc 0.4.0, the first with `gacalc.gl.gl_state`

**Status:** held by the maintainer until the Lean work on branch
`lean-chains-from-gn-to-coordinates` is merged (William Emerison Six
<billsix@gmail.com>, 2026-12-31)

**Priority:** 4

**Difficulty:** 2

**Created:** 2026-12-31

## BLUF

github.com/billsix/Programming3DComputerGraphics cannot use gacalc's GL state context
managers until a gacalc release carries `gacalc.gl.gl_state`; its
`tasks/gl-global-state-in-context-managers.md` is blocked on that. The maintainer makes
the release himself, after the Lean branch is merged. Done when PyPI serves 0.4.0, the
tag `v0.4.0` is pushed, and the book repository's blocked task has been told.

## Context

- **Who does what.** The agent stages the version bump and the changelog promotion when
  asked. The maintainer commits, runs `make release` (it uploads with his PyPI token and
  makes the tag) and pushes. No push credential enters a container.
- **What the release already has** (read 2026-12-31, at `master` `d60f523a`).
  `src/gacalc/gl/gl_state.py` is on `master`. `CHANGELOG.md`'s `[Unreleased]` holds the
  entries, two of them breaking: `gacalc.gl.grapher3d` plots in a right-handed system,
  and `gacalc.gl` leaves no program, mesh or texture current after it draws. `version`
  in `pyproject.toml` is `0.3.0`; the newest tag is `v0.3.0`.
- **Why 0.4.0.** The project is before 1.0, and `[Unreleased]` has breaking entries, so
  the minor number moves.
- **Why it waited.** The release could have been cut from `master` at `d60f523a`, from a
  second checkout; the maintainer chose to hold it until the Lean work is merged, so one
  release carries both. The Lean branch changes no version line and no changelog entry
  of its own so far; if it adds one, it goes under `[Unreleased]` before step 1.
- **How a release is made:** `CLAUDE.md`, "Dev workflow" (`make dist`, `make release`),
  and the rules on versions and changelogs in the versioning-and-changelogs.md reference
  document of github.com/billsix/runClaudeInContainer.

## Steps

1. **[AGENT, when asked] Stage the bump.** `version = "0.4.0"` in `pyproject.toml`, and
   `[Unreleased]` promoted to `## [0.4.0] — <date>` in `CHANGELOG.md`, with a new empty
   `[Unreleased]` above it. First diff the public surface since `v0.3.0` against the
   changelog (`git diff v0.3.0 -- src/gacalc`), so nothing breaking is missing. Check:
   `make format` exits 0 (it runs `tools/check_changelog.py`).
2. **[HOST, maintainer] Commit** the two files, signed.
3. **[HOST, maintainer] `make test-all-dims`** on that commit (about 1.5 hours). It
   generates 𝒢₁ to 𝒢₅, type-checks them, runs the suite and writes a stamp for the tree.
   **`make release` does not run these tests.** It only reads the stamp and stops with
   an error when the stamp is missing or is for another tree, so this step cannot be
   skipped. Not run on `d60f523a` or later as of 2026-12-31.
4. **[HOST, maintainer] `make release`.** It builds the sdist and wheel with all five
   dimensions, uploads to PyPI, and tags `v0.4.0`. PyPI rejects a version number that
   was ever used, so a failed upload after a partial one needs 0.4.1.
5. **[HOST, maintainer] Push** `master` and the tag to both remotes.
6. **[AGENT] Tell the consumer.** In github.com/billsix/Programming3DComputerGraphics:
   move the pin (`gacalc[gl]==` in `requirements.txt`, `gacalc==` in `constraints.txt`,
   and `GACALC_VERSION` in the `Dockerfile`, which must match), rebuild its image, and
   run the recheck in its `tasks/gl-global-state-in-context-managers.md`. The
   right-handed `grapher3d` and the GL state change are breaking for that repository's
   demos that import `gacalc.gl`: read its use of both before calling the pin move done.
7. **Archive this task.**
