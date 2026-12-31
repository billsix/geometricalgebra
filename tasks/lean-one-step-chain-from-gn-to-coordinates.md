# Lean: a chain of one-step proofs from the symbolic `Gn` down to coordinates

**Status:** investigated 2026-12-31 — waits for the maintainer's answers ("Open
questions", at the end)

**Priority:** 5

**Difficulty:** 6

**Created:** 2026-12-31

**Depends on:** `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`
(what the definitions in `G1`/`G2`/`G3` are decides what the first links of each chain
look like; do that investigation first, or the two together)

## BLUF

The Lean library is a sequence of proofs meant to teach a student. A proof can
substitute one equation or one property into another, and by repeating that it gets from
a symbolic statement down to an implementation in coordinates. The maintainer wants many
of the library's results presented that way: **one substitution per step, each step
proved to be an equality, continuously from the purely symbolic `Gn` to the coordinate
implementations in `G1`, `G2` and `G3`** (William Emerison Six <billsix@gmail.com>,
2026-12-31). This task investigates how to do that and for which results, and ends with
a design and follow-on tasks. It rewrites no proof itself.

## Context

Read first:

- `proofs/GacalcProofs/Gn.lean` (the symbolic end), `G1.lean`/`G2.lean`/`G3.lean` (the
  coordinate end), `GnG2G3.lean` (the bridge between them as it is today).
- `tasks/reference/lean-ga-proof-architecture.md`: "The general algebra `Gn n`",
  "Coordinates only when needed", and its techniques sections.
