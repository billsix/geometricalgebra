# Lean: audit every definition of `G1`, `G2` and `G3` against `Gn` and Hestenes

**Status:** go-ahead given (William Emerison Six <billsix@gmail.com>, 2027-01-01);
starts when `tasks/archive/2027/01/01/lean-gn-definition-for-each-python-operation.md`
is done

**Priority:** 6

**Difficulty:** 7

**Created:** 2027-01-01 (asked for by William Emerison Six <billsix@gmail.com>)

**Source:** the maintainer's request of 2027-01-01

**Depends on:**
`tasks/archive/2027/01/01/lean-gn-definition-for-each-python-operation.md` (it gives
every operation its `Gn` definition and its ties; this audit compares against them)

## BLUF

Once every operation has a definition in `Gn`, read every definition in the `G1`, `G2`
and `G3` Lean files against its `Gn` definition and against the formula in Hestenes and
Sobczyk, and confirm that it is the same operation on every multivector, not only on
vectors. Done means a dated record with one row per definition and a verdict for each,
every wrong or narrower definition repaired (or listed with the maintainer's decision to
leave it), and the Lean gate passing.

## Context

**Hestenes' formulas are the truth.** The library is an implementation of Hestenes and
Sobczyk, *Clifford Algebra to Geometric Calculus*; `Gn` states their formulas, and `G1`,
`G2` and `G3` are those formulas with the grades filled in and then in coordinates. A
`G2` or `G3` definition is correct when it equals the `Gn` definition for every argument
the type admits. Binding names and taking one step at a time from the Hestenes formula
toward coordinates is wanted (`CLAUDE.md`, "What the Lean proofs are for"); a definition
that is a different formula, right only on a subset, is a defect.

**Why this audit was asked for.** On 2027-01-01 two defects of this kind were found in
one day, and the agent doing the work (Claude) found neither by itself:

- `proj` and `project_onto` were defined by the vector formula; repaired to `(a·b)*b⁻¹`
  (`tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md`).
- `cos_between` was `⟨ab⟩/(|a||b|)` on all of `G2` and `G3`, with no reverse, while
  Hestenes' eq. 1.53b and Python's `cosine` are `⟨ãb⟩/(|a||b|)`, and `Gn` had no cosine.
  The agent had classified it by how it used the scalar product and was about to
  re-spell it with `(dot a b).s`, which would have kept the wrong formula. The
  maintainer caught it.

The misstep to guard against: treating a `G2`/`G3` definition as given and reasoning
about its uses, instead of checking it against the Hestenes formula first.

Read first: `tasks/reference/lean-ga-proof-architecture.md` ("How each definition is
written, against `Gn`", and its table of each definition against its tie; "Dot or scalar
product in a statement about two vectors"); `tasks/reference/lean-for-gacalc.md`;
`tasks/reference/lean-one-step-proof-chains.md`; the record of
`tasks/archive/2027/01/01/lean-gn-definition-for-each-python-operation.md` and its
operation map.

## Plan

1. **List every `def` of the `G1`, `G2` and `G3` namespaces,** in every file of
   `proofs/GacalcProofs/` (`git grep -n "^noncomputable def\|^def "`), with the file and
   the namespace. On 2027-01-01 that is 23 in `G1.lean`, 26 in `G2.lean`, 33 in
   `G3.lean`, and those of the files built on them.

2. **For each, one row:** the Hestenes and Sobczyk page and equation (from the Python
   docstring of the same operation, which cites it, or from the book); the `Gn`
   definition; the tie theorem (`toG2_…`, `toG3_…`) and whether it is stated for every
   multivector or carries hypotheses; and a verdict:

   - **same**: the tie holds for every argument, with no hypothesis;
   - **narrower**: the tie needs `IsVector` or another hypothesis, so the definition
     differs from `Gn` off that set;
   - **no tie**: nothing connects it to `Gn`;
   - **as Hestenes, for vectors** (or for the kind of argument Hestenes states it for):
     the formula is the book's and the book gives no wider one;
   - **not in Hestenes**: a helper of this project (say which, and what it is for).

3. **Check a verdict by trying the tie, never by reading.** For "same", the `toG2_`
   theorem must build with no hypothesis. For a suspected "narrower", evaluate both
   sides on a non-vector (a bivector, a mixed multivector) in Lean or in Python and
   record the two values.

4. **Repair each "narrower" and "no tie"** as `proj` and `cos_between` were: the
   definition becomes the general formula, the former formula becomes a theorem with its
   hypotheses, and the tie is proved for every multivector. One commit per definition,
   with the statements that changed listed.

5. **The theorems.** For each theorem of `G1`, `G2` and `G3` that has a counterpart in
   `Gn`, check that the statements agree after `toG2`/`toG3`; list those with no `Gn`
   counterpart.

6. **The record:** `tasks/review/<YYYY>/<MM>/<DD>/lean-g1-g2-g3-against-gn.md`, frozen
   and dated, with the table and the counts by verdict; the rules that come out of it go
   to `tasks/reference/lean-ga-proof-architecture.md`.

7. **The tie check:** a script in `tools/` that lists each definition of the `G2` and
   `G3` namespaces with no `toG2_`/`toG3_` theorem naming it, less an exemption list
   kept beside it with a reason per entry. A report: it prints and exits 0. Say in
   `tasks/reference/lean-ga-proof-architecture.md` how to run it.

Write the `## Milestones` list when the table of step 2 exists and says how many repairs
there are. Checks: `make shell-exec CMD="bash proofs/check.sh"` prints `[lean] OK` and
exits 0; `python tools/check_one_step_proofs.py` finds no fault.

## Decisions

1. **A definition that Hestenes gives only for vectors (or only for some other kind of
   argument) stays as it is,** with its doc comment saying what it is defined for, and
   is listed in the record. Where the formula in Hestenes is stated for vectors, or for
   any one type, that is what the proof is about (William Emerison Six
   <billsix@gmail.com>, 2027-01-01, taking the recommendation). Its verdict in the table
   is "as Hestenes, for vectors", not "narrower": "narrower" is for a definition whose
   Hestenes formula covers more than the Lean one does.
2. **A check is added that lists each `G2`/`G3` definition with no `toG2_`/`toG3_`
   tie,** with a list of exemptions beside it, as a report first and not yet a failure
   of `make lean` (William Emerison Six <billsix@gmail.com>, 2027-01-01, taking the
   recommendation). It is step 7 of the plan.

## Open questions

None. It depends on
`tasks/archive/2027/01/01/lean-gn-definition-for-each-python-operation.md`.
