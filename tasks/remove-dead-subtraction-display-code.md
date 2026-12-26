# Remove the dead subtraction-display code and `gacalc.nbplotutils`

**Status:** approved 2026-12-26; not started

**Priority:** 6

**Difficulty:** 2

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2, §4.3, §9.2 F15

## BLUF

`src/gacalc/nbdisplay.py` still holds `show_cancellation`, `show_difference` and four
helpers that no notebook calls and that draw the display the chain rule retired;
`gacalc.nbplotutils` has been deprecated for two releases with no notebook using it.
Done means both are gone, the module docstring describes `show_equal`, and the changelog
says so.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- Confirm no caller:
  `git grep -n "show_cancellation\|show_difference\|nbplotutils" -- src tests notebooks book examples tools`.
- `nbplotutils` is deprecated in its docstring only (no `DeprecationWarning`); it is in
  `book/docs/api.rst` and has tests (12 of 22 names covered).
- The maintainer decided on 2026-12-26 that this task removes `nbplotutils` in the next
  release, which is already a breaking one (`CHANGELOG.md` `[Unreleased]`).
- Docs that mention them: `tasks/reference/demo-and-book-notebooks.md`,
  `book-notebook-teaching-style.md`, `book-and-docs-pipeline.md`, `CLAUDE.md`'s module
  layout, `README.md`.

## Plan

1. Delete the dead functions and rewrite the `nbdisplay` module docstring.
2. Delete `src/gacalc/nbplotutils.py`, its tests and its `api.rst` entry; drop
   matplotlib from the dependencies if nothing else imports it
   (`git grep -n matplotlib`).
3. `CHANGELOG.md` `[Unreleased]`: Removed, breaking.
4. Update the docs that name them.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
