# Refresh the reference docs that have fallen behind the code

**Status:** approved 2026-12-26; not started

**Priority:** 5

**Difficulty:** 5

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §1.1, §1.2, §2.2 F18

## BLUF

Three reference docs are stale as a whole and a dozen more carry status text or claims
the code contradicts. Done means each states what is true today, in the present tense,
and the listed claims match the code.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- `tasks/reference/lean-ga-proof-architecture.md`: says 35 modules (42 exist); puts 𝒢₂'s
  product split in `Projection2D.lean` (it is in `G2.lean`; unfixed since the 2026-11-08
  review); contradicts itself on whether frames and `gn` are covered; a row count that
  does not match its rows; two table cells cut by a `|` inside backticks.
- `tasks/reference/book-outline.md`: says `proof-rotate` has no notebook and most
  companions are stubs; omits `preview-moving-a-triangle`.
- `tasks/reference/galgebra-comparison.md`: stale throughout (no `exp`, no reciprocal
  frames, Python 3.13, about 246 tests).
- Status text no longer true, and history narration: the list in §1.2.
- Claims the code contradicts: the list in §2.2 (generator line counts and flags, `Odd`
  gated on `n == 3`, the exception `i(a, b)` raises, `reject` used as an instance
  method, the eleven shaders, the annotation floor, timings and test counts).
- Orphans: nothing names `emacs-lsp-setup.md` or `gn-product-structure-options.md`.
  `[[slug]]` links without paths in five docs. mdformat-damaged text in five docs.
- Decisions in force that no reference doc holds (LEAD, phrase greps only): the
  four-part test for keeping a Lean theorem, "push the tag on its own", "no widgets", "a
  label prints its constants' values", the book-wide colour rule.
- The retired-rule passages are `tasks/reference-docs-still-teach-retired-rules.md`;
  `CLAUDE.md` is `tasks/trim-claude-md.md`.

## Plan

1. Rewrite the architecture doc's counts and tables from the tree
   (`ls proofs/GacalcProofs`, `python tools/check_lean_arch_doc_names.py`).
2. Rewrite the outline's status from `notebooks/README.md` and the toctree.
3. `galgebra-comparison.md` as question 1 decides.
4. Work through §1.2 and §2.2 item by item, reading the code for each.
5. Harvest the five decisions into the docs that own their topics, after confirming each
   in its archived task.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
- `tasks/reference/galgebra-comparison.md` is cut down to a short capability table and a
  link to github.com/pygae/galgebra.
