# The everything notebooks: code a novice can read, with the same output

**Status:** proposed — needs the maintainer's decisions (the questions below)

**Priority:** 4

**Difficulty:** 6

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2027-01-02.

## BLUF

The output of `notebooks/everything-in-2d.py` and `notebooks/everything-in-3d.py` is
right and stays exactly as it is. The code above each output is hard on a novice: a
proof is about 20 lines of LaTeX strings mixed with Python, typed by the author and read
by everyone. Done means a reader meets short, named calls, every displayed formula is
the same as before, and every check still runs.

## What the maintainer said

He reviewed both notebooks on 2027-01-02 and "absolutely love[s] how they look, and the
latex output"; the output "is phenomenal and is better than I had expected". **So the
displayed LaTeX, the figures and the prose are not up for change here.** His concern is
the code: a novice wants to learn what is output, and does not want complicated
`show_equal` parameter lists full of LaTeX and Python. His two first ideas were named
wrappers with no parameters (option A), or with only the parameters that are not LaTeX
(option B).

## Context

- `show_equal` and `show_proof` are in `src/gacalc/nbdisplay.py`. Each takes LaTeX
  strings beside the values they describe, checks that the values are equal, and
  displays the chain. The check raises if the values differ.
- **The figures already went through this.** They were moved to one module per notebook
  (`src/gacalc/epixscene/figures/`), so a figure cell is one call,
  `figures.tip_to_tail(a=a, b=b, values=values)`. The maintainer's words then: "the user
  of the notebook just wants to plot stuff in pre-canned ways" (2026-12-08). Rules:
  `tasks/reference/demo-and-book-notebooks.md`, "Figure modules: a figure cell is one
  call".
- Neither notebook is in the book (`book/docs/conf.py` excludes both), so a reader meets
  them in JupyterLab, with the code showing.

## What a novice meets today

Counted on 2027-01-02, leaving out the license cell:

|  | 2D | 3D |
| -- | -- | -- |
| code cells | 469 | 99 |
| lines of code | 2,356 | 1,003 |
| of those, in cells that check or prove | 1,301 | 791 |
| `show_equal` calls, average lines | 167, 4.5 | 24, 4.6 |
| `show_proof` calls, average lines (longest) | 20, 24 (43) | 31, 20 (63) |
| cells of one line | 183 | 30 |
| `# twin:` comments, naming a Lean theorem | 55 | 38 |

**What already reads well:** the one-line cells (`a + b`, `double(p)`), the figure
calls, and the 50 `show_equal` calls in 2D that hold no LaTeX, such as
`show_equal((G.from_real(k) * a).magnitude_squared(), k**2 * a.magnitude_squared())`.

**What gets in the way, worst first:**

1. **The proofs.** Each line is written twice, once as LaTeX and once as Python, and the
   reason is a third string. The reader has to scroll past all of it to reach the
   display, which says the same thing far better.
2. **The checks with names in LaTeX** (117 in 2D, all 24 in 3D): four to nine lines, for
   one equality.
3. **The first code cell:** 62 lines of imports in 2D and 37 in 3D, with `twin:`
   comments above them in 2D, before the first vector.
4. **The functions defined in the notebook** (29 in 2D, 3 in 3D). `rotation_from_e_1` is
   a one-line formula in the prose and 22 lines in the cell, mostly labels, inverses and
   `linearity=`.
5. **Small noise:** `# twin:` comments, which mean nothing to a novice, and
   `G.from_real(k) * a` where the prose says $k * \\vec{\\mathbf{a}}$ (206 uses in 2D,
   75 in 3D).

**What should not be lost:** the Python of a proof shows a curious reader how each line
is computed, and shows that the page does not merely claim it.

## The options

The example is the proof "the dot keeps $\\vec{\\mathbf{p}}$ and loses
$\\vec{\\mathbf{r}}$", 30 lines today.

### A. Named functions with no parameters

```python
proofs.dot_keeps_the_part_along()
```

- For: the shortest cell there can be.
- Against: the module has to make its own `a` and `x`, so the cell is not connected to
  the vectors the reader has been working with. Nothing can be tried with other vectors,
  and a cell with no inputs reads like a picture being loaded.

### B. Named functions that take the vectors, and no LaTeX (recommended)

```python
proofs.dot_keeps_the_part_along(x=x, a=a)
```

- For: it is the rule the figures already follow. The cell says what the proof is about.
  A reader can pass their own vectors, and every line is checked again for them.
  `proofs.dot_keeps_the_part_along??` shows the code.
- Against: the Python of each line is one step away. About 75 long checks and proofs
  need a good name each.
- Parameters stay few. Counting every notebook name a call uses, most use two to four;
  the longest lists are coordinates (`a_1`, `a_2`), which the function can read from
  `a`.

### C. Leave the code, and hide it

Mark the cell `jupyter={"source_hidden": true}`. JupyterLab is meant to open it
collapsed, and one click shows it.

- For: the smallest change, no code moves, and the full Python is one click away.
- Against: the code is as hard as before once opened. It hides the code only in
  JupyterLab: exported to HTML or to LaTeX, the cell prints in full.

### D. Values that know how they are written

```python
prove(
    X.dot(A) * A.inverse(),
    ((P + R).dot(A) * A.inverse(), "x is the sum of its two parts"),
    ((P.dot(A) + R.dot(A)) * A.inverse(), "the dot distributes over a sum"),
    ...
)
```

