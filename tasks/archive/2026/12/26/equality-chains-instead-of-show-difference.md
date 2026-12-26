# Show equalities the way a written proof does

**Status:** done 2026-12-26

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26: "reevaluate how
you use show difference or whatever throughout the whole restructuredetext book and
notebooks, and have it use normal math derivation/proof of equality notations"; then "I
actually really like the underbrace numbering if you can use it to help with the
proofs", and "if you have to make the math proofs non-dynamic to make them the best,
that's fine. but for the notebooks ... the equality proofs will have to be dynamic".

## What was done

The notebooks had shown equality as `left − right = 0` (`show_difference`), with each
side simplified first. They now show a chain, `left = … = right`, computed from the
values: `gacalc.nbdisplay.show_equal`. Terms that cancel inside a side are written out
and numbered alike under braces, and a law's two sides (distributivity, associativity)
are numbered against each other. Where both sides print alike the calls carry names, and
the prose that announced "their difference" says the two are equal. The rule is in
`CLAUDE.md`, "Book: one name per operation", and
`tasks/reference/book-notebook-teaching-style.md`.

The book's hand-written proofs in `book/docs/*.rst` were already chains, so they were
left as they were.

## Decisions (the agent's unless said otherwise)

1. The braces stayed, as a step of the chain (the maintainer's wish).
2. `show_difference` and `show_cancellation` stayed in `nbdisplay`, unused here: they
   are released names that outside code may call.
3. A side too wide to print (the 4D and 5D expansions) is checked but not printed; its
   name stands for it.
4. A law's two sides are displayed one after the other, since together they are taller
   than a printed page.

## Checks

The format gate, the fast tests (2068 passed), basedpyright over `notebooks/` and
`make docs` (no equation or table past the margin) passed, and every notebook that calls
`show_equal` ran with no unequal chain. Not run: the slow tests and Lean.
