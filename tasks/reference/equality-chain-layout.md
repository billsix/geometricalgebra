# How `show_equal` lays out a chain of equalities

What `gacalc.nbdisplay.show_equal` and `equality_chain_latex` print, why, and the
sources the rules come from. The code is `_chain_block`, `_side_rows` and `_group_rows`
in `src/gacalc/nbdisplay.py`; the tests are `tests/test_equality_chain.py`. Decided by
William Emerison Six <billsix@gmail.com>, 2026-12-26, after all 260 `show_equal` calls
in `notebooks/` were typeset and read (record:
`tasks/archive/2026/12/26/equality-chains-readable-layout.md`).

## The layout

A chain that fits in `base.LATEX_LINE_WIDTH` (60 visible characters) is one line,
`a = b = c`. A longer one is **one flat `aligned` block**:

```latex
\begin{aligned}
\text{name} &= (a_1 + \dots         % a side starts at its "="
\\ &\phantom{{}={}} \qquad + \dots)\vec{\mathbf{e}}_1   % a blade's later rows: indented
\\ &\phantom{{}={}} + (b_1 + \dots)\vec{\mathbf{e}}_2   % the next blade: a new row
\\[1.5ex] &= \dots                  % the next side, further away
\end{aligned}
```

1. **Every `=` is in one column, on the first row of the side it starts.** A reader
   finds the sides by running an eye down that column.
2. **A side's later rows start to the right of the `=` column** (`\phantom{{}={}}`), so
   nothing but an `=` is ever in it.
3. **A side too long for a line gets a row for each blade.** Two multivectors are equal
   exactly when they agree blade by blade, so a reader compares the `e_1` rows of two
   sides, then the `e_2` rows. A blade's own later rows are indented again (`\qquad`);
   the next blade's `+ (` is not.
4. **A row breaks before a `+` or `-`**, never after one, and never inside a fraction.
5. **Sides stand further apart than the rows of one side** (`\\[1.5ex]`), but only when
   some side has more than one row.
6. **A short first side stays left of the first `=`** (a name, at most
   `LATEX_LINE_WIDTH // 3` characters). A longer first side takes rows of its own,
   starting where the other sides' rows start.
7. **Parentheses around a fraction are as tall as it**: `\left(` and `\right)` when both
   are on one row, `\biggl(` and `\biggr)` when rows part them (`\left` cannot be closed
   on a later row).
8. **A term that starts with a minus sign takes no `+` in front of it.**

## Why the block is flat

The first version put each long side in an `aligned` block of its own, after
`&\quad = `. TeX and MathJax center a nested `aligned` on the line it sits in, so the
`=` stood beside the *middle* row of its side, a name left of the first `=` was centered
on up to twelve rows, and the rows of two neighboring sides looked alike. A nested block
can be top-aligned (`\begin{aligned}[t]`), but then a side cannot give each blade a row
at the block's own indent without a third level of nesting.

## Names

`equality_chain_latex` raises `ValueError` when the first and the last value print alike
and neither end of the chain is a name: the chain would read `X = X`, and a reader could
not tell what was compared. One name is enough. With a name on each end the value is
printed once, between them.

A value too wide to print (over `4 * LATEX_LINE_WIDTH` characters, or holding a fraction
wider than a line) is still checked; its name stands for it. With no name the side is
absent, so a chain whose values are all too wide needs two names, and
`equality_chain_latex` raises `ValueError` when it has fewer.

## What it must render in

Jupyter (MathJax 3, with the `ams` extension that JupyterLab loads), the book's HTML
(MathJax 3 through Sphinx) and the book's PDF (lualatex with `amsmath`). So the block
uses only `aligned`, `\phantom`, `\qquad`, `\\[1.5ex]`, `\left`/`\right` and
`\biggl`/`\biggr`. `multlined` and `\MoveEqLeft` need `mathtools`, which Jupyter does
not load, and `split`, `multline` and `align` are whole displays, which cannot sit
inside the `Math` object a notebook displays.

## Layouts that were tried and not chosen

Each was typeset for the eight worst chains and read next to the others.

- **Hanging only** (rules 1, 2, 4 and 5, rows packed full): fixes the `=`, but in a
  twelve-row side the blades start mid-row and are hard to find. It is what a side with
  no blades (a number) still gets.
- **A rule down the left of each side** (`\begin{array}[t]{|l}`): the sides are plain,
  but the rule reads as an absolute-value bar next to `|a|`.
- **A label above each side** ("multiplied out", "collected"): the labels are right for
  three sides and noise for two, and the function cannot know what a hand-written step
  is.
- **A one-line summary, then each side as its own display**: loses the chain, which is
  the point of the function.

## Sources

- Donald Knuth, *The TeXbook*, chapter 19, "Displayed Equations": break a displayed
  formula before a binary operation or relation, and indent the continuation. Read as
  quoted at <https://docs.aspose.com/tex/java/latex-math-displayed-equations>.
- American Mathematical Society, *User's Guide for the amsmath Package*, section 3,
  "Displayed equations": `split` and `aligned` put the relation at the alignment point
  and continuation lines to its right.
  <https://www.math.uni-bielefeld.de/~rost/amslatex/doc/amsldoc.pdf>
- Michael Downes, "Breaking equations", *TUGboat* 18(3), 1997: a broken equation is read
  by its relation symbols, which belong in one column at the left; a line that continues
  one side is indented past them. <https://tug.org/TUGboat/tb18-3/tb56down.pdf>
- MathJax 3.2, the `ams` extension (what it supports of `amsmath`):
  <https://docs.mathjax.org/en/v3.2/input/tex/extensions/ams.html>; the `mathtools`
  extension (present, not loaded by Jupyter):
  <https://docs.mathjax.org/en/v3.2/input/tex/extensions/mathtools.html>.
- Not read: Ellen Swanson, *Mathematics into Type* (the American Mathematical Society's
  copy at <https://community.ams.org/arc/styleguide/mit-2.pdf> refused the download).
  Nothing here rests on it.

The "row for each blade" rule is this project's own; no source gives it.

## `show_proof`: a reason on every line

`show_proof(name, value, *steps)` prints a proof. Each step is a tuple of LaTeX, value
and reason; the LaTeX is what the reader sees, and the value is only checked, equal to
the first. So a line can show a form that gacalc would not print, such as an unexpanded
sum over grades, and still cannot be false. A step that is not equal raises.

- The reasons stand beside the lines when the widest line and the longest reason fit in
  72 characters together, and above their lines otherwise. 88 was tried first and ran
  off the edge of JupyterLab's page.
- A line break inside one step's LaTeX continues it on the next row, indented.
- Use it for a claim that takes more than one step, and `show_equal` for a check whose
  interest is the computation.

It is in `src/gacalc/nbdisplay.py`, with its tests in `tests/test_proof_display.py`
(William Emerison Six <billsix@gmail.com>, 2027-01-02, asked for proofs with every line;
the layout is the agent's).
