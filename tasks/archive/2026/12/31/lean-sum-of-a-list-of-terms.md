# Lean: a sum of many terms is a list, not nested `add`s

**Source:** the maintainer's request and sketch (William Emerison Six
<billsix@gmail.com>, 2026-12-31): `sum [x, y, z, w]` in place of
`add (add (add x y) z) w`, whose parentheses a student has to count.

`G1`, `G2` and `G3` each gained `sum`, with `sum_nil` and `sum_cons`, both true by
`rfl`. `mul` became a list of lists, one inner list for each blade of `a`; `wedge`,
`inner` and `G3`'s `reverse` became lists. The chains that prove their coordinate
tables, and the ones that link them to `Gn`, go through the lists.
`tools/derive_lean_algebra.py --lean-mul` prints the list form of `mul`.

The rules that came out of it are in `tasks/reference/lean-ga-proof-architecture.md`, "A
sum of four or more terms is a list".

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

1. `sum` is a `foldr` and not the sketch's `foldl`, so that its unrolling rule is true
   by definition.
2. Only sums of four terms or more changed; a sum of two or three keeps `add`.

Decided while doing the work:

- **Theorem statements kept `add`,** the long ones included (`eq_sum_rVectorPart` and
  `eq_smul_basis` in `G3`), since other proofs rewrite with them.
- **The step checker gained one group, "a sum as a list"**, which holds `sum_cons`,
  `sum_nil`, `add_assoc`, `add_zero`, `zero_add` and `neg_zero`. Writing a sum as a
  list, or adding one up, is one idea to a student; split by the older groups it would
  have repeated a sum of up to sixteen terms for the sake of a `+ 0`.
- **`mul` is not one flat list:** in `G3`, 64 terms in one list reach Lean's recursion
  limit.

## Milestones

- **1 to 3:** `sum` in the three files; `mul` as a list of lists, printed by the tool;
  the other definitions of four or more terms. Commit `e820bf9c`. They were planned as
  three commits and made as one, since one script rewrote the files together. Checked:
  `proofs/check.sh` passed (1667 declarations), `python tools/check_one_step_proofs.py`
  read 68 chains and printed no row, the tool's output for `n = 1, 2, 3` equaled the
  text in the files, and a comparison of every theorem in the four files found no
  changed statement.
- **4:** this rewrite.
