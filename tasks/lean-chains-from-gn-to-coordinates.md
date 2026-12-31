# Lean chains from `Gn` to coordinates: the umbrella, and where the work stands

**Status:** in progress on branch `lean-chains-from-gn-to-coordinates` (8 of 10 steps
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
- [x] **2. `mul` as the sum over basis blades, and distributivity shown.**
  `tasks/archive/2026/12/31/lean-mul-as-the-sum-over-basis-blades.md`. `mul` is 4, 16
  and 64 terms with the basis product beside each; `mul_table` is the table; the laws of
  the product name the law of the real numbers they rest on. Two proofs were repaired by
  hand. Proof gate: 1442 declarations.
- [x] **3. The shared links.** `tasks/archive/2026/12/31/lean-chain-shared-links.md`:
  the sum of the grade parts and the product expanded by grades in all four algebras,
  the reverse by grades in `Gn` for every `n`, and the small facts a chain cites. Proof
  gate: 1497 declarations.
- [x] **4. Bridges.**
  `tasks/archive/2026/12/31/lean-bridges-from-gn-for-all-grades-and-g1.md`: the grade
  part and the outer and inner products for all multivectors, every bridge for `G1`, and
  a vector carried back to `Gn`. Proof gate: 1536 declarations.
- [x] **5. The first chains.**
  `tasks/archive/2026/12/31/lean-chains-grade-part-outer-wedge-dot.md`: the product of
  two vectors in coordinates, and from it the outer, scalar and inner products; the
  reverse; `a*b = a·b + a∧b`; and the `_table` theorems. Proof gate: 1592 declarations.
- [x] **6. The check tool.**
  `tasks/archive/2026/12/31/lean-check-one-step-proofs-tool.md`: a report,
  `tools/check_one_step_proofs.py`, and a test that the tree's 42 chains pass it.
- [x] **7. The remaining operations defined in `Gn` first.**
  `tasks/archive/2026/12/31/lean-gn-definitions-for-dual-inverse-projection.md`: the
  inverse, projection, rejection, reflection, sandwich and dual, with their bridges and
  chains. Its open question is now
  `tasks/lean-g2-g3-operations-as-the-general-formula.md`. Proof gate: 1658
  declarations.
- [ ] **8. Investigation: `dot` or `scalarProduct` in each vector theorem.**
  `tasks/lean-dot-or-scalar-product-in-each-vector-theorem.md`. It ends in findings and
  questions for the maintainer, not in changes.
- [x] **9. Python twins.**
  `tasks/archive/2026/12/31/python-twins-for-the-unrolled-lean-definitions.md`: every
  `_table` theorem, the two expansions by grades, and the main results of
  `GnOperations.lean`.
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

## State

Updated at each step's end; the milestones' commits are in the step tasks.

- **Branch:** unsigned commits ahead of `master` (`d60f523a`). Nothing is pushed.
- **Not run on this branch:** the Python test suite and `make ci-local`. The Python
  changes so far are comments and docstrings citing renamed theorems, and
  `tools/derive_lean_algebra.py` (its doctests pass).
- **The proof gate is quick now:** the axioms step takes 4 s, down from 91 s, so all of
  `proofs/check.sh` takes under two minutes.
- **Image:** `localhost/gacalc:latest` is the full image (Lean included).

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
- **No Python twin, page or notebook** exists yet for `wedge_table`, `inner_table`,
  `inner_vec`, `reverse_table` or `inner_vb_eq_inner` (steps 9 and 10).

## Questions still with the maintainer

1. Answered 2026-12-31: equation 1.9, the sum of the grade parts, is on page 3 (the
   outline entry `sum-of-grade-parts`); the reverse's sign by grade is equation 1.19 on
   page 5.
2. `tasks/archive/2026/12/31/lean-gn-definitions-for-dual-inverse-projection.md`: its
   one question.
3. Not Lean, same repository: `tasks/gl-pipeline-objects-in-cayley-gl.md` (two) and
   `tasks/screenshot-option-in-the-graphers.md` (one).
