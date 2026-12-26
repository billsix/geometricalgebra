# Notation slips and developer text on reader pages

**Status:** approved 2026-12-26; not started

**Priority:** 7

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.6, §3.7, §3.8 F22 F23

## BLUF

Notebooks, figure labels and a few book pages break the notation rules (function
application without parentheses, products by juxtaposition, an argument that is not one
name, unit vectors with an arrow), and several notebooks show developer text to the
reader. Done means the listed sites follow the rules and the reader pages point at
nothing under `tasks/` or `tests/`.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- The sites are in §3.6 (inside the record's notation-rule fence, so a sweep skips the
  record itself), §3.7 and the code-rule and Markdown items of §3.8.
- The figure helper `product_triangle` in `src/gacalc/epixscene/frame_scene.py` draws
  the slip onto three reference pages; `src/gacalc/epixscene/figures/frame_qr_2d.py`
  labels unit vectors with an arrow.
- Book pages: the title of `one-dimension.rst` uses a middle dot for multiplication;
  `rotation-from-vectors.rst` and `proof-dependencies.rst` use a Unicode symbol for the
  algebra's name where other pages use LaTeX; em dashes are dense on five of the oldest
  pages; `reference-card.rst` names the frame differently from the proof page.
- Developer text: `tasks/reference/…` and `tests/…` pointers in nine notebooks, a dated
  sanction note in `displayvectorcalc.py`, history in `displaygraded.py`.
- The rules: `CLAUDE.md` (notation) and
  `tasks/reference/book-notebook-teaching-style.md`. The maintainer's voice pass will
  rewrite much of the book's prose, so this matters most for the notebooks and figures,
  which that pass does not touch.
- Lean doc comments are in `tasks/lean-cleanups-after-the-2026-12-26-review.md`.

## Plan

1. Save the discovery greps and their output under
   `tasks/adhoc/notation-sweep-notebooks-and-figure-labels/`.
2. Fix by hand, a notebook at a time, re-running each.
3. Fix the two figure helpers; `make docs`; look at the three pages.
4. For each developer pointer, say the thing in the reader's terms or delete it.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
