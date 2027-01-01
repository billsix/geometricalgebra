# Lean: chains of one-step proofs from `Gn` to coordinates

**What this is:** what is known about writing a Lean proof as a chain of single
substitutions that runs from a symbolic statement in `proofs/GacalcProofs/Gn.lean` to
the coordinate implementation in `G1.lean`, `G2.lean` or `G3.lean`. It holds the rule,
the chains in the tree, the facts every chain shares, the list of results with the state
of each link, and the measurements. Written 2026-12-31 from the investigation
`tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`, at commit
`e226e125`.

**Status of the rule:** adopted (William Emerison Six <billsix@gmail.com>, 2026-12-31),
with the choices listed in the archived task's "Decisions". A chain theorem is marked
`-- chain` on the line above it.

Companion documents: `tasks/reference/lean-ga-proof-architecture.md` (the corpus, and
the section "How each definition is written, against `Gn`", which this one builds on),
`tasks/reference/lean-python-notebook-workflow.md` (the `twin:` tags),
`tasks/reference/equality-chain-layout.md` (how `show_equal` lays a chain out in a
notebook).

## Where the proofs stand

- 1118 theorems in the 44 files of `proofs/GacalcProofs/`, 68 of them chains
  (2026-12-31; `python tools/check_one_step_proofs.py` counts the chains). Before the
  chains, 6 proofs used `calc`; `G2.e_12_sq`, four lines with a comment above each, was
  the model for them.
- Beside the chain `outer_vec_coords`, the short proofs of the same path stay:
  `Gn.outer_vec` (a case split: on two vectors the outer product is
  `rVectorPart 2 (a * b)`) and `Gn.toG2_wedge` (`toG2_outer` under the name `wedge`,
  which in `Gn` is a spelling of `outer`). Neither shows an intermediate expression; the
  chains cite the second.

## The rule

A **chain theorem** is one whose proof is a single `calc` block, optionally preceded by
`have name : statement := term` lines that give a short name to an instance of a cited
fact. Each `calc` step is an equality, and its justification is one of:

1. `rfl`: the two sides are the same by definition (a definition unfolded, `toG2_smul`).
2. A term: one named theorem applied to arguments, with no `by`.
3. `by rw [L]` or `by simp only [L]`, where every name in `L` belongs to **one named
   group of facts**. A group is one idea a student would say in a sentence. The groups
   met so far:
   - write a sum out (`sum_range_three`);
   - a vector's other grade parts are 0 (`rVectorPart_of_isVector_of_ne`);
   - arithmetic with 0 and 1 (`zero_mul`, `mul_zero`, `mul_one`, `one_smul`,
     `neg_one_smul`, `smul_zero`, `neg_zero`, `rVectorPart_zero`, `add_zero`,
     `zero_add`);
   - a vector is its own grade-1 part (`rVectorPart_one_of_isVector`);
   - a vector in coordinates (`vector_eq_coords`);
   - the product distributes (`add_mul`, `mul_add`);
   - numbers move to the front (`smul_mul_smul_comm`);
   - the products of the basis vectors (`e1_mul_e1`, `e1_mul_e2`, `e2_mul_e1`,
     `e2_mul_e2`);
   - the products of the grade parts (`mul_grades_0_1`, …);
   - a grade part as a list of coefficients (`rVectorPart_0`, …, `rVectorPart_above`);
   - the coefficient of `1` in a basis blade (`one_apply_empty`, `e_apply_empty`);
   - the sign the reverse gives a grade (`reverse_sign_0`, …);
   - the grade part is linear (`rVectorPart_add`, `rVectorPart_smul`,
     `rVectorPart_neg`);
   - the grade of a basis blade (`rVectorPart_e_of_card`, `rVectorPart_e_of_card_ne`);
   - two vectors: which number, multivector or part an operation gives (`inner_vec`,
     `outer_vec`, `project_vec`, `reject_vec`);
   - a sum as a list (`sum_cons`, `sum_nil`, with `add_assoc`, `add_zero`, `zero_add`,
     `neg_zero`): writing a sum as a list, or adding a list up. How the terms are
     grouped does not matter, and adding 0 changes nothing;
   - the basis blades times the pseudoscalar (`e1_mul_e12`, …);
   - change of representation (`toG2_add`, `toG2_smul`, `toG2_mul`, `toG2_rVectorPart`,
     `toG2_e12`).
