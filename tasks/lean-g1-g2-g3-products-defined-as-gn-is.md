# Lean: define the dot and wedge of `G1`, `G2`, `G3` the way `Gn` defines them

**Status:** investigated 2026-12-31 — waits for the maintainer's answers ("Open
questions", at the end)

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

## Findings (2026-12-31)

Done at commit `e226e125`. The inventory tables and every measurement are in
`tasks/reference/lean-ga-proof-architecture.md`, "How each definition is written,
against `Gn` (inventory, 2026-12-31)"; this section says what they mean for the
decision. All Lean was built in the project's container on scratch copies under
`proofs/GacalcProofs/`, deleted afterwards; no tracked `.lean` file changed.

### What was tried

1. **Inventory.** Every `def` outside the `Gn*.lean` files, classified. Five are tables
   of a rule `Gn` states (`mul`, `wedge`, `reverse`, `rVectorPart`, the two sign maps of
   `GeneralInverse.lean`); six are narrower than they need to be (`dot` as a name, the
   contractions, three field reads, `inner_vb`, `proj`, `conjNorm`); the rest are
   written from other operations or are coordinates on purpose. 85 theorems unfold
   `wedge`, 61 `dot`, 224 `mul`, 101 `reverse`.
2. **The four shapes on `G2.wedge`.**
   - (A), the `∑` with a bound: builds. Needs `Add`, `Zero` and `AddCommMonoid G2`
     instances, which can only come after the four addition laws, so `wedge` moves below
     them. 10 proofs break; the repair is the table theorem and one word in each.
   - (B), the sum unrolled as nested `add`: builds. Needs `rVectorPart` above `wedge`.
     The same 10 break, with the same repair.
   - (C), through `Gn`: built only as a second definition after `GnG2G3.lean`
     (`wedgeC a b = G2.wedge a b` is three rewrites once `toG2_outer` exists). As the
     definition inside `G2.lean` it needs `Gn.lean` and the bridge first, and
     `GnG2G3.lean` imports `G2.lean` through `Trig.lean`.
   - (D), the table kept and the sum a theorem: builds, 0 break.
3. **The repair without touching proofs.** Mathlib's `eqns` attribute and `@[simp]` on
   the table were tried. Neither works: the proofs say `simp only [wedge, …]`, which
   unfolds the definition itself.
4. **Shape (B) in all three algebras, whole library.** A scratch copy of all 43 files,
   `wedge` unrolled in `G1`, `G2`, `G3` (3, 6 and 10 terms), `rVectorPart` moved into
   them, and one mechanical edit: the element `wedge` in a lemma list becomes
   `wedge_table`. 88 lists in 24 files. **All 43 files built, 0 errors, 0 warnings, no
   other edit.** 69 s against 67 s for an unchanged copy (one run each).
5. **The bridges.** `toG2_gradePart`, `toG2_outer` (all multivectors) and `toG2_inner`
   built in a scratch file. With `wedge` written as all nine terms, grouped the way the
   double sum unrolls, the bridge is the definition, the sum written out and
   `simp only [toG2_add, toG2_gradePart, toG2_mul]`: 279 heartbeats against 3346 for the
   bridge to today's table, and no coordinates in the proof.

Not built: shapes (A), (C), (D) for `G3` and `G1`; any `toG3_` or `G1` bridge; `inner`
as a definition inside `G2.lean`/`G3.lean` (only its unrolled form in a scratch file);
the nine-term form across the whole library (the whole-library run used the six-term
form, and 3 and 10 terms for `G1` and `G3`).

### Recommendation

**Shape (B), with every term of the double sum written (nine in `G2`), and the old table
kept as the theorem `wedge_table`.** In `G2.lean`:

