# Discuss I in the 2D notebook: print it, and show that I * I = -1

**Status:** proposed

**Priority:** 2

**Difficulty:** 2

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26: "make a task in
the everything 2d to discuss i, print it out as latex, and show that i\*2 == -1", then
"and obviously, for the i^2 = -1, make that task, commit it unsigned, do the work,
commit unsigned, archive it, commit unsigned".

## BLUF

`notebooks/everything-in-2d.py` names `e_1 * e_2` as `I` in "More than two factors" and
shows its square only as one unexplained output. Give `I` its own passage there: print
it, and show `I * I = -1` as a chain of equalities. Done means the cells run, the
equality is shown step by step, and the format gate passes.

## Decisions (the agent's)

1. The message says `i*2 == -1`. It is read as `I * I = -1` (`I` times `I`), as the
   second message writes it (`i^2 = -1`), with the notebook's name `I`.
2. The chain is `I * I`, then the four basis vectors, then the middle two swapped, then
   the two squares, then `-1`, each step by one of the three rules for the basis
   vectors.
3. The passage says what `I` is (the unit of area), what it does to a vector (the
   quarter turn), and that `x + y * I` multiplies as the complex numbers do, so `I` is
   their `i`.
