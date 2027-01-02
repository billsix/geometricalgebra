# Should the book's notebooks get the named calls too?

**Status:** proposed — waiting for the maintainer's review (the questions below)

**Priority:** 5

**Difficulty:** 4

**Source:** decision 4 of
`tasks/archive/2027/01/02/everything-notebooks-readable-code-for-a-novice.md` (William
Emerison Six <billsix@gmail.com>, 2027-01-02): "make a follow up task and ask me for my
review with specifics of the work that was done".

## BLUF

`notebooks/everything-in-2d.py` and `everything-in-3d.py` no longer hold the LaTeX of
their checks and proofs: each is one short call. Look at them in JupyterLab, say whether
you like how they read, and decide whether the other 68 notebooks change the same way.
Done means the questions are answered and, if the answer is yes, the notebooks are
converted with every output unchanged.

## What was done, for the review

|  | 2D before | 2D now | 3D before | 3D now |
| -- | -- | -- | -- | -- |
| Lines of code | 2,356 | 975 | 1,003 | 208 |
| LaTeX strings in a check or proof | yes | none | yes | none |
| Outputs displayed | 503 | the same 503 | 117 | the same 117 |

- **A proof is one line.** The cell under "The dot keeps the part along" was 30 lines
  and is now `proofs.dot_keeps_the_part_along(x=x, a=a)`. It displays the same seven
  lines of LaTeX with the same reasons.
- **A reader can pass other vectors** to the same call, and it still checks every line.
- **The code is one step away:** `proofs.dot_keeps_the_part_along??` in a cell prints
  it. It is in `src/gacalc/everything/` (`checks_2d`, `proofs_2d`, `operations_2d`, and
  the same for 3D).
- **The functions that the 2D notebook builds** (`rotation_from_e_1`, `project`,
  `by_peeling` and others) moved too. Their cells show only the result.
- **The imports cell opens collapsed** in JupyterLab.
- **New prose:** one paragraph near the top of each notebook, saying what such a call
  does and how to read its code.
- **Not changed:** the one-line cells such as `a + b`, the figure calls, and the checks
  with no LaTeX.

**How to look:** `make jupyter`, then open `everything-in-2d.py`, sections "Projection
and rejection" and "From Hestenes' definitions to coordinates".

**What might bother you:** the names are the agent's
(`git grep "^def" -- src/gacalc/everything` lists them), and a reader no longer sees the
Python of each step beside its LaTeX.

## The other notebooks

They need this less. A rough count by script (2027-01-02): 155 cells in 68 notebooks
have a check or proof with LaTeX, 837 lines in all, and the longest is 12 lines. The
longest proofs in the two converted notebooks were 43 lines in 2D and 63 in 3D.

A book notebook also teaches the formula it checks, and its page is printed with the
code shown, so a named call there hides more than it does in these two.

## Plan, if the answer is yes

1. Record every output first (`record_outputs.py`, in the archived task's commits, or
   the shared tool if github.com/billsix/runClaudeInContainer has taken it in).
2. Convert one notebook and stop for a look.
3. Convert the rest, one commit for each part of the book.

Gates: the format gate, `make test`, `make check-notebooks`, `make docs`, and
`make ci-local` before the merge request.

## Open questions

1. Do the two converted notebooks read the way you wanted, names included?
2. Should the book's notebooks change: (a) not at all, (b) only the checks longer than
   ten lines, or (c) every check with LaTeX? Recommended: (b).
3. Should their imports cells open collapsed too? Recommended: yes. It changes
   JupyterLab only, not the book.