4. `by ring` or `by module`, only on the step that collects real-number or vector-space
   arithmetic at the bottom of a chain. `ring` proves an equation from the laws of a
   commutative ring alone, so it stands for the named steps a student would write: `+`
   and `*` are commutative and associative, `*` distributes over `+`, 0 and 1, negation.
   `module` stands for the vector-space laws in the same way. **The comment above such a
   step says so**, with the words `commutative`, `associative` and `distributive` for
   `ring`, and `vector-space laws` for `module`; the check tool reads for those words.
   For example:
   `-- real arithmetic (ring: + and * are commutative and associative, * is distributive over +)`.

Every step carries a comment on the line above it that says the idea in words. A step
that needs more than one group is split in two. A step that is hard (a sum over all
blades, the sign rule) is its own named theorem with its own chain, and the outer chain
cites it as a term. A **leaf** is a fact a student would accept as "multiply it out",
stated on its own with a name; a leaf may be proved any way that works (`ext <;> ring`,
`decide`, `simp`), and a chain may cite it. **A `_table` theorem is not a leaf.** It
proves that a definition written as the general formula with the grades filled in
(`wedge`, `inner`, `reverse`) equals its coordinate form, which is the proof the
maintainer asked for, so it is written as a chain down to the fields. At the bottom of
such a chain the two sides are structures; comparing them field by field is one allowed
last step, `G2.ext` (or `G1.ext`, `G3.ext`) applied as a term to the field equalities,
each of which is `rfl` or a `ring` step with its comment.

Banned in a chain theorem: `simp` without `only`, `ext`, `norm_num`, `decide`, `omega`,
`linarith`, `field_simp`, `<;>`, and any tactic outside the `calc`.

**The check.** `python tools/check_one_step_proofs.py` reads every marked theorem and
prints a row for each step that breaks the rule; the groups above are its table
`GROUPS`. It is a report and not a gate, but `tests/test_check_one_step_proofs.py`
asserts that the chains in the tree have no row, so `make test` fails on a new chain
that breaks the rule. Two facts from no common group in one `rw` or `simp only` are a
row; a single fact is always one group, so a chain may cite any one theorem. A fact that
belongs with others is added to its group there and here.

Each step is an equality, so the chain read from the bottom up is the proof that the
coordinate formula implements the definition. No second proof is needed for that
direction.

## The chains in the tree

Every one is marked `-- chain`; `git grep -A3 -- '-- chain' proofs` lists them.

**On the `Gn` side,** in `GnG2G3.lean`, namespaces `Gn.Dim1`, `Gn.Dim2` and `Gn.Dim3`:

| Theorem | From | To |
| -- | -- | -- |
| `mul_coords` | the product of two vectors written in the basis | a number and a multiple of each `eᵢ*eⱼ` |
| `rVectorPart_two_mul_coords` | the grade-2 part of that product | the multiples of `eᵢ*eⱼ` |
| `outer_vec_coords` | `outer a b`, H&S eq. 1.22 | the same multiples of `eᵢ*eⱼ` |
| `scalarProduct_coords` | `scalarProduct a b`, H&S eq. 1.44 | `a₁*b₁ + a₂*b₂` |
| `inner_vec_coords` | `inner a b` | that number times `1` |

All four that follow `mul_coords` cite it, so the student multiplies two vectors out
once and reads the scalar product and the wedge off the result. 𝒢₁ has no wedge of two
vectors, so `Dim1` has the first, fourth and fifth only.

**Across to `G2.lean` and its siblings:** `toG2_outer_coords`, `toG2_mul_of_vectors`
(`a*b = a·b + a∧b`), `toG2_reverse`, `toG2_outer`, `toG2_inner`, and the same names for
`G3`; `G1` has the last three.

**Inside each algebra's file:** `eq_sum_rVectorPart`, `mul_eq_sum_rVectorPart_mul`, and
the coordinate tables `wedge_table`, `inner_table` and `reverse_table`. The first two
tables rest on leaves named `mul_grades_r_s`, the product of the grade-`r` part of `a`
and the grade-`s` part of `b` multiplied out, one for each pair of grades: 4, 9 and 16
of them. The chain is then the definition, the products, the one grade kept of each, the
sum coefficient by coefficient (each coefficient the sum of a list of numbers, except in
a sum of two or three terms), adding up each list, and the table's order. The same six
steps serve all three algebras.

**The operations built on the products,** in `GnOperations.lean`: for vectors in any
dimension, without coordinates (`inverse_vec`, `mul_inverse_vec`, `project_vec`,
`project_add_reject`, `reflect_vec`, `sandwich_vec`); across to `G2` and `G3`; and to
coordinates at `n = 2` and `n = 3` (`project_coords`, `reject_coords`, `reflect_coords`,
`dual_coords`, and `dual_outer_coords`, which ends in the cross product).

