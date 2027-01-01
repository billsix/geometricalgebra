# Lean: audit every definition of `G1`, `G2` and `G3` against `Gn` and Hestenes

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-01); the record is written, three small repairs are made; both open questions
are answered (decisions 3 and 4) and milestones 2 to 7 are in hand

**Priority:** 6

**Difficulty:** 7

**Created:** 2027-01-01 (asked for by William Emerison Six <billsix@gmail.com>)

**Source:** the maintainer's request of 2027-01-01

**Record:** `tasks/review/2027/01/01/lean-g1-g2-g3-against-gn.md` (frozen)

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

Checks: `make shell-exec CMD="bash proofs/check.sh"` prints `[lean] OK` and exits 0;
`python tools/check_one_step_proofs.py` finds no fault.

## Milestones

The check of each is `make shell-exec CMD="bash proofs/check.sh"` (`[lean] OK`, exit 0)
and `python tools/check_one_step_proofs.py` (no fault); for 1 and 2 also
`python tools/check_lean_gn_ties.py`, whose last line is the count it names.

1. **The tie report, the record and the small repairs.** `tools/check_lean_gn_ties.py`
   lists every coordinate definition with its ties, less the exemptions of
   `tools/lean_gn_tie_exemptions.toml`; the record has a row and a verdict for each of
   the 194. Repaired with it: `toG1_zero`, `toG2_zero`, `toG3_zero`; the grade
   involution is `involute` in `G2` and `G3` as in `Gn`, with its two ties;
   `Gn.rotorSandwich` and its two ties; the doc comments of `Gn.reject` and
   `Gn.reflect`. Check: the report's last line is
   `194 definitions read, 20 with no tie and no exemption`. Commit: `dedaca1d`.
2. **The definitions with no tie that do not depend on `project`:** a `Gn` form and ties
   for `unitPlane`, `planeRotor` and `expBivector12`; `inner_vb` removed, its uses
   written with `inner`. Check: the report's count falls by 4. Reached 2027-01-01:
   `193 definitions read, 16 with no tie and no exemption`. Commit: `ff060a56`.
3. **The even versor and the rotor:** `Gn.IsEven` (`evenPart R = R`) and `Gn.IsRotor`,
   tied to `IsEvenVersor` and `IsRotor` of `G2` and `G3` by `iff` theorems, with the doc
   comments saying that even and versor are the same thing only up to 𝒢₃; `evenVersor`
   exempt as a constructor. Check: the report's count falls by 6. Reached 2027-01-01:
   `193 definitions read, 10 with no tie and no exemption`. `Gn.IsRotor` also asks that
   the sandwich take vectors to vectors, which every even multivector of 𝒢₂ and 𝒢₃ does.
   Commit: `44e4ce85`.
4. **`project`** in Hestenes' form (decision 3): the definition in `Gn`, `G2` and `G3`,
   the former formula as a theorem with its hypotheses, the ties for every multivector,
   and then `project_plane` and the two `projRotation` definitions, which are built on
   it. Check: the report's count falls by 3, and `project_against_python.py` counts 0 of
   25 cases in which Lean's `project` differs from Python's. Reached 2027-01-01:
   `195 definitions read, 7 with no tie and no exemption` (`maxGrade` is new in `G2` and
   `G3`), and 0 of 25. `G2.projRotation` is written with `project` as `G3.projRotation`
   is, so its theorems take a plane that is not degenerate, as the 3D ones do and as
   Python's `projection_rotation` requires. Commit: `19da869f`.
5. **The peel inverse** (decision 4): the orthogonal frame in `Gn` first. Check: the
   report's count falls to 0. Reached 2027-01-01:
   `195 definitions read, 0 with no tie and no exemption`. In 𝒢₃, rejecting one vector
   at a time is proved equal to rejecting the plane
   (`G3.reject_reject_eq_reject_wedge`). Commit: `9082fa4b`.
6. **The theorems** (step 5 of the plan): for each theorem of `G1`, `G2` and `G3` with a
   theorem of the same name in `Gn`, the two statements compared; the rest listed by
   file. Check: every pair has a verdict in "The theorems", and
   `theorem_names.py --files` prints the rest. Reached 2027-01-01, with 12, 35 and 36
   pairs: the 9, 31 and 31 first counted left out the theorems declared `protected` or
   `@[simp]`.
