# Lean: every definition of `G1`, `G2` and `G3` checked against `Gn` and Hestenes

**Done:** 2027-01-01, on the branch `lean-audit-g1-g2-g3-against-gn` (asked for and
given the go-ahead by William Emerison Six <billsix@gmail.com>, 2027-01-01)

**Source:** the maintainer's request of 2027-01-01, made after two definitions, the
projection and the cosine, were found to hold a formula that is right only for vectors.

**Record:** `tasks/review/2027/01/01/lean-g1-g2-g3-against-gn.md` (frozen): one row and
one verdict for each of the 194 definitions there were when the audit began.

## What was done

Each definition of the `G1`, `G2` and `G3` namespaces was read against its `Gn`
definition, the Python operation and the formula in Hestenes and Sobczyk. A verdict of
"the same" rests on a theorem that ties the two for every multivector, never on reading.
At the start 20 definitions had no such theorem; at the end none has, of 195, apart from
those listed with a reason in `tools/lean_gn_tie_exemptions.toml`.

- **`project` was wrong off one case, in all three algebras.** `(A·B)*B⁻¹` drops a
  scalar part and is not 0 for a grade above the blade's. `project` is now Hestenes'
  three cases (H&S 2.9a to 2.9c), and the former formula is the theorem
  `project_of_isVector`. Of 25 cases tried in 𝒢₃ the former definition differed from
  Python in 16 and the present one in none.
- **No tie could have shown that,** because the three definitions agreed with each
  other. A tie checks a coordinate definition against `Gn`; only reading `Gn` against
  the book and Python checks `Gn`.
- **`Gn` gained** `maxGrade`, `projRotation`, `project_plane`, `unitPlane`,
  `planeRotor`, `IsEven`, `IsRotor`, `rotorSandwich`, `orthogonalFrame`,
  `orthogonalVector` and its two Hestenes forms, `peelCoordinates` and `invPeel`, each
  with its ties.
- **`inner_vb` was removed.** It was Hestenes' inner product for one pair of grades;
  `inner_eq_rVectorPart_one` says what `inner` is there.
- **`G2.projRotation` is written with `project`,** as `G3.projRotation` is. Its theorems
  therefore ask for vectors that are not parallel, as the 3D ones do and as Python's
  `projection_rotation` requires.
- **Even and versor are the same thing only up to 𝒢₃.** `1 + e₁₂₃₄` is even and is not a
  product of vectors, so `Gn.IsRotor` also asks that the sandwich take vectors to
  vectors. Every even multivector of 𝒢₂ and 𝒢₃ does, and the ties prove it.

Of the other definitions, 26 are stated by the book or by Python for one kind of
argument and stay that way (decision 1), 102 were the same as `Gn` for every argument
from the start, and 44 are helpers of this project.

What is true now, by operation: `tasks/reference/lean-python-operation-map.md`. The
rules: `tasks/reference/lean-ga-proof-architecture.md`, "How each definition is written,
against `Gn`".

## Milestones

Each was checked with `make shell-exec CMD="bash proofs/check.sh"`, which prints
`[lean] OK`, and `python tools/check_one_step_proofs.py`, which found no fault. The
count is the last line of `python tools/check_lean_gn_ties.py`: definitions read, and
those with no tie and no exemption.

1. **The tie report, the record and the small repairs:** 194 read, 20 with no tie.
   Commit: `dedaca1d`.
2. **The plane's unit bivector, its rotor and `exp(θ*e₁₂)` tied; `inner_vb` removed:**
   193 and 16. Commit: `ff060a56`.
3. **Even and rotor in `Gn`, equivalent to those of `G2` and `G3`:** 193 and 10. Commit:
   `44e4ce85`.
4. **`project` in Hestenes' three cases, with `project_plane` and `projRotation`:** 195
   and 7, and 0 of 25 cases that differ from Python. Commit: `19da869f`.
5. **The orthogonal frame in `Gn`, and the peel inverse tied:** 195 and 0. Commit:
   `9082fa4b`.
