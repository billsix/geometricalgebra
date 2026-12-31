# Lean: a chain of one-step proofs from the symbolic `Gn` down to coordinates

**Done:** 2026-12-31 (an investigation; it changed no proof)

**Created:** 2026-12-31

## What this was

The maintainer wants the Lean library to read as a sequence a student can follow: from
the symbolic statement in `Gn`, by one substitution at a time, down to the coordinate
implementation in `G1`, `G2` and `G3` (William Emerison Six <billsix@gmail.com>,
2026-12-31). This task investigated what "one step" can mean in Lean, built one chain
(the wedge of two vectors, `n = 2`) in a scratch file, and asked nine questions. The
rule, the chain as it compiled, the shared links and the measurements are in
`tasks/reference/lean-one-step-proof-chains.md`.

## Decisions

The maintainer's (William Emerison Six <billsix@gmail.com>, 2026-12-31). Each took the
recommended letter as the question stood after its rewording.

1. **A step holds one group of facts** (1a): `rfl`, one named theorem, or a `rw` or
   `simp only` whose names all belong to one group.
2. **`ring` or `module` may be the one collecting step** (2a), **and each such step
   carries a comment that says what it stands for.** The maintainer asked whether `ring`
   implies the named laws; it does: `ring` proves an equation in a commutative ring from
   the ring laws alone (`+` and `*` are commutative and associative, `*` distributes
   over `+`, 0 and 1, negation), and `module` does the same from the vector-space laws.
   So the comment above a `ring` step names those laws, and the check tool reports a
   step without it. The agent read "everywhere it's used" as every `ring` or `module`
   step of a chain, not the leaves' `ext <;> ring`.
3. **The `_table` theorems become chains; the other leaves stay** (3c).
4. **A chain replaces the proof of the existing theorem**, and the facts for one `n`
   live in `GnG2G3.lean` (4a).
5. **The first batch** (5a): grade part, outer product, inner product, reverse, the
   wedge and dot of two vectors, and `a*b = a·b + a∧b`, for `n = 2`, then 3, then 1.
6. **The results with no statement in `Gn` are defined in `Gn` first** (6b), one
   operation at a time:
   `tasks/archive/2026/12/31/lean-gn-definitions-for-dual-inverse-projection.md`.
7. **The check is a report tool** (7a):
   `tasks/archive/2026/12/31/lean-check-one-step-proofs-tool.md`.
8. **The chains stay a Lean matter for now** (8a), **changed the same day to: each chain
   gets its book page and notebook.** The agent's recommendation of (a) treated the
   pages as an optional extra. The maintainer then said what the Lean is for (to help
   him write the book's proofs for students; `tasks/reference/lean-for-gacalc.md`, "What
   these proofs are for"), the agent withdrew the recommendation, and he agreed.
   `tasks/book-pages-for-chains-from-gn-to-coordinates.md` is approved.
9. **`Gn.reverse` keeps its definition and gains a theorem stating it by grades** (9a):
   in `tasks/archive/2026/12/31/lean-chain-shared-links.md`.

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

- `tasks/archive/2026/12/31/lean-chain-shared-links.md`
- `tasks/archive/2026/12/31/lean-chains-grade-part-outer-wedge-dot.md`
- `tasks/archive/2026/12/31/lean-check-one-step-proofs-tool.md`
- `tasks/book-pages-for-chains-from-gn-to-coordinates.md`

## What the maintainer's later answers mean for the questions (2026-12-31)

After this investigation the maintainer answered the questions of
`tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md` and stated a rule
(William Emerison Six <billsix@gmail.com>, 2026-12-31), recorded in
`tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`, "The rule":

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

## The questions as asked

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
