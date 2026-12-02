# Lean proofs: finish what the fit cleanup left

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`): two items
done, three closed with reasons

**Created:** 2026-11-23

## What was done, item by item

1. **The three coordinate leaves of `ProjectionRotation3D.lean`**
   (`inplane_perp_reject`, `versor_mul_project_eq`, `versor_mul_reject_comm`): **kept as
   coordinate proofs**, the case the task foresaw. A structural proof needs that the
   in-plane product of a vector in the plane of `f ∧ t` with `f` and `t` stays a vector
   in that plane, and that `project_onto`/`reject` give vectors; the corpus has no such
   closure lemmas (no `isVector_project`, `isVector_reject` or in-plane closure; only
   `isBivector_wedge`, `isBivector_unitPlane`), so adding them would be a project of its
   own.
2. **`hrn` in `projRotation_eq_sandwich`: done.** The 𝒢₃ `normSq_versorFromVectors_eq`,
   `normSq_versorFromVectors` and `normSq_versorFromVectors_ne_zero` moved from
   `Rotor.lean` up into `ProjectionRotation3D.lean` (same namespace, so the names are
   unchanged). A new lemma, `magnitude_mul_add_dot_ne_zero_of_wedge`, shows by Lagrange
   that a nondegenerate plane `|f∧t|² ≠ 0` forces `|f|*|t| + f·t ≠ 0`, so
   `projRotation_eq_sandwich` derives `|R|² ≠ 0` itself and takes one hypothesis fewer,
   and so does `rotorSandwich_rotorFromVectors_eq_projRotation`. The other `Rotor`
   theorems that carry `hr` (`isRotor_rotorFromVectors`, `…_carries_from_to`) have no
   plane hypothesis to derive it from, so they keep it.
   `tasks/reference/lean-ga-proof-architecture.md` says where the theorems live now.
3. **`Bootstrap2D` against `RotateFromTo2D` and `Projection2D`: no duplicate found.**
   `Projection2D.lean` holds `reject_perp_dot`, `wedge_I_eq_zero`,
   `reject_from_I_eq_zero`; `RotateFromTo2D.lean` holds the `rotPlane` and
   `rotateFromTo` results. Neither states `mul_proj_eq_dot`, `mul_reject_eq_wedge` or
   their neighbours for 𝒢₂; the only similar statements are `StandardPosition.lean`'s,
   for 𝒢₃, a different algebra. `Bootstrap2D.lean` keeps them, and the `bootstrap-*`
   pages cite them there.
4. **`G2.lean`'s late sections: left as they are.** They already follow
   `tasks/reference/algebra-teaching-order.md`: the reverse after the product, and the
   dual after the algebra laws as in `G3.lean`. The one difference from `G3`, the "dual
   of a vector is perpendicular" theorem sitting after the dot/wedge facts, is forced,
   since its proof uses them. Moving only the dual's definition up to mirror `G3` would
   be cosmetic and costs a full rebuild.
5. **The `exp` docstring: done.** `MultiVectorBase.exp` names
   `GacalcProofs.G2.rotor_eq_expBivector` and
   `GacalcProofs.G3.planeRotor_eq_expBivector12` (`proofs/GacalcProofs/Exp.lean`); the
   generator copies the docstring into `g1`–`g3`. The same edit put `e^s` and
   `cos(|A|) + sin(|A|) * Â` in code markup, which ended the book build's "Undefined
   substitution referenced: A" error.

Gates: `make lean` (`proofs/check.sh`): `lake build --wfail` (8960 jobs), no
`sorry`/`admit`, and the axioms gate (1120 declarations on `propext`,
`Classical.choice`, `Quot.sound` only). For item 5, `make format`'s steps (lean image)
and the `exp` doctests; the generator's determinism and doc-region checks ran earlier in
the batch on the same generator.
