# Recheck the Hestenes and Sobczyk bibliography online

**Status:** blocked

**Blocked on:** the maintainer having internet access to check catalogues (WorldCat,
publisher, library records) against his copy.

**Recheck:** ask the maintainer whether he can look up the title online; if he can,
record what the catalogue says and compare it with the values below.

**Priority:** 7

**Difficulty:** 2

**Started:** 2026-12-30 (William Emerison Six <billsix@gmail.com>)

## BLUF

The banner of `tasks/sources/hestenes-sobczyk.toml` was entered from the maintainer's
hardcover copy on 2026-12-30, with no internet check. When internet is available, verify
those values against a catalogue record and correct the banner if the copy's printing
differs from the first edition. Done = `publisher`, `year`, `isbn` and `citation`
confirmed against a catalogue, or corrected with the source of the correction recorded.

## Context

Read first:

- `tasks/sources/hestenes-sobczyk.toml` — banner currently: D. Reidel Publishing
  Company, year 1984, ISBN `90-277-1673-0`, paperback reprint 1987 with ISBN
  `90-277-2561-6` recorded in the header comment.
- `tasks/hestenes-sobczyk-bibliography-and-pages.md` — "Answers received so far": the
  maintainer read "first published in 1984 in hardbound" from his copy (an earlier
  reading of 1943 was corrected by him to 1984), and has no internet access at the
  moment. The edition statement on the title page was still unanswered.
- `~/.config/crush/reference/external-source-outlines.md` — entry IDs never change;
  banner fields are free-form top-level keys.

## Goal

- Confirm or correct `publisher`, `year`, `isbn` and `citation` in
  `tasks/sources/hestenes-sobczyk.toml` against a catalogue record (WorldCat, a library
  catalogue, or the publisher), noting which record was used.
- If the catalogue disagrees with the copy (for example, the hardcover is a later
  printing than the first edition), enter the values for the copy the maintainer
  actually holds and record the distinction in the header comment.
- Settle the edition statement if the catalogue or the title page gives one; otherwise
  leave `edition` out.
- Run `python3 ~/.config/crush/reference/source_coverage.py hestenes-sobczyk` and
  confirm no problem lines.

## Plan

1. When the maintainer has internet, ask him (or fetch, if the session has network) a
   catalogue record for *Clifford Algebra to Geometric Calculus* by Hestenes and
   Sobczyk, hardbound, D. Reidel.
2. Compare publisher, year, ISBN and edition against the banner. Correct only where the
   record or the copy is unambiguous; record the source used.
3. Re-run `source_coverage` for `hestenes-sobczyk` and commit unsigned.

## Notes

- The values entered on 2026-12-30 came from the maintainer's copy only, per the
  decision that bibliographic details are entered from the copy, never from memory. This
  task is a check, not a rewrite from memory.
- Page verification (`page_verified`) belongs to
  `tasks/hestenes-sobczyk-bibliography-and-pages.md`, not here.
