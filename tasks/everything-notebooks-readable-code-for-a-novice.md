# The everything notebooks: code a novice can read, with the same output

**Status:** done 2027-01-02 (William Emerison Six <billsix@gmail.com> gave the go-ahead
that day)

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2027-01-02.

## What was done

`notebooks/everything-in-2d.py` and `everything-in-3d.py` held the LaTeX of every check
and proof in their cells, about 20 lines for a proof. Each is now one call that takes
the notebook's vectors, such as `proofs.dot_keeps_the_part_along(x=x, a=a)`, and
everything the two notebooks display is the same as before.

|  | 2D before | 2D after | 3D before | 3D after |
| -- | -- | -- | -- | -- |
| lines of code | 2,356 | 975 | 1,003 | 208 |
| outputs displayed | 503 | the same | 117 | the same |
| longest proof, in lines of its cell | 43 | 1 | 63 | 1 |

- `src/gacalc/everything/` holds the functions: 139 checks, 51 proofs, and the
  operations the notebooks build.
- The imports cell opens collapsed in JupyterLab.
- One paragraph near the top of each notebook says what such a call does, how to read
  its code, and that a reader can pass other vectors. No other prose changed, except two
  sentences that had led up to code that moved.
- `tests/test_everything_notebooks.py` takes each call from the notebook and makes it
  with the notebook's symbols and again with numbers.
- The rule for such cells is in `tasks/reference/demo-and-book-notebooks.md`, "Checks
  and proofs as named calls".

## What the maintainer said

He reviewed both notebooks and "absolutely love[d] how they look, and the latex output",
which was "phenomenal and [...] better than I had expected". The output was therefore
fixed, and only the code above it was open to change: a novice wants to learn what is
output, and does not want `show_equal` parameter lists full of LaTeX and Python.

## The options, and why B

| Option | Why not, or why |
| -- | -- |
| A. named functions with no parameters | the cell would not say what it is about, and a reader could not try other vectors |
| **B. named functions that take the vectors** | **chosen**: the figures already work this way, and the output is unchanged |
| C. the same code, collapsed | as hard as before once opened, and exports print it; used for the imports cell only |
| D. values that write their own LaTeX | the most work, and it changed some output: `x * p * q` printed as `(x * p) * q` |
| E. a second copy with no code | nothing to run or change in the copy a novice reads |

The cost of B is that the Python of each line is one step away. `??` after the name
shows it. Cells of one line, and checks with no LaTeX, stayed as they were: they are the
Python a novice can learn from.

## How the output was shown to be unchanged

`record_outputs.py` ran a notebook and wrote one line per output: LaTeX and text as they
are, a figure as a hash of its eepic commands. The record of the old notebook was
compared with the record of the new one at each milestone. In a copy of the 3D notebook,
one altered letter and one altered plot value each showed in the comparison, and nothing
else did. `name_the_checks.py` moved the code, from a list of 190 names and docstrings
written by hand. Both are in the commits below.

- **Not checked:** how the collapsed cell looks in JupyterLab.
- **Two mistakes on the way:** the first records of an unchanged 2D notebook differed,
  because figures were compared by their PNG bytes and some text outputs held memory
  addresses.

## The other open tasks

All 35 were searched or read for what these decisions change. Facts and plans were
updated in `tasks/book-explain-volume-change-in-part-one.md`,
`book-frames-in-the-plane-page.md`,
`book-page-projection-by-swapping-orthogonal-vectors.md` and
`book-pages-for-chains-from-gn-to-coordinates.md`. No status, priority or decision was
changed. The book's own notebooks wait for the maintainer's review:
`tasks/book-notebooks-readable-code-review.md`.

## Milestones

1. Everything the two notebooks display is on record. Commit: `404a3604`
2. "Projection and rejection" in the 2D notebook uses named calls. Commit: `a31692c8`
3. The rest of the 2D notebook. Commit: `ba51b9fc`
4. The 3D notebook. Commit: `b088533c`
5. Each call is tested on symbols and on numbers. Commit: `4cc64f1f`
6. The rule is in the reference document and `CLAUDE.md`. Commit: `fc45aa04`
