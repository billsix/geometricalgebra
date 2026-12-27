# Six reference docs narrate their history where they should state the present

**Status:** proposed — needs go-ahead

**Priority:** 7

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §1.2 F18

## BLUF

Six reference docs carry passages that tell what changed and when, or list issues that
are resolved, where a reference doc states what is true now. Done means each passage is
rewritten in the present tense or removed, with the history left to git and the archived
tasks.

## Context

- This is the part of `tasks/archive/2026/12/26/refresh-stale-reference-docs.md` that
  was not done: that task corrected the claims the code contradicts and the stale status
  lines, and left these longer rewrites.
- The passages, by the review's line numbers on 2026-12-26 (find each by its text):
  `tasks/reference/algebra-teaching-order.md` 126-154;
  `tasks/reference/code-generator-architecture.md` 69-71, 82-84, 175-183, 362, 371;
  `tasks/reference/generated-product-typing.md` 227-296;
  `tasks/reference/book-notebook-teaching-style.md` 303-317;
  `tasks/reference/frames-qr-and-reciprocal-frames.md` 140-244;
  `tasks/reference/book-and-docs-pipeline.md` 543-590 (its first item was rewritten).
- The rule: a reference doc describes the present; rationale that still explains the
  present stays, a dated account of what it used to be goes (the
  reference-doc-conventions.md doc of github.com/billsix/runClaudeInContainer).
- One more lead from the same review section: the figures draw a projection green and a
  rejection blue (`src/gacalc/epixscene/figures/`), and no reference doc or archived
  task records that as a rule. Whether it is one is the maintainer's to say.

## Plan

1. For each passage, keep the facts that are true today and the reasons that still
   explain them; cut the narration.
2. Check each kept claim against the code.

Gate: the format gate.

## Open questions

1. Is "projections green, rejections blue" a book-wide rule to write into
   `tasks/reference/book-and-docs-pipeline.md` ("Figure conventions"), or only a habit
   of the present figures? Recommendation: write it down as a rule.
