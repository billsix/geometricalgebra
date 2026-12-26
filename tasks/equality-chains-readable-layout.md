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

## Steps 1 to 4: what was found (2026-12-26)

Scripts: `tasks/adhoc/equality-chains-readable-layout/` (`collect_chains.py` runs every
notebook and records what each `show_equal` call displays; `layouts.py` measures the
records and sets chosen ones out in each candidate layout; `render_chains.py` typesets a
set of records with lualatex and writes the same set as a MathJax page). Their output is
in the gitignored `output/equality-chains/`. The scripts ran in the project's container
(`make shell-exec EXPOSE_PORT= CMD=...`, the port left out so two can run at once); the
MathJax page was screenshot with the sandbox's `chromium-browser --headless`, which the
image does not have, and `pdftoppm` made the page images.

### The count

260 calls run (a few are in loops, so more than the 258 in the source). 122 display one
line. 138 display an `aligned` block, and in 64 of those some side has several rows. All
260 were typeset and looked at, the 138 at reading size.

### Why a long chain cannot be read

`equality_chain_latex` joins the steps as `&S0 \\ &\quad = S1 \\ &\quad = S2`, and a
step too long for a line is itself an `aligned` block (`latex_broken`). TeX and MathJax
centre a nested block on the line it sits in, so:

- the `=` stands beside the **middle** row of the side it starts, not its first row;
- the rows of two neighbouring sides are the same distance apart as the rows of one
  side, and start at nearly the same indent;
- a name left of the first `=` (`A * B + A * C =`) is centred on a block of up to twelve
  rows.

Worst cases, one of each kind: `everything-in-2d.py` line 3677 (five steps, braces),
`bootstrap-rotation-from-projection.py` 417 and `displayrotations.py` 112 (fractions),
`displaymv.py` 603 (a name and 64 numbered braces), `bootstrap-projection.py` 349,
`angle-in-any-dimension.py` 184 (no blades), `reflection-3d.py` 111 and `dual-3d.py` 176
(three dimensions). `layouts.py` holds this list as `CASES`.

### What is written about breaking equations

- Donald Knuth, *The TeXbook*, chapter 19, "Displayed Equations": a displayed formula
  breaks **before** a binary operation or a relation, and a continuation row starts at
  least two quads to the right of where the broken subformula began. The rule as quoted
  online: https://docs.aspose.com/tex/java/latex-math-displayed-equations
- American Mathematical Society, *User's Guide for the amsmath Package* (`amsldoc`),
  "Displayed equations": `split` and `aligned` put the relation symbols in one column; a
  row that continues a side is indented by hand past that column (`&\qquad`).
  https://www.math.uni-bielefeld.de/~rost/amslatex/doc/amsldoc.pdf
- Michael Downes, "Breaking equations", *TUGboat* 18(3), 1997 (the `breqn` package): a
  break falls before a `+` or `−`, and the rows of a right-hand side hang to the right
  of the relation. https://tug.org/TUGboat/tb18-3/tb56down.pdf
- MathJax 3.2's `ams` extension supports `aligned`, `alignedat`, `array` (with `[t]` and
  a `|` column rule) and `\\[1.5ex]`
  (https://docs.mathjax.org/en/v3.2/input/tex/extensions/ams.html); `multlined` needs
  the `mathtools` extension
  (https://docs.mathjax.org/en/v3.2/input/tex/extensions/mathtools.html), which Jupyter
  does not load. Every candidate below was rendered in MathJax 3 and in lualatex, and
  uses only `aligned`, `array`, `\phantom`, `\qquad` and `\\[...]`.
- Ellen Swanson, *Mathematics into Type* (the AMS copy-editing rules) could not be read:
  the AMS site refused the download
  (https://community.ams.org/arc/styleguide/mit-2.pdf). Nothing here rests on it.

### The candidates

Each is drawn on the eight worst cases, beside the layout as it is now:
`output/equality-chains/candidates.pdf` (lualatex, 37 pages) and
`output/equality-chains/candidates.html` (MathJax; open it in a browser).

- **A, hanging.** One flat block. Every `=` is in one column at the left, at the first
  row of the side it starts; a side's later rows are indented two quads past it; a gap
  of 1.5ex separates sides and there is none inside a side. A short name stays left of
  the first `=`, on the first row.
- **B, ruled.** A, and a side of several rows has a vertical rule down its left. The
  rule needs an `array`, which sets its fractions in the small text size.
- **C, labelled sides.** Each side by itself after `(1)`, `(2)`, …, then a last line
  `(1) = (2) = (3)`.
- **D, summary first.** `(1) = (2) = x_1 * e_1 + x_2 * e_2` on one line, then "where"
  and each numbered side written out.
- **E, a row per blade.** A, and a side of several rows starts a new row at each blade:
  the rows of one blade's coefficient are indented, the next blade's `+ (` is not. In
  `layouts.py` this is cut from the rows as they are; built for real, each blade's
  coefficient would be broken into rows by itself.

**Recommended: E**, for every chain that does not fit one line. It keeps the chain a
written proof would have (the rule in `CLAUDE.md`), answers "where does this side start"
with the `=` and "which rows belong together" with the indent and the gap, and lets two
sides be compared blade against blade because each blade starts a row. A is the same
without the blade rows and is the fallback for a side that has no blades (a number). C
and D make the reader look up numbers, and D puts the sentence before what it is about;
B adds ink without adding information once the gap is there.

### Other things the renders showed

None is layout; each needs the maintainer's word before it is changed.

1. **Six calls display nothing**: both values are too wide to print and there are no
   names, so the chain is empty. `angle-in-any-dimension.py` 117, `defining-g2.py` 273,
   `displayg3.py` 210, `everything-in-2d.py` 2663 and 2681, `reflection-3d.py` 279.
2. **47 chains show the same text on both ends**, `X = X` (22) or `X = Y = X` (25), with
   no name on either side: two values built in different ways print alike, and the
   reader cannot tell what was compared. Examples: `geometric-product.py` 162,
   `everything-in-2d.py` 1200, `bootstrap-projection.py` 305.
3. **A fraction inside plain parentheses** (36 chains): `_cancelling_body` and
   `latex_broken` swap `\left(` for `(` so a side can break across rows, and the
   parenthesis then stands half the height of the fraction beside it.
4. **`+ −`** where a negative coefficient follows a plus (`bootstrap-product.py` 385,
   `proof-reciprocal-frame.py` 134).

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-26)

1. **Layout E**, a row per blade (the agent's recommendation, accepted), with A for a
   side that has no blades.
2. **The six calls that display nothing are a follow-up task**, not this one:
   `tasks/show-equal-displays-nothing.md` ("make a follow up task for those ... don't
   start the work").
3. **`show_equal` requires a name on each side when the two ends print the same**, and
   the notebooks get the names ("whatever you recommend").
4. **The half-height parentheses beside a fraction are fixed in this task** ("whatever
   you recommend").
5. **The source links go in the relevant places**: the docstring of the layout code and
   the reference doc that describes it, as well as this task.
6. **The general LaTeX layout advice goes to the sandboxes' shared docs**, as a task of
   its own, not started: `tasks/port-latex-math-layout-advice-to-the-sandboxes.md`.

## Open questions

None.
