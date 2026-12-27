# No `v0.2.0` tag, and the 0.1.1 tag has no `v`

**Status:** waiting on the maintainer: his `v0.2.0` tag and pushes on the host

**Priority:** 4

**Difficulty:** 1

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §8.3 F9

## BLUF

PyPI has 0.1.1, 0.2.0 and 0.3.0. The repository has no tag for 0.2.0, and the 0.1.1 tag
is `0.1.1` without the `v`, so the Lean workflow (which runs on `v*` tags) never ran for
it. `CHANGELOG.md` says "versions match the `git` tags and PyPI releases". Done means
the tags and that sentence agree. Tagging and pushing are the maintainer's; the agent's
part is finding the commits and printing the commands.

## Start here (cold start)

- Nothing of this task is started: no code, test or page has changed for it.
- Branch off `master` (which holds the 2026-12-26 review batch and the fixes for
  follow-ups F2, F4, F5 and F8), commit unsigned (`git commit --no-gpg-sign`), run the
  format gate before each commit, and `make ci-local` before asking for the merge.
- Run project code in the container: `make shell-exec EXPOSE_PORT= CMD="..."`. The
  everyday tests are `make shell-exec EXPOSE_PORT= CMD='pytest -m "not slow" -q'` (2245
  passed, 2 skipped on 2026-12-27).
- `make ci-local` leaves a lean image tagged `gacalc:latest`. Tag the full image first
  (`podman tag localhost/gacalc:latest localhost/gacalc:full-before-ci-local`) and tag
  it back afterwards, or ePiX and Lean are missing from later runs.
- The gate tools are pinned in `constraints.txt` (`ty` 1.5.0, `ruff` 0.17.8, `pytest`
  9.2.0).
- The agent's part of step 1 is done (2026-12-27): the 0.2.0 release commit is
  `290db534` ("Release 0.2.0: version bump and changelog", 2026-12-22), where
  `pyproject.toml` first says `version = "0.2.0"`; 29 commits later `95bdb9ab` sets
  0.3.0. Not compared with the PyPI sdist.
- Tagging and pushing are the maintainer's, on the host. An agent never pushes and no
  push credential enters a container.

## Context

- Checked on 2026-12-26 with `git tag --sort=v:refname` and the PyPI JSON API. Tags:
  `0.0.2`, `0.0.3`, `0.1.1` (no `v`), `v0.0.4` … `v0.0.20`, `v0.3.0`.
- The 0.2.0 release record: `tasks/archive/2026/12/22/release-0.2.0.md`.
- `[0.3.0]` is dated 2026-12-25 in the changelog; tag `v0.3.0` is dated 2026-12-24.
- Rules: github.com/billsix/runClaudeInContainer
  `tasks/reference/versioning-and-changelogs.md`.

## Plan

1. Done: the release commit is found (see "Start here").
2. The maintainer runs the three commands in decision 1 on the host.
3. Done 2026-12-27: the `CHANGELOG.md` sentence and the `[0.3.0]` date are edited
   (decisions 2 and 3).
4. Confirm `git tag --sort=v:refname` lists `v0.2.0`, then write the done-record and
   archive the task.

## Decisions

1. **The maintainer tags `v0.2.0`; the changelog sentence stays.** (William Emerison Six
   <billsix@gmail.com>, 2026-12-27; the agent's recommendation, accepted.) On the host:

   ```
   git tag v0.2.0 290db534
   git push github v0.2.0
   git push origin v0.2.0
   ```

   The pushed `v*` tag starts `lean.yml` on that commit; `make ci-local FULL=1` passed
   its Lean job on the release commit (`tasks/archive/2026/12/22/release-0.2.0.md`).

2. **No `v0.1.1` tag.** A new `v*` tag would start `lean.yml` on a November commit for
   no gain. The `CHANGELOG.md` sentence now names the three tags without a `v`: `0.0.2`,
   `0.0.3` and `0.1.1` (`v0.0.4` to `v0.0.20` have it). (William Emerison Six
   <billsix@gmail.com>, 2026-12-27; the agent's recommendation, accepted.)

3. **`[0.3.0]` is dated 2026-12-24 in `CHANGELOG.md`**, the date of tag `v0.3.0` and its
   commit; it said 2026-12-25. (William Emerison Six <billsix@gmail.com>, 2026-12-27;
   the agent's recommendation, accepted.)

## Open questions

None. The task is archived once the tag exists (`git tag --sort=v:refname` shows
`v0.2.0`).
