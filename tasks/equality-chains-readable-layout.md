# Lay out long equality chains so a student can tell the sides apart

**Status:** in progress (go-ahead from William Emerison Six <billsix@gmail.com>,
2026-12-26, on branch `readable-equality-chains-and-2d-notebook`)

**Priority:** 2

**Difficulty:** 6

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26. To be done by
Fable.

## BLUF

`show_equal` is liked, but a long chain is hard to read: a side runs over several lines
and the reader cannot tell which lines belong to which side of the `=`. Research better
layouts, render every chain and look at it, show the maintainer the candidates on the
worst cases, and apply the one chosen. Done means a student can see at a glance where
each side starts and ends, in Jupyter, in the book's HTML and in its PDF.

## The maintainer's words

"The show equals stuff you did overall looks fantastic. but, I want you to render all of
them, and take a look - the equal stuff isn't aligned well. like, half the time, if the
equation is long, I can't tell what stuff is on what side of the equation, as it spans
multiple lines." And: "I'm not opposed to specific functions for showing equality, based
off of the main procedure, if warranted. obviously, if there is commonality, use that,
but, these equations aren't going to change daily, and even if they were, the highest
goal is understandability for the student."

## Context

- The code: `src/gacalc/nbdisplay.py` (`equality_chain_latex`, `show_equal`, `_fits`,
  `_matched_bodies`, `_cancelling_body`, `_LONGEST_NAME`, `_LONGEST_STEP`) and, for how
  one value breaks into rows, `src/gacalc/base.py` (`LATEX_LINE_WIDTH`,
  `latex_visible_length`, `latex_rows`, `latex_broken`). Tests:
  `tests/test_equality_chain.py` and the doctests.
- 258 `show_equal` calls in 41 notebooks, 109 of them in `everything-in-2d.py`.
- The rule in force: a chain `left = … = right`, never `left − right = 0`, with numbered
  `\underbrace` on terms that cancel or match (`CLAUDE.md`, "Book: one name per
  operation"). `match_terms=True` already shows a law's two sides as separate displays.
- How it was built:
  `tasks/archive/2026/12/26/equality-chains-instead-of-show-difference.md`.
- A layout has to work in MathJax (Jupyter, HTML) and in lualatex (PDF). `make docs`
  fails on an equation past the margin or taller than the page
  (`tools/check_math_overflow.py`).
- `make ci-local` leaves a lean image tagged `gacalc:latest`, with no ePiX; check
  `podman images` before rendering.

## Plan

1. **Render every chain** from the notebooks as they are, and look at each. Keep the
   images in a gitignored folder under `output/`. Sort the unreadable ones by what makes
   them so (long side, fraction, braces, many blades, long name). Also count the rows of
   each step from its LaTeX, so the worst cases are picked by measurement as well as by
   eye.
2. **Research online** how long equalities are typeset for readers: the `amsmath`
   manual's alignment environments, style guides on breaking equations, and textbook
   practice. Cite what is used. Check what MathJax supports before relying on a package.
3. **Study the code** named above.
4. **Draw at least three strategies** on the same handful of worst cases. Starting
   points, none tried yet:
   - every `=` in one column, the continuation rows of a side indented past it, and more
     space between sides than between the rows of one side;
   - each side displayed by itself under a label (left side, right side), then a short
     line saying they are equal;
   - a short chain of names and small forms, with each long expansion set out below it;
   - a multivector set out one blade per row, so the two sides are compared blade by
     blade;
   - a bracket or rule that encloses each side.
5. **Show the maintainer** the strategies side by side, with a recommendation. Change no
   notebook's output before the choice.
6. **Apply** the choice. Separate functions for separate shapes of equality are welcome
   where one layout does not serve them all; share what they have in common.
7. Render every chain again and look at each; run the format gate, the tests,
   `make check-notebooks` and `make docs`.

## Open questions

None before the research; step 5 is where the maintainer chooses.
