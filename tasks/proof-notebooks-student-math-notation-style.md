# Every proof gets a student-followable Python notebook that renders math notation

**Status:** in progress — decisions recorded 2026-12-08.

This is an **umbrella initiative**: a convention plus a **backfill** of the existing proofs.
Standing preference from William Emerison Six <billsix@gmail.com> (2026-10-29).

**Priority:** 5 (valuable, not blocking)

**Difficulty:** 6 (small per notebook, but there are many proofs to backfill — see the
backlog)

**Scope narrowed (William Emerison Six <billsix@gmail.com>, 2026-11-16):** the *style*
half of this task (how a proof notebook reads, and upgrading the existing
proof-companion notebooks) moved to
`tasks/archive/2026/11/16/book-notebooks-teaching-style-sweep.md` (done), under the
standard in `tasks/reference/book-notebook-teaching-style.md`. This task keeps only the
**backfill**: every proof gets a companion notebook, written to that standard. Open
question 2 below is answered by the move (the sweep upgrades the existing ones).

## BLUF

The maintainer wants **every proof** to have a companion **Python notebook that a
student can read, follow, print, and check off** — where the Python is only the *engine*
and the **rendered output is ordinary math notation** (LaTeX/MathJax), walking the
derivation **step by step** with the intermediate pieces shown explicitly (e.g. a
product expanded into its **pairwise term products, each printed as math**). Scope is
**not** future-only:

- **every proof that exists right now gets one** (a backfill of the current corpus);
- **every update to an existing proof gets one** (add it if missing, refresh it if
  present);
- **every proof added in the future gets one.**

This doc captures the preference, the convention to adopt, and the backlog to work
through.

## Context

This is the **umbrella** for the proof-notebook work. Its children:

- done 2026-11-18: the reference doc stating the Lean → symbolic test → student notebook
  method and its purpose (the *why*), `tasks/reference/lean-python-notebook-workflow.md`
  (record
  `tasks/archive/2026/11/18/reference-doc-lean-workflow-and-proof-notebooks.md`);
- done 2026-11-18: the *how*. Notebooks are checked by Lean, not generated from it, and
  `gacalc.nbdisplay.show_cancellation` shows the cancellation (prototype
  `notebooks/displayproofs.py`; record
  `tasks/archive/2026/11/18/investigate-lean-to-python-proof-notebooks.md`).

**Shared requirement** (the maintainer, 2026-09-30; both children used to state it): a
proof notebook shows the **cancellation**, not a bare `0`. Lay the two expansions out
term by term with labels, and mark matching `+t`/`−t` pairs with LaTeX
`\underbrace{…}_{cancel}`, through a `show_cancellation` display helper beside
`show_mult` (`src/gacalc/nbplotutils.py`). myst_nb/MathJax render `\underbrace`.

The model trio for a finished proof is `book/docs/proof-projection.rst` +
`notebooks/proof-projection.py` + `proofs/GacalcProofs/StandardPosition.lean`
(`CLAUDE.md` › "Every piece of math comes in three forms").

## What the maintainer asked for (verbatim intent)

- "I want all proofs ... to have python notebooks that do the same thing, symbolically,
  in a way that a student can understand and follow, and print out and check stuff off
  as they verify it."
- "find notebooks I made that take multiplications, and show the pairwise
  multiplications, that print them all out in markdown in the notebook. that's the style
  I want, for students to learn from."
- "the output formulas should be normal math notation that a student can understand. So
  the python is just there to drive the math notation for a student."
- Scope correction: "it's not every future proof, it's every proof that exists right now
  gets one, and every update to an existing proof gets one, and ones added in the future
  get one."

## The style, from existing exemplars (read these first)

- **`notebooks/displaygraded.py`** — the clearest model of the *rendering* style: a
  `show(*values)` helper displaying each value as **LaTeX** via `IPython.display.Math` +
  `_repr_latex_()` (the student sees `A:\quad <math>`, not a Python repr), and a
  **Markdown multiplication table of pairwise products** built with
  `display(Markdown(...))` (around lines 217–223) — the "print the pairwise
  multiplications out in markdown" pattern the maintainer named.