7. **One voice:** this document as a done-record, and the reference documents read
   through.

## What the audit found

The record has the detail. In short:

- **`project` is wrong off one case** (finding 1): `(A·B)*B⁻¹` drops a scalar part and
  is not 0 for a grade above the blade's, where Python (H&S 2.9a to 2.9c) keeps the
  scalar and gives 0. It differs from Python in 16 of 25 cases tried in 𝒢₃; `(A⌋B)*B⁻¹`
  agrees in all 25
  (`tasks/adhoc/lean-audit-g1-g2-g3-against-gn/project_against_python.py`). The three
  definitions agree with each other, so no tie could have shown it: a tie checks a
  coordinate definition against `Gn`, and only reading `Gn` against Python and the book
  checks `Gn`.
- **`inner_vb` is narrower** than its type; **19 definitions have no tie** and none of
  them was found to hold a wrong formula.
- **26 definitions are stated by the book or Python for one kind of argument** and stay
  (decision 1).
- **102 are the same as `Gn`** for every argument, and 44 are helpers of this project.

## The theorems

The pairs of milestone 6, 40 names in `Gn`, by what the comparison found:

- **The same statement** with the dimension filled in, for 35 names (an operation, a sum
  over the grades, a power of −1 or a `∑ i` written out). `wedge_antisymm` has `a` and
  `b` exchanged and `magnitudeSquared_mul_vec` its two factors, which say the same.
  `wedge_vec` in `G1` says the wedge is 0, which is the grade-2 part there.
- **`Gn` was narrower, repaired:** `scalarProduct_comm` asked for two vectors in `Gn`
  and for nothing in `G2` and `G3`. It holds for all multivectors in all three.
- **`G2` and `G3` are narrower than `Gn`:** `cosine_vec` asks for two vectors, and in
  `Gn` only for the first. They need the second because they write the number as
  `(dot a b).s`; it goes when `tasks/lean-restate-vector-theorems-with-dot.md` writes
  `scalarProduct a b`.
- **The same name for two statements:** `project_add_reject` is about a vector blade in
  `Gn` and about a plane in `G3` (for a vector blade `G3` has `reject_vec_eq`);
  `reject_vec` and `reverse_vec` are about vectors in `Gn` and about the coordinates of
  `vec` in `G2` and `G3`. All are true; none was renamed.

The theorems with no theorem of the same name in `Gn`, 38 in `G1`, 294 in `G2` and 422
in `G3`, are counted by file by `theorem_names.py --files`, and named by
`theorem_names.py --list G2`. Most are about objects that `Gn` does not have (the
bootstrap in coordinates, the student's trigonometric forms, the Mathlib bridges) or are
coordinate steps; the names are what was compared, so a law that `Gn` states under
another name is among them.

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

3. **`project` states Hestenes' three cases** (H&S 2.9a to 2.9c) in `Gn`, `G2` and `G3`,
   as Python has them: a sum over the grades of `A`, the scalar part kept, `(A_r·B)*B⁻¹`
   for `r` from 1 to the grade of `B`, and nothing above (William Emerison Six
   <billsix@gmail.com>, 2027-01-01). **The alternative, which the maintainer may want to
   consider later:** the one-line `(A⌋B)*B⁻¹`, with the left contraction in place of the
   inner product. It agreed with Python in all 25 cases tried in 𝒢₃
   (`tasks/adhoc/lean-audit-g1-g2-g3-against-gn/project_against_python.py`) and needs no
   cases, because the left contraction keeps the grade-0 term and drops the grades above
   the blade's; the contraction is Taylor's, not Hestenes', which is why it is not the
   definition.

4. **`Gn` gets the orthogonal frame,** so that the peel inverse can be tied (William
   Emerison Six <billsix@gmail.com>, 2027-01-01). It is milestone 5.

5. **The number of a product of two vectors in `Gn` is written `scalarProduct a b`,**
   never `scalarPart (dot a b)`: the scalar product is well defined (William Emerison
   Six <billsix@gmail.com>, 2027-01-01). It is decision 4 of
   `tasks/lean-restate-vector-theorems-with-dot.md`.
