# Lean: `wedge` in `G1`/`G2`/`G3` as Hestenes' sum over grades, written out

**Status:** in progress — started 2026-12-31 under the maintainer's conditional
permission (see "Go-ahead")

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-31

**Source:** `tasks/lean-g1-g2-g3-products-defined-as-gn-is.md`, "Findings (2026-12-31)"
and its open questions 1, 2, 5 and 8

**Next:** `tasks/lean-inner-product-in-g2-g3.md`,
`tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`

## BLUF

Replace the coefficient-table definition of `wedge` in `proofs/GacalcProofs/G1.lean`,
`G2.lean` and `G3.lean` by H&S eq. 1.22 with the grades filled in: the sum of
`⟨⟨a⟩_r * ⟨b⟩_s⟩_(r+s)` written out as nested `add`. The old table becomes the theorem
`wedge_table`, and the 88 lemma lists that name `wedge` name `wedge_table` instead. Done
when `make lean` passes and no proof other than those lists changed.

## Context

Read first: `tasks/reference/lean-ga-proof-architecture.md`, the section "How each
definition is written, against `Gn` (inventory, 2026-12-31)" and its "Measurements";
`tasks/reference/algebra-teaching-order.md`; `proofs/GacalcProofs/Gn.lean` section 5
(`gradePart`, `outer`).

This was measured on a scratch copy of all 43 files on 2026-12-31, at commit `e226e125`:
with the steps below, the whole library built with 0 errors and 0 warnings and no other
edit, in 69 s against 67 s unchanged. The scratch copy and the script that made it were
deleted; the steps are written out here so they can be redone.

**Waits on the maintainer's answers** to questions 1 and 2 of the source task (the
shape, and six or nine terms in `G2`). The plan below is for the recommended answers:
nested `add`, every term of the double sum.

## Go-ahead

The maintainer (William Emerison Six <billsix@gmail.com>, 2026-12-31) went to bed with
this permission: "If you look at them, and you think that you understand my tasking well
enough, that basically I'm not using lean the way I think it's normally intended, but
I'm using it to prove everything ourselves, every step of the way, then I give you
permission to go ahead and implement the task after the investigation is complete."

The agent took it for this task only, and took the recommended answers to the four
questions of the source task that this task depends on. They are the agent's choices
under that permission, for the maintainer to overrule:

- **Question 1, the shape: (a)** the sum unrolled as nested `add`. His request named
  "loop unrolling" first and a bounded summation second.
- **Question 2, the terms: (a)** every term of the double sum (4 in `G1`, 9 in `G2`, 16
  in `G3`), so that nothing is left out by a judgment the reader cannot see.
- **Question 5, the name: (a)** `wedge` is kept.
- **Question 8:** yes.

Questions 3, 4, 6 and 7 of the source task, and all eight of
`tasks/lean-one-step-chain-from-gn-to-coordinates.md`, are not answered; the other
follow-on tasks stay proposed. The work is on its own branch,
`lean-wedge-as-the-unrolled-sum`, on top of `double-integral-grapher`, so it can be left
unmerged.

## Plan

One commit per algebra, `G1` first.

1. **Move the grade part ahead of the products.** Cut `rVectorPart` for `G2` and for
   `G3` out of `proofs/GacalcProofs/GradeProjection.lean` and paste each, unchanged,
   above `wedge` in `G2.lean` and `G3.lean` (after `mul`, which it does not need, and
   after `smul`, `add`, `one` and the basis constants, which the `G2` one uses). Write
   one for `G1`: `| 0 => ⟨a.s, 0⟩ | 1 => ⟨0, a.c1⟩ | _ => ⟨0, 0⟩`. `evenPart`, `oddPart`
   and the grade-part theorems stay in `GradeProjection.lean`.
2. **Redefine `wedge`** as the nested `add` of
   `rVectorPart (r + s) (mul (rVectorPart r a) (rVectorPart s b))` for `r` and `s` from
   0 to the top grade, grouped by `r` the way a double sum unrolls
   (`(t00 + t01 + t02) + (t10 + t11 + t12) + (t20 + t21 + t22)` in `G2`). The source
   task shows the `G2` definition in full. Keep the `r = …, s = …` reading visible:
   write the grade as `(1 + 2)`, not `3`.
3. **State the old table as a theorem**, directly below:
   `theorem wedge_table (a b : G2) : wedge a b = ⟨a.s * b.s, …⟩`, the right-hand side
   being the old definition's four fields in order. Proof measured for the six-term
   form:
   `simp only [wedge, rVectorPart, mul, add, smul, one, e_1, e_2, e_12]; ext <;> ring`
   (for `G1` and `G3`, whose `rVectorPart` is struct literals:
   `simp only [wedge, rVectorPart, mul, add]; ext <;> ring`). The nine-term form was
   built only through the `∑` spike, where the same `simp only` reduced
   `rVectorPart (1 + 2)` and `rVectorPart (2 + 2)`; expect it to work and check.
4. **Point the proofs at the table.** In every tactic lemma list (`simp only […]`,
   `simp […]`, `rw […]`), an element that is exactly `wedge`, or `wedge` qualified by a
   namespace (`G2.wedge`), becomes `wedge_table` with the same qualifier. An occurrence
   that is applied to arguments (`normSq_nonneg (wedge a b)`) is not an element and does
   not change. In the `Gn*.lean` files change only the qualified `G1.`/`G2.`/
   `G3.wedge`: a bare `wedge` there is `Gn.wedge`. Counted on 2026-12-31: 88 lists in 24
   files. Write the edit as a script under `tasks/adhoc/` and run it once per commit,
   restricted to that algebra's namespace where a file holds both `G2` and `G3`.
5. **Doc comments.** `wedge`'s comment in each file says it is the outer product of any
   two multivectors, H&S eq. 1.22, and names `Gn.outer`. `G3.wedge`'s "transcribed from
   gacalc's `Gn`" moves to `wedge_table`.
6. **Gate and documents.** `make lean`. Then
   `tasks/reference/lean-ga-proof-architecture.md`: the inventory rows for `wedge` and
   `rVectorPart`, the section "dot/wedge/measures and `rVectorPart`" (its alternative
   (b) is now what was done, for `wedge`), and the sentence "the hand-written
   `G1`/`G2`/`G3` stay as they are", with the new decision and its date.
   `python tools/check_lean_arch_doc_names.py` afterwards.

## Not in this task

`mul`, `reverse`, `dot`, a new `inner`, any rename, the bridges to `Gn`.
