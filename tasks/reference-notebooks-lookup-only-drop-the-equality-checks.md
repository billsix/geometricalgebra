# Reference notebooks: lookup only, without the cells that show two things are equal

**Status:** proposed — needs go-ahead (open questions below)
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
- **Where the checks came from:** the archived task's line 69 told each page to state an alternative form
  and "show its difference from the computed value with `show_difference`". That instruction is what this
  task reverses.
- **Count on `master`, 2026-11-30:** 37 `show_difference(` cells in 13 of the 18 pages:
  `reference-dot-product` 5; `reference-geometric-product`, `reference-reflection`,
  `reference-wedge-product` 4 each; `reference-cross-product`, `reference-projection-rejection` 3 each;
  `reference-dual`, `reference-magnitude`, `reference-reciprocal-frame`, `reference-reverse`,
  `reference-rotation`, `reference-scalar-product-contractions` 2 each; `reference-exponential` 1. Recount
  with `bash -c "grep -c 'show_difference(' notebooks/reference-*.py"`: the branch
  `reference-figures-reverse-magnitude-product-and-labels` adds two more (in `reference-magnitude` and
  `reference-geometric-product`), see open question 5.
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

1. Read all 18 pages and make a table here: page, cell, what it shows, and keep / rewrite / remove.
2. Apply it, page by page: remove the equality demonstrations, and rewrite the sentence before each
   per open question 1.
3. Write the rule into `tasks/reference/demo-and-book-notebooks.md` (and a pointer per open question 3).
4. Gates and the book build; look at each page once in the built book for orphaned sentences.

## Options considered so far

- **Demonstrate by cancellation** (what the pages do now). Rejected by the maintainer, 2026-11-30.
- **Where to make the task:** on its own branch, apart from the figure batch in progress, as asked.

## Open questions

1. **What replaces a removed check?** (a) The identity stays as one formula line in Markdown, with a link
   to the teaching page or Lean theorem that proves it (recommended: a lookup page should still tell the
   reader the equivalent forms); or (b) the identity goes too, unless it is the page's defining formula.
2. **May a page show the output of an equivalent form next to the operation's own output?** For example
   `R.reverse()` and then `b * a`, so the two printed results can be compared by eye. (a) No: only the
   operation's own call and output (recommended, it is the stricter reading of "lookup"); or (b) yes,
   where the equivalent form is a different gacalc call a reader might want.
3. **Where does the rule live?** (a) In the reference-notebook rules of
   `tasks/reference/demo-and-book-notebooks.md`, with one line in `CLAUDE.md` (recommended); or (b) a new
   reference doc for reference notebooks alone.
4. **Term-by-term expansions** (`show_mult` on `reference-geometric-product`): (a) remove them as lesson
   content (recommended); or (b) keep them, since that page is where the product rules are looked up.
5. **The two checks the figure batch is adding** (`a * rej_a(b)` against `a ^ b` on `reference-magnitude`;
   the squared parts against the squared lengths on `reference-geometric-product`): (a) leave them for
   this task, so the batch stays as specified (recommended); or (b) have the batch drop them before it is
   merged.