**`mul_table` is a leaf,** the one exception among the tables: `mul` is already a sum
over basis blades, and writing its fields out before collecting them would take 64 terms
in each of the eight fields of `G3`.

### The first chain, built as an experiment

The wedge of two vectors of the plane was built in a scratch file on 2026-12-31, before
the shared links were in the tree, to find out what Lean requires. It held the
distributing steps in `rVectorPart_two_mul_coords` and ended in `toG2_outer_vec`, whose
last step was an `ext <;> simp`; the chains above need no such step. The next section
and "Measurements" are about that file.

### The sketch against what Lean required

The task's sketch had 7 lines and one more link. The compiled chain has 13 `calc` steps
and 4 for the link.

| Sketch line | Lean steps | What Lean forced, or let pass |
| -- | -- | -- |
| the definition of the outer product | 1, `rfl` | passes as written; `range (2 + 1)` and `range 3` are the same by definition |
| vectors: the other grades are 0 | 3 | forced apart: write the sum out (9 terms); replace four grade parts by 0; arithmetic with 0 (five names) |
| a vector is its own grade-1 part | 1 | passes; Lean also accepts `rVectorPart (1 + 1)` for `rVectorPart 2` here without a step, because `rw` closes the goal by `rfl` |
| `n = 2`: a vector in coordinates | 1 | passes, with a lemma that did not exist (`vector_eq_coords`) |
| the product distributes | 2 | forced apart: distribute (`add_mul`, `mul_add`), then move the numbers to the front (`smul_mul_smul_comm`) |
| `eᵢ*eᵢ = 1`, `e₂*e₁ = −e₁*e₂` | 1 | passes, with four lemmas that did not exist |
| keep grade 2 | 3 | forced apart: the grade part is linear (three names); the grade of `1` and of `e₁*e₂`; collect (`module`) |
| `toG2` | 4 | the first three are rewriting; the fourth is the leaf above |

Three things Lean does silently, which a reviewer of a chain should know about:

- `rw` finishes with `rfl`, so a step may also use a definitional fact that is not named
  (`1 + 1 = 2`, `toG2 (k • A) = G2.smul k (toG2 A)`).
- `rw [name]` rewrites every instance of the first match and no other, so one name
  repeated four times in a list is four uses of one fact, not four facts.
- `simp only [L]` applies its lemmas any number of times, in any order, anywhere in the
  expression. It is the right tool for "the grade part is linear" and it hides how many
  times the fact was used.

## The shared links

The facts a chain cites, each usable as one step. Those that speak only of `Gn` are in
`Gn.lean`; those for one `n` are in `GnG2G3.lean`; the ones about `G1`, `G2` and `G3`
are in each algebra's own file.

| Group | Fact | Where |
| -- | -- | -- |
| a multivector is the sum of its grade parts (H&S eq. 1.9) | `Gn.eq_sum_rVectorPart`; `eq_sum_rVectorPart` | `Gn.lean`; `G1`/`G2`/`G3.lean`, below `rVectorPart` |
| the product, expanded by grades | `Gn.mul_eq_sum_rVectorPart_mul`; `mul_eq_sum_rVectorPart_mul` | `Gn.lean`; `G1`/`G2`/`G3.lean`, below `mul_add` and `add_mul` |
| write a sum out | `Gn.sum_range_two`, `sum_range_three`, `sum_range_four` | `GnG2G3.lean` |
| specialize `n` over blades | `Gn.sum_blade1`, `sum_blade2`, `sum_blade3`, `univ_blade1`, `univ_blade2`, `univ_blade3` | `GnG2G3.lean` |
| a vector's grade parts | `Gn.rVectorPart_one_of_isVector`, `rVectorPart_of_isVector_of_ne` | `Gn.lean`; `rVectorPart_vec` holds both in one `if` and is a `simp` lemma, not a step |
| a vector in coordinates | `Gn.Dim1.vector_eq_coords`, and the same in `Dim2` and `Dim3` | `GnG2G3.lean` |
| the basis products | `Gn.Dim2.e1_mul_e1`, `e1_mul_e2`, …; `Gn.Dim3.e1_mul_e1`, …; `Gn.e_empty : e ∅ = 1` | `GnG2G3.lean`; `Gn.e_mul_e` is the general rule and needs two `decide` facts and a cast |
| linearity of the product | `add_mul`, `mul_add`, `smul_mul_smul_comm` | Mathlib, through `Gn`'s `Ring` and `Algebra` instances |
| linearity of the grade part | `Gn.rVectorPart_add`, `rVectorPart_smul`, `rVectorPart_neg` | `Gn.lean` |
| the grade of a blade | `Gn.rVectorPart_e_of_card`, `rVectorPart_e_of_card_ne` | `Gn.lean` |
| linearity of the reverse | `Gn.reverse_add`, `reverse_sub`, `reverse_smul`, `reverse_one` | `Gn.lean` |
| the reverse by grades (H&S eq. 1.19) | `Gn.reverse_eq_sum_rVectorPart` | `Gn.lean` |
| change of representation | `Gn.toG2_add`/`_sub`/`_neg`/`_smul` (`rfl`), `toG2_mul`, `toG2_one`, `toG2_reverse`, `toG2_magnitudeSquared`, `toG2_magnitude`, `toG2_scalarProduct`, `toG2_rVectorPart`, `toG2_outer`, `toG2_inner`, `toG2_dot`, `toG2_e1`, `toG2_e2`, `toG2_e12`, `toG2_vec`, `isVector_toG2`, `isVector_ofG2`, and the `toG1_` and `toG3_` sets | `GnG2G3.lean` |

