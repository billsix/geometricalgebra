# Lean: the links from `dot` to `scalarProduct`, and the missing `isVector_` theorems

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2027-01-01)

**Priority:** 6

**Difficulty:** 3

**Created:** 2027-01-01

**Source:**
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`, finding
5; `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a
statement about two vectors"

**Next:** `tasks/lean-restate-vector-theorems-with-dot.md`

## BLUF

Add the three theorems that let a statement about two vectors be written with `dot`, and
an `isVector_` theorem for each of the six vector-valued operations that has none. No
existing statement changes. Done when the Lean gate passes with them in the library and
the inline derivations they replace are gone.

## Context

Read first: `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a
statement about two vectors", and `CLAUDE.md`, "What the Lean proofs are for".

- **The links.** `dot_vec` (`dot a b = scalar (scalarProduct a b)`), `dot_s_vec`
  (`(dot a b).s = scalarProduct a b`) and `dot_eq_zero_iff`
  (`dot a b = zero ↔ scalarProduct a b = 0`), each for two vectors. They exist for `G3`,
  with proofs, in `tasks/adhoc/lean-restate-vector-theorems-with-dot/DotForms.lean`.
  They are wanted in `G1`, `G2` and `G3`, beside `inner_vec` (`G1` has no `scalar`
  constructor: `inner_vec` there says `smul (scalarProduct a b) one`).
- **The six operations** whose value is a vector for vector arguments, with no theorem
  that says so: `reject`, `proj_plane`, `comb`, `segmentMidpoint`, `rotateFromToProj`
  and `rotorSandwich`. Proofs that need the fact derive it inline
  (`have hr : IsVector (reject a b) := …`); 17 theorems stated with `scalarProduct` have
  such an operand. `proj`, `cross`, `dual`, the rotations and the reciprocal frame have
  theirs (`isVector_proj`, `isVector_cross`, …), which are the model.
- This task is useful whichever form question 1 of the investigation settles on: the
  `isVector_` theorems shorten proofs that exist, and the links are three theorems.

## Milestones

The check of each is `make shell-exec CMD="bash proofs/check.sh"`: `[lean] OK`, exit 0.

1. **The three links** in `G1`, `G2` and `G3`. `DotForms.lean` in the adhoc directory
   uses the library's copies and still builds.
2. **The six `isVector_` theorems,** in `G2` and `G3` where the operation exists in
   both, each beside its operation.
3. **The inline derivations use them.** Check also: `git grep -n "IsVector (reject"`
   over `proofs/GacalcProofs` finds no `have` that proves what a theorem now states.
4. **Documents:** the section named above says the links exist and lists no operation as
   missing its theorem. Check: the format gate and
   `python tools/check_lean_arch_doc_names.py`.
5. **One voice.**

## Decisions

1. **Go ahead** (William Emerison Six <billsix@gmail.com>, 2027-01-01). The task has no
   question of its own.

## Open questions

None.
