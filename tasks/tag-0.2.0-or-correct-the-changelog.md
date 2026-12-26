# No `v0.2.0` tag, and the 0.1.1 tag has no `v`

**Status:** proposed — needs go-ahead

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

## Context

- Checked on 2026-12-26 with `git tag --sort=v:refname` and the PyPI JSON API. Tags:
  `0.0.2`, `0.0.3`, `0.1.1` (no `v`), `v0.0.4` … `v0.0.20`, `v0.3.0`.
- The 0.2.0 release record: `tasks/archive/2026/12/22/release-0.2.0.md`.
- `[0.3.0]` is dated 2026-12-25 in the changelog; tag `v0.3.0` is dated 2026-12-24.
- Rules: github.com/billsix/runClaudeInContainer
  `tasks/reference/versioning-and-changelogs.md`.

## Plan

1. Find the commit each release was built from: the commit that set `version = "0.2.0"`
   in `pyproject.toml` (`git log -S'version = "0.2.0"' -- pyproject.toml`), and compare
   its tree with the PyPI sdist if in doubt.
2. Print for the maintainer: `git tag v0.2.0 <sha>`, and if he wants it
   `git tag v0.1.1 0.1.1^{}`, with the push commands. A pushed `v*` tag starts
   `lean.yml` on that old commit; say so beside the command.
3. Or, if he prefers no new tags: reword the changelog sentence to say which versions
   have tags.
4. Correct the `[0.3.0]` date or leave it, as he says.

## Open questions

1. Tag `v0.2.0` now (the agent's recommendation), or reword the changelog sentence?
2. Add a `v0.1.1` tag beside `0.1.1`?
