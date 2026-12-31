# Book and notebooks: pages for the chains from the definition to coordinates

**Status:** approved (William Emerison Six <billsix@gmail.com>, 2026-12-31), not
started; it was parked for a few hours the same day on the agent's recommendation, which
the agent withdrew

**Priority:** 5

**Difficulty:** 6

**Created:** 2026-12-31

**Source:** `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
"What to investigate" 5 and open question 8

**Depends on:** `tasks/lean-chains-grade-part-outer-wedge-dot.md` (the first chains);
the maintainer's answers to the two questions at the end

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

1. Record the maintainer's choice of place and of direction (the two questions at the
   end).
2. Decide how a step is marked across the three forms. Proposed: the Lean step's
   comment, the page's right-hand text and the notebook step's label are the same
   sentence, and the page cites the Lean theorem by name; no per-step tag.
3. Write the wedge page and notebook from the Lean chain. `Gn`'s symbolic side in the
   notebook is `Gn.symbolic_multivector`; check that `show_equal` can show a sum over
   grades before promising it.
4. `make docs`, `make test`, and the proof graph (`python tools/check_proof_graph.py`).

## Not in this task

Any Lean; chains other than the first.

## Open questions

1. Where do the pages go: (a) an appendix, "From the definition to coordinates", one
   page per chain, cited from the page that first teaches the operation, or (b) inside
   Part IV, beside the material of `notebooks/displaymv.py`? Recommended: (a); Parts I
   to III stay free of anything the reader has not been taught, and each page there can
   point forward to its chain.
2. Which way does a page read: (a) from coordinates up, starting at the calculation the
   student knows and ending at Hestenes' one line (the chain read from the bottom), or
   (b) from the definition down, as the Lean is written? Recommended: (a); it is the
   order in which the student is led, and the compact form arrives last, as the relief.
