# Hestenes and Sobczyk: confirm the bibliography and verify the pages

**Status:** in progress — bibliography and most pages answered, tagging still open

**Priority:** 5

**Difficulty:** 3

**Started:** 2026-12-30 (William Emerison Six <billsix@gmail.com>)

## BLUF

The outline in `tasks/sources/hestenes-sobczyk.toml` originally carried only authors and
title in its banner, and every harvested page was `page_verified = false`. The
maintainer read the bibliography and most pages from his hardcover copy on 2026-12-30:
the banner now holds D. Reidel, 1984, ISBN `90-277-1673-0`, and 11 of the 14 entries are
verified. Page 8 (parity) and equations 3.1 and 3.2 are still unverified, and the
tagging decision is still open. Done = the banner holds the confirmed bibliography, each
verified page has `page_verified = true`, the three equation-only entries have pages,
and the tagging decision is recorded.

## Context

Read first:

- `tasks/sources/hestenes-sobczyk.toml` — the outline: 14 entries, all `undecided`; 9
  page entries (pages 4, 5, 6, 8, 9, 13, 14, 18, 27) plus equations 2.9c, 3.1, 3.2, 3.6,
  3.7. Pages came from citations in `src/` and `tests/`; the book itself was not read
  until the maintainer checked them against his copy.
- `tasks/archive/2026/12/30/external-source-outline-hestenes-sobczyk.md` — "Follow-up":
  the bibliographic confirmation and the page verification, and tagging as a separate
  unit of work.
- `~/.config/crush/reference/external-source-outlines.md` — entry fields,
  `page_verified` (default `false`), and the rule that entry IDs never change when a
  page is corrected.
- `tasks/verify-textbook-lesson-pages.md` — the model workflow for reading pages from a
  copy and flipping `page_verified`.

## What was done

Answers arrived in two batches, each recorded as it came and applied before the next
batch:

1. **Bibliography** (from the maintainer's hardcover copy; no internet at the time). The
   publisher was entered as D. Reidel Publishing Company (Dordrecht/Boston/ Lancaster,
   Tokyo); the year as 1984, first published in hardbound (an earlier reading of 1943
   was corrected by the maintainer), reprinted 1987 in paperback; and the ISBNs as
   `90-277-1673-0` (hardbound, entered as `isbn`) and `90-277-2561-6` (paperback).
   `citation` was updated to match. The blocked follow-up task
   `tasks/hestenes-sobczyk-check-bibliography-online.md` was opened to recheck these
   values against a catalogue once the maintainer has internet.
2. **Pages and equations.** Grades were introduced on page 3, with the r-vector part and
   homogeneity on page 4; the reverse on page 5; the inner and outer products on page 6;
   orthogonality on page 9; the scalar product and magnitude on page 13; the cosine
   between arbitrary multivectors on page 14; projection, rejection, and the inverse of
   a product of mutually orthogonal vectors on page 18; the frame definition on page 27.
   Equation 2.9c was placed on page 20; equations 3.6 and 3.7 on page 28.
   `page_verified = true` was set on each confirmed page, and `page` was added to
   `eq-2-9c`, `eq-3-6` and `eq-3-7`. Page 8 (parity) and equations 3.1 and 3.2 (page 27
   as cited in the code) were not confirmed and stayed `page_verified = false`. No
   edition statement is printed in the maintainer's copy.
3. **Verification after each batch.** `source_coverage` for `hestenes-sobczyk` ran clean
   (14 entries, no problem lines), and the format gate was run before each commit.

## What remains

- Page 8 (parity) and equations 3.1 and 3.2: confirm against the copy and set
  `page_verified = true` only if read from it.
- Tagging: decide whether product files get `covers: hestenes-sobczyk/...` tags now, or
  the outline stays a pure index.
- The online bibliography recheck in
  `tasks/hestenes-sobczyk-check-bibliography-online.md`, blocked on internet access.

## Open questions

1. **Bibliography.** Answered in part (see "What was done"): publisher, year and ISBN
   entered; no edition statement is printed in the copy. The online recheck still has to
   confirm the values against a catalogue.
2. **Page verification.** Answered in part (see "What was done"): pages 4, 5, 6, 9, 13,
   14, 18 and 27 confirmed, as are equations 2.9c (page 20) and 3.6 and 3.7 (page 28).
   Still outstanding: page 8 (parity) and equations 3.1 and 3.2.
3. **Tagging.** Add `covers: hestenes-sobczyk/...` tags to the citing product files now,
   or keep the outline a pure index? (Recommendation: keep it a pure index — Position A
   — and tag in a separate unit of work; Position B is to tag now, while the book is in
   hand.)
