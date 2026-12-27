# Book: write the placeholder pages `hook` and `three-dimensions`, and `frames-qr`'s prose

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 5

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §9.2 F19; the review's §3.1

## BLUF

Two pages a reader meets early are one-line placeholders, and one page is figures with
no prose. Done means each has its text, in the book's manner, and `make docs` passes.

## Context

- `book/docs/hook.rst` is the first page of the book: "Placeholder — content to come.
  Open with what geometric algebra lets you do — before any definitions."
- `book/docs/three-dimensions.rst` opens Part II: "Placeholder — content to come. The
  second half of the book: restart from the geometric product in 3D."
- `book/docs/frames-qr.rst` has a `TODO prose` comment where its sections' text belongs;
  its notebooks (`notebooks/frame-qr-2d.py`, `frame-qr-3d.py`) hold the material.
- The other placeholders (`multiplication`, `trigonometry`, `sets`,
  `interactive-calculator`) and the other `TODO prose` sections (`vector-addition`,
  `projection`, `relative-graph-paper`, `projection-rejection-3d`) are listed in the
  review's §3.1 and are not in this task.
- What each page is for: `tasks/reference/book-outline.md`. Voice and notation:
  `tasks/reference/book-notebook-teaching-style.md`, `CLAUDE.md`. The preview notebook
  `notebooks/preview-moving-a-triangle.py` already shows results before explaining them;
  the hook should not repeat it.
- `book/docs/trigonometry.rst` carries two `covers:` tags on a one-line placeholder, so
  `/source-coverage` counts those entries as covered. Remove the tags until the page has
  content, or write the page.

## Plan

1. Draft `hook` and `three-dimensions` from the outline; draft `frames-qr`'s prose from
   its notebooks.
2. Mark each with the book-wide draft note for the maintainer's voice pass.
3. Fix the `trigonometry` tags.
4. `make docs`.

## Open questions

1. Should the agent draft these pages for a later voice pass (the agent's
   recommendation), or does the maintainer write them himself?