```lean
/-- The outer (wedge) product (H&S eq. 1.22): `⟨⟨a⟩_r * ⟨b⟩_s⟩_(r+s)` summed over the grades
    `r` and `s` from 0 to 2, written out. -/
noncomputable def wedge (a b : G2) : G2 :=
  add (add
    (add (add (rVectorPart (0 + 0) (mul (rVectorPart 0 a) (rVectorPart 0 b)))
      (rVectorPart (0 + 1) (mul (rVectorPart 0 a) (rVectorPart 1 b))))
      (rVectorPart (0 + 2) (mul (rVectorPart 0 a) (rVectorPart 2 b))))
    (add (add (rVectorPart (1 + 0) (mul (rVectorPart 1 a) (rVectorPart 0 b)))
      (rVectorPart (1 + 1) (mul (rVectorPart 1 a) (rVectorPart 1 b))))
      (rVectorPart (1 + 2) (mul (rVectorPart 1 a) (rVectorPart 2 b)))))
    (add (add (rVectorPart (2 + 0) (mul (rVectorPart 2 a) (rVectorPart 0 b)))
      (rVectorPart (2 + 1) (mul (rVectorPart 2 a) (rVectorPart 1 b))))
      (rVectorPart (2 + 2) (mul (rVectorPart 2 a) (rVectorPart 2 b))))
```

Reasons, each from a measurement:

- It is the maintainer's first wording ("loop unrolling with the specifics"), and it
  reads next to `Gn.outer` as the same line with `r` and `s` filled in.
- The cost is known and small: one new theorem per algebra, 88 one-word edits, no proof
  rewritten, build time unchanged.
- It makes the bridge to `Gn` a proof by rewriting, which is what
  `tasks/lean-one-step-chain-from-gn-to-coordinates.md` wants.
- It needs no instance. `G1`/`G2`/`G3` keep writing `add`, `mul`, `smul`, as the
  architecture document records.

Rejected, and why:

- **(A)**: it works, and it is the maintainer's second wording. It costs three instances
  and puts two spellings of addition (`+` and `add`) in one file, and `wedge` has to
  move below the addition laws, away from `mul` and `dot`. It buys the `∑` sign and
  nothing else: the proofs unroll the sum on their first line either way.
- **(C)**: it turns the import order around (`Gn` before `G2`), and `G2.lean` stops
  being readable without `Gn.lean`. The teaching order document puts the concrete case
  first.
- **(D)**: no cost, and the reader of `G2.lean` still meets the table first, which is
  what the maintainer objected to.

**Names.** Recommended: no rename.

- `G*.wedge` is the outer product of any two multivectors, as Python's `^` is; the
  vector-only one is `Gn.wedge`. A doc comment in each place says so, and the new bridge
  `toG2_outer` states that `Gn.outer` is `G2.wedge`. Renaming `G*.wedge` to `outer`
  would touch the 207 theorems that mention it and leave 96 theorem names that contain
  `wedge` describing an operation called `outer`.
- `G*.dot` is `(mul a b).s`, and so is `Gn.dot` (`(a * b) ∅`): the two already agree,
  and `toG2_dot` holds for all multivectors. Both are the scalar product, used as the
  dot product on vectors. Keep the name; add Hestenes' `inner` (H&S eq. 1.21) to `G2`
  and `G3` as the unrolled sum, with `inner_vec : inner a b = scalar (dot a b)` for
  vectors, as `Gn.inner_vec` has. Renaming `dot` would touch 181 theorems that mention
  it and 89 theorem names.
- What a rename would touch, for either: the lemma lists (85 theorems for `wedge`, 61
  for `dot`); 141 lines of `tasks/reference/lean-ga-proof-architecture.md`; 18 `twin:`
  tags name a theorem with `wedge` or `dot` in its name (they change only if theorem
  names change); 11 reader-facing files (`book/docs`, `notebooks`, `src`, `tests`,
  `README.md`) cite such a name; `tools/derive_lean_algebra.py` prints the label
  `wedge  A ^ B` and has no other tie; `tools/check_lean_arch_doc_names.py` reads the
  architecture document's inventory and would list any stale name.

