# Hestenes and Sobczyk: confirm the bibliography and verify the pages

**Status:** in progress — bibliography and most pages answered, tagging still open

**Priority:** 5

**Difficulty:** 3

**Started:** 2026-12-30 (William Emerison Six <billsix@gmail.com>)

## BLUF

The outline in `tasks/sources/hestenes-sobczyk.toml` (built by
`tasks/archive/2026/12/30/external-source-outline-hestenes-sobczyk.md`) originally
carried only authors and title in its banner, and every harvested page was
`page_verified = false`. This task closes those two gaps once the maintainer reads them
from his copy of the book, and settles whether product files get
`covers: hestenes-sobczyk/...` tags. Done = the banner holds the confirmed bibliography,
each verified page has `page_verified = true`, the three equation-only entries have
pages, and the tagging decision is recorded.

## Context

Read first:

- `tasks/sources/hestenes-sobczyk.toml` — the outline: 14 entries, all `undecided`; 9
  page entries (pages 4, 5, 6, 8, 9, 13, 14, 18, 27) plus equations 2.9c, 3.1, 3.2, 3.6,
  3.7. Pages came from citations in `src/` and `tests/`; the book itself was not read.
- `tasks/archive/2026/12/30/external-source-outline-hestenes-sobczyk.md` — "Still open":
  the bibliographic confirmation and the page verification, and tagging as a separate
  unit of work.
- `~/.config/crush/reference/external-source-outlines.md` — entry fields,
  `page_verified` (default `false`), and the rule that entry IDs never change when a
  page is corrected.
- `tasks/verify-textbook-lesson-pages.md` — the model workflow for reading pages from a
  copy and flipping `page_verified`.

## Goal

- Banner: edition, publisher, year and ISBN entered exactly as printed in the
  maintainer's copy, and `citation` updated to match.
- Pages: each of 4, 5, 6, 8, 9, 13, 14, 18, 27 confirmed against the copy and
  `page_verified = true` set; pages added for `eq-2-9c`, `eq-3-6` and `eq-3-7` (cited by
  number only, no page in the code).
- Tagging: decision recorded — either `covers:` tags added to the citing product files,
  or the outline stays a pure index.
- `/source-coverage hestenes-sobczyk` still runs clean afterwards.

## Plan

1. Collect the maintainer's answers to the Open questions below. Answers may arrive in
   parts; record each as it comes and do the part it unlocks.
2. Enter the confirmed bibliography in the banner. Do not enter anything from memory; an
   unanswered field stays out.
3. Correct any page that differs from the code's citation and set `page_verified = true`
   only on pages actually read from the copy. Add `page` (and `page_verified`) to
   `eq-2-9c`, `eq-3-6` and `eq-3-7` when their pages are known. Entry IDs do not change.
4. Apply the tagging decision from Question 3, if Position B.
5. Run `python3 ~/.config/crush/reference/source_coverage.py hestenes-sobczyk` and
   confirm no problem lines; run the format gate before committing.

## Answers received so far (William Emerison Six <billsix@gmail.com>, 2026-12-30)

- **Publisher:** D. Reidel Publishing Company (Dordrecht/Boston/Lancaster, Tokyo);
  entered as `publisher`.
- **Year:** first published 1984 in hardbound (the maintainer's copy is the hardcover);
  reprinted 1987 in paperback. Entered as `year = 1984`. The year was read from the
  copy, not checked online; `tasks/hestenes-sobczyk-check-bibliography-online.md`
  rechecks it when the maintainer has internet.
- **ISBN:** `90-277-1673-0` (hardbound, entered as `isbn`) and `90-277-2561-6`
  (paperback).
- **Edition statement:** none printed in the maintainer's copy ("it doesn't that I
  see"). No `edition` field entered; the online recheck in
  `tasks/hestenes-sobczyk-check-bibliography-online.md` handles it when the maintainer
  has internet.
- **Pages (Question 2, answered in part):** confirmed against the copy — grades
  introduced on page 3, with the r-vector part and homogeneity on page 4; the reverse on
  page 5; the inner and outer products on page 6; orthogonality on page 9; the scalar
  product and magnitude on page 13; the cosine between arbitrary multivectors on page
  14; projection, rejection, and the inverse of a product of mutually orthogonal vectors
  on page 18; the frame definition on page 27. Equation 2.9c is on page 20; equations
  3.6 and 3.7 are on page 28. Not confirmed: page 8 (parity) and equations 3.1 and 3.2
  (page 27 as cited in the code) — those entries stay `page_verified = false`.
  `page_verified = true` set on the confirmed pages and `page` added for equations 2.9c,
  3.6 and 3.7.
- **Tagging (Question 3):** not yet answered.

## Open questions

1. **Bibliography.** Answered in part (see "Answers received so far"): publisher, year
   and ISBN entered; only the edition statement is still outstanding. (Recommendation:
   verbatim from the copy.)
2. **Page verification.** Answered in part (see "Answers received so far"): pages 4, 5,
   6, 9, 13, 14, 18 and 27 confirmed, as are equations 2.9c (page 20) and 3.6 and 3.7
   (page 28). Still outstanding: page 8 (parity) and equations 3.1 and 3.2.
   (Recommendation: verify each page; flip `page_verified = true` only for pages read
   from the copy.)
3. **Tagging.** Add `covers: hestenes-sobczyk/...` tags to the citing product files now,
   or keep the outline a pure index? (Recommendation: keep it a pure index — Position A
   — and tag in a separate unit of work; Position B is to tag now, while the book is in
   hand.)
