# Lay out long equality chains so a student can tell the sides apart

**Done 2026-12-26**, on branch `readable-equality-chains-and-2d-notebook`. Asked for and
decided by William Emerison Six <billsix@gmail.com>, 2026-12-26; done by Fable.

A long `show_equal` chain could not be read: a side ran over several rows and nothing
showed which rows belonged to which side of the `=`. All 260 chains in `notebooks/` were
typeset and read, five layouts were drawn on the eight worst, the maintainer chose one,
and `equality_chain_latex` now prints it. What the layout is, why, the layouts not
chosen and the sources: **`tasks/reference/equality-chain-layout.md`**.

## The maintainer's words

"The show equals stuff you did overall looks fantastic. but, I want you to render all of
them, and take a look - the equal stuff isn't aligned well. like, half the time, if the
equation is long, I can't tell what stuff is on what side of the equation, as it spans
multiple lines." And: "I'm not opposed to specific functions for showing equality, based
off of the main procedure, if warranted. obviously, if there is commonality, use that,
but, these equations aren't going to change daily, and even if they were, the highest
goal is understandability for the student."

## What was found

### The count (before the change)

260 calls run (a few are in loops, so more than the 258 in the source). 122 display one
line. 138 display an `aligned` block, and in 64 of those some side has several rows. All
260 were typeset and looked at, the 138 at reading size.

### Why a long chain could not be read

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

Four more defects showed in the renders: six calls displayed nothing (both values too
wide to print, no names); 47 chains showed the same text at both ends, `X = X` (22) or
`X = Y = X` (25), with no names; 36 chains had a fraction inside half-height
parentheses, because `\left(` was swapped for `(` so that a side could break across
rows; and `+ -` was printed where a negative term followed a plus.

Five layouts were drawn on the eight worst chains, in lualatex and in MathJax: A
hanging, B ruled, C labelled sides, D summary first, E a row per blade. The reference
doc describes each and why E was chosen.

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

## What was done

- **`src/gacalc/base.py`:** `blade_term_groups` (and the `TermGroup` alias) gives each
  blade's term of a value as an opening, its pieces and a closing. `blade_dict_latex` is
  built on it and prints what it printed before.
- **`src/gacalc/nbdisplay.py`:** a side of a chain is a list of those groups (`Side`).
  `_dict_side`, `_cancelling_side` and `_matched_sides` build sides; `_group_rows` and
  `_side_rows` cut one into rows, a row started at each blade; `_chain_block` sets the
  sides out as one flat `aligned` block. `_chain_block`'s docstring carries the source
  links. `show_equal(..., match_terms=True)` displays each side through the same block.
- **Parentheses around a fraction** are `\left(` and `\right)` on one row and `\biggl(`,
  `\biggr)` across rows. A fraction that itself holds fractions is taller than
  `\biggl(`; two chains have one (`bootstrap-rotation-from-projection.py` 417,
  `everything-in-2d.py` 2753), and their parentheses are still shorter than it.
- **`+ -`:** a term that starts with a minus sign takes no plus in front of it.
- **Names (decision 3):** `equality_chain_latex` raises `ValueError` when the first and
  the last value print alike and neither end of the chain is a name. One name is enough
  for the function; the 47 calls each got a name on both sides, written from the
  sentence above the call, by `name_alike_ends.py` (run twice; the second run changed
  nothing).
- **The six calls that display nothing** still display nothing:
  `tasks/show-equal-displays-nothing.md`.
- **Docs:** `tasks/reference/equality-chain-layout.md` (new), pointers in `CLAUDE.md`
  and `tasks/reference/lean-python-notebook-workflow.md`, and the `CHANGELOG.md` entry
  for `show_equal`, which is not yet released.

## How it was checked

- Every notebook was run again and its 260 displays recorded. The 133 that are a block
  were typeset with lualatex and read at reading size, the 127 one-line chains at a
  smaller size; no box was overfull. Four of the longest were also rendered by MathJax 3
  in headless Chromium and matched.
- `tests/test_equality_chain.py`: the flat block, the row per blade, the gap between
  sides, the tall parentheses, the minus sign and the three name cases.
- The format gate (`entrypoint/format.sh`), `pytest -m "not slow"` (2077 passed),
  `basedpyright notebooks/` (0 errors), and `make docs` with its overflow check.

The scripts ran in the project's container (`make shell-exec EXPOSE_PORT= CMD=...`).
Three sandbox tools the image does not have were used on their output:
`chromium-browser --headless` for the MathJax screenshots, `pdftoppm` and `magick` for
page images.

The one-shot scripts (`collect_chains.py`, `layouts.py`, `render_chains.py`,
`name_alike_ends.py`) were deleted with this archive move;
`git show 929085d8:tasks/adhoc/equality-chains-readable-layout/<name>` brings one back.
