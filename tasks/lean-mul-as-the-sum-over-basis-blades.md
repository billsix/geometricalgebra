# Lean: `mul` in `G1`, `G2` and `G3` as the sum over basis blades, and distributivity shown

**Status:** in progress (approved, William Emerison Six <billsix@gmail.com>, 2026-12-31)

**Priority:** 4

**Difficulty:** 6

**Created:** 2026-12-31

**Depends on:** `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md` (done
2026-12-31; it came first because both rewrite `G1.lean`, `G2.lean` and `G3.lean`).
**Before:** `tasks/lean-chain-shared-links.md`, whose expanded product is stated below
`mul_add` and `add_mul`.

## BLUF

`mul`, the geometric product, is the one definition in `G1`, `G2` and `G3` still written
as a finished coefficient table. Rewrite it as the sum a student gets by writing both
factors in the basis and distributing (4, 16 and 64 terms), with `mul_table` proving
that sum equal to the table, and rewrite `mul_add`, `add_mul` and their siblings so each
proof shows that it rests on distributivity of real numbers. Done when `proofs/check.sh`
exits 0, the declaration count is the old one plus the new theorems, and no proof of a
distributive law is `ext <;> ring` with no comment.

## Context

- **Why.** Read `CLAUDE.md`, "What the Lean proofs are for", and
  `tasks/reference/lean-for-gacalc.md`, "What these proofs are for", first. For a
  student the argument runs: write `a` and `b` in the basis, distribute, apply the basis
  products (`e_1 * e_1 = 1`, `e_1 * e_2 = -(e_2 * e_1)`), collect. The table is where
  that ends. Today the Lean starts at the table and proves distributivity from it, which
  checks consistency and explains nothing.
- **What exists** (read 2026-12-31). `mul` is a struct literal of coefficients
  (`G2.lean`, below the vector-space operations). `mul_add`, `add_mul`, `mul_sub`,
  `sub_mul`, `smul_mul`, `mul_smul` and `mul_assoc` are each
  `simp only [mul, …]; ext <;> ring`. The basis products are theorems (`e_1_sq`,
  `e_1_mul_e_2`, `e_2_mul_e_1`, …). `Gn`'s product is
  `(A * B) C = ∑ S, sign S (S ∆ C) * A S * B (S ∆ C)` (`Gn.lean`), tied to these by
  `toG2_mul` and `toG3_mul` (`GnG2G3.lean`). About 224 theorems unfold `mul` (the count
  in `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`).
- **The model** is `wedge`: commit `e226e125` made it a written-out sum with
  `wedge_table`, and the lemma lists that had unfolded `wedge` gained `wedge_table`. The
  record is `tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`.
- **Method:** `tasks/reference/lean-one-step-proof-chains.md` (a chain, a group of
  facts, the comment a `ring` step carries) and
  `tasks/reference/lean-ga-proof-architecture.md`. The file order rule is
  `tasks/reference/algebra-teaching-order.md`. Run Lean through `make shell-exec`
  (`proofs/check.sh`); never read `proofs/.lake`.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

Both were the agent's recommendations, which the maintainer took. They replace his
earlier answer that `mul` stay a table, which the agent had recommended by counting the
theorems a change would touch.

1. **The proofs of the distributive laws are rewritten coordinate by coordinate,** so
   each shows real-number distributivity as its reason.
2. **The written-out sum is the definition of `mul`, and `mul_table` is the theorem,**
   measured in a scratch copy first.

## The shape

For `G2`, with `a = a.s + a.c1 * e_1 + a.c2 * e_2 + a.c12 * e_12` and the same for `b`,
`mul a b` is sixteen terms, one per pair of basis blades, in the order a student writes
them (by the blade of `a`, then the blade of `b`), each the product of the two
coefficients times the blade their product comes to, with its sign:

```lean
add (add (add (smul (a.s * b.s) one) (smul (a.s * b.c1) e_1)) …)
    … (smul (a.c1 * b.c2) e_12) … (smul (-(a.c2 * b.c1)) e_12) … (smul (-(a.c12 * b.c12)) one)
```

