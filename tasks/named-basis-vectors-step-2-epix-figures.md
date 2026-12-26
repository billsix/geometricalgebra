# Named basis vectors, step 2: the ePiX figures

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 5

**Part of:** `tasks/named-basis-vectors.md`

**Depends on:** step 1.

**Next:** `tasks/named-basis-vectors-step-3-graphers.md`

## BLUF

Every ePiX figure labels its axes and basis arrows with the current names. Done means no
figure shows `e_1` when `e_1` has been named.

## Plan

1. `basis_vectors` in `epixscene/scene2d.py` and its twin in `scene3d.py` ask step 1 for
   each label.
2. The figure modules' hardcoded strings (`|a| * e_1`, `x'_1 * e_2`, function labels)
   ask for it too.
3. `nbplotutils`' axis labels (deprecated module, two lines).
4. With no names set, render the book's figures before and after and compare: nothing
   may change.
