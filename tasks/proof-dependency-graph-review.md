# Re-check the proof dependency graph against the pages and the Lean proofs

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2026-12-22,
overnight batch)

**Priority:** 4

**Difficulty:** 5

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

## BLUF

`book/docs/proof-dependencies.dot`, the graph on the book's first page of which result
builds on which, was drawn 2026-11-17 and patched by hand since; 25 commits have changed
`proofs/` since then (42 Lean files). The maintainer finds the graph much more
complicated than he expected. Done means: every edge is checked against what the page's
construction (notebook, and the Lean proof that mirrors it) actually calls; wrong and
missing edges are fixed; the first page shows a graph a reader can follow; and a
per-result "what it needs, and when it is first available" table exists.

## Context

- The rules the graph encodes, its update procedure and the teaching order:
  `tasks/reference/teaching-order-and-dependencies.md`. A solid arrow `X -> Y`: `Y`'s
  construction uses `X`; dashed: `Y` is only checked against `X`.
- The graph is drawn by `.. graphviz:: proof-dependencies.dot` in `book/docs/index.rst`
  (`sphinx.ext.graphviz`, SVG; `book/docs/conf.py`).
- The Lean side: `proofs/GacalcProofs/*.lean` and its reference docs
  `tasks/reference/lean-ga-proof-architecture.md`, `lean-for-gacalc.md`,
  `lean-python-notebook-workflow.md`. The Lean `import` graph and each theorem's used
  lemmas are mechanical evidence of what builds on what (they can also differ from the
  book's order on purpose: Lean proves some things by a different route).
- Commits since the graph was drawn that changed proofs or book order include `46f058f1`
  ("prove by the reason the book gives"), `66f33533`, `46c5822c`, `2a5881aa` ("theorems
  the book needs, and proofs that follow its pages"), `64499bb0` (`Gn`, the angle
  formulas in any dimension).

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-22; the maintainer asked the agent to answer these itself and log the reasons)

1. **What "accurate" is checked against:** the construction each page teaches (its
   notebook's calls and the page text), with the Lean proofs as corroborating evidence.
   Reason: the graph describes the book's teaching order (rule 1 of the reference doc),
   and a Lean proof may take a different route than the page; where the Lean route
   differs, the graph follows the page and the difference is recorded in the
   done-record, not drawn.
2. **The first page gets a simpler graph; the full one moves to its own page.** The
   first page shows only solid edges after transitive reduction (an arrow implied by a
   longer path is dropped; Graphviz's `tred` does this) and only the results a chapter
   is named for. The full graph, dashed checks included, goes on a reference page linked
   from the first one. Reason: the maintainer's complaint is readability; a transitive
   reduction removes edges without removing any dependency, and the checks (dashed) are
   detail a first-time reader does not need. If one hand-kept `.dot` can serve both (the
   simpler view derived from it during the docs build), keep one source: two hand-kept
   graphs would drift.
3. **"What's needed when":** a table on the full graph's page (or in the reference doc):
   one row per result, its page, its direct prerequisites, and whether a Lean theorem
   proves it (by name). Reason: answers the maintainer's question in a form that can be
   checked row by row.
4. **A check, not only a redraw:** `tools/check_proof_graph.py` verifies that every
   node's page exists and that the teaching order (the toctrees in
   `book/docs/index.rst`) is a topological order of the solid edges (no result used
   before its page). It is advisory: run it in this task and document it; wiring it into
   `make docs` is a follow-on task (proposed — needs go-ahead). Reason: house rule, a
   promoted tool is proposed for a gate, not wired in silently.
5. **Lean-only results** (proved in Lean but not taught as a named result on a page) get
   no node. Reason: the graph is the book's; the table in decision 3 lists them
   separately so nothing is hidden.

## Plan

1. Inventory: for each node, read its page and notebook (`notebooks/*.py`) and list what
   the construction calls; for each Lean file, its imports and which book result its
   theorems state.
2. Compare with the graph; fix edges; add missing nodes for named results added since
   2026-11-17 (e.g. the `notation` chapter, `angle-in-any-dimension`, the preview page's
   rule 6 says previews add none).
3. Write the check; run it.
4. The simpler first-page view and the full page; build the book (`make docs`) and check
   both render.
5. Update `tasks/reference/teaching-order-and-dependencies.md`.

## Open questions

None (answered above).
