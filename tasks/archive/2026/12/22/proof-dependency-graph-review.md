# Re-check the proof dependency graph against the pages and the Lean proofs

**Completed:** 2026-12-22 (William Emerison Six <billsix@gmail.com>, overnight batch;
the maintainer asked the agent to answer the questions itself)

**Priority:** 4

**Difficulty:** 5

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

The maintainer found `book/docs/proof-dependencies.dot`, the graph on the book's first
page, much more complicated than he expected, and asked whether it was still accurate
after the Lean work since 2026-11-17 and what is needed when. Every arrow was checked
against the page and notebook that build the result; the graph was corrected; the first
page now shows a simpler graph derived from it, one box per page; the full graph moved
to its own page with a list of what each result needs; and a check tool keeps the graph
consistent. Durable rules and findings:
`tasks/reference/teaching-order-and-dependencies.md`.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-22; answered by the agent at the maintainer's request)

1. **Accuracy is checked against the page's construction** (the page text and its
   notebook's calls), with the Lean proofs as corroboration. Where Lean takes another
   route, the graph follows the page and the difference is recorded (in the reference
   doc, "Where the Lean route differs"), not drawn.
2. **The first page gets a simpler graph, derived from the one hand-kept file.** As
   built: one box per page, titled as the page is, with only the solid arrows between
   pages after a transitive reduction. The full graph, dashed checks included, moved to
   a new page, `book/docs/proof-dependencies.rst`, linked from the first page. Grouping
   by page (instead of marking a headline result per page) needed no extra attribute and
   gives each box the title a reader sees in the table of contents.
3. **"What's needed when"** is on that page, generated from the graph: one item per
   result in teaching order, its page, what it is built from, what it is checked
   against, and its Lean theorems (from a new `lean=` node attribute). It was a
   `list-table` first; the PDF ran long Lean names up to 30 pt into the next column, so
   it became a bullet list, which wraps.
4. **A check, advisory:** `tools/check_proof_graph.py`. Wiring it into a gate is the
   proposed `tasks/wire-proof-graph-check-into-make-docs.md`.
5. **Lean-only results get no node;** the new page lists them by Lean file.

## What was done

- **Inventory.** For each node: the page's text and its cross-references (every `:doc:`
  and `:eq:` that points at another page, extracted mechanically), the notebook's gacalc
  calls, and the Lean file's imports and cited theorems.
- **Edges changed** (full graph; each is a direct use the page makes):
  - Rotation by an angle → Rotation is a product: dashed → solid (`geometric-product`
    derives `x * R` from `eq-rotate-formula`).
  - Rejection → The dual of a plane: removed, replaced by Projection and rejection in
    space → The dual of a plane (the rejection there is in space).
  - Added: Projection in space → Cross product (`proof-cross` reuses
    `proof-projection-3d`'s two rotations); → Mirror in a plane (proj and rej onto a
    plane and along the normal); → Frames (`frame-qr-3d` orthogonalizes in space).
  - Added: Dot and wedge ⇢ Reflection, dashed (the page calls its product form "a
    check"); Dot and wedge → Frames (the coefficients are dot products).
  - Added: Rotation is a product → The dual (`I * I = −1` and the basis products); Angle
    and area → The dual (`cos(θ) = 0` from `eq-angle-measure`); Rotation is a product →
    Product in space (the multiplication rules, term by term).
  - Added: Dual of a plane → Reciprocal frame (theorem 2: a face's dual is perpendicular
    to it); Product in space → Angle in any dimension (the product splits into dot and
    wedge there); Frames → Angle in any dimension (its last section takes the height
    from `frames-qr`).
  - Part III: added Step 1 → Step 4 (the quarter turn as a product) and Step 3 → Step 4
    (`eq-bootstrap-from-projection-cos-sin`). Step 3 ⇢ Step 6 stayed dashed: Step 6
    shows its product equals Step 3's definition.
- **Nodes added:** `orthogonal` (u · v = 0, rej ⊥ a, Pythagoras, an orthogonal frame;
  built from Angle and area, projection, rejection; feeds Frames) and
  `blade-square-sign` (built from Rotation is a product; feeds The dual of a plane).
  Relabelled: Rotation is a product (adds `e₁₂ * e₁₂ = −1`), the base cases and
  projection in space (both name rejection too), Dot and wedge (one page,
  `product-from-projection`). No node for `notation` (no result) or the preview pages
  (rule 6).
- **Counts.** Before: 31 nodes, 57 edges (48 solid, 9 dashed). Full graph after: 33
  nodes, 76 edges (67 solid, 9 dashed). First page after: 27 boxes, 36 edges, all solid;
  Part III became a plain chain.
- **Tool.** `tools/check_proof_graph.py` (doctests for every function) checks pages,
  teaching order (including file order within a page) and that every `lean=` name is a
  declaration in `proofs/GacalcProofs/`; `--write-views DIR` writes
  `proof-dependencies-pages.dot` and `proof-dependencies-needs.inc`.
  `entrypoint/docs.sh` runs the write mode into the gitignored `book/docs/_generated/`.
  `pyproject.toml` lets the tool print (T201).
- **Book.** `book/docs/index.rst` draws the by-page view, with a new paragraph saying
  what an arrow means and linking the new page; `proof-dependencies` joined the
  "Reference" toctree.
- **Docs.** The reference doc gained the tool, the generated views, the node rules,
  "Where the Lean route differs" and "Known gaps in the teaching order"; `CLAUDE.md`,
  `tasks/reference/book-outline.md` and the `conf.py` comment were updated.

## Found and not fixed

- Part II uses the angle between vectors in space (`dual-3d`'s cosines, `proof-cross`'s
  `|a| * |b| * sin(θ)`) before `angle-in-any-dimension` defines it. Proposed:
  `tasks/angle-in-space-used-before-its-page.md`.
- `three-dimensions` and `frames-qr` are placeholder pages; their nodes rest on their
  notebooks.
- `tools/check_math_overflow.py` did not report the first build's table overflow (up to
  30 pt): it classifies a box by the `.tex` lines it spans, and a cell's lines inside a
  `longtable` hold `varwidth`, not the word `longtable`, so the boxes counted as text,
  which never fails the build. A table elsewhere could overflow the same way unseen. Not
  fixed here (outside this task's scope); recorded in
  `tasks/reference/book-and-docs-pipeline.md`.

## Verification

- `python tools/check_proof_graph.py`: 33 results, 67 solid and 9 dashed edges,
  consistent. Its doctests (9) pass under `pytest --doctest-modules`; `ruff check`,
  `ruff format --check` and `ty check` are clean on it, run by name in the container
  (`make shell-exec`; the worktree's `.git` is outside the mount, so `make format`'s
  `git ls-files` steps would skip files). `tools/check_annotations.py` reports only loop
  targets for it (exempt). Markdown was formatted by name with mdformat.
- The book was built with `make shell-exec SCRIPT=entrypoint/docs.sh` on the existing
  full image (the Dockerfile is unchanged), not `make docs`: the shared build lock was
  held by another agent's `make ci-local FULL=1`. It passed, with the overflow check: 0
  equations or tables more than 10 pt too wide, 0 boxes too tall; no overfull box in the
  new chapter; no warning from `index.rst` or `proof-dependencies.rst`. The 48 "Missing
  character U+007F" lines in the LaTeX log are on pages before 360, earlier than the new
  chapter (page 557).
- The rendered first-page SVG (converted to PNG and looked at) has 27 boxes and 36
  arrows; the full graph's SVG has 76 arrows.
