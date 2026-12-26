# Trim `CLAUDE.md` and correct what it says

**Status:** approved 2026-12-26; not started

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §1.2, §2.2 F18

## BLUF

The project `CLAUDE.md` is 1,001 lines, read every session; it repeats three reference
docs, keeps resolved items, and has several claims the tree contradicts. Done means it
holds rules and pointers only, each claim below is corrected, and nothing a session
needs is lost (moved, not deleted).

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- Repeats reference docs: the ePiX section (near 620-659), notation (773-842),
  coordinates (894-937).
- A resolved item under known issues (near 983); a "Future directions" bullet marked
  built (991); a malformed bold (682).
- Wrong: "~1,600 tests" twice (2,077 passed for `make test` on 2026-12-26); "a 7 GB
  image" beside "17.1 GB"; "~27 min" beside "about 32"; "every `book/docs/proof-*.rst`
  has a companion notebook" (`proof-dependencies.rst` has none); "the base image has no
  git" (`entrypoint/install-mdformat.sh` installs `git-core`); "float-in, float-out" for
  `magnitude` with no `Gn` exception; the module layout omits names in `functions.py`
  and `frame.py`.
- `README.md` calls `CLAUDE.md` the canonical coding standard; the standard is
  `tasks/reference/python-coding-standard-gacalc.md`. `type-annotation-exemptions.md`
  and `conditional-refactoring-rules.md` cite `CLAUDE.md` subsections that no longer
  exist.
- A previous trim: `tasks/archive/2026/09/14/trim-claude-md.md`. The open issues rule:
  resolved items are removed, not annotated.

## Plan

1. Move each repeated section's unique content into its reference doc; leave the rule
   and a pointer.
2. Correct the claims; prefer a pointer to a number that will drift.
3. Fix the three docs that cite sections by name.
4. Read the result top to bottom once as a new session would.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
