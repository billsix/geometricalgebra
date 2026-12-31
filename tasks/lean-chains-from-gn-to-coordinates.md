# Lean chains from `Gn` to coordinates: the umbrella, and where the work stands

**Status:** in progress on branch `lean-chains-from-gn-to-coordinates` (1 of 10 steps
done)

**Priority:** 3

**Difficulty:** 8

**Created:** 2026-12-31 (William Emerison Six <billsix@gmail.com>), as the hand-over
between two sessions; written to be picked up cold

## BLUF

The maintainer uses Lean to draft the book's proofs for students: Hestenes' formula, the
same formula with the grades filled in, then coordinates, one readable step at a time.
This umbrella lists the step tasks that carry that out, in order, with what is done and
what each needs. Done when every step below is archived, the branch passes
`make ci-local FULL=1`, and the maintainer has merged it; the 0.4.0 release follows.

## Read first, in this order

1. `CLAUDE.md`, "What the Lean proofs are for" and "Every piece of math comes in three
   forms".
2. `tasks/reference/lean-for-gacalc.md`, "What these proofs are for" (the maintainer's
   own words, and three recommendations that were wrong for missing them).
3. `tasks/reference/lean-one-step-proof-chains.md` (the adopted rule for a chain: one
   group of facts per step; `ring`/`module` only as the collecting step, with a comment
   naming the laws; the `-- chain` marker).
4. `tasks/reference/lean-ga-proof-architecture.md` (what is proved, the file order).
5. The step task you are about to do. Each is written to be executed cold.

## The rules of this branch

- **Commits:** the agent commits here, unsigned (`git commit --no-gpg-sign`), staged by
  path, one commit per milestone, message form `<area>: <state>` /
  `Milestone N of tasks/<slug>.md.` / What works now / How to see it / Not checked /
  Next. Never `--amend` (two writers once collided, see "Known flaws"), never push. The
  maintainer merges and signs.
- **A task's last milestone is the voice rewrite** (the task as a past-tense
  done-record; the reference documents it changed read through in their own voice), in
  its own commit; then the archive move (`git mv`, plus `git rm` of one-shot
  `tasks/adhoc/` scripts) as a separate commit; then reconcile the facts in the other
  open tasks.
- **Run everything in the project's container:**
  `make shell-exec EXPOSE_PORT= CMD='bash proofs/check.sh'` (the proof gate: build with
  warnings as errors, no `sorry`, the axioms gate, and the declaration count),
  `make shell-exec EXPOSE_PORT= CMD='bash entrypoint/format.sh'`, and
  `python tools/check_lean_arch_doc_names.py`. `EXPOSE_PORT=` is needed only while
  another container holds port 8888.
- **Never run `lake clean`:** in this Lake version it deletes Mathlib's built files too.
  To time a clean build, remove `proofs/.lake/build` only. If Mathlib is lost, copy the
  image's `/opt/gacalc-proofs/.lake` over `proofs/.lake`.
- **Search with `git grep`,** never a recursive grep (`proofs/.lake` is 7.7 GB).
- **The method that has worked three times** (`wedge`, `inner`, `reverse`): a script
  rewrites the definition and repoints every lemma list that unfolded it to the new
  `_table` theorem; the uncommitted working tree is the scratch copy, one algebra at a
  time (run, build, count what breaks, repair, commit). 99 lemma lists and one hand
  repair for `reverse`; the 44 proof modules build in about 70 s.
- **Tables come from the oracle,** `tools/derive_lean_algebra.py`, never typed by hand.

## The steps, in order

Each waits on the one before it (they rewrite the same three files), not on anything
outside our control.

- [x] **1. `scalarProduct`, `inner`, `dot`, `reverse`.**
  `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`. Lean's `dot` was the scalar
  product and is renamed `scalarProduct`; `inner` is Hestenes' sum over grades with
  `inner_table`; `dot` is a spelling of `inner`; `reverse` is the signed sum of grade
  parts with `reverse_table`. Proof gate: 1439 declarations.
- [ ] **2. `mul` as the sum over basis blades, and distributivity shown.**
  `tasks/lean-mul-as-the-sum-over-basis-blades.md`. Milestone 1 is a measurement; stop
  and report if the repair of the roughly 224 dependent proofs is not mechanical. State
  at hand-over: see "State at hand-over" below.
- [ ] **3. The shared links.** `tasks/lean-chain-shared-links.md`: the sum of the grade
  parts (`A = ⟨A⟩₀ + ⟨A⟩₁ + …`, facing that way, in all four algebras, `G1` included),
  the product expanded by grades (`A * B = Σ_r Σ_s ⟨A⟩_r * ⟨B⟩_s`), and
  `reverse_eq_sum_gradePart` in `Gn`.
- [ ] **4. Bridges.** `tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`.
- [ ] **5. The first chains.** `tasks/lean-chains-grade-part-outer-wedge-dot.md`,
  including the `_table` theorems rewritten as chains. Each step's comment is the
  sentence a page would print beside it.
- [ ] **6. The check tool.** `tasks/lean-check-one-step-proofs-tool.md` (a report, not a
  gate).
- [ ] **7. The remaining operations defined in `Gn` first.**
  `tasks/lean-gn-definitions-for-dual-inverse-projection.md` (one open question, in the
  task).
- [ ] **8. Investigation: `dot` or `scalarProduct` in each vector theorem.**
  `tasks/lean-dot-or-scalar-product-in-each-vector-theorem.md`. It ends in findings and
  questions for the maintainer, not in changes.