- `tasks/reference/lean-python-notebook-workflow.md` (the `twin:` tags, "verify, don't
  derive"), `tasks/reference/teaching-order-and-dependencies.md` and
  `book/docs/proof-dependencies.dot` (what the book may use before what),
  `tasks/reference/algebra-teaching-order.md`.
- `CLAUDE.md`: "Every piece of math comes in three forms", "Book: one name per
  operation, every version an equation, simple versions first", "Coordinates only when
  needed".
- `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`, whole.

### How the proofs read today (read 2026-12-31, at commit `0cd059c2`)

- 888 theorems in `proofs/GacalcProofs/`. 330 proofs contain `ext <;>`: unfold
  everything to coefficients, then `simp` and `ring`. Such a proof is a verdict, not an
  explanation: it says the two sides are equal and shows none of the steps between.
- The bridge is the same kind. `toG2_mul` and `toG3_mul` are tables, one line per blade
  (an 8 by 8 table for `G3`), "long and mechanical … written out once" (the architecture
  document). `toG2_wedge` is one `ext <;> simp [...]` with eight facts passed in.
- `Gn.lean`'s own proofs are short finite-sum arguments, closer to what is wanted, but
  they stop at `Gn`: nothing walks a result from there to `a.c1 * b.c2 - a.c2 * b.c1`.
- The book and the notebooks already have the form asked for. A page shows an equality
  as an `aligned` block of `&=` lines; a notebook as
  `show_equal(left_name, left, …, right, right_name)`, each step a value checked equal
  to the last (`CLAUDE.md`, "never `left − right = 0`"). Lean's `calc` is the same
  thing: a chain of `_ = …` lines, each with its own justification. The Lean side is the
  one of the three forms that does not yet read as a chain.

### An example of what is meant (a sketch, not checked in Lean)

The wedge of two vectors in the plane, from Hestenes' definition to the formula a
student computes with. Each line is one substitution, and the name on the right is the
one fact it uses:

```text
a ∧ b
  = ∑ r, ∑ s, ⟨⟨a⟩_r * ⟨b⟩_s⟩_(r+s)                    the definition of the outer product
  = ⟨⟨a⟩_1 * ⟨b⟩_1⟩_2                                    a and b are vectors: other grades are 0
  = ⟨a * b⟩_2                                            a vector is its own grade-1 part
  = ⟨(a₁*e₁ + a₂*e₂) * (b₁*e₁ + b₂*e₂)⟩_2               n = 2: a vector in coordinates
  = ⟨a₁*b₁*e₁*e₁ + a₁*b₂*e₁*e₂ + a₂*b₁*e₂*e₁ + a₂*b₂*e₂*e₂⟩_2    the product distributes
  = ⟨a₁*b₁ + a₁*b₂*e₁*e₂ − a₂*b₁*e₁*e₂ + a₂*b₂⟩_2       eᵢ*eᵢ = 1 and e₂*e₁ = −e₁*e₂
  = (a₁*b₂ − a₂*b₁) * e₁*e₂                              keep grade 2
```

and one more link, `toG2`, turns the last line into `G2`'s struct with
`c12 := a.c1 * b.c2 - a.c2 * b.c1`, which is the entry in `G2.wedge`'s table. Today that
whole distance is covered by `outer_vec` (a tactic proof) and `toG2_wedge`
(`ext <;> simp`).

## What to investigate

### 1. What "one step" means, as a rule that can be checked

Write the rule down precisely enough that a reviewer, and a script, can say whether a
proof follows it. Points to settle:

- The form: a `calc` block, one line per step. Is each justification restricted to `rfl`
  (a definition unfolding), a named theorem applied directly, or `by rw [name]` with
  exactly one name?
- Arithmetic on real numbers at the bottom of a chain (`a₁*b₂ − a₂*b₁` rearranged): is
  `ring` allowed as a step there, on the grounds that the student knows that algebra, or
  must it too be named steps (commutativity, distributivity)? Recommend one.
- `simp` hides which lemmas it used. Is it banned from chain proofs, or allowed only as
  `simp only [one_name]`?
- A step that is itself hard (the sign rule's multiplicativity, a sum over all blades
  reduced to four terms): it becomes its own named theorem with its own chain, and the
  outer chain cites it in one step. How deep does that go before a leaf may be proved
  any way that works? The existing `ext <;> ring` leaves can stay as leaves if each is
  one named fact a student would accept ("multiply it out").
- Whether both directions are wanted: each step an equality (`=`), so the chain read
  upward is the proof that the coordinate formula implements the definition.

Try the rule on the example above, for real, in a scratch file under `proofs/` (not
committed): write the wedge chain as a `calc`, and note every place Lean forces a step
that the sketch skipped, or lets several be one. That list is the main finding.

### 2. Which results get a chain

"For many of the things in this lean library", not all. Propose the list, in teaching
order, with for each: the symbolic statement in `Gn`, the coordinate statement in
`G1`/`G2`/`G3`, the links between, and which links exist as theorems today. Candidates:

- the geometric product of two vectors, then of two multivectors (`mul`);
- `a * b = a · b + a ∧ b` for vectors (`mul_eq_dot_add_wedge` exists in `G2`, `G3` and
  `Gn`, three separate proofs);
- the dot and the wedge of two vectors; the inner and outer products in general;
- the grade part, the reverse, `|A|²`, the magnitude;
- the dual, the inverse of a vector and of a versor;
- projection and rejection, reflection, the rotation sandwich;
- the area and volume measures, the cross product.

Mark the ones where `Gn` has no statement yet (the architecture document's "Not proved"
list, and `tasks/lean-theorems-left-unstated-2026-12-19.md`): a chain cannot start there
until the symbolic end exists.

### 3. The links every chain shares

Most chains pass through the same few facts. Identify them, so they are proved once and
cited:

- **Specialize `n`.** A sum over all blades of `Gn 2` written out as four terms
  (`sum_blade2` exists; `sum_blade3` exists; nothing for `n = 1`).
- **A vector in coordinates.** `vec` and "an `IsVector` is `vec` of its coordinates".
- **The basis products.** `eᵢ*eᵢ = 1`, `eⱼ*eᵢ = −eᵢ*eⱼ`, and the blades they generate,
  as named rewriting facts.
- **Linearity.** The product, grade part, reverse and so on distribute over sums and
  pull out scalars.
- **Change of representation.** `toG2`/`toG3` (and a `toG1` that does not exist) carry
  each operation across; today each is a table proof.

For each, say whether today's theorem is usable as a single step in a `calc`, or is
stated in a shape that only `simp` can use.

### 4. Where the chains live, and what happens to the present proofs

- New files beside the old (for example `GnToG2Wedge.lean`), or the existing theorems
  re-proved in place? New names for the same statements are forbidden by the book rule
  "one name per operation"; a chain should be the proof **of** the existing theorem
  where one exists.
- The `ext <;> ring` proofs are shorter and faster to check. If a chain replaces one,
  the build time changes: measure on two or three (`make lean` is 15 to 28 minutes;
  build single files with `lake build GacalcProofs.<File>` inside the container).
- Import order: a chain from `Gn` to `G2` needs both. `Gn` is imported last today.
  Either the chains go in files after both, or the order changes (see the other task's
  shape (C)).

### 5. The other two forms

By `CLAUDE.md`'s three-forms rule a chain has a notebook and a page:

- Does each Lean `calc` line correspond to one `show_equal` step and one `&=` line, so
  that the three can be compared line by line? Propose how to mark the correspondence
  (the `twin:` comment is per theorem today, not per step).
- The book's teaching order goes the other way from this chain: it starts in the plane
  with coordinates and reaches the general statements later ("simple versions first").
  The chain from `Gn` down is a second reading of the same facts. Say where in the book
  it belongs (Part IV, or the proof pages, or an appendix), or whether it stays a Lean
  matter with pages only for selected chains. This is a question for the maintainer;
  bring the options.

### 6. A check

If the rule in step 1 is mechanical, propose a tool (`tools/check_one_step_proofs.py`,
Python, a report first and a gate only on the maintainer's word) that reads the chain
files and lists each proof step that is not one of the allowed forms. Without a check
the next proof written will be `ext <;> ring` again.

## Deliverable

- A new reference document, `tasks/reference/lean-one-step-proof-chains.md`: the rule,
  the worked wedge chain as it actually compiled, the shared links, the list of results
  with the state of each link, the measurements.
- A recommendation on scope and order, with what was tried and rejected.
- Follow-on task documents, each `proposed — needs go-ahead`: the shared links first,
  then one task per chain or per small group of chains, in teaching order; the check
  tool; the book and notebook side if the maintainer wants it.
- Questions for the maintainer as a numbered list, each with its options named.

## Not in this task

- Rewriting proofs in the committed tree.
- Changing the definitions in `G1`/`G2`/`G3` (the other task).
- Proving the `Gn` results that are still missing (the 2026-12-19 task).

## Findings (2026-12-31)

Done at commit `e226e125`, after the investigation in
`tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`. The rule, the
chain as it compiled, the shared links, the list of results and the measurements are in
the new reference document `tasks/reference/lean-one-step-proof-chains.md`; this section
says what was done and what is recommended. The Lean was built in the project's
container in one scratch file under `proofs/GacalcProofs/` that imported
`GacalcProofs.GnG2G3`, deleted afterwards; no tracked `.lean` file changed.

### What was tried

1. **The sketch's wedge chain, for real.** Three theorems, each a single `calc`:
   `gradePart_two_mul_coords` (6 steps), `outer_vec_coords` (7 steps, from H&S eq. 1.22
   to `(a₁*b₂ − a₂*b₁) • e₁₂`) and `toG2_outer_vec` (4 steps, onto `G2.wedge`). They
   built on the first run with no error and no warning.
2. **Where Lean forced a step the sketch skipped** (the main finding; the table is in
   the reference document):
   - "vectors: the other grades are 0" is three steps: write the double sum out (nine
     terms), replace four grade parts by 0, then arithmetic with 0;
   - "the product distributes" is two: distribute, then move the numbers to the front;
   - "keep grade 2" is three: the grade part is linear, the grade of `1` and of `e₁*e₂`,
     then collect.
3. **Where Lean let several be one.** `rw` ends with `rfl`, so definitional facts pass
   without a step: `1 + 1 = 2` in a grade, `range (2 + 1) = range 3`, and
   `toG2 (k • A) = G2.smul k (toG2 A)`.
4. **The shared links.** The chain needed 13 facts that do not exist: `sum_range_three`;
   `gradePart_add`, `_smul`, `_neg`; `gradePart_e_of_card` and `_of_card_ne`;
   `gradePart_one_of_isVector` and `gradePart_of_isVector_of_ne` (because
   `Gn.gradePart_vec` is stated with an `if`, which only `simp` can use); `e_empty`; the
   four basis products of `Gn 2` (because `Gn.e_mul_e` needs two `decide` facts and a
   cast at each use); `vector_eq_coords`; `toG2_e12`. All were proved in the scratch
   file.
5. **One leaf could not be removed.** The last step onto `G2.wedge` is `ext <;> simp`,
   because `G2.wedge` is a coefficient table. With the definition the other task
   recommends (the sum written out), that step is replaced by a bridge that is three
   rewrites (`toG2_outer9`, built there).
6. **Cost.** 7965 heartbeats for the three chain theorems against 3579 for the two
   proofs they would replace (`Gn.outer_vec`, `Gn.toG2_wedge`), both under 4% of the
   limit; the scratch file built in 4.0 s. 82 lines against 21.

Reasoned and not built: a second and third chain; the count of steps under a "one name
per step" rule (about 25 for the wedge, from the names in each step); the check tool;
anything on the book or notebook side.

### Recommendation

1. **Adopt the rule in the reference document, with "one group of facts per step".** A
   chain theorem is one `calc`; each step is `rfl`, one named theorem, or a `rw`/
   `simp only` whose names all belong to one group (distributes; arithmetic with 0; the
   basis products; …); `ring`/`module` only on the collecting step; a comment above
   every step. One name per step was rejected as the default: it turns "arithmetic with
   0" into five steps that teach nothing. Free-form `calc` was rejected: it cannot be
   checked.
2. **Leaves stay.** An `ext <;> ring` proof that states one named fact a student would
   accept as "multiply it out" (`G2.mul_assoc`, a basis product, `wedge_table`) is a
   leaf and is not rewritten. 330 proofs use `ext <;>`; which of them are leaves is
   decided when a chain reaches one, not in a sweep.
3. **A chain is the proof of the existing theorem where one exists** (`toG2_wedge`,
   `G2.mul_eq_dot_add_wedge`), and a new theorem only for a new statement
   (`outer_vec_coords`). No new files beside the old.
4. **Placement.** Links that speak only of `Gn` go in `Gn.lean`; the facts for one `n`
   and the chains go in `GnG2G3.lean`. Nothing has to be imported before `G2.lean`, so
   the teaching order of the files is unchanged.
5. **Order.** After the definitions task (its nine-term `wedge` removes the one leaf):
   the shared links; then the first group of chains for `n = 2` (grade part, outer
   product, wedge and dot of two vectors, `a*b = a·b + a∧b`), then the same for `n = 3`
   and `n = 1`; then reverse, `|A|²`, `I²`, Lagrange, the measures.
6. **The blocked results** (dual, inverse, projection, rejection, reflection, sandwich)
   have no statement in `Gn`. Give them chains inside `G2`/`G3` first; defining them in
   `Gn` is new mathematics and belongs with
   `tasks/lean-theorems-left-unstated-2026-12-19.md`.
7. **A check, as a report.** `tools/check_one_step_proofs.py` reads the theorems marked
   `-- chain` and lists each step that is not an allowed form or that mixes groups. The
   groups are a table in the tool.
8. **The other two forms wait.** Each `calc` step's comment is already the text of an
   `&=` line, so a page can be written from a chain later. Whether the book gets such
   pages is the maintainer's choice (question 8).

Follow-on tasks written, each `proposed — needs go-ahead`:

- `tasks/lean-chain-shared-links.md`
- `tasks/lean-chains-grade-part-outer-wedge-dot.md`
- `tasks/lean-check-one-step-proofs-tool.md`
- `tasks/book-pages-for-chains-from-gn-to-coordinates.md`

## What the maintainer's later answers mean for the questions (2026-12-31)

After this investigation the maintainer answered the questions of
`tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md` and stated a rule
(William Emerison Six <billsix@gmail.com>, 2026-12-31), recorded in
`tasks/lean-inner-product-in-g2-g3.md`, "The rule":

- A definition in `G1`, `G2` or `G3` is the general formula with the grades filled in. A
  theorem, `<name>_table`, then proves that written-out form equal to the coordinate
  form. The coordinate table is a result, never the definition.
- `reverse` is unrolled as `wedge` was. `dot` is renamed `scalarProduct`; `inner` is
  added; `dot` becomes a spelling of `inner`, as in Python.

So a chain's links are already declarations in the files: `Gn`'s definition, the bridge
(`toG2_…`), the unrolled definition, and the `_table` theorem. What that changes below:

- **Question 3.** The `_table` theorems are the proof the rule asks for, "unrolled
  equals coordinates", and `wedge_table` is one line today (`simp only […]` and
  `ext <;> ring`). The question now has a third option, (c): the `_table` theorems
  become chains a student can read, and the other leaves stay. The recommendation moves
  from (a) to (c).
- **Question 4.** It supports (a): the links sit next to the definitions, so no new
  files are needed.
- **Question 5.** The first batch gains `inner` and `reverse`, and the "dot of two
  vectors" chain starts from `inner` and ends through `inner_vec`.
- **Question 6.** The rule assumes a general formula exists to fill the grades into. For
  the dual, the inverse, projection, rejection, reflection and the sandwich, `Gn` states
  none. That leans toward (b), and the recommendation moves from (a) to (b), one
  operation at a time, each its own task. Its cost was not measured.
- **A gap.** `Gn.reverse` is a sign for each blade (`sign S S`), not a sum over grades,
  so the unrolled `G3.reverse` does not read as `Gn.reverse` with the grades filled in.
  A `Gn` theorem stating the reverse by grades would close it; it is the new question 9.

Questions 1, 2, 7 and 8 are unaffected.

## Open questions

Each can be answered by its number and a letter. The recommended letter is marked.
Questions 3, 5 and 6 were reworded on 2026-12-31 for the section above, and 9 was added.

1. What one step may hold: (a) the names of one group of facts, such as "arithmetic with
   0" or "the product distributes" (recommended; the wedge chain is 13 steps and 4 for
   the last link), (b) exactly one named fact (about 25 steps for the same chain,
   estimated and not built), or (c) any justification, with a comment?
