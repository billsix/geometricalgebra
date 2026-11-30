# Reference notebooks: lookup only, without the cells that show two things are equal

**Status:** decided, ready to implement — needs go-ahead to start
**Priority:** 4
**Difficulty:** 4
**Created:** 2026-11-30 (William Emerison Six <billsix@gmail.com>)
**Related:** `tasks/archive/2026/11/29/reference-notebooks-per-operation-replace-cheat-sheets.md` (the task
that created the pages), `tasks/reference/demo-and-book-notebooks.md` (their rules today)

## BLUF

The 18 reference notebooks (`notebooks/reference-*.py`) were scoped as lookup pages, not lessons, yet they
contain cells that demonstrate an identity by showing a difference cancel to zero. The maintainer does not
want those on a reference page (2026-11-30: "I don't care to see things cancel to know they are equal").
Study all 18 against their original scope, remove what does not belong, and write down what a reference
notebook contains from now on. Done = every page has been read and trimmed, the rule is in the docs, and
`make format`, `make check-notebooks`, `make test`, `make docs` pass.

## Context

- **The original scope** (`tasks/reference/demo-and-book-notebooks.md`, "reference notebook"): one
  operation per page; the form in every dimension and the gacalc call; a section for the plane and one
  for space; per kind of argument, the formula, the call on symbolic values, its output and a live figure;
  "Taught in" links last. Nothing there asks for a demonstration that two forms agree.
- **Where the checks came from:** the archived task's rule "Hand-written forms are checked, not trusted":
  where a page states a form gacalc does not print (one number times a vector; twice the projection minus
  the vector), it shows the form's difference from the computed value with `show_difference`. The check
  guards a hand-written formula against being wrong; the reader never needed to watch it. This task moves
  the guard into the test suite and takes it off the page.
- **Count on `master`, 2026-11-30:** 37 `show_difference(` cells in 13 of the 18 pages:
  `reference-dot-product` 5; `reference-geometric-product`, `reference-reflection`,
  `reference-wedge-product` 4 each; `reference-cross-product`, `reference-projection-rejection` 3 each;
  `reference-dual`, `reference-magnitude`, `reference-reciprocal-frame`, `reference-reverse`,
  `reference-rotation`, `reference-scalar-product-contractions` 2 each; `reference-exponential` 1. Recount
  with `bash -c "grep -c 'show_difference(' notebooks/reference-*.py"`: the branch
  `reference-figures-reverse-magnitude-product-and-labels` adds two more (in `reference-magnitude` and
  `reference-geometric-product`); they are removed here with the rest (decision 6).
- **Their shape:** a Markdown sentence that states an identity and ends "The difference between the two:"
  (or "The difference:"), then a code cell calling `show_difference(left, right)`. Removing the code cell
  leaves a sentence that has to be rewritten, not just cut.
- **Other lesson-like content to look for while reading each page:** term-by-term expansions
  (`show_mult` in `reference-geometric-product`), "predict, then run" prompts, derivation steps that
  build a result up instead of stating it, and intermediate values shown only to be compared.
- The identities themselves are proved elsewhere: on the teaching pages each page links under "Taught
  in", and in Lean (`proofs/GacalcProofs/`).
- The one-page card `book/docs/reference-card.rst` links to these pages row by row; a removed heading
  must not leave a dangling link.

## Plan

1. Read all 18 pages and make a table here: page, cell, what it shows, and keep / rewrite / remove / move
   to a test.
2. For each `show_difference` cell: add one assertion to the test suite that the hand-written form equals
   the computed value (a new `tests/test_reference_notebook_identities.py`, one test per page, each
   assertion commented with the page and heading it guards), then remove the cell from the page.
3. Rewrite the sentence before each removed cell as one formula line, followed by a link to the teaching
   page or Lean theorem that proves the identity. Where no proof exists yet, write the placeholder
   `(proof: to be written)` and list the identity in this document under "Identities without a proof"; none
   is expected.
4. Remove the term-by-term expansions (`show_mult` on `reference-geometric-product`) and any other lesson
   content found in step 1.
5. Where an equivalent form is a gacalc call a reader might want, the page may show that call and its
   output beside the operation's own (decision 3); it shows no difference between them.
6. Write the rule into the reference-notebook rules of `tasks/reference/demo-and-book-notebooks.md`, with
   one line in `CLAUDE.md`.
7. Gates and the book build; look at each page once in the built book for orphaned sentences, and check
   that no row of `book/docs/reference-card.rst` points at a removed heading.

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-30; each item lists every option that was on
the table.

1. **What replaces a removed check on the page?**
   - (a) The identity stays as one formula line in Markdown, with a link to the teaching page or Lean
     theorem that proves it. **Chosen**, with the maintainer's addition: where there is no proof yet, put
     a placeholder in; there should not be any such case.
   - (b) The identity goes too, unless it is the page's defining formula. Rejected.
2. **Where does the correctness check go?**
   - (a) Into the test suite, one assertion per hand-written formula. **Chosen**: the formulas stay
     guarded and the reader does not see the guard.
   - (b) A hidden cell in the notebook. Rejected.
   - (c) Nowhere. Rejected.
3. **May a page show the output of an equivalent form beside the operation's own output** (for example
   `R.reverse()` and then `b * a`)?
   - (a) No, only the operation's own call and output. Rejected.
   - (b) Yes, where the equivalent form is a gacalc call a reader might want. **Chosen.**
4. **Where does the rule live?**
   - (a) In the reference-notebook rules of `tasks/reference/demo-and-book-notebooks.md`, with one line in
     `CLAUDE.md`. **Chosen** (the maintainer left the choice to the recommendation).
   - (b) A new reference doc for reference notebooks alone. Rejected: the rules for these pages are
     already in that doc, and a second home would split them.
5. **Term-by-term expansions** (`show_mult` on `reference-geometric-product`):
   - (a) Remove them as lesson content. **Chosen.**
   - (b) Keep them, since that page is where the product rules are looked up. Rejected.
6. **The two checks the figure batch added** (`a * rej_a(b)` against `a ^ b` on `reference-magnitude`; the
   squared parts against the squared lengths on `reference-geometric-product`):
   - (a) Leave them for this task, so the figure batch stays as specified. **Chosen.**
   - (b) Have the figure batch drop them before it is merged. Rejected.

Earlier choices:

- **Demonstrating by cancellation** is what the pages did. Rejected by the maintainer, 2026-11-30: "I don't
  care to see things cancel to know they are equal."
- **Where the task was made:** on its own branch, `reference-notebooks-lookup-only`, apart from the figure
  batch, as asked. It must be rebased onto `master` after the figure batch is merged, because that batch
  edits several of the same pages.