6. **The theorems compared with those of `Gn`:** 40 names. Commit: `62b7187c`.
7. **One voice:** this record, and the reference documents read through.

## The theorems

40 theorems of `Gn` share their name with one of `G1`, `G2` or `G3` (12, 35 and 36
pairs). By what the comparison found:

- **The same statement** with the dimension filled in, for 35 names (an operation, a sum
  over the grades, a power of −1 or a `∑ i` written out). `wedge_antisymm` has `a` and
  `b` exchanged and `magnitudeSquared_mul_vec` its two factors, which say the same.
  `wedge_vec` in `G1` says the wedge is 0, which is the grade-2 part there.
- **`Gn` was narrower, and was repaired:** `scalarProduct_comm` asked for two vectors in
  `Gn` and for nothing in `G2` and `G3`. It holds for all multivectors in all three.
- **`G2` and `G3` are narrower than `Gn`:** `cosine_vec` asks for two vectors, and in
  `Gn` only for the first. They need the second because they write the number as
  `(dot a b).s`; it goes when `tasks/lean-restate-vector-theorems-with-dot.md` writes
  `scalarProduct a b`.
- **The same name for two statements:** `project_add_reject` is about a vector blade in
  `Gn` and about a plane in `G3` (for a vector blade `G3` has `reject_vec_eq`);
  `reject_vec` and `reverse_vec` are about vectors in `Gn` and about the coordinates of
  `vec` in `G2` and `G3`. All are true; none was renamed.

The theorems with no theorem of the same name in `Gn` are 38 in `G1`, 294 in `G2` and
422 in `G3`. Most are about objects that `Gn` does not have (the bootstrap in
coordinates, the student's trigonometric forms, the Mathlib bridges) or are coordinate
steps. Names were compared, so a law that `Gn` states under another name is among them.

## Decisions

1. **A definition that Hestenes gives only for vectors (or only for some other kind of
   argument) stays as it is,** with its doc comment saying what it is defined for, and
   is listed in the record. Where the formula in Hestenes is stated for vectors, or for
   any one type, that is what the proof is about (William Emerison Six
   <billsix@gmail.com>, 2027-01-01, taking the recommendation).

2. **A tool lists each coordinate definition with no tie,** with its exemptions beside
   it, as a report and not a failure of `make lean` (William Emerison Six
   <billsix@gmail.com>, 2027-01-01, taking the recommendation).

3. **`project` states Hestenes' three cases** in `Gn`, `G2` and `G3`, as Python has them
   (William Emerison Six <billsix@gmail.com>, 2027-01-01). **The alternative, which the
   maintainer may want to consider later:** the one line `(A⌋B)*B⁻¹`, with the left
   contraction. It needs no cases, because the contraction keeps the grade-0 term and
   drops the grades above the blade's. It is the theorem
   `Gn.project_eq_leftContraction_mul_inverse`, for a `B` of one grade with an inverse.
   The contraction is Taylor's, not Hestenes', which is why it is not the definition.

4. **`Gn` has the orthogonal frame,** so that the peel inverse could be tied (William
   Emerison Six <billsix@gmail.com>, 2027-01-01).

5. **The number of a product of two vectors in `Gn` is written `scalarProduct a b`,**
   never `scalarPart (dot a b)` (William Emerison Six <billsix@gmail.com>, 2027-01-01).
   It is decision 4 of `tasks/lean-restate-vector-theorems-with-dot.md`.

## Not proved

- That rejecting one vector at a time equals rejecting the span at once, and that
  Hestenes' forms give the same vectors, in every dimension. Both are proved for frames
  of `G2` and `G3` (`G3.reject_reject_eq_reject_wedge`, `hestenes_second`,
  `hestenes_third` and the two with the inverse).

The scripts (the audit table, the comparison with Python, the theorem names and the two
renaming scripts) were `tasks/adhoc/lean-audit-g1-g2-g3-against-gn/`, removed when this
document was archived; they are in the git history.
