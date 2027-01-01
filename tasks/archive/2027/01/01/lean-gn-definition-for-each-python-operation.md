# Lean: a `Gn` definition for each Python operation, tied to `G1`, `G2` and `G3`

**Done:** 2027-01-01, on the branch
`lean-dot-or-scalar-product-and-proj-as-the-general-formula` (asked for and given the
go-ahead by William Emerison Six <billsix@gmail.com>, 2027-01-01)

**Source:** the maintainer's request of 2027-01-01, made when `cos_between` was found to
be defined in `G2` and `G3` with a formula that is right only for vectors, and not
defined in `Gn` at all.

## What was done

Every operation the Python offers on a multivector of any dimension was read against
`proofs/GacalcProofs/`, and the result is one table,
`tasks/reference/lean-python-operation-map.md`: a row per operation, with its `Gn`
definition, its `G1`, `G2` and `G3` forms, the theorems that tie them, and its state.
The gaps the first reading found were then filled:

- **Twenty-seven definitions were added to `Gn`:** `scalarPart`, `evenPart`, `oddPart`,
  `normalize`, `absSin`, `area`, `volume`, `content`, `signedContent`, `signedArea`,
  `signedVolume`, `cross`, `halfwayVector`, `halfwayVectorNormalized`,
  `versorFromVectors`, `rotorFromVectors`, `IsRVector` with `IsScalar`, `IsBivector` and
  `IsTrivector`, `leftContraction`, `rightContraction`, `outerList`, `reciprocalVector`,
  `frameMap`, `invReciprocal` and `expBlade`. Each states the formula of Hestenes and
  Sobczyk, or of the Python docstring where the book has none, for every multivector.
- **Each is tied to its coordinate forms** by `toG1_`, `toG2_` and `toG3_` theorems, in
  a new file, `proofs/GacalcProofs/GnOperationTies.lean`. Most are one-step chains; the
  tree went from 68 chains to 96.
- **Four ties lost hypotheses they did not need:** `toG2_project`, `toG3_project`,
  `toG2_reflect` and `toG3_reflect` hold for every multivector.
- **The contractions of `G3` no longer take the grades of their operands as numbers.**
  `G2` and `G3` each define `leftContraction` and `rightContraction` as Taylor's sum
  over the grades, written out; `leftContraction_of_grades` and
  `rightContraction_of_grades` give the one term that is left for a grade-`k` and a
  grade-`m` operand.
- **Three definitions that said the same thing twice were merged:** `normalizeVec` into
  `normalize`, `project_onto` into `project`, `reflectPlane` into `reflect`.
- **Seven names became the Python names,** in the casing of the Lean files:
  `cos_between` is `cosine`, `sin_between` is `absSin`, `Gn.gradePart` is `rVectorPart`,
  `normSq` is `magnitudeSquared`, `bisector` is `halfwayVector`, `proj` is `project`,
  `reflectVec` is `reflect`. The theorems named for each, the `twin:` tags, the book
  pages and the documents followed.

## What is left, by decision or for a later task

- **No `Gn` definition:** the orthogonal frame (`make_orthogonal_frame` and its two
  Hestenes forms), and the peel inverse of a frame's map, which is built on it. The
  coordinate forms (`peelLast`, `peelMid`, `peelFirst`, `invPeel`) stay as they are.
- **No Lean form at all:** `is_r_vector` (homogeneous of some one grade) and the scalar
  case of `exp`.
- **The exponential's coordinate forms take an angle or three coordinates,** not a
  multivector, so `toG2_expBlade` and `toG3_expBlade` are stated for `θ*e₁₂` and for a
  bivector.
- **No theorem says `content [a, b] = area a b`:** `content` folds `wedgeVec` over a
  list and `area` is an outer product.
- **The theorems about the contractions are stated in `G3` only.**
- **`project_plane`** (the projection onto the plane of two vectors, built from the
  normal) is a second construction of what `project` onto a bivector gives; whether it
  stays is for `tasks/lean-audit-g1-g2-g3-against-gn.md`.

## Decisions

1. **`G1.lean` is tied to `Gn` for every definition it has.** The question was asked on
   a false premise, that no `toG1` existed; it did, with 21 theorems, so the answer left
   one theorem to add, `toG1_wedge` (William Emerison Six <billsix@gmail.com>,
   2027-01-01, taking the recommendation).