**`Gn.Dim1`, `Gn.Dim2` and `Gn.Dim3`** are namespaces for the facts whose names would
collide: the basis products and `vector_eq_coords` have the same name in each. Opening
one also turns on its notation for the basis blades (`e₁` in `Dim1`; `e₁`, `e₂`, `e₁₂`
in `Dim2`; `e₁` to `e₁₂₃` in `Dim3`), so a chain reads as the page does. Open one at a
time.

`toG2_mul` and `toG3_mul` are usable as one step and are themselves close to chains
already: each coefficient is `rw [mul_apply, sum_blade2]`, a `simp only` with the four
symmetric differences, a `simp only` with the four signs, then `push_cast; ring`.

## Which results can have a chain, in teaching order

"Links" names what connects the `Gn` statement to the coordinate one.

| Result | `Gn` statement | Coordinate statement | Links | State |
| -- | -- | -- | -- | -- |
| the geometric product | `mul_apply` (the definition) | `G1.mul`, `G2.mul`, `G3.mul` (sums over pairs of blades; `mul_table`) | `toG1_mul`, `toG2_mul`, `toG3_mul` | the links exist as table proofs; on two vectors, the chain `mul_coords` |
| the grade part | `rVectorPart` | `rVectorPart` | `toG2_rVectorPart` and its twins | link exists |
| the outer product, any grades | `outer` | `wedge`, `wedge_table` | `toG2_outer` and its twins | chains, `n = 1, 2, 3` |
| the wedge of two vectors | `outer_vec`, `wedge` | `G2.wedge` on vectors | `outer_vec_coords`, `toG2_outer_coords` | chains, `n = 2, 3` |
| the scalar product of two vectors | `scalarProduct`, `scalarProduct_vec` (`∑ i, x i * y i`) | `G2.scalarProduct_vec`, `G3.scalarProduct_vec` | `scalarProduct_coords`, `toG2_scalarProduct` | chains, `n = 1, 2, 3` |
| the inner product, any grades | `inner`; `inner_vec` | `inner`, `inner_table` | `toG2_inner`, `inner_vec_coords` | chains, `n = 1, 2, 3` |
| `a*b = a·b + a∧b` | `Gn.mul_eq_dot_add_wedge` | `G2.mul_eq_dot_add_wedge`, `G3.mul_eq_dot_add_wedge` | `toG2_mul_of_vectors`, `toG3_mul_of_vectors` | chains across, `n = 2, 3`; the `G2` and `G3` theorems keep their own coordinate proofs |
| the reverse | `reverse`, `reverse_eq_sum_rVectorPart`, `reverse_mul` | `reverse`, `reverse_table`, `reverse_mul` | `toG2_reverse` and its twins | chains, `n = 1, 2, 3` |
| `\|A\|²`, the magnitude | `magnitudeSquared`, `magnitudeSquared_eq_sum` | `G2.magnitudeSquared`, `magnitudeSquared_eq_sum_sq` | `toG2_magnitudeSquared`, `toG2_magnitude` | links exist, and `toG2_magnitudeSquared` is already four rewrites |
| `I²` | `Gn.I_sq` | `G1.I_sq`, `G2.I_sq`, `G3.I_sq` | `toG2 I = G2.I` missing | one link missing |
| Lagrange, Cauchy–Schwarz | `Gn.lagrange`, `abs_scalarProduct_le` | `lagrange_2d`, `lagrange_property` | the dot and wedge links | after those |
| the angle's cosine and sine | `scalarProduct_eq_magnitude_mul_cos`, `magnitude_wedge_eq_magnitude_mul_sin` | `cosine`, `absSin` | `cosine_toG2`, `absSin_toG2` and the `toG3` pair | exist, as `rw` then `field_simp` |
| area, volume | `wedgeList`, `magnitude_wedgeList_cons` | `Measures.area`, `volume` | `wedgeVec_eq_outer`, then the outer link | after the outer link |
| the dual | `dual` | `dual` in `G1`, `G2`, `G3` | `toG2_dual` and its twins; `dual_coords`, `dual_outer_coords` | chains to coordinates, `n = 2, 3` |
| the inverse of a vector, of a versor | `inverse`, `inverse_vec`, `mul_inverse_vec` | `Sandwich.inverse`, `G1.inverse` | `toG2_inverse` and its twins | chains, every `n` for a vector; a versor's inverse has no chain |
| projection, rejection | `project`, `reject`, `project_vec`, `project_add_reject` | `proj`, `reject`, `project_onto` | `toG2_project`, `toG2_reject`, `toG3_project_plane`; `project_coords`, `reject_coords` | chains to coordinates for vectors, `n = 2, 3` |
| reflection, the rotation sandwich | `reflect`, `sandwich`, `reflect_vec`, `sandwich_vec` | `reflectVec`, `sandwich` | `toG2_reflect`, `toG2_sandwich`; `reflect_coords` | chains to coordinates for a reflection; the sandwich by a versor has its bridge and no coordinate chain |
| the cross product | `dual (outer a b)` at `n = 3` | `Cross.cross` | `dual_outer_coords` | chain, `n = 3` |

