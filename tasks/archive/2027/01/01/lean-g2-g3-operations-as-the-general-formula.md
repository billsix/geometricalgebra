# Lean: `proj` and `project_onto` in `G2`/`G3` are the general formula

**Done:** 2027-01-01, on branch
`lean-dot-or-scalar-product-and-proj-as-the-general-formula` (go-ahead and the answer to
its one question: William Emerison Six <billsix@gmail.com>, 2027-01-01)

**Source:** the open question of
`tasks/archive/2026/12/31/lean-gn-definitions-for-dual-inverse-projection.md`

## What was done

The rule on record is that a definition in `G1`, `G2` or `G3` is Hestenes' formula with
the grades filled in (`CLAUDE.md`, "What the Lean proofs are for"). Two definitions did
not follow it, and now do:

| Definition | Was | Is |
| -- | -- | -- |
| `G2.proj a b`, `G3.proj a b` | `smul (scalarProduct b a / scalarProduct a a) a` | `mul (inner b a) (inverse a)` |
| `G3.project_onto B a` | `mul (inner_vb a B) (inverse B)` | `mul (inner a B) (inverse B)` |

Both are `(A·B)*B⁻¹` (Hestenes and Sobczyk eq. 2.9c, p. 18), the formula of `Gn.project`
and of Python's `project`. The other operations measured on 2026-12-31 (`inverse`,
`sandwich`, `reject`, `dual`, `reflectVec`, `reflectPlane`) already were the general
formula.

**The former definitions are theorems.** `proj_vec_eq` (in `Projection2D.lean` and
`Projection3D.lean`) says `proj a b = (b·a / a·a)*a` for two vectors, and
`project_onto_vb_eq` says `project_onto B a = ⟨a*B⟩₁*B⁻¹` for a vector and a bivector. A
proof that unfolded the definition rewrites with the theorem: 36 uses of `proj_vec_eq`
and 7 of `project_onto_vb_eq`. Four proofs still unfold `proj`, each to apply
`inner_vec`.

**Statements that changed.** The old `proj` was a number times `a` for any two
multivectors, so some theorems about it had no `IsVector` hypothesis on the projected
argument, or none at all. With the general formula they are theorems about vectors:

- In both `G2` and `G3`: `isVector_proj`, `reject_perp_scalarProduct`,
  `proj_eq_scalarProduct_mul_inverse`, `proj_onto_x_axis`, `projectNB_eq_proj`,
  `rejectNB_eq_vecReject`, `proj_eq_magnitude_mul_cos`, and `reject_perp` of
  `StudentTrigForms.lean`.
- In `G2`: `proj_rotPlane_equivariant`, `vecReject_rotPlane_equivariant`.
- In `G3`: `wedge_reject`, `proj_rotXY_equivariant`, `proj_rotXZ_equivariant`,
  `vecReject_rotXY_equivariant`, `project_onto_eq_smul` (a bivector and a vector), and
  `proj_plane_perp_normal_scalarProduct` with `proj_plane_perp_normal` (three vectors).

Two theorems lost their hypotheses: `toG3_project_plane` and `toG3_reflect_plane` hold
for all multivectors, since `Gn.project` and `G3.project_onto` are one formula and the
chain ends in `rfl`. `toG2_project` and `toG3_project` stay theorems about vectors; each
chain goes through the form `(b·a / a·a)*a` and ends with `proj_vec_eq`.

**New and moved.** `G2.isVector_rotPlane` is new. `isVector_dual_of_isBivector` moved
from `Reflect.lean` to `Projection3D.lean`, and `isVector_rotXY` and `isVector_rotXZ`
from `CrossNaturalBasis.lean` to `NaturalBasis.lean`, where they are first needed.

The Python twins of the tagged theorems already tested vectors only, so no test or
notebook changed. No book page quotes the changed statements.

## What was learned

- The doc comments of the old `proj` warned against "tightening" `scalarProduct a a` to
  `normSq a`, because the old definition was stated for every multivector. With the
  general formula that warning has no object: `proj_vec_eq` is a theorem about vectors,
  where the two are equal, and it keeps `scalarProduct a a` only because the proofs that
  use it rewrite with that form.
- Rewriting with `proj_vec_eq` needs the rewrite before any `simp only […, vec]`: `simp`
  unfolds `vec` first and the theorem's left side no longer matches.
- A theorem whose statement has `proj (f a) (f b)` needs `IsVector (f a)` to rewrite, so
  each vector-valued operation a proof projects through needs its `isVector_` theorem.
  The three added or moved here came from that. The same gap, for seven more operations,
  is recorded in
  `tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`,
  "Findings".

## Milestones

The check of each of the first three was the Lean gate on the whole tree:
`make shell-exec CMD="bash proofs/check.sh"` printed `[lean] OK` and exited 0 (1671
declarations pass the axioms gate at the third), and
`python tools/check_one_step_proofs.py` read 68 chains and found no fault.

1. **`G2.proj` is `mul (inner b a) (inverse a)`,** with `proj_vec_eq` for the former
   form. Commit: `720f8351`.
2. **`G3.proj` is the same formula,** with its theorem. Commit: `351ed058`.
3. **`G3.project_onto` is written with `inner`,** with `project_onto_vb_eq` for the
   former form. Commit: `3d208f2a`.
4. **Documents:** the rows of `tasks/reference/lean-ga-proof-architecture.md` for `proj`
   and `project_onto`, and the theorems named in
   `tasks/reference/reduction-to-natural-basis.md`. Check: the format gate, and
   `python tools/check_lean_arch_doc_names.py` listed none of the new names as absent.
   Commit: `8015cc29`.
5. **One voice:** this document as a done-record. Commit: `b08691cf`.