**`mul`, `reverse` and the rest.** Recommended: leave `mul` a table. It is the root (224
theorems unfold it), `toG2_mul`/`toG3_mul` already tie every coefficient to the general
rule, and its unrolled form would be the same table with the signs written as
`sign {0} {1}`. `reverse` could be written as a signed sum of grade parts; it is one
line per algebra today and 101 theorems unfold it. Leave it, unless the maintainer wants
it in the same pass. The narrower definitions (`signedArea`, the contractions,
`inner_vb`, `proj`) are separate questions and none blocks this.

**The missing bridges** (section 4 of "What to investigate"):

| Bridge | State | Cost |
| -- | -- | -- |
| `toG2_gradePart` | built in scratch | one `rcases` and `ext <;> simp` |
| `toG2_outer`, all multivectors | built in scratch | three rewrites with the nine-term `wedge` |
| `toG2_inner` | built in scratch, against an unrolled `inner` | the same shape |
| `toG3_gradePart`, `toG3_outer`, `toG3_inner` | not built | the same proofs with 4 grades and 8 blades |
| `toG1`, `ofG1`, `toG1_mul` and the rest for `G1` | not built | `univ_blade1`, `sum_blade1`, a 2 by 2 table |
| `outer` is associative; `dual` for general `n` | not built | stay in `tasks/lean-theorems-left-unstated-2026-12-19.md` |

**Order of work**, as three follow-on tasks, each `proposed — needs go-ahead`:

1. `tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`:
   `rVectorPart` into the three algebra files, `wedge` unrolled, `wedge_table`, the 88
   edits. `G1`, then `G2`, then `G3`, a commit each.
2. `tasks/lean-inner-product-in-g2-g3.md`: `inner` as the unrolled sum, `inner_vec`, and
   `inner_vb` tied to it.
3. `tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`: the table above.

The Python side is the model and needs no change: `Gn` computes these products by the
general rule and `tools/gen_specialized.py` writes the unrolled closed forms into
`g1.py`–`g3.py`.

## Open questions

Each can be answered by its number and a letter. The recommended letter is marked.

**Questions 1, 2, 5 and 8 were answered by the agent on 2026-12-31,** under the
maintainer's conditional permission of that night, with the recommended letters (1a, 2a,
5a, 8 yes), and the wedge was redefined:
`tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`. The maintainer
may overrule any of them. Questions 3, 4, 6 and 7 are open.

1. The shape of `wedge` in `G1`/`G2`/`G3`: (a) the sum unrolled as nested `add`
   (recommended), (b) `∑ r ∈ Finset.range 3, …` with `Add`, `Zero` and `AddCommMonoid`
   instances on the structs, or (c) the table stays and the sum becomes a theorem?
2. If the sum is unrolled, which terms are written: (a) every term of the double sum,
   nine in `G2`, three of them grade parts above the top grade and so zero (recommended:
   the bridge to `Gn` is then three rewrites), or (b) only the terms with `r + s` at
   most the top grade, six in `G2`?
3. `mul`: (a) it stays a coefficient table, tied to `Gn` by `toG2_mul`/`toG3_mul`
   (recommended), or (b) it is also rewritten as an unrolled sum over blades (224
   theorems unfold it; not measured)?
4. `reverse`: (a) left as it is (recommended), or (b) rewritten in the same pass as a
   signed sum of grade parts (101 theorems unfold it; not measured)?
5. The name of `G*.wedge`: (a) kept, with doc comments and the bridge `toG2_outer`
   saying it is `Gn.outer` (recommended), or (b) renamed `outer` in `G1`/`G2`/`G3`?
6. The name of `G*.dot`: (a) kept, with `inner` (H&S eq. 1.21) added beside it in `G2`
   and `G3` (recommended), or (b) renamed for the scalar product, with a vector-only
   `dot` and `inner` added?
7. The narrower definitions (`signedArea`, `signedVolume`, `signed_sin_between`, the
   contractions' grade arguments, `proj`): (a) left alone, apart from one theorem tying
   `inner_vb` to the new `inner` (recommended), or (b) a further task that restates each
   through `rVectorPart` and `inner`?
8. Go-ahead for
   `tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`, in the
   shape your answers to 1 and 2 give: yes or no?