- [ ] **9. Python twins.** `tasks/python-twins-for-the-unrolled-lean-definitions.md`.
- [ ] **10. The book.** `tasks/book-geometric-product-by-grades-then-distribution.md`
  (the agent drafts the 𝒢₂ page section and notebook, the maintainer revises), then
  `tasks/book-pages-for-chains-from-gn-to-coordinates.md` (an appendix, one page per
  chain, each read from coordinates up).

**Then, to finish the branch:** a last read of the task and reference documents for one
voice (no history rewrite); `make ci-local FULL=1` (Lean changed, so the Lean job must
run); afterwards retag the full image as `latest`, because `ci-local` leaves a lean
image under that name
(`podman tag localhost/gacalc:full-before-ci-local localhost/gacalc:latest`; check
`podman images` first); then ask the maintainer to merge, with the `ci-local` summary in
the request.

**After the merge:** `tasks/release-0.4.0-with-gl-state.md` (the maintainer's release,
held until then).

## Decisions that span the steps

All by William Emerison Six <billsix@gmail.com>, 2026-12-31; the full records are in
`tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md` and
`tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`.

- A definition in `G1`/`G2`/`G3` is the general formula with the grades filled in, and
  comes with a `_table` theorem proving it equal to coordinates and a bridge from `Gn`.
  This now covers `wedge`, `inner`, `reverse` and (step 2) `mul`.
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

## State at hand-over (2026-12-31)

- **Branch:** 30-odd unsigned commits ahead of `master` (`d60f523a`); the tree is clean.
  Nothing is pushed.
- **Step 1** is archived. The proof gate was run again by the main session on its
  result: exit 0, 1439 declarations on the three standard axioms.
- **Step 2 has not started.** No Lean file is changed, nothing is built or measured, and
  there is no script yet. `tasks/lean-mul-as-the-sum-over-basis-blades.md`, "What was
  done", holds what a reading of the tree found (every proof unfolds `mul` through a
  lemma list; `G2` states 7 basis products and `G3` 11, in a later section) and the plan
  (the working tree as scratch copy, a codemod modeled on `unroll_reverse.py` as it was
  at commit `327a5f32`, a `--lean-mul` option for the oracle). Start at its milestone 1.
- **Not run on this branch:** the Python test suite and `make ci-local`. The Python
  changes so far are comments and docstrings citing renamed theorems and one added line
  in `tools/derive_lean_algebra.py`.
- **Image:** `localhost/gacalc:latest` is the full image (Lean included).
- **How the work was run:** the main session briefed one background subagent with the
  step task's path and the rules above; the subagent committed per milestone and kept
  the task's "What was done" section. That worked; the one collision came from the main
  session committing on the branch at the same time (use plain commits by path, never
  `--amend`, or wait).

## Where a less capable model should stop and ask

Written by the session that handed this over, for whichever model continues. These are
the places where a plausible-looking result can be wrong without any gate saying so.

- **Never change what a theorem states to make it build.** The proof gate catches
  `sorry` and new axioms; it does not catch a weakened statement, an added hypothesis or
  a deleted theorem. After every milestone the declaration count must be the old count
  plus the theorems the milestone added, and `git diff` of the Lean files must show no
  existing `theorem` line changed except by a planned rename. If a proof will not go
  through after three honest attempts, restore the file, write down the goal Lean
  printed, and stop.
- **Step 2, milestone 1** asks for a judgment: is repairing the proofs that unfold `mul`
  mechanical? If more than a handful per algebra need hand repair, stop and report.
  `mul_assoc` in `G3` may stay a one-line leaf; say so with the measured build time.
- **Steps 5 and 7 are the hard Lean.** Step 5 writes `calc` chains where each step is
  one group of facts; a step closed by `simp` with a long list, or by `ring` doing more
  than collecting, breaks the rule while still building. Step 7 defines operations in
  `Gn` over finite sums for any `n`; it has an open question and no measured cost. Do
  one operation, show the maintainer, then continue.
- **Step 8 and every recommendation:** before recommending, open the Python source and
  the book page and ask what a student reads. Three recommendations on this work were
  wrong because they counted the cost of a change instead
  (`tasks/reference/lean-for-gacalc.md`).
- **Step 10 is a draft for the maintainer to revise.** Do not call it done, and do not
  restyle the pages around it.
- **Do not skip the per-task close-out** (done-record and voice in one commit, the
  archive move in the next) or run two writers on the branch at once.

## Known flaws to clean up on this branch

- **Commit `02459701`** ("docs: mul is to be rewritten too…") also carries a two-line
  change to `tasks/release-0.4.0-with-gl-state.md` that its message does not mention: an
  `--amend` by one writer landed on the other's commit. Content is right; left as it is.
- **Owed doc comments:** "eq. 1.19" (Hestenes and Sobczyk p. 5, read from the
  maintainer's copy) in the doc comments of `reverse` in `G1.lean`, `G2.lean` and
  `G3.lean`.
- **No Python twin, page or notebook** exists yet for `wedge_table`, `inner_table`,
  `inner_vec`, `reverse_table` or `inner_vb_eq_inner` (steps 9 and 10).

## Questions still with the maintainer

1. Answered 2026-12-31: equation 1.9, the sum of the grade parts, is on page 3 (the
   outline entry `sum-of-grade-parts`); the reverse's sign by grade is equation 1.19 on
   page 5.
2. `tasks/lean-gn-definitions-for-dual-inverse-projection.md`: its one question.
3. Not Lean, same repository: `tasks/gl-pipeline-objects-in-cayley-gl.md` (two) and
   `tasks/screenshot-option-in-the-graphers.md` (one).
