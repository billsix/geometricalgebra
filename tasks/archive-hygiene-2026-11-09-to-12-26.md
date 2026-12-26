# Archive hygiene for 2026-11-09 to 2026-12-26

**Status:** approved 2026-12-26; not started

**Priority:** 8

**Difficulty:** 3

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §10 F25

## BLUF

The archive since the previous review is sound in form, with a handful of docs never
rewritten into done-records, six superseded decisions with no note, and stale pointers.
Done means the items in §10 are corrected. It matters before the next history squash,
when two cited SHAs would dangle.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- Not rewritten into done-records:
  `tasks/archive/2026/11/09/generalize-sandwich-other-grades.md`, four docs of
  2026-11-30, a live "Owed" section in
  `tasks/archive/2026/11/25/apply-2026-11-06-naming-and-scope-rules.md` and in
  `tasks/archive/2026/12/22/release-0.2.0.md`; leftover Priority and Difficulty lines in
  24 docs.
- Superseded with no note: the six decisions in §10.2.
- About 30 `tasks/<slug>.md` pointers in 20 docs name tasks since archived; 12 docs cite
  `book/docs/notebooks/*.py` (moved 2026-11-19).
- SHAs `cb74f2c` and `968eec6` in
  `tasks/archive/2026/11/17/notebook-text-vector-notation-matches-output.md` are
  unreachable objects.
- `tasks/archive/2026/12/14/remove-gnupg-mount.md` blames 151 `ty` diagnostics on an
  unpinned `ty`, which was pinned by then (LEAD).
- Before each "Owed" list is dropped, check whether the owed thing was done; if not, it
  goes to the maintainer or a task, not the bin.
- Conventions: github.com/billsix/runClaudeInContainer
  `tasks/reference/task-doc-conventions.md`.

## Plan

1. Save the discovery greps under `tasks/adhoc/archive-hygiene-2026-11-09-to-12-26/`.
2. Rewrite the listed docs into one past-tense voice.
3. Add a one-line "Superseded by" note, with the later task's path, to each of the six.
4. Repoint the stale paths; repoint or drop the two SHAs.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
