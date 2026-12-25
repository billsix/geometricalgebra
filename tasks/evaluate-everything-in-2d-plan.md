# Evaluate the plan for the 2D notebook

**Status:** ready, not started. Meant for Claude Fable, which did not write the plan.

**Priority:** 1

**Difficulty:** 3

## BLUF

Reread `tasks/everything-in-2d-notebook.md` against the maintainer's new constraints and
say whether its plan would meet them. Done means the plan is corrected, the maintainer
has a short verdict with any decisions numbered, and the work has stopped there: the
notebook and its figures are not edited in this task.

## Context

The maintainer wants `notebooks/everything-in-2d.py` to be the CliffsNotes version of
2D: plots for most things, starting with scaling a vector, and a quick proof of
everything, for someone who already knows the material (William Emerison Six
<billsix@gmail.com>, 2026-12-25; quoted in full in the plan). The model that wrote the
first version also wrote the plan, so judge both afresh, including the table of what is
missing.

Read, in this order:

1. The quoted request in `tasks/everything-in-2d-notebook.md`, before the plan under it.
2. `notebooks/everything-in-2d.py`, all of it. List what you would add before looking at
   the plan's table, then compare.
3. The rest of the plan.
4. The 2D statements in `proofs/GacalcProofs/` and the notebooks the plan names, where a
   proof or a missing topic needs checking.

## What to evaluate

1. **Coverage.** Is any 2D idea missing that the reader needs? Compare with the book's
   2D pages and the 2D Lean files. The maintainer settled the order and left QR and the
   reciprocal frame out; challenge that only with a reason.
2. **Plots.** Is each row marked as needing no plot right? The default is a plot.
3. **Proofs.** Is every claim in the notebook covered by a row, including those made in
   passing? Is each proof idea correct, short, and complete, with cases such as `a = 0`
   named?
4. **Order.** Does each proof use only what comes before it? The plan names one gap, the
   cosine formula in the dual's proof. Look for others, and for circular arguments.
5. **Length.** With all of this added, is it still a quick review? Say what to cut or
   merge if not.
6. **The three open questions** in the plan: agree or disagree with each proposed
   answer, and say why.

## Output

- Corrections made in `tasks/everything-in-2d-notebook.md`, the table included.
- To the maintainer: the verdict first, then what changed in the plan, then the
  decisions they need to make, as a numbered list with a recommendation in each.
- Then stop, and wait for their answers before building anything.