- **`notebooks/proof-projection.py`** (+ `proof-cross.py`,
  `proof-rotate-from-a-to-b.py`) — the existing proof-companion notebooks: they
  re-derive a chapter's result symbolically and check it. The target style **upgrades**
  these so the intermediate steps render as math, not just a final `.simplified() == …`
  check.
- The trio model named in `CLAUDE.md` ("Every piece of math comes in three forms"):
  `book/docs/proof-projection.rst` + `.../notebooks/proof-projection.py` +
  `proofs/GacalcProofs/StandardPosition.lean`.

## Style requirements (what "student-followable" means here)

1. **Output is math notation; Python is the driver.** Every displayed result is
   LaTeX/MathJax (via `_repr_latex_()` / `Math` / `Markdown`), reading like the textbook
   — never a bare value or `print()`.
2. **Show the steps, term by term.** Expand the derivation into its pieces and render
   each — a product as its table/sum of **pairwise blade products**, a distribution
   per-term — so each step is independently checkable, not one opaque equality.
3. **Printable and checkable.** Reads top-to-bottom as a worksheet a student can print;
   each verifiable step is phrased so the student can tick it off (an explicit "✓ check:
   …" / checkbox markdown item).
4. **Symbolic and general** where possible (the `sym_vec*` vectors), with the
   cross-construction `(a − b).simplified() == 0` idiom where `==` would be structural.
5. **Cite the Lean theorem** it mirrors, by name, so the three forms cross-reference.

## Backlog (the current corpus, measured 2026-10-29)

- **32 Lean proof files** under `proofs/GacalcProofs/`.
- **4 book proof-chapters**: `proof-projection.rst`, `proof-cross.rst`,
  `proof-rotate-from-a-to-b.rst`, `proof-rotate.rst`.
- **3 existing proof-companion notebooks**: `proof-projection.py`, `proof-cross.py`,
  `proof-rotate-from-a-to-b.py` — so **`proof-rotate.rst` has no companion notebook
  yet**, and the 3 that exist predate this style (to be upgraded to the full
  math-notation / step-by-step form).

The gap between **32 Lean proofs** and **3–4 book proofs** is why the *granularity*
question below must be settled before enumerating the backfill as step-tasks.

## Proposed adoption (needs go-ahead)

- **Refine the `CLAUDE.md` "Every piece of math comes in three forms" convention** so
  form 2 (symbolic Python) explicitly means a **student-followable,
  math-notation-rendering** worksheet in the style above — and record that **every proof
  (existing, updated, or new) carries one** (dropping the current "not a backfill order"
  caveat for this specific form). Point at this doc for the detail.
- **Backfill as step-tasks** once granularity is set: one per proof needing a notebook,
  plus upgrading the 3 existing ones; track against the backlog here.
- **Lift the shared display helpers** (`show`, `kind`, the pairwise product-table
  builder), today defined inside `displaygraded.py`, into an importable place so every
  proof notebook reuses them.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-08)

1. **Granularity: one notebook per book proof page** (named results a student studies),
   not one per Lean file. Measured 2026-12-08: the book has six proof pages
   (`proof-cross`, `proof-projection`, `proof-projection-3d`, `proof-reciprocal-frame`,
   `proof-rotate-from-a-to-b`, `proof-rotate`), and every one but `proof-rotate.rst` has
   a companion notebook. The backfill is therefore `notebooks/proof-rotate.py`.
2. **The existing proof notebooks are upgraded in place** — already done by the
   2026-11-16 teaching-style sweep (`tasks/archive/2026/11/16/book-notebooks-teaching-style-sweep.md`).
3. **Shared helpers are lifted into an importable module.** The product table and the
   cancellation display already live in `gacalc.nbdisplay` (`show_mult`,
   `show_difference`, `show_cancellation`); the two left inside
   `notebooks/displaygraded.py`, `show` and `kind`, move there too.
