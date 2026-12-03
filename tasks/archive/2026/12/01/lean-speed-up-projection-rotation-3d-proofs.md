# Speed up the three slow 𝒢₃ proofs in `ProjectionRotation3D.lean`

**Created:** 2026-11-25 (William Emerison Six <billsix@gmail.com>) · **Done:**
2026-12-01 (go-ahead from William Emerison Six <billsix@gmail.com>: "do 1 and 4")

**Source:** `tasks/archive/2026/11/25/lean-first-build-time.md` (the measurement).

## Outcome

A clean `lake build` of `GacalcProofs` fell from 2 min 42 s to 61 s wall (24 cores,
Mathlib cached), and `proofs/GacalcProofs/ProjectionRotation3D.lean` from 119 s to 9.3
s. No module now takes more than 12 s (`Sandwich.lean`). `proofs/check.sh`
(`lake build --wfail`, the sorry grep, the axioms gate: 1123 declarations on
`propext`/`Classical.choice`/`Quot.sound`) passed. The new numbers and the two
techniques are in `tasks/reference/lean-for-gacalc.md` ("Build time").

## What changed

- Two new lemmas write the only division out of the way: `project_onto_eq_smul`
  (`project_B v = (1/|B|²) * ((v·B) * B̃)`) and `reject_eq_smul`
  (`reject_B v = (1/|B|²) * ((v∧B) * B̃)`), each a three-step `rw` through `inverse`.
- `versor_mul_project_eq` and `versor_mul_reject_comm`: pull that scalar out of both
  sides, `congr 1`, then the rest is a polynomial identity of degree 7 that
  `ext <;> ring` closes. `field_simp`, the `maxHeartbeats 8000000` / `maxRecDepth 8000`
  options and the plane hypothesis `hn` are gone; both now hold for any three vectors,
  and their one caller (`projRotation_eq_sandwich`) passes three arguments.
- `inplane_perp_reject` is structural. A new lemma, `scalar_mul_four_vectors`
  (`⟨x*y*z*w̃⟩ = (x·y)*(z·w) − (x·z)*(y·w) + (x·w)*(y·z)` for vectors, degree 4,
  `ring`), expands the scalar part into dot products; each term holds the rejection
  dotted with `f`, `t` or the projection, which is `0` by `reject_plane_perp` (imported
  from `ReciprocalFrame3D.lean`) and `project_perp_reject` (moved above its new caller).
  Keeps `hn`, which `reject_plane_perp` needs.

## Tried and rejected

- Pulling the scalar out of `inplane_perp_reject` and closing with `ring`, as for the
  other two: the leftover polynomial has degree 12 in nine coordinates and timed out at
  the default heartbeats.
- `generalize` of the denominator before `field_simp` (2026-11-25): the identity needs
  the denominator's definition, so the goal is false with it free.
