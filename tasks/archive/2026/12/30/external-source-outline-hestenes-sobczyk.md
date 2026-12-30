# A third external source outline: Hestenes and Sobczyk, *Clifford Algebra to Geometric Calculus*

**Status:** done 2026-12-30

**Priority:** 5

**Difficulty:** 4

**Started:** 2026-12-30 (William Emerison Six <billsix@gmail.com>)

## BLUF

The Python code was surveyed for every reference to Hestenes and Sobczyk, *Clifford
Algebra to Geometric Calculus*, and what was found was put in a third
`tasks/sources/hestenes-sobczyk.toml` outline, following the scheme already used for
`pearson-geo` and `im-geo`. The outline was built with 14 stable entry IDs, the survey
was kept as an audit trail, `/source-coverage hestenes-sobczyk` ran clean, and the
`CLAUDE.md` "External sources" pointer named the new file. Bibliography and page
verification were left to a follow-up task, since the book itself was not read.

## What was built

- `tasks/sources/hestenes-sobczyk.toml` — 14 entries, all `undecided`, no `skip`: one
  per cited page (4, 5, 6, 8, 9, 13, 14, 18, 27) and one per equation cited by number
  (2.9c, 3.1, 3.2, 3.6, 3.7). Titles and summaries are the project's own words,
  describing what the citing method computes; each entry's `note` records the citing
  file and line. Every harvested page was entered `page_verified = false`.
- The survey audit trail, `tasks/adhoc/external-source-outline-hestenes-sobczyk/` —
  `discover.sh` (the exact `git grep` discovery commands, relative paths), `hits.txt`
  (the full 98-hit list), and `classification.md` (each hit classified as page citation,
  equation citation, bare mention, or name-only `make_orthogonal_frame_hestenes*` / Lean
  `twin:`). The trail was removed once the task was archived; it is in git history
  (commit `0111291b`).
- `CLAUDE.md` — the external-sources paragraph now names `hestenes-sobczyk` as a third
  source, outlined only from the page and equation citations in `src/` and `tests/`.

## Decisions applied (William Emerison Six <billsix@gmail.com>, 2026-12-30)

1. **Key:** `hestenes-sobczyk`, both authors, matching the citation form in the code.
2. **Entry granularity:** one entry per cited page (as a section-level entry), plus one
   entry per equation the code cites by number (2.9c, 3.1, 3.2, 3.6, 3.7). No chapter or
   section titles were invented; the book was not read.
3. **Search scope:** all four of `src/`, `tests/`, `tools/` and `notebooks/` were
   surveyed; entries were built from the `src/`/`tests/` citations only. Notebook
   mentions are in the survey only.
4. **Tagging:** no prose citation in any file was changed, and no `covers:` tag was
   added. The outline was left as a pure index until a new unit of work touches a
   citation.
5. **Bibliography and page verification:** the banner carried only authors and title;
   edition, publisher, year and ISBN were entered only once the maintainer confirmed
   them from his copy. Every harvested page was `page_verified = false`.

## Verification

- `python3 ~/.config/crush/reference/source_coverage.py hestenes-sobczyk` reported 14
  entries, all `not-addressed` (no tags exist yet, per Decision 4), 11 page numbers
  unchecked, and no problem lines; exit 0.
- The TOML parsed with `tomllib`; all 19 full-title page citations and all 5 equation
  citations were represented.

## Follow-up

`tasks/hestenes-sobczyk-bibliography-and-pages.md` took the two open items: the
bibliography was entered from the maintainer's hardcover copy (D. Reidel, 1984, ISBN
`90-277-1673-0`), and 11 of the 14 entries were verified against the copy (pages 4, 5,
6, 9, 13, 14, 18, 27; equations 2.9c on page 20 and 3.6 and 3.7 on page 28). Page 8
(parity) and equations 3.1 and 3.2 remained unverified, the tagging decision remained
open, and an online bibliography recheck was opened as the blocked task
`tasks/hestenes-sobczyk-check-bibliography-online.md`.
