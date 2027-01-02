# Book and notebooks: pages for the chains from the definition to coordinates

**Status:** the wedge page and notebook are drafted (2026-12-31); waiting for the
maintainer's revision (William Emerison Six <billsix@gmail.com>)

**Priority:** 5

**Difficulty:** 6

**Created:** 2026-12-31

**Source:** `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
"What to investigate" 5 and open question 8

**Depends on:** `tasks/archive/2026/12/31/lean-chains-grade-part-outer-wedge-dot.md`
(the first chains)

## BLUF

Give each Lean chain from `Gn` to coordinates its other two forms: a book page whose
`aligned` block has one `&=` line per `calc` step, and a companion notebook whose
`show_equal` has one step per line. Done when the wedge chain has a page and a notebook
that match its Lean proof step for step, and the place of such pages in the book is
recorded in `tasks/reference/book-outline.md`.

## Why this is not optional

The chains exist to help the maintainer write the book's proofs for a student who knows
coordinates and is being led to the coordinate-free form
(`tasks/reference/lean-for-gacalc.md`, "What these proofs are for"). A chain with no
page is a draft nobody reads. `CLAUDE.md`'s three-forms rule already said that a result
comes as Lean, symbolic Python and prose; the chains are no exception.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

Both were the agent's recommendations, which the maintainer took.

1. **The pages go in an appendix, "From the definition to coordinates",** one page per
   chain, cited from the page that first teaches the operation. Parts I to III stay free
   of anything the reader has not been taught, and each page there can point forward to
   its chain. Not inside Part IV.
2. **A page reads from coordinates up.** It starts at the calculation the student knows
   and ends at Hestenes' one line: the Lean chain read from its last step to its first.
   That is the order in which the student is led, and the compact form arrives last, as
   the relief. The notebook's `show_equal` runs in the same order as the page. The Lean
   stays as it is written, from the definition down; every step is an equality, so no
   second proof is needed.

## Context

Read first: `CLAUDE.md`, "Every piece of math comes in three forms" and "Book: one name
per operation, every version an equation, simple versions first";
`tasks/reference/lean-one-step-proof-chains.md` (the wedge chain; each step's comment is
the text of the right-hand column); `tasks/reference/lean-python-notebook-workflow.md`
(`twin:` tags are per theorem); `tasks/reference/equality-chain-layout.md`;
`tasks/reference/teaching-order-and-dependencies.md`.

The book teaches from the plane upward, coordinates first. A chain from `Gn` down is a
second reading of facts the reader already has, so it cannot sit in Parts I to III
without breaking "every construction uses only results taught before it".

## Plan

1. Add the appendix "From the definition to coordinates" to the book's toctree and to
   `tasks/reference/book-outline.md`, beside the appendix of reference notebooks, with
   the rule for a page from "Decisions" above.
2. Decide how a step is marked across the three forms. Proposed: the Lean step's
   comment, the page's right-hand text and the notebook step's label are the same
   sentence, and the page cites the Lean theorem by name; no per-step tag.
3. Write the wedge page and notebook from the Lean chain. `Gn`'s symbolic side in the
   notebook is `Gn.symbolic_multivector`; check that `show_equal` can show a sum over
   grades before promising it.
4. `make docs`, `make test`, and the proof graph (`python tools/check_proof_graph.py`).

## Not in this task

Any Lean; chains other than the first.

## The draft (2026-12-31)

`book/docs/wedge-from-the-definition.rst` and its notebook, in a new appendix, "From
coordinates to the definition". (The decision above named it "From the definition to
coordinates"; the title follows the direction the pages read in, and is one line of
`book/docs/index.rst` to change back.) The rule for such a page is in
`tasks/reference/book-outline.md`.

- **How a step is marked:** the words at the right of a line on the page are the comment
  on the Lean step, shortened; the page cites the Lean theorem by name, and there is no
  tag per step.
- **The page is in 𝒢₂, not `Gn`:** the notebook uses `g2`, whose results the reader has
  met. The Lean chain is `Gn.Dim2.outer_vec_coords`.
- **The page has one line per idea, not one per `calc` step.** The Lean writes the nine
  terms out and then removes eight; on the page that is one line, with the nine terms
  below it.

**Pages for the other chains** (scalar product, inner product, reverse, projection,
cross product) are not planned until the maintainer has read this one.

- **A second form of these chains exists:** `src/gacalc/everything/proofs_2d.py` and
  `proofs_3d.py` hold `wedge_in_coordinates` and `dot_in_coordinates`, with a reason on
  every line (`show_proof`). Whether this page's notebook uses such a call is question 2
  of `tasks/book-notebooks-readable-code-review.md`.
