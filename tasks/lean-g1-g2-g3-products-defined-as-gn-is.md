# Lean: define the dot and wedge of `G1`, `G2`, `G3` the way `Gn` defines them

**Status:** open — investigation, not started

**Priority:** 5

**Difficulty:** 5

**Created:** 2026-12-31

**Next:** `tasks/lean-one-step-chain-from-gn-to-coordinates.md` (it builds on what this
one decides)

## BLUF

`proofs/GacalcProofs/Gn.lean` defines Hestenes' inner and outer products as he does: a
sum over grades of a grade part of the geometric product. `G1.lean`, `G2.lean` and
`G3.lean` define `wedge` as a table of coefficients and `dot` as one coefficient of the
product. The maintainer wants the fixed-dimension definitions to read like the general
one, with the difference that the top grade is known: the sum written out term by term
("loop unrolling"), or a sum with a stated upper bound (William Emerison Six
<billsix@gmail.com>, 2026-12-31). This task investigates that across everything in
`proofs/`, and ends with a recommendation and follow-on tasks. It changes no definition
itself.

## Context

Read first:

- `proofs/GacalcProofs/Gn.lean`, sections 1 and 5 (`sign`, the `Mul` instance,
  `gradePart`, `inner`, `outer`, `dot`, `wedge`, `outer_vec`, `inner_vec`).
- `proofs/GacalcProofs/G1.lean`, `G2.lean`, `G3.lean`: the definitions block at the top
  of each.
- `proofs/GacalcProofs/GnG2G3.lean`: how the two are tied together today.
- `proofs/GacalcProofs/GradeProjection.lean` and `Contractions.lean`.
- `tasks/reference/lean-ga-proof-architecture.md`, "The general algebra `Gn n` (every
  dimension)" and the coverage table near its end;
  `tasks/reference/algebra-teaching-order.md` (the order of declarations in the `G*`
  files); `tasks/reference/lean-for-gacalc.md`.
- `tasks/archive/2026/12/19/lean-general-gn-product-and-hestenes-dot-wedge.md`, the
  record of the `Gn` work, and `tasks/lean-theorems-left-unstated-2026-12-19.md`, which
  already lists "the general `outer` is bridged to `G3.wedge` for vectors only" and "no
  bridge to `G1`".

**A recorded decision is being reopened.** The architecture document says the
hand-written `G1`/`G2`/`G3` "stay as they are; the maintainer's decisions, William
Emerison Six <billsix@gmail.com>, 2026-12-17", and `Gn.lean`'s header repeats it. This
task exists because the maintainer, having read the result, asked for the comparison on
2026-12-31. The investigation may recommend changing them; record the new decision in
that document when it is made.

### What the definitions are today (read 2026-12-31, at commit `0cd059c2`)

`Gn n` (a multivector is a function from blades, `Finset (Fin n)`, to `ℝ`):

```lean
-- the product: e_S * e_T = ± e_{S ∆ T}
mul A B := fun C => ∑ S, (sign S (S ∆ C) : ℝ) * A S * B (S ∆ C)

gradePart (r : ℕ) (A : Gn n) : Gn n := fun S => if S.card = r then A S else 0

-- H&S eq. 1.21
inner (A B : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1), ∑ s ∈ range (n + 1),
    if r = 0 ∨ s = 0 then 0 else gradePart (max r s - min r s) (gradePart r A * gradePart s B)

-- H&S eq. 1.22
outer (A B : Gn n) : Gn n :=
  ∑ r ∈ range (n + 1), ∑ s ∈ range (n + 1), gradePart (r + s) (gradePart r A * gradePart s B)

-- for two vectors only
dot (a b : Gn n) : ℝ := (a * b) ∅
wedge (a b : Gn n) : Gn n := gradePart 2 (a * b)
```

with `outer_vec : outer a b = wedge a b` and `inner_vec : inner a b = dot a b • 1` for
vectors.

`G2` (a structure with fields `s`, `c1`, `c2`, `c12`; `G1` and `G3` are the same shape
with 2 and 8 fields):

```lean
mul a b   -- a table: four coefficients, each a sum of four products
wedge a b where
  s := a.s * b.s
  c1 := a.c1 * b.s + a.s * b.c1
  c2 := a.c2 * b.s + a.s * b.c2
  c12 := a.c1 * b.c2 - a.c2 * b.c1 + a.c12 * b.s + a.s * b.c12
dot a b : ℝ := (mul a b).s
```

