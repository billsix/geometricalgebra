# Port the LaTeX math layout advice to the two sandboxes' shared reference docs

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 3

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26: "if there's
general latex math formatting advice to add, it would make sense to add it to
runClaudeInContainer and mirror it to runCrushInContainer, so this works cross projects
for me."

**Source:** `tasks/equality-chains-readable-layout.md` (once archived,
`tasks/archive/2026/12/26/equality-chains-readable-layout.md`) and, when that task has
written it, `tasks/reference/equality-chain-layout.md`.

## BLUF

The equality-chains task learned how to lay out long displayed math so that it reads in
both MathJax and LaTeX. The part that is not about gacalc belongs in the shared,
cross-project reference docs that github.com/billsix/runClaudeInContainer ships, with a
copy for github.com/billsix/runCrushInContainer. Done means a reference doc on math
layout exists in runClaudeInContainer's `tasks/reference/`, the shared `CLAUDE.md` has a
read-on-demand trigger line for it, runCrushInContainer has the same doc by whatever
mechanism it uses for shared docs today, and this repository's doc points at the shared
one for the general rules.

The work is in two other repositories. It is written here because this is where the
knowledge was produced; nothing in this repository changes except a pointer.

## Context (read first)

- In this repository: `tasks/reference/equality-chain-layout.md` (the rules as applied
  to `show_equal`) and `src/gacalc/nbdisplay.py`, `equality_chain_latex` (a working
  example). `tasks/reference/book-and-docs-pipeline.md` already holds two related facts:
  an equation past the PDF's margin fails `make docs` (`tools/check_math_overflow.py`),
  and a hand-written `.. math::` block needs `\\` at each line break.
- In runClaudeInContainer: `CLAUDE.md` at the root describes that repository;
  `entrypoint/dotfiles/.claude/CLAUDE.md` is the shared conventions file every session
  loads, whose last section lists each reference doc with the trigger that says when to
  read it; the docs are `tasks/reference/*.md` (mounted in a session at
  `~/.claude/reference/`). The nearest existing doc is
  `tasks/reference/sphinx-book-conventions.md` (Sphinx pages, lualatex PDF). Decide
  whether the advice is a section of that doc or a new `latex-math-layout.md`; a new doc
  is the agent's recommendation, since the advice applies to a Jupyter notebook with no
  Sphinx book.
- In runCrushInContainer: `client/entrypoint/dotfiles/.config/crush/CLAUDE.md` and
  `tasks/reference/`. How a shared doc reaches it changed in December 2026: read
  `tasks/archive/2026/12/24/one-copy-of-each-reference-doc.md` there, and
  runClaudeInContainer's `tasks/check-documents-shared-with-runcrush.md`, before copying
  anything by hand.
- The rules for a shared reference doc: runClaudeInContainer's
  `tasks/reference/reference-doc-conventions.md`.

## What to port (general), and what stays here (gacalc's)

General, for any project that prints math through MathJax or LaTeX:

1. **A nested `aligned` (or `array`) block is centred on the line it sits in.** Put one
   after an `=` and the `=` stands beside the block's middle row. Build one flat block
   instead, or give the inner block `[t]`.
2. **Break before a `+`, a `−` or a relation, never after**, and start a continuation
   row to the right of where the broken part began (Knuth, two quads).
3. **Relations in one column; a side's later rows indented past it; more space between
   sides than between the rows of one side** (`\\[1.5ex]` against `\\`).
4. **`\left( … \right)` cannot span a row break.** Each row needs its delimiters
   balanced, so a broken side uses fixed sizes (`\bigl(`, `\Bigl(`) chosen from what the
   parentheses hold, or plain `(`; plain parentheses beside a fraction are half its
   height.
5. **A leading `+` in an `array` cell is set as a sign, not an operator**; write `{}+`.
   An `array` also sets its cells in text style, so a fraction in one needs
   `\displaystyle`.
6. **What MathJax 3 has**: `aligned`, `alignedat`, `array` (with `[t]` and `|` column
   rules), `\phantom`, `\\[length]`. `multlined` needs the `mathtools` extension, which
   JupyterLab does not load. `breqn` does not exist there.
7. **Look at it in both renderers.** lualatex: typeset a sheet of displays and turn the
   PDF into page images (`pdftoppm -r 70 -png`). MathJax: write the same displays into
   an HTML page that loads MathJax 3 and screenshot it with
   `chromium-browser --headless --screenshot --window-size=800,9000 --virtual-time-budget=20000`.
   The source task's `render_chains.py` did both from one JSON-lines file; port it as a
   tool beside the doc if a second project needs it.
8. **An empty display is an error in TeX** (a blank line in math mode) and a blank in
   MathJax: refuse to emit one.

Stays in this repository: a row per blade, the numbered braces, when a side gets a name,
`LATEX_LINE_WIDTH`.

## Sources (carry these into the shared doc)

- Donald Knuth, *The TeXbook*, chapter 19, "Displayed Equations": break before binary
  operations and relations; the continuation starts at least two quads right of the
  broken subformula. The rule as quoted online:
  https://docs.aspose.com/tex/java/latex-math-displayed-equations
- American Mathematical Society, *User's Guide for the amsmath Package* (`amsldoc`),
  "Displayed equations" (`split`, `aligned`, `multline`):
  https://www.math.uni-bielefeld.de/~rost/amslatex/doc/amsldoc.pdf (in a TeX Live
  install: `texdoc amsldoc`)
- Michael Downes, "Breaking equations", *TUGboat* 18(3), 1997:
  https://tug.org/TUGboat/tb18-3/tb56down.pdf
- MathJax 3.2, the `ams` extension (environments supported):
  https://docs.mathjax.org/en/v3.2/input/tex/extensions/ams.html and the `mathtools`
  extension (`multlined`):
  https://docs.mathjax.org/en/v3.2/input/tex/extensions/mathtools.html
- Not read: Ellen Swanson, *Mathematics into Type* (AMS). The AMS site refused an
  automated download on 2026-12-26 (https://community.ams.org/arc/styleguide/mit-2.pdf).
  If the maintainer has a copy, its chapter on displayed equations is the copy-editing
  authority and should be checked against rules 2 and 3.

## Plan

1. Read the context docs above; confirm with `git status` in both sandboxes that no
   rebase or unmerged sweep branch is in the way (the diversion stack listed
   `one-copy-of-each-reference-doc` as unmerged on 2026-12-24).
2. Write the doc in runClaudeInContainer `tasks/reference/`, with the eight rules, a
   before/after pair for rules 1 to 3, and the sources.
3. Add its trigger line to the shared `CLAUDE.md` ("read before writing code that prints
   multi-line math, or laying out a long equation by hand").
4. Give runCrushInContainer the doc and the trigger line by its current mechanism.
5. Here: replace the general rules in `tasks/reference/equality-chain-layout.md` with a
   pointer to the shared doc (by its GitHub URL), keeping what is gacalc's.
6. Each repository's format gate; stage in each.

## Open questions

1. A new shared doc `latex-math-layout.md` (recommended), or a section of
   `sphinx-book-conventions.md`?
