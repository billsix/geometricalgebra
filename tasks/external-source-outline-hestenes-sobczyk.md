# A third external source outline: Hestenes and Sobczyk, *Clifford Algebra to Geometric Calculus*

**Status:** proposed — needs go-ahead (and answers to the Open questions below)

**Priority:** 5

**Difficulty:** 4

**Started:** 2026-12-30 (William Emerison Six <billsix@gmail.com>)

## BLUF

Search the Python code for every reference to Hestenes and Sobczyk, *Clifford
Algebra to Geometric Calculus*, especially the ones carrying a page number or an
equation number, and put what is found in a third `tasks/sources/<key>.toml`
outline, following the scheme already used for `pearson-geo` and `im-geo`.
Done = the outline exists with stable entry IDs, the survey that produced it is
kept as an audit trail, `/source-coverage <key>` runs clean, and the
`CLAUDE.md` "External sources" pointer names the new file. Tagging product
files with `covers:` is a separate decision (Open question 4), not assumed.

## Context

Read first:

- `~/.config/crush/reference/external-source-outlines.md` (the shared
  convention: outline in `tasks/sources/<key>.toml`, coverage derived by
  `source_coverage.py`, never stored; entry IDs are permanent short names,
  never numbers or pages).
- `tasks/sources/pearson-geo.toml` and `tasks/sources/im-geo.toml` (the two
  worked examples; note IM's `url` field and Pearson's `page` /
  `page_verified`).
- `tasks/archive/2026/11/27/external-source-outline-pearson-geometry.md` and
  `tasks/archive/2026/12/01/external-source-outline-illustrative-mathematics-geometry.md`
  (how each file was built and tagged).
- `CLAUDE.md`, "External sources the book reads" — currently lists only the
  two high-school sources.

Initial survey (2026-12-30, `git grep -n -i "hestenes|sobczyk" -- '*.py'`):

- 98 mentions across `src/`, `tests/`, `tools/`, `notebooks/`; about 60 in
  `src/`, `tests/` and `tools/` once `make_orthogonal_frame_hestenes*` and
  Lean `twin:` names are set aside.
- 19 full-title citations ("Hestenes and Sobczyk, *Clifford Algebra to
  Geometric Calculus*, page N" or `p. N`): 17 in `src/gacalc/base.py`
  (pages 4, 5, 6, 8, 9, 13, 14, 18), 1 in `src/gacalc/frame.py` (p. 27),
  and 2 in `tests/test_frame.py` (p. 27). Every page cited is in the range
  4–27.
- Equation references without a page: `frame.py:244` (eq-3.2),
  `frame.py:582` (eqs 3.6 and 3.7), `base.py:3184` (Eq. 2.9c).
- `tools/gen_specialized.py` mentions Hestenes only for notation and the
  grade-0-excluding dot product — no page numbers. The generated
  `g1.py`/`g2.py`/`g3.py` are gitignored build artifacts: search the
  generator, never the generated files.
- No other source in the repo currently has an outline; this would be the
  first one for a book the library itself is implemented from (see
  `CLAUDE.md`: "Many methods cite the page/equation number they implement").

Copyright: the book is all rights reserved. An outline holds titles, numbers,
page numbers and own-words summaries only — never its definitions, theorem
statements, equations' statements, examples or figures. Equation *numbers*
(e.g. "3.7") are bare listings, as lesson numbers are for Pearson.

## Goal

- A survey of every Python reference to the book, with page/equation numbers,
  kept under `tasks/adhoc/external-source-outline-hestenes-sobczyk/`.
- `tasks/sources/<key>.toml` in the established format, banner stating
  provenance and what may be added, entries with stable IDs.
- `/source-coverage <key>` reporting the new entries with no problem lines.
- The `CLAUDE.md` external-sources pointer updated to name the third file.

## Plan

1. **Survey.** `git grep -n -i "hestenes|sobczyk"` and
   `git grep -n "Clifford Algebra to Geometric Calculus"` over `*.py`,
   excluding the gitignored generated modules. For each hit, record
   file, line, the citing function or docstring, and any page or equation
   number. Save the discovery command and the hit list as
   `tasks/adhoc/external-source-outline-hestenes-sobczyk/` (relative paths,
   per the ad-hoc script rules); a substantive script goes there too.
   Classify each hit: page citation, equation citation, bare mention
   (notation, "Hestenes dot", naming), or Lean `twin:` name (not a citation).
2. **Decide the entry shape** from the Open questions, then group the
   citations into entries. Start from what the code actually cites (pages
   4–27 and equations 2.9c, 3.1–3.7); do not invent chapters or sections
   the code does not support, and do not read the book to fill gaps the
   maintainer has not asked for. A partial outline is valid.
3. **Write the TOML.** Banner: bibliographic details confirmed from the
   maintainer's copy (Open question 5), provenance of each field, licence
   note. Entries: `id`, `title`, `number` (chapter/section/equation as
   applicable), `page` with `page_verified = false` unless the maintainer
   read it from his copy, `summary` in the project's own words, `decision`
   only where stated. `entered = <today>`.
4. **Verify.** Run
   `python3 ~/.config/crush/reference/source_coverage.py <key>` (or
   `/source-coverage <key>`); fix every problem line (duplicate or malformed
   ID, `skip` without `reason`, citation of a non-existent entry).
5. **Docs.** Update the `CLAUDE.md` external-sources paragraph. Do not add a
   hand-kept coverage column anywhere.
6. **Stage** the TOML, the adhoc audit trail, and the `CLAUDE.md` change by
   path.

## Open questions

1. **Key:** `hestenes-sobczyk` (both authors, matches the citation form in
   the code) or `hestenes` (shorter; the code also says "the Hestenes
   inner product", "Hestenes' notation")? Recommendation:
   `hestenes-sobczyk`.
2. **Entry granularity:** chapters/sections only, with pages on the
   sections; or also one entry per cited equation (2.9c, 3.1, 3.2, 3.6,
   3.7)? Recommendation: sections plus equation entries only where the code
   cites an equation by number, since those are the citable units.
3. **Search scope:** `src/` + `tests/` + `tools/` only (the maintainer said
   "the python source"), or also `notebooks/*.py` (5 bare mentions, no page
   numbers)? Recommendation: survey all four, but build entries from the
   `src/`/`tests/` citations and record notebook mentions in the survey
   only.
4. **Tagging:** convert the existing prose citations in docstrings into
   `covers: <key>/...` comments, add `covers:` alongside them, or leave the
   docstrings alone and let the outline be a pure index until a page or
   notebook is written against it? Recommendation: leave the docstrings
   alone for now; the outline first, tagging when a new unit of work
   touches a citation.
5. **Bibliography and page verification:** confirm edition, publisher,
   year and ISBN from the maintainer's copy before the banner is written,
   and treat every page harvested from the code as `page_verified = false`
   until he checks it? Recommendation: yes on both; do not enter
   bibliographic details from memory.

## Notes

- A new entry is "not addressed" until a product file tags it or a task
  cites it on a `**Source:**` line — adding the outline changes no status
  elsewhere.
- If the maintainer later reads pages from his copy, correct `page` and set
  `page_verified = true` the way `tasks/verify-textbook-lesson-pages.md`
  does for Pearson; entry IDs never change with such corrections.
- This task does not change any citation in `src/`, `tests/`, `tools/` or
  `notebooks/`; that is Open question 4's decision, if it is taken.
