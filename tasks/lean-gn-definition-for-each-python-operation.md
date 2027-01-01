# Lean: a `Gn` definition for each Python operation, tied to `G1`, `G2` and `G3`

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2027-01-01)

**Priority:** 6

**Difficulty:** 7

**Created:** 2027-01-01 (asked for by William Emerison Six <billsix@gmail.com>)

**Source:** the maintainer's request of 2027-01-01, made when `cos_between` was found to
be defined in `G2` and `G3` with a formula that is right only for vectors, and not
defined in `Gn` at all; `tasks/reference/lean-ga-proof-architecture.md`

## BLUF

Go through every operation the Python offers on a multivector of any dimension, and for
each one make sure `proofs/GacalcProofs/` has a definition in `Gn` and a theorem that
ties it to the definition in each of `G1`, `G2` and `G3`. Done means a table with one
row per Python operation, every row either complete (a `Gn` definition, its `toG1_`,
`toG2_` and `toG3_` theorems, and the links between them in the doc comments) or
declined with a reason, and the Lean gate passes.

## Context

Read first: `tasks/reference/lean-ga-proof-architecture.md` (the levels: `Gn` is the
general algebra, `G2.lean` and `G3.lean` are its coordinate forms; "Dot or scalar
product in a statement about two vectors"); `tasks/reference/lean-for-gacalc.md`;
`CLAUDE.md`, "What the Lean proofs are for" and "Every piece of math comes in three
forms"; `tasks/reference/lean-one-step-proof-chains.md` (a `toG2_`/`toG3_` theorem is a
chain of one-fact steps, and `tools/check_one_step_proofs.py` checks it).

The state on 2027-01-01:

- **Python.** The operations of any dimension are the methods of `MultiVectorBase` in
  `src/gacalc/base.py` (93 `def`s), with `src/gacalc/gn.py`, `src/gacalc/functions.py`,
  `src/gacalc/measure.py`, `src/gacalc/frame.py` and `src/gacalc/transforms.py`. The
  files `g1.py` to `g5.py` are generated; never edit them.
- **Lean.** `Gn.lean`, `GnAngle.lean`, `GnOperations.lean` and `GnWedgeList.lean` hold
  27 definitions; `G1.lean` 23, `G2.lean` 26, `G3.lean` 33, and the files built on them
  hold more (`Trig.lean`, `Cross.lean`, `ReciprocalFrame2D.lean`, ...). The ties are the
  `toG1_`, `toG2_` and `toG3_` theorems of `GnG2G3.lean` and `GnOperations.lean` (21, 34
  and 38 of them). This document first said that `G1.lean` was not tied to `Gn`; that
  was wrong, written without reading `GnG2G3.lean`. `toG1` and 21 `toG1_` theorems
  exist, and the one missing for a definition `G1.lean` has is `toG1_wedge`.
- **The inventory** is `tasks/reference/lean-python-operation-map.md`: one row per
  Python operation, with its state. Read it before anything else.
- **A table to start from.** `tasks/reference/lean-ga-proof-architecture.md` has a table
  of Python operations against Lean (`HAS`, `PARTIAL`, ...) and a table of each
  `G2`/`G3` definition against its `Gn` tie. Neither says whether a definition's formula
  is the general one, and the names differ in places: Python's `cosine` (Hestenes and
  Sobczyk p. 14, eq. 1.53b) is Lean's `cos_between`.
- **The case that prompted this.** `cos_between` was defined in `Trig.lean` for all of
  `G2` and `G3` as `⟨ab⟩/(|a||b|)`, which is the cosine only when `a` is a vector, and
  `Gn` had no cosine. On 2027-01-01 it became `⟨ãb⟩/(|a||b|)` in all three, with
  `cos_between_vec` for vectors and `toG2_cos_between`, `toG3_cos_between`. The same
  morning `proj` and `project_onto` had the same repair
  (`tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md`).
- **The rule the maintainer gave (2027-01-01):** a theorem may be about vectors only; a
  definition that takes every multivector of `G2` or `G3` states the formula that is
  right for every multivector.