**The order of the terms is free.** The maintainer wants the product *explained* by
grade parts before distribution, in the book
(`tasks/book-geometric-product-by-grades-then-distribution.md`) and by the expanded
product theorem (`tasks/lean-chain-shared-links.md`); he does not require it to be
*defined* that way ("maybe it doesn't have to be defined that way, but at least
explained", William Emerison Six <billsix@gmail.com>, 2026-12-31). Grouping the terms by
the grades of the two factors costs nothing where the blade order already does it (`s`,
`e_1`, `e_2`, `e_12`), so prefer it, and do not bend the definition to get it.

The definition cannot say `mul e_1 e_2` inside itself, so each term already holds the
blade the pair comes to. The basis-product theorems (`e_1_mul_e_2 : mul e_1 e_2 = e_12`)
then say, one pair at a time, that the term's blade is that product; keep them directly
below `mul_table`, and check that all pairs are stated (16 in `G2`, 64 in `G3`; add the
missing ones only if a chain cites them, and say which were left out).

`mul_table` states that the sum equals today's struct literal, as a chain: one
coordinate at a time, the terms that land on that blade collected (`ring`, with its
comment). This is "unrolled equals coordinates" for the product.

**Which sum is it?** It is `Gn`'s product with `n` filled in: the sum over pairs of
blades `S`, `T` of `sign S T * A S * B T` on the blade `S ∆ T`. Say so in the doc
comment, and re-prove `toG2_mul` and `toG3_mul` against the new definition. `G1` has no
bridge yet (`tasks/lean-bridges-from-gn-for-all-grades-and-g1.md` adds it).

**The tables come from the oracle,** `tools/derive_lean_algebra.py`, never typed by
hand; extend it to print the term list if it does not.

**Distributivity.** `mul_add (a b c) : mul a (add b c) = add (mul a b) (mul a c)` keeps
its statement. Its proof becomes: both sides to their tables (`mul_table`), then one
coordinate at a time, each closed by a step whose comment names the law of the real
numbers used (`x * (y + z) = x * y + x * z`, with commutativity and associativity to
regroup). The same for `add_mul`, `mul_sub`, `sub_mul`, `smul_mul`, `mul_smul`, in all
three algebras. `mul_assoc` is the long one (in `G3`, 8 coordinates of 64 products
each): do it the same way if the build time allows, otherwise leave it a leaf and say so
with the measured time.

## Milestones

Each is an unsigned commit on the branch the Lean work is on, after `proofs/check.sh`
and `entrypoint/format.sh` exit 0 (run through `make shell-exec`).

1. **Measured in scratch copies.** `SpikeG2Mul.lean` and `SpikeG3Mul.lean`: the new
   definition, `mul_table`, and the file's own theorems repaired. Record in this task:
   which proofs broke and how each was repaired (expected: `mul_table` added to a lemma
   list), the build time before and after, and whether `G3`'s 64 terms need a helper.
   Check: both build; the scratch files are deleted and no `Spike*.lean` is in
   `git status`. If the repair is not mechanical, stop here and report.
2. **`G1`:** `mul` written out, `mul_table`, every dependent proof repaired. Check:
   `proofs/check.sh`; the declaration count is the old one plus the new theorems.
3. **`G2`:** the same, with `toG2_mul` re-proved.
4. **`G3`:** the same, with `toG3_mul` re-proved.
5. **The distributive laws, coordinate by coordinate,** in all three algebras. Check:
   `git grep -n -A2 -E 'theorem (mul_add|add_mul|mul_sub|sub_mul|smul_mul|mul_smul)\b'`
   on the three files shows no `ext <;> ring` proof without a comment.
6. **Documents.** `tasks/reference/lean-ga-proof-architecture.md` (the definition, the
   new theorems, what `mul_assoc` is), `tasks/reference/lean-one-step-proof-chains.md`
   (the row for the product), `proofs/README.md`, the `CHANGELOG.md` entry if the proofs
   have one, and the facts in the other open Lean tasks that this changes
   (`tasks/lean-chain-shared-links.md` cites `mul_add` and `add_mul`). Check:
   `python tools/check_lean_arch_doc_names.py` exits 0.
7. **One voice.** This task as its done-record, and the reference documents it changed
   read through in their own voice, in a commit that changes nothing else.

## Not in this task

- `Gn`'s product, which is Mathlib-style and stays.
- The expanded product by grades, `A * B = Σ_r Σ_s ⟨A⟩_r * ⟨B⟩_s`
  (`tasks/lean-chain-shared-links.md`). That expansion is over grade parts; this one is
  over basis blades. A student meets this one first.
- Book pages (`tasks/book-pages-for-chains-from-gn-to-coordinates.md`).

## What was done

Kept as the work goes. A reading of the tree on 2026-12-31 predicted that every proof
which unfolds `mul` does it through a lemma list, so that naming `mul_table` there would
be the whole repair. The measurement confirmed it.

### Milestone 1: measured in the working tree, 2026-12-31

- **The scratch copy was the working tree, uncommitted,** not `Spike*.lean` files: the
  measurement then covers the whole library, and a second copy of `proofs/` would need
  its own 7.7 GB `.lake`.
- **The terms come from the oracle:** `tools/derive_lean_algebra.py <n> --lean-mul`
  prints the body of `mul`, one term to a line, by the blade of `a` and then the blade
  of `b`, with the basis product beside each term.
- **The codemod** is `tasks/adhoc/lean-mul-as-the-sum-over-basis-blades/unroll_mul.py`:
  it writes the definition, writes `mul_table` below it with the old coefficient form
  unchanged, and repoints the lemma lists of one algebra.
- **What broke:** with all three algebras converted (237 lemma-list elements: 20 for
  `G1`, 97 for `G2`, 120 for `G3`), 2 proofs of the library failed, both in
  `ProjectionRotation3D.lean` (`versor_mul_project_eq`, `versor_mul_reject_comm`) and
  both at `congr 1`, which tries `rfl` on two products and ran out of heartbeats
  unfolding 64 terms each. `refine congrArg (smul _) ?_` in its place says the step that
  was meant, and both build. No other proof needed a change, and `G3` needs no helper.
- **Build time:** `G3.lean` 5.5 s, `G2.lean` 4.1 s, `G1.lean` 3.3 s and `GnG2G3.lean`
  7.5 s after. The unchanged library builds from nothing in 69 s; the converted one is
  timed at milestone 4.
- **Decision:** the repair is mechanical, so the task goes on.