A chain does not have to start in `Gn`: `G2.e_12_sq` starts and ends in `G2`.

## Measurements

One scratch file, built in the project's container on 2026-12-31. `#count_heartbeats`
reports in the unit of `maxHeartbeats`, whose default limit is 200000.

| Proof | Heartbeats |
| -- | -- |
| `rVectorPart_two_mul_coords` (chain, 6 steps) | 4055 |
| `outer_vec_coords` (chain, 7 steps) | 1864 |
| `toG2_outer_vec` (chain, 4 steps) | 2046 |
| the three together | 7965 |
| `Gn.outer_vec` (copied under another name) | 1452 |
| `Gn.toG2_wedge` (copied) | 2127 |
| the two together | 3579 |

The chain costs 2.2 times the heartbeats of the two proofs it would replace, and both
are under 4% of the limit. The whole scratch file (13 shared links, the three chain
theorems and the two copies) built in 4.0 s, of which about 3 s is `import Mathlib`. For
scale, all 43 files of the library build in 67 s on the same machine. Build time is not
a reason to choose either style. The heartbeats of the 13 shared links were not measured
one by one.

The chain is long to read: the three theorems are 82 lines against 21 for the two they
would replace.

The chains since then bear it out: `GnG2G3.lean`, which holds most of them, builds in
8.5 s, against 8.2 s before them.

## Where chains live, and the other two forms

Decided 2026-12-31: links that speak only of `Gn` go in `Gn.lean`; the facts for one `n`
and the chains go in `GnG2G3.lean`; a chain replaces the proof of the existing theorem;
each chain gets a book page and a notebook (drafted for the wedge:
`book/docs/wedge-from-the-definition.rst`;
`tasks/book-pages-for-chains-from-gn-to-coordinates.md`; the first answer, that the
chains stay a Lean matter, was withdrawn the same day, since the chains are how the
book's proofs are drafted: `tasks/reference/lean-for-gacalc.md`, "What these proofs are
for").

- **Placement.** A chain from `Gn` to `G2` needs both, and `GnG2G3.lean` imports both.
  It is the longest file of the library; one file per dimension is the natural split if
  it grows further.
- **One name per statement.** Where a theorem with the chain's statement exists
  (`toG2_wedge`), the chain replaces its proof. `outer_vec_coords` and
  `rVectorPart_two_mul_coords` are new statements, not second names for old ones.
- **The three forms.** A `calc` step, a `show_equal` step and an `&=` line can
  correspond one to one: the worked chain's comments are already the right-hand column
  of the task's sketch. The `twin:` tag is per theorem; a per-step mark would be new.

## Cross-links

- `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`: the
  investigation, its recommendation and the open questions.
- `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`: what `wedge` is
  defined as decides the last link of this chain. With the nine-term definition measured
  there, the bridge for all multivectors (`toG2_outer`) needs no coordinates.
