# A `grade_simp` tactic to collapse the getter-native proof boilerplate (declined)

**Created:** 2026-10-04, from a design discussion (William Emerison Six
<billsix@gmail.com>). **Closed:** declined (William Emerison Six <billsix@gmail.com>,
2026-12-10), on the agent's recommendation. Nothing was built.

## What was proposed

The getter-native Lean proofs repeat a boilerplate shape:
`obtain ⟨hs, h12, …⟩ := ha; … ; simp only [defs, those-zeros]; ring`. The idea was a
custom tactic, `grade_simp [extra lemmas]`, that found the grade hypotheses in context
(`IsVector`/`IsEvenVersor`/`IsBivector`/`IsTrivector`), destructured them into their
component `= 0` facts and ran the `simp only` with exactly those facts, so a typical
leaf proof became one line. It would have changed no theorem signatures. Left undecided
at design time: how it picked the definition lemmas, whether it finished with `ring`,
and how it handled the divide-by-`normSq` proofs that need `field_simp`.

## Why the signatures stay as they are

The discussion that produced the task first asked whether a grade `match` or a per-grade
type could replace the `{a : G3} (ha : IsVector a)` hypothesis. It concluded no, and
that the repetition lives in proof bodies, not in the signature design. That conclusion
is durable and now lives in `tasks/reference/lean-ga-proof-architecture.md` ("The
representation (settled)", "Grade is a hypothesis, not a type").

## Why it was declined

Counted on 2026-12-10, after the proof cleanup of 2026-11-22 to 12-01
(`tasks/archive/2026/11/23/lean-proofs-fit-cleanup.md`,
`tasks/archive/2026/11/25/lean-proofs-remove-extras.md`,
`tasks/archive/2026/12/01/lean-proofs-fit-cleanup-leftovers.md`) restated many theorems
over objects:

- destructuring a grade hypothesis (`obtain ⟨has, ha12⟩ := ha`): 169 lines in
  `proofs/GacalcProofs/`;
- naming a vector's coordinates
  (`obtain ⟨p, q, rfl⟩ : ∃ p q, a1 = vec p q := ⟨_, _, eq_vec_of_isVector ha1⟩`): 103
  lines, a second shape the tactic as proposed did not cover.

Nothing depended on the tactic, and the 2026-12-01 speed-up
(`tasks/archive/2026/12/01/lean-speed-up-projection-rotation-3d-proofs.md`) showed that
the slow step in these proofs is `field_simp`, which neither shape touches. The
per-proof `simp only` lists stay minimized by hand
(`tasks/archive/2026/10/04/trim-unused-simp-components.md`).