- For: each line is written once, as math, and the LaTeX comes from it. The LaTeX and
  the value can never disagree. Of the five, this teaches the most gacalc.
- Against: the most work, a second kind of value for a novice to understand, and the
  cells stay 8 to 15 lines. Python does not tell it which parentheses were typed, so
  `x * p * q` prints as `(x * p) * q`, and lines such as the fractions and the sums over
  grades would still need LaTeX by hand. So some of the output he likes would change.

### E. A reading copy

Leave the notebooks alone and build a page of each with no code
(`jupyter nbconvert --no-input`).

- For: no notebook changes, and the cleanest page for reading.
- Against: two things to open, and nothing to run or change in the one a novice reads.

### Compared

|  | proof cell | output unchanged | try own vectors | Python of a line | work |
| -- | -- | -- | -- | -- | -- |
| A. no parameters | 1 line | yes | no | in the module | medium |
| B. math parameters | 1 line | yes | yes | in the module | medium |
| C. hidden | collapsed | yes | yes, by editing | one click | small |
| D. written values | 8 to 15 lines | not everywhere | yes, by editing | in the cell | large |
| E. reading copy | none | yes | no | in the notebook | small |

**Recommendation: B for the proofs and for every check that holds LaTeX, and C for the
first code cell only.** The 50 checks with no LaTeX and the one-line cells stay as they
are: they are the Python a novice can learn from.

**What was tried** (`tasks/adhoc/everything-notebooks-for-a-novice/compare_options.py`,
run in the project's image, 2027-01-02):

- B and D each gave the example's LaTeX exactly as the notebook does now, character for
  character.
- B also proved it for a reader's own vectors, $2 * \\vec{\\mathbf{e}}\_1 + 3 \*
  \\vec{\\mathbf{e}}\_2$ and $\\vec{\\mathbf{e}}\_1 + \\vec{\\mathbf{e}}\_2$.
- D printed `x * p * q` with the extra parentheses.
- C's mark survives a save as `.py` and back. The HTML and LaTeX exports print the cell.
  `--no-input` leaves out all code. **Not checked:** how a collapsed cell looks in
  JupyterLab itself.

## Milestones

These assume option B. Another choice rewrites them first.

1. **The displayed LaTeX of both notebooks is recorded**, so that any change shows.
   Check: two runs give the same record.
2. **"Projection and rejection" in the 2D notebook uses named calls.** Check: the record
   is unchanged. **Then stop: the maintainer looks at that one section** before the rest
   is converted.
3. **The rest of the 2D notebook.** Check: the record is unchanged; `make format`.
4. **The 3D notebook.** Check: the same.
5. **The new module has tests:** each function runs on symbols and on one pair of
   numeric vectors. Check: `make test`.
6. **The rule is in `tasks/reference/demo-and-book-notebooks.md` and `CLAUDE.md`,** and
   this task is its done-record.

Each `# twin:` comment moves with its proof. Before the first one moves, `git grep` for
what reads them.

## When the decisions are made: study every other open task

The maintainer asked for this (2027-01-02). As soon as the questions are answered, and
before any code: read **every** file in `tasks/*.md`, and update the facts and plans the
decisions change. Report a changed priority, status or decision to him and do not make
it. A first look, by searching the tasks for the display calls and the two notebooks,
found these:

| Task | What may change |
| -- | -- |
| `tasks/book-page-projection-by-swapping-orthogonal-vectors.md` | Its companion notebook is unwritten, and proves the same results: write it in the chosen style, perhaps with the same functions |
| `tasks/book-explain-volume-change-in-part-one.md` | Takes its cells from the 2D notebook, "each check a chain" |
| `tasks/book-frames-in-the-plane-page.md` | Writes its notebook "from the existing cells" of the 2D notebook |
| `tasks/book-pages-for-chains-from-gn-to-coordinates.md` | Asks for a `show_equal` with one step per line |
| `tasks/book-geometric-product-by-grades-then-distribution.md` | The 3D page's notebook is owed, with its sums shown by `show_equal` |
| `tasks/book-placeholder-pages-hook-three-dimensions-frames-qr.md` | Its pages use the frame notebooks |
| `tasks/book-abstract-algebra-tutorial.md` | New pages, so new notebook cells if they get companions |
| `tasks/named-basis-vectors.md` | Names typed in a proof's LaTeX do not follow `set_basis_names`; moving the LaTeX is the time to decide whether they should |
| `tasks/port-latex-math-layout-advice-to-the-sandboxes.md` | Describes `show_equal` |
| `tasks/levels-of-abstraction-book-voice-pass.md`, `tasks/proof-projection-book-voice-pass.md` | Only if the book's own notebooks are converted too (question 4) |

## Open questions

1. Which option for the proofs and for the checks that hold LaTeX: (A) named functions
   with no parameters, (B) named functions that take the vectors, (C) hidden code, (D)
   values that know how they are written, or (E) a separate reading copy? Recommended:
   B.
2. Should the first code cell, the imports, be collapsed? Recommended: yes.
3. Should the functions defined in the 2D notebook, such as `rotation_from_e_1`, move to
   a module too? Recommended: yes. The prose derives each formula and the output shows
   it, and the cell is mostly labels.
4. Should the book's own notebooks get the same treatment? Recommended: not in this
   task; decide after seeing these two.
