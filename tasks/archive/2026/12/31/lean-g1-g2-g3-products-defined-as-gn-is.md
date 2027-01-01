# Lean: define the dot and wedge of `G1`, `G2`, `G3` the way `Gn` defines them

**Done:** 2026-12-31 (an investigation; it changed no definition)

**Created:** 2026-12-31

**Next:** `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md` (the work the
answers give), then
`tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`

## What this was

`proofs/GacalcProofs/Gn.lean` defines Hestenes' inner and outer products as he does: a
sum over grades of a grade part of the geometric product. `G1.lean`, `G2.lean` and
`G3.lean` defined `wedge` as a table of coefficients and `dot` as one coefficient of the
product. The maintainer wanted the fixed-dimension definitions to read like the general
one, with the sum written out term by term ("loop unrolling") or given a stated upper
bound (William Emerison Six <billsix@gmail.com>, 2026-12-31). This task investigated
that across `proofs/`, recommended a shape, and asked eight questions. The inventory
tables are in `tasks/reference/lean-ga-proof-architecture.md`, "How each definition is
written, against `Gn` (inventory, 2026-12-31)".

## Decisions

Answers 1, 2, 5 and 8 were the agent's, taken with the recommended letters under the
maintainer's conditional permission; he may still overrule them. Answers 3, 4, 6 and 7
are the maintainer's (William Emerison Six <billsix@gmail.com>, 2026-12-31).

1. **`wedge` is the sum unrolled as nested `add`** (1a). Built:
   `tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`.
2. **Every term of the double sum is written** (2a), those above the top grade included.
3. **`mul` stays a coefficient table** (3a), **changed the same day to: `mul` is the sum
   over pairs of basis blades, written out, with `mul_table` as the theorem.** The agent
   had recommended (3a) by counting the theorems that unfold `mul`, the mistake it made
   on `dot` and `reverse`; it withdrew that, and the maintainer agreed. Task:
   `tasks/archive/2026/12/31/lean-mul-as-the-sum-over-basis-blades.md`.
4. **`reverse` is unrolled** (4b): a signed sum of grade parts, as `wedge` is a sum of
   them. The recommendation had been to leave it; the maintainer's reason is the same
   rule as for `wedge`: a definition reads as Hestenes' formula with the grades filled
   in.
5. **`G*.wedge` keeps its name** (5a).
6. **`dot` is renamed, because it is not the dot product.** Neither offered letter was
   taken as written. The maintainer pointed at the Python source: `MultiVectorBase.dot`
   is a spelling of `inner_product` (H&S eq. 1.21, any two multivectors, a multivector
   out, grade 0 left out), and `scalar_product` is `⟨A * B⟩` (H&S eq. 1.44, a number
   out). Lean's `G1.dot`, `G2.dot`, `G3.dot` and `Gn.dot` are all `(mul a b).s`: the
   scalar product under the name `dot`. The two agree only on two vectors
   (`e_1 · (e_1 * e_2)` is `e_2`, and its scalar product is 0). So, in all four
   algebras: today's `dot` becomes `scalarProduct`; `inner` is added as the sum over
   grades written out; `dot` becomes a spelling of `inner`, as in Python. The
   recommendation (keep the name) had counted what a rename costs and had not checked
   what the name means.
   - The theorems about vectors that say `dot` today say `scalarProduct` after the
     rename, with no proof touched, "for now". Whether each should use the new `dot` is
     its own task:
     `tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`.
7. **The narrower definitions are left alone** (7a), apart from one theorem tying
   `inner_vb` to the new `inner`.
8. **Go-ahead for the wedge task** (yes).

Answers 4, 6 and 7 are planned in
`tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`.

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
  `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md` wants.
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

**Names.** Recommended at the time: no rename. The maintainer overruled this for `dot`
(see "Decisions", answer 6); the paragraph is kept as the record of what was counted.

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
2. `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`: `inner` as the unrolled
   sum, `inner_vec`, and `inner_vb` tied to it.
3. `tasks/archive/2026/12/31/lean-bridges-from-gn-for-all-grades-and-g1.md`: the table
   above.

The Python side is the model and needs no change: `Gn` computes these products by the
general rule and `tools/gen_specialized.py` writes the unrolled closed forms into
`g1.py`–`g3.py`.

### The questions as asked

Each had a recommended letter, marked.

**Questions 1, 2, 5 and 8 were answered by the agent on 2026-12-31,** under the
maintainer's conditional permission of that night, with the recommended letters (1a, 2a,
5a, 8 yes), and the wedge was redefined:
`tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`. The maintainer
may overrule any of them. Questions 3, 4, 6 and 7 were answered by the maintainer the
same day (above).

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