2. **`G4` and `G5` are out of scope:** `Gn` covers them, and a coordinate file for each
   would be generated work with no reader (same stamp).
3. **An operation the book defines only on vectors gets the general formula where
   Hestenes has one; otherwise the definition stays,** and its doc comment says it is
   meaningful for vectors (same stamp).
4. **Where the Lean name differed from the Python name for the same operation, the Lean
   definition was renamed to the Python name,** one commit per name (same stamp).
5. **A theorem may be about vectors only; a definition that takes every multivector of
   `G2` or `G3` states the formula that is right for every multivector** (the
   maintainer's rule, 2027-01-01).

## Milestones

The check of each was `make shell-exec CMD="bash proofs/check.sh"` (`[lean] OK`, exit 0)
and `python tools/check_one_step_proofs.py` (no fault), with the map's rows updated in
the same commit.

01. **The inventory:** the map exists and says which operations lack a `Gn` definition,
    a tie, or the Python name. Commit: `9cc2e34a`.
02. **The ties that were narrower than their two ends** hold for every multivector, and
    `toG1_wedge` exists. Commit: `ed332326`.
03. **The parts of a multivector:** `Gn.scalarPart`, `Gn.evenPart`, `Gn.oddPart` and
    `Gn.normalize`, with their ties; `normalizeVec` became `normalize`. Commit:
    `251a9b2b`.
04. **The sine and the measures,** and `cross` in `Gn 3`, with their ties. Commit:
    `660bc325`.
05. **The halfway vector, the versor and the rotor from two vectors** in `Gn`, with
    their ties. Commit: `4dc63c7b`.
06. **The grade predicates:** `Gn.IsRVector` and its cases, with their ties. Commit:
    `1c6f1a44`. It was made after its build passed and before the full gate ran; the
    gate was then run on the same tree and passed (`6377c17d`).
07. **The contractions,** split from milestone 6 (`6c57b485`): the predicates were three
    short ties, and each contraction needed a written-out sum and a chain of about sixty
    lines for each of four ties. Commit: `e880d902`.
08. **The frames and the exponential:** the reciprocal frame, the map of a frame and its
    inverse by the reciprocal frame, and the exponential of a blade. Commit: `b96a73c7`.
09. **The names,** one commit each: `cosine` (`9ceaeb51`), `absSin` (`d889128c`),
    `rVectorPart` (`3a8961ef`), `magnitudeSquared` (`d63ec7a1`), `halfwayVector`
    (`8355d737`), `project` (`0f555e31`), `reflect` (`23381c0e`).
10. **One voice:** this document as a done-record, and the map read through.

## What the work taught

- **A law named as Mathlib names one shadows Mathlib's inside the namespace.**
  `G3.mul_zero` broke every `simp [mul_zero]` in the files of namespace `G3`; the law is
  `mul_zero_right`.
- **Prove a statement about grades from the grade parts, not from the product table.**
  `leftContraction_of_grades` timed out as sixteen cases through `mul_table`; with
  `rVectorPart_of_ne` (a grade part has no part of another grade) all but one term of
  the sum drop out and no coordinate is needed.
- **A renaming by text must know what else is spelled that way.** `proj` is the book's
  notation (`proj_a(x)`), "bisector" is a word, and `project_onto` is a Python function
  of the figure helpers; a replacement of the bare text reached all three. The script
  that renames a definition takes the names from the Lean declarations and changes the
  bare name only in Lean code and in code spans.
- **Merging two definitions can make two theorems want one name.** The theorem about a
  vector took the name the theorem about a plane had, twice; the plane theorems are now
  `project_perp_reject_of_isBivector` and `magnitudeSquared_reflect_of_isBivector`.
- **The chain checker counts the groups of facts in a step:** `rw [pow_zero, one_smul]`
  is two steps.

## Scripts

`tasks/adhoc/lean-gn-definition-for-each-python-operation/contraction_ties.py` wrote the
text of the four contraction definitions and their four chains, once, and
`rename_bisector.py` beside it made one rename; both were removed with the archive. The
other two renaming scripts, `rename_lean_name.py` and `rename_lean_definition.py`, made
the rest of milestone 9 and are kept for the audit that follows, under
`tasks/adhoc/lean-audit-g1-g2-g3-against-gn/`.
