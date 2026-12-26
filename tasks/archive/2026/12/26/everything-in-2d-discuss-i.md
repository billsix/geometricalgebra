# Discuss I in the 2D notebook: print it, and show that I * I = -1

**Status:** done 2026-12-26

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26: "make a task in
the everything 2d to discuss i, print it out as latex, and show that i\*2 == -1", then
"for the i^2 = -1, make that task, commit it unsigned, do the work, commit unsigned,
archive it, commit unsigned".

## What was done

In `notebooks/everything-in-2d.py`, after the quarter turn by `I` on either side, a
passage says what `I` is (the unit of area), prints it, shows `I * I = -1` as a chain of
equalities, and shows that `p_1 + p_2 * I` multiplies as a complex number, so `I` is
their `i`. It replaces the one-line output that showed the square without saying why.

## Decisions (the agent's)

1. `i*2 == -1` was read as `I * I = -1`, with the notebook's name `I`.
2. The middle steps of the chain are written by hand, since gacalc multiplies them out
   at once; the last value is computed.

## Checks

The format gate and `make check-notebooks` passed, and the notebook's `show_equal` calls
ran with no unequal chain.
