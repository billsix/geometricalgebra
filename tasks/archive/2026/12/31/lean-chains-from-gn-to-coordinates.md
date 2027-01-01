# Lean chains from `Gn` to coordinates: the umbrella

**Done:** 2026-12-31, on branch `lean-chains-from-gn-to-coordinates` (approved by
William Emerison Six <billsix@gmail.com>, 2026-12-31)

The maintainer uses Lean to draft the book's proofs for students: Hestenes' formula, the
same formula with the grades filled in, then coordinates, one readable step at a time.
This umbrella ordered the work that brought the Lean to that form. The rule for a chain
and the list of chains are in `tasks/reference/lean-one-step-proof-chains.md`; how each
definition is written is in `tasks/reference/lean-ga-proof-architecture.md`.

## Milestones

Each step's commits are in its own record.

- **1. `scalarProduct`, `inner`, `dot`, `reverse`.**
  `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`. Lean's `dot` was the scalar
  product and is renamed `scalarProduct`; `inner` is Hestenes' sum over grades with
  `inner_table`; `dot` is a spelling of `inner`; `reverse` is the signed sum of grade
  parts with `reverse_table`. Proof gate: 1439 declarations.
- **2. `mul` as the sum over basis blades, and distributivity shown.**
  `tasks/archive/2026/12/31/lean-mul-as-the-sum-over-basis-blades.md`. `mul` is 4, 16
  and 64 terms with the basis product beside each; `mul_table` is the table; the laws of
  the product name the law of the real numbers they rest on. Two proofs were repaired by
  hand. Proof gate: 1442 declarations.
- **3. The shared links.** `tasks/archive/2026/12/31/lean-chain-shared-links.md`: the
  sum of the grade parts and the product expanded by grades in all four algebras, the
  reverse by grades in `Gn` for every `n`, and the small facts a chain cites. Proof
  gate: 1497 declarations.
- **4. Bridges.**
  `tasks/archive/2026/12/31/lean-bridges-from-gn-for-all-grades-and-g1.md`: the grade
  part and the outer and inner products for all multivectors, every bridge for `G1`, and
  a vector carried back to `Gn`. Proof gate: 1536 declarations.
- **5. The first chains.**
  `tasks/archive/2026/12/31/lean-chains-grade-part-outer-wedge-dot.md`: the product of
  two vectors in coordinates, and from it the outer, scalar and inner products; the
  reverse; `a*b = a·b + a∧b`; and the `_table` theorems. Proof gate: 1592 declarations.
- **6. The check tool.** `tasks/archive/2026/12/31/lean-check-one-step-proofs-tool.md`:
  a report, `tools/check_one_step_proofs.py`, and a test that the tree's 42 chains pass
  it.
- **7. The remaining operations defined in `Gn` first.**
  `tasks/archive/2026/12/31/lean-gn-definitions-for-dual-inverse-projection.md`: the
  inverse, projection, rejection, reflection, sandwich and dual, with their bridges and
  chains. Its open question is now
  `tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md`. Proof
  gate: 1658 declarations.
- **9. Python twins.**
  `tasks/archive/2026/12/31/python-twins-for-the-unrolled-lean-definitions.md`: every
  `_table` theorem, the two expansions by grades, and the main results of
  `GnOperations.lean`.

## What went on as tasks of its own

- **Step 8,** whether each theorem about vectors means `dot` or `scalarProduct`:
  `tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`. Not
  started. It is a judgment on about 181 theorems, and nothing here depended on it.
- **Step 10,** the book. Two pages with notebooks are drafted and wait for the
  maintainer's revision: `tasks/book-geometric-product-by-grades-then-distribution.md`
  and `tasks/book-pages-for-chains-from-gn-to-coordinates.md`.
- **The question step 7 raised,** whether `proj` in `G2` and `G3` should be defined by
  the general formula:
  `tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md`.
- **The release** that waited for this branch:
  `tasks/archive/2026/12/31/release-0.4.0-with-gl-state.md`.

## Decisions that spanned the steps

All by William Emerison Six <billsix@gmail.com>, 2026-12-31; the full records are in
`tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md` and
`tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`.

- A definition in `G1`/`G2`/`G3` is the general formula with the grades filled in, and
  comes with a `_table` theorem proving it equal to coordinates and a bridge from `Gn`.
  This covers `mul`, `wedge`, `inner` and `reverse`.
- An equality a mathematician would call redundant is wanted. Judge a definition by
  whether a student can read it, never by how many theorems a change touches.
- The product is to be **explained** by grade parts before distribution (the book, and
  the expanded-product theorem); it need not be **defined** that way.
- `ring` and `module` are allowed as a chain's collecting step, with a comment naming
  the laws. This applies to chain steps, not to the roughly 330 existing `ext <;> ring`
  leaf proofs (the agent's reading, told to the maintainer, not contradicted).
- Chains replace the existing proof where a theorem exists; `Gn`-to-`G2`/`G3` facts go
  in `GnG2G3.lean`.
- Every chain gets a book page and a notebook; pages read from coordinates up.

## What happened on the way

- **How the definitions were rewritten:** a script rewrote each definition and pointed
  every lemma list that unfolded it at the new `_table` theorem, one algebra at a time.
  `reverse` took 99 lemma lists and one repair by hand.
- **Commit `02459701`** ("docs: mul is to be rewritten too…") also carries a two-line
  change to `tasks/archive/2026/12/31/release-0.4.0-with-gl-state.md` that its message
  does not mention: one writer's `--amend` fell on another's commit.
- **Commit `abf62422` gives a wrong cause** for the book build's failure, and says
  `master` had it too. A theorem name that this branch lengthened did not fit the PDF's
  line; `65705557` fixed that.
- **The proof gate's axioms step** went from 91 s to 4 s.