## Milestones

The check of each is `make shell-exec CMD="bash proofs/check.sh"` (`[lean] OK`, exit 0)
and `python tools/check_one_step_proofs.py` (no fault), with the rows of
`tasks/reference/lean-python-operation-map.md` it completes updated in the same commit.
A new `Gn` definition states the formula of Hestenes and Sobczyk, or of the Python
docstring where the book has none, for every multivector; its doc comment cites the page
and names its coordinate forms, and each coordinate definition's doc comment names the
`Gn` definition and the tie.

01. **The inventory:** `tasks/reference/lean-python-operation-map.md` exists and says
    which operations lack a `Gn` definition, a tie, or the Python name. Check: every
    Lean name in it resolves (`git grep` for each).
02. **The ties that are narrower than their two ends:** `toG2_project`, `toG3_project`,
    `toG2_reflect` and `toG3_reflect` for every multivector, and `toG1_wedge`.
03. **The parts of a multivector:** `Gn.scalarPart`, `Gn.evenPart`, `Gn.oddPart` and
    `Gn.normalize`, with their ties; `normalize` becomes `normalize`.
04. **The sine and the measures:** `Gn.abs_sin` (for `sin_between`), `Gn.area`,
    `Gn.volume`, `Gn.content`, the signed measures, and `cross` in `Gn 3`, with their
    ties.
05. **The halfway vector, the versor and the rotor from two vectors** in `Gn`, with
    their ties.
06. **The grade predicates:** `Gn.IsRVector`, with `IsScalar`, `IsBivector` and
    `IsTrivector` as its cases and `IsVector` as its grade 1, with their ties.
07. **The contractions:** `Gn.leftContraction` and `Gn.rightContraction` for every
    multivector; `G2` and `G3` forms that take no grade arguments, each the sum over the
    grades written out, with a tie as `toG2_inner` has. Split from milestone 6 on
    2027-01-01: the predicates are three short ties, and each contraction needs a
    written-out sum of 9 (`G2`) and 16 (`G3`) terms, a chain of about sixty lines for
    each of the four ties, and the seven theorems of `Contractions.lean` restated.
08. **Frames:** the reciprocal frame and the frame map in `Gn`, with their ties; and
    `Gn.exp`.
09. **The names:** each Lean name that differs from the Python name is renamed, one
    commit per name, with its uses, `twin:` tags, book pages and documents (the list is
    in the map, "Names that differ from Python's").
10. **One voice:** this document as a done-record, and the reference documents read
    through.

If a milestone's ties turn out to need more than a day (8 is the likely one: it needs
`toG2` of a `wedgeList`), it is split in a `tasks:` commit that says why.

## Decisions

1. **`G1.lean` is tied to `Gn` for every definition it has.** The question was asked on
   the false premise that no `toG1` existed; it does, with 21 theorems, so what the
   answer leaves to do is `toG1_wedge` (milestone 2) (William Emerison Six
   <billsix@gmail.com>, 2027-01-01, taking the recommendation).
2. **`G4` and `G5` are out of scope:** `Gn` covers them, and a coordinate file for each
   would be generated work with no reader (William Emerison Six <billsix@gmail.com>,
   2027-01-01, taking the recommendation).
3. **An operation the book defines only on vectors** (the reciprocal frame's `frameMap`,
   the peel) **gets the general formula where Hestenes has one; otherwise the definition
   stays,** and its doc comment says it is meaningful for vectors (William Emerison Six
   <billsix@gmail.com>, 2027-01-01, taking the recommendation). See also decision 1 of
   `tasks/lean-audit-g1-g2-g3-against-gn.md`: where the formula in Hestenes is stated
   for vectors, that is what the proof is about.
4. **Where the Lean name differs from the Python name for the same operation**
   (`cos_between` against `cosine`), **the Lean definition is renamed to the Python
   name,** one commit per name (William Emerison Six <billsix@gmail.com>, 2027-01-01,
   taking the recommendation).

## Open questions

None.