2. Real-number and vector-space arithmetic at the bottom of a chain: (a) `ring` or
   `module` allowed as the one collecting step (recommended), or (b) named steps there
   too (commutativity, distributivity)?
3. The existing `ext <;> ring` proofs: (a) each stays as a leaf when it states one named
   fact a student would accept as "multiply it out", (b) every leaf is rewritten as a
   chain down to arithmetic on the fields, or (c) the `_table` theorems (`wedge_table`,
   `inner_table`, `reverse_table`) become chains and the other leaves stay
   (recommended)?
4. Where a chain goes: (a) it replaces the proof of the existing theorem, and the facts
   for one `n` live in `GnG2G3.lean` (recommended), or (b) new files beside the old
   ones, such as `GnToG2Wedge.lean`, with the present proofs kept?
5. The first batch: (a) grade part, outer product, inner product, reverse, the wedge and
   dot of two vectors, and `a*b = a·b + a∧b`, for `n = 2`, then `n = 3`, then `n = 1`
   (recommended), or (b) every unblocked row of the reference document's table planned
   before any is written?
6. The results with no statement in `Gn` (dual, inverse, projection, rejection,
   reflection, sandwich): (a) chains inside `G2`/`G3` only, from each definition to its
   coordinate formula, or (b) define each in `Gn` first so the chain starts there, one
   operation at a time (recommended; cost not measured)?
7. The check: (a) build `tools/check_one_step_proofs.py` as a report over theorems
   marked `-- chain` (recommended), or (b) no tool, the rule kept by review?
8. The book: (a) the chains stay a Lean matter for now (recommended), (b) an appendix of
   pages "from the definition to coordinates", one per chain, each with a notebook, or
   (c) such pages inside Part IV?
9. `Gn.reverse`: (a) keep its definition by blade sign and add a theorem stating it as a
   signed sum of grade parts, which the unrolled `G2.reverse`/`G3.reverse` then match
   (recommended), or (b) leave `Gn` as it is and link through `toG2_reverse` alone?
