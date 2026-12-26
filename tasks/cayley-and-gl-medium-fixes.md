# Cayley graph and `gl` toolkit: accepted bad input and silent no-ops

**Status:** approved 2026-12-26; not started

**Priority:** 6

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2 F15

## BLUF

Five faults in `src/gacalc/cayleygraph.py`, `cayleyscene.py` and `src/gacalc/gl/` let a
wrong picture or a crash through without a message. Done means each raises or is
handled, with a test where no display is needed.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- `CayleyGraph` rejects only directed cycles: a diamond is accepted and `path(a, d)`
  returns the first route found, though the docstring says "the unique morphism".
- `cayleyscene.ndc_tree` shows only the first edge of a multi-edge inverse path; a
  placement spanning two edges dies unpacking.
- `matrix_stack` mutators called on a derived stack do nothing, silently, the case
  `_not_a_stack` exists for.
- A plotted function that raises kills the grapher (`src/gacalc/gl/grapher2d.py`,
  `grapher3d.py`, which catches three exception types and lets `AttributeError` and
  `OverflowError` through).
- LEAD, needs a real window: a zero framebuffer height divides by zero (`cayley_gl.py`,
  `labels.py`). Not reproduced here; guard it anyway.
- Read first: `tasks/reference/gl-toolkit.md`. Related open tasks:
  `tasks/imgui-ids-for-labels-from-data.md`,
  `tasks/named-basis-vectors-step-3-graphers.md`.

## Plan

1. Tests for the graph, the tree and the stack (no display needed).
2. Reject an undirected cycle in `CayleyGraph`, or drop "unique" from the docstring
   (question 1).
3. Raise from the derived-stack mutators; show the error text in the grapher in place of
   the curve; guard the zero height.
4. The maintainer checks the two graphers on a display.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
- `CayleyGraph` rejects any second route between two nodes, matching its docstring's
  "unique morphism".