`G3.wedge`'s doc comment says it was "transcribed from gacalc's `Gn`": the table is the
output of the general rule, written down with the rule left out.

### What is already visible without investigating

1. **The table is the unrolled sum, with the sum missing.** `G2.wedge` is `outer` at
   `n = 2` after every term is computed. Nothing in `G2.lean` says so, and no theorem
   states it: `toG2_wedge` relates `Gn.wedge` (two vectors) to `G2.wedge` under
   `IsVector` hypotheses only. There is no `toG2_outer`.
2. **One name, two meanings.** `G2.wedge` is the outer product of any two multivectors.
   `Gn.wedge` is the wedge of two vectors; the general one there is `Gn.outer`.
3. **`dot` is the scalar product.** In `G1`/`G2`/`G3`, `dot a b = (mul a b).s` for any
   multivectors, which is `⟨A * B⟩₀`, Python's `scalar_product` (the doc comments say
   so). It is Hestenes' inner product only on two vectors. No `G2.inner` or `G3.inner`
   exists; the architecture document's table lists `inner_product` as PARTIAL.
4. **The grade part comes after the products.** `rVectorPart` is defined in
   `GradeProjection.lean`, which imports `G2`/`G3`, as a `match` on `r`. A wedge defined
   through grade parts needs it first, inside `G2.lean`, in the teaching order.
5. **Contractions take the grades as arguments.** `leftContraction (k m : ℕ) (a b : G3)`
   is `rVectorPart (m - k) (mul a b)`, for `G3` only, with the caller saying what the
   grades are. `Gn` has no contraction to compare with.
6. **`Gn` is a ring; the structs are not.** `Gn` writes `+`, `*`, `•` and `∑`. The
   structs have `add`, `mul`, `smul` as plain functions and no `AddCommMonoid` instance,
   so `∑ r ∈ range 3, …` does not typecheck on `G2` today.
7. **Much rests on these definitions.** 888 theorems in `proofs/GacalcProofs/`; the word
   `wedge` appears 485 times (most in `ReciprocalFrame3D`, `G3`, `ProjectionRotation3D`,
   `G2`, `ReciprocalFrame2D`); 330 proofs contain `ext <;>`, the pattern that unfolds a
   definition to coefficients and closes with `ring`. A changed definition breaks every
   proof that unfolds it, unless the table survives as a theorem those proofs can
   rewrite with.
8. **`Gn` is imported last** (`proofs/GacalcProofs.lean`): the `G*` files cannot mention
   it today.

## What to investigate

### 1. Inventory: every definition, across all of `proofs/`

For each `def` in `G1.lean`, `G2.lean`, `G3.lean` and in every file built on them
(`git grep -n -E '^(noncomputable )?def ' -- proofs/GacalcProofs`), one row:

- the definition and where it is;
- what `Gn.lean` has for the same thing, if anything, and whether a bridge theorem in
  `GnG2G3.lean` ties them;
- how it is written: (a) the way Hestenes and `Gn` state it; (b) a coefficient table
  that is the unrolled form of (a); (c) more specific than it needs to be for another
  reason (grades passed in by the caller, a field read such as `(wedge a b).c12`, a
  definition for vectors that the book states for multivectors); (d) coordinates on
  purpose (`vec`, the basis constants, `IsVector` as field equations);
- for (b) and (c): how many theorems unfold it (`tools/lean_usage.py` and `git grep`).

Expected to need a decision, beyond `wedge` and `dot`: `mul` itself, `reverse`,
`normSq`, `dual`, `rVectorPart`/`evenPart`/`oddPart`, `leftContraction`/
`rightContraction`, `Measures.area`/`volume`/`signedArea`, `Cross.cross`/`signedVolume`,
`IsVector`/`IsBivector`/`IsTrivector`, and whatever `Reflect`, `Exp`, `Rotor` and
`GeneralInverse` define.

The table goes in `tasks/reference/lean-ga-proof-architecture.md` (it is knowledge about
the corpus, and outlives this task).

### 2. The candidate shapes, each tried on `G2.wedge`

Spike each in a scratch copy (a throwaway file under `proofs/`, never committed), and
measure: does `G2.lean` still build, how many proofs in `G2.lean` break, and what does
the smallest repair look like.

