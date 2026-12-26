# The PDF build logs "Missing character: U+007F in FreeSerif/B"

**Status:** proposed — needs go-ahead

**Priority:** 8

**Difficulty:** 3

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §9.2 F19;
`tasks/archive/2026/11/17/notebook-text-vector-notation-matches-output.md`

## BLUF

Every `make docs` logs "Missing character: U+007F in FreeSerif/B", 39 times in November
and 151 by 2026-12-01. Four task records note it and none traced it. Done means the
cause is known and either fixed or recorded as harmless with the evidence.

## Context

- The log: `output/gacalc/geometry2.log` after `make docs`.
- The 2026-11-17 record's reading: U+007F is the math font's skew character, which
  lualatex uses to place an accent over a bold letter, and the bold text font has no
  such glyph. The count grows with the number of accented bold vectors on the pages.
- Unknown: whether any accent is misplaced in the PDF because of it.
- The font setup: `book/docs/conf.py` and `tasks/reference/book-and-docs-pipeline.md`;
  the shared notes on missing glyphs are in github.com/billsix/runClaudeInContainer
  `tasks/reference/sphinx-book-conventions.md`.
- `CLAUDE.md` requires the accent outside the bold (`\vec{\mathbf{a}}`) for a related
  reason.

## Plan

1. Build a three-line LaTeX file that reproduces the message with the book's preamble.
2. Compare the accent's position with and without a font that has the glyph.
3. Fix the preamble (a `\skewchar` setting or a bold math font) or record the finding in
   the pipeline doc.
