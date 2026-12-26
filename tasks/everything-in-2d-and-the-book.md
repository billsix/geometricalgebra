# The 2D notebook: take in the other notebooks, then compare it with the book

**Status:** approved (William Emerison Six <billsix@gmail.com>, 2026-12-26); starts
after `tasks/equality-chains-readable-layout.md`

**Priority:** 3

**Difficulty:** 7

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26. To be done by
Fable.

## BLUF

Two pieces of work on `notebooks/everything-in-2d.py`, each committed separately: bring
into it whatever the other notebooks teach about the plane that it lacks, then use its
order of ideas to judge the book's dependency graph and contents. Done means both
commits, and the book changed only as far as the maintainer agreed.

## Context

- `everything-in-2d.py` is the maintainer's reference, not a page of the book:
  everything taught in 2D, in order, symbolic, each claim with **Why** and **Check**.
  How it is written: `tasks/reference/demo-and-book-notebooks.md` (the "standalone
  notebook" paragraph) and `book-notebook-teaching-style.md`.
- The other notebooks are listed in `notebooks/README.md`.
- The book's graph of ideas is `book/docs/proof-dependencies.dot`, checked by
  `python tools/check_proof_graph.py`; the teaching order:
  `tasks/reference/teaching-order-and-dependencies.md`; the contents:
  `tasks/reference/book-outline.md`.
- Its plot values: `x` starts in the upper right and is rebound at two section heads
  (`tasks/archive/2026/12/26/everything-in-2d-x-per-section.md`).
- `tasks/equality-chains-readable-layout.md` changes how equalities look. It comes first
  (decided 2026-12-26, below): this notebook holds 109 of the 258 chains, and a passage
  added here is then written and rendered once, in the chosen layout.

## Plan

Make each a unit of its own, with its own commit (unsigned).

### 1. Take in the other notebooks

Read every notebook in `notebooks/`. List what each teaches that holds in the plane and
is missing from `everything-in-2d.py`, with where it would go; a topic that needs space
(3D and up) is listed as left out. Write the list in this doc, **show it to the
maintainer and wait**: he strikes what he does not want before anything is added. Then
add the topics that remain, in the notebook's own manner, each after everything it uses,
run every cell and look at each new figure. The list, with what was taken and what was
not and why, stays in this doc.

### 2. Compare the notebook's order with the book

Read the dependency graph and the contents, and set the notebook's flow of ideas beside
them. Write down where they differ: an order, a missing link, a topic the notebook
derives more simply, a page that would change. Say for each whether the book should
follow, and why. Show the maintainer that proposal and wait; change the graph and the
book only as agreed. The commit holds the proposal and whatever was agreed.

## Decisions

- A long topic (the frames and QR pages, the reciprocal frame) is taken into the 2D
  notebook in its plane version only (the agent's recommendation, which William Emerison
  Six <billsix@gmail.com> said to record, 2026-12-26).

- The equality-chains task is done first, and unit 1 stops after its list of missing
  topics for the maintainer to strike from (both the agent's recommendations, accepted
  by William Emerison Six <billsix@gmail.com>, 2026-12-26).

## Open questions

None.