- **(A) A sum with a stated upper bound**, on the struct:

  ```lean
  noncomputable def wedge (a b : G2) : G2 :=
    ∑ r ∈ Finset.range 3, ∑ s ∈ Finset.range 3,
      rVectorPart (r + s) (mul (rVectorPart r a) (rVectorPart s b))
  ```

  Needs `rVectorPart` moved ahead of it and an `AddCommMonoid G2` instance (and then a
  choice: does the rest of the file keep writing `add a b`, or move to `+`?).

- **(B) The loop unrolled by hand**: the same nine terms written as nested `add`, or
  only the ones that can be nonzero (`r + s ≤ 2`: six terms). No instance needed. It
  reads as "the sum, with the grades filled in", which is the maintainer's first
  wording.

- **(C) Through `Gn`**: `wedge a b := toG2 (Gn.outer (ofG2 a) (ofG2 b))`. One definition
  for every dimension, but `Gn` would have to come first in the import order, which
  turns the teaching order (`G1`, `G2`, `G3`, then the general case) around.

- **(D) The table stays the definition; the sum becomes a theorem**
  (`wedge_eq_sum_of_grades`). The least change, and not what was asked for: the reader
  of `G2.lean` still meets the table first. Measure it anyway, as the baseline.

For (A), (B) and (C) the old table must come back as a theorem, proved once:

```lean
theorem wedge_table (a b : G2) : wedge a b = ⟨a.s * b.s, …, …, …⟩
```

and the existing proofs that say `simp [wedge]` or `unfold wedge` then say
`rw [wedge_table]`. Count how many need that edit, and whether a `@[simp]` on the table
theorem makes most of them pass untouched.

The same four shapes then apply to `dot` and to a new `inner`.

### 3. Names

Decide, and record why:

- whether `G*.wedge` is renamed `outer` (matching `Gn` and Hestenes) with `wedge` kept
  for two vectors, or `Gn.outer` is renamed, or both stay with a note;
- whether `G*.dot` is renamed for what it is (the scalar product), and a real `inner`
  (H&S eq. 1.21) and a vector `dot` are added beside it. Python has all three
  (`scalar_product`, `inner_product`, `dot`); `CLAUDE.md`'s "Dot product for vectors,
  scalar product only where it is meant" is the rule the Python follows, and the Lean
  names should not contradict it.

A rename touches the `twin:` comments
(`tasks/reference/lean-python-notebook-workflow.md`), the names the book pages cite,
`tools/check_lean_arch_doc_names.py`'s input and `tools/derive_lean_algebra.py`. List
what each rename would touch before recommending it.

### 4. The bridges that are missing

Whatever shape is chosen, these state that the fixed-dimension definition **is** the
general one, for all multivectors and not only vectors: `toG2_outer`, `toG3_outer`,
`toG2_inner`, `toG3_inner`, a `toG2_gradePart`/`toG3_gradePart`, and the whole `G1`
bridge (`toG1`, `ofG1` and its theorems). Say which exist, which are cheap, and which
belong to `tasks/lean-theorems-left-unstated-2026-12-19.md` instead.

### 5. Cost

`make lean` takes 15 to 28 minutes and needs the image built with `USE_LEAN=1`. For the
spikes, build one file at a time inside the container
(`make shell-exec CMD='cd proofs && lake build GacalcProofs.G2'`). Report, for the
recommended shape: files touched, proofs edited, and the build time before and after (a
definition as a sum may slow `simp` and `decide`).

## Deliverable

- The inventory table and the measurements, in
  `tasks/reference/lean-ga-proof-architecture.md`.
- A recommendation: one shape, the naming, and the order of work, with what was tried
  and rejected.
- Follow-on task documents, each `proposed — needs go-ahead`: at least one for the
  redefinitions (probably one per algebra: `G1` first as the smallest, then `G2`, then
  `G3`) and one for the missing bridges.
- Questions for the maintainer as a numbered list, each with the options named.

## Not in this task

- Changing any definition in the committed tree.
- The step-by-step chain of proofs from `Gn` to coordinates: that is
  `tasks/lean-one-step-chain-from-gn-to-coordinates.md`. This task settles what the
  definitions are; that one settles how the proofs between them read.
- The Python library. Its `Gn` computes these products by the general rule and the
  generated `g1.py`–`g3.py` are the unrolled closed forms, written by
  `tools/gen_specialized.py`; that is the same relation this task is about, already in
  place on the Python side. Mention it in the write-up as the model.
