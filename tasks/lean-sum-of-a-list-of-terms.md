# Lean: write a long sum as the sum of a list, not as nested `add`s

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>,
2026-12-31), on the branch `lean-sum-of-a-list`

**Priority:** 5

**Difficulty:** 4

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-31, with this
sketch:

```lean
def sum (terms : List M) : M :=
  terms.foldl add zero -- Assumes you have a `zero : M` element

-- Usage:
sum [
  smul (a.s * b.s) one,
  smul (a.s * b.c1) e_1,
  smul (a.s * b.c2) e_2,
  smul (a.s * b.c12) e_12
]
```

## BLUF

`G1.lean`, `G2.lean` and `G3.lean` write a sum of many terms as
`add (add (add … ) … ) …`, so the reader counts parentheses to see a plain list of
terms. Give each algebra a `sum : List G → G` and write those sums as `sum [ …, …, … ]`.
Done means `mul` in all three files, and the other definitions the first milestone
selects, read as lists of terms, and `make lean` passes with no theorem's statement
changed.

## Context (read first)

- `CLAUDE.md`, "What the Lean proofs are for": a definition is judged by whether a
  student can read it.
- `tasks/reference/lean-one-step-proof-chains.md` (the rule for a proof chain) and
  `tasks/reference/lean-ga-proof-architecture.md`, "How each definition is written,
  against `Gn`".
- `mul` in `proofs/GacalcProofs/G2.lean`: 16 terms in four groups, one group for each
  basis blade of `a`, with a comment beside each term. In `G3.lean` it has 64 terms in
  eight groups. These terms are printed by
  `python tools/derive_lean_algebra.py N --lean-mul`, so the tool changes too.
- `wedge`, `inner` and `reverse` there are sums over the grades, also nested `add`s.
  Lines holding nested `add`s: 62 in `G3.lean`, 38 in `G2.lean`, 4 in `G1.lean`, and a
  few in a dozen other files (a rough search).

## What was tried (2026-12-31, scratch files checked with `lake env lean`)

`mul` was rewritten as a list and its `mul_table` proved again. The proof is today's,
with `sum`, `zero` and the fold's name (`List.foldl` or `List.foldr`) added to its
`simp only`.

| Form | 𝒢₂ | 𝒢₃ |
| -- | -- | -- |
| one flat list, `foldl` or `foldr` | proved | fails: `maximum recursion depth has been reached` |
| the same, with `set_option maxRecDepth 4000` | not needed | proved |
| a list of lists, `sum [sum [ … ], sum [ … ], …]`, one inner list for each blade of `a` | not tried | proved, no option needed |

The two rules a reader would use to unroll a sum:

- With `foldr`, `sum [] = zero` and `sum (x :: xs) = add x (sum xs)` are both `rfl`.
- With `foldl`, `sum [] = zero` is `rfl`. The other was left unproved: it needs `add` to
  be associative and an induction on the list.

## Recommended form

```lean
/-- The sum of a list of multivectors: `sum [x, y, z]` is `x + (y + (z + 0))`. -/
noncomputable def sum (terms : List G2) : G2 := terms.foldr add zero
```

- **`foldr`, where the sketch has `foldl`.** The value is the same. `foldr` makes the
  unrolling rule true by definition, so a chain can cite it with `rfl`.
- **A list of lists for `mul`,** so the grouping by the blades of `a`, and its comments,
  stay as they are.
- **One definition in each of the three files,** as `add` and `zero` are.

## Milestones

1. `sum`, `sum_nil` and `sum_cons` are in `G1`, `G2` and `G3`, beside `add`, and `mul`
   in `G2` is a list of lists. Check: `make lean` passes, and `git diff` shows no
   changed theorem statement. This entry then lists the other definitions to convert.
2. `mul` in `G1` and `G3`, and `tools/derive_lean_algebra.py --lean-mul` prints the list
   form. Check: `make lean`, and the tool's output equals the text in the files.
3. The definitions listed in milestone 1. Check: `make lean`, and
   `python tools/check_one_step_proofs.py` reports no more rows than before.
4. The voice rewrite of this document, and the reference documents that show `mul`'s
   form.

## Watch for

- **Proofs that name `add` after unfolding a definition** need `sum` and `List.foldr` in
  the same `simp only`, and leave an `add … zero` at the end of each list. In a chain
  that shows as a step, "adding 0 changes nothing"; the check tool's table of fact
  groups needs `sum` in it.
- **A sum of two or three terms** may read better as `add`. Convert where the
  parentheses are what is hard to read.
- **Nothing checks for a weakened statement** (`tasks/reference/lean-for-gacalc.md`), so
  read the diff of every theorem's statement.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

1. `sum` is a `foldr`, so that its unrolling rule is true by definition.
2. Only sums of four terms or more change; a sum of two or three keeps `add`.
