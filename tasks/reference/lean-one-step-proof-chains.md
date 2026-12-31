# Lean: chains of one-step proofs from `Gn` to coordinates

**What this is:** what is known about writing a Lean proof as a chain of single
substitutions that runs from a symbolic statement in `proofs/GacalcProofs/Gn.lean` to
the coordinate implementation in `G1.lean`, `G2.lean` or `G3.lean`. It holds a proposed
rule, one chain that compiled, the facts every chain shares, the list of results with
the state of each link, and the measurements. Written 2026-12-31 from the investigation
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

- 888 theorems in `proofs/GacalcProofs/`. 330 `ext <;>` proofs. 6 proofs use `calc`, one
  per file in `G2.lean` (`e_12_sq`), `G3.lean`, `Gn.lean` (`normSq_mul_vec`),
  `GnWedgeList.lean`, `ProjectionRotation3D.lean` and `ReciprocalFrame2D.lean`.
  `G2.e_12_sq` is the model already in the tree: four lines, each with a comment that
  says what the step does.
- The path from `Gn.outer` to `G2.wedge` for two vectors is two theorems today:
  `Gn.outer_vec` (a case split and seven `simp` calls) and `Gn.toG2_wedge` (one
  `ext <;> simp` with thirteen facts). Neither shows an intermediate expression.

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
   - a vector's other grade parts are 0 (`gradePart_of_isVector_of_ne`);
   - arithmetic with 0 (`zero_mul`, `mul_zero`, `gradePart_zero`, `add_zero`,
     `zero_add`);
   - a vector is its own grade-1 part (`gradePart_one_of_isVector`);
   - a vector in coordinates (`vector_eq_coords`);
   - the product distributes (`add_mul`, `mul_add`);
   - numbers move to the front (`smul_mul_smul_comm`);
   - the products of the basis vectors (`e1_mul_e1`, `e1_mul_e2`, `e2_mul_e1`,
     `e2_mul_e2`);
   - the grade part is linear (`gradePart_add`, `gradePart_smul`, `gradePart_neg`);
   - the grade of a basis blade (`gradePart_e_of_card`, `gradePart_e_of_card_ne`);
   - change of representation (`toG2_add`, `toG2_smul`, `toG2_mul`, `toG2_gradePart`,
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
(`mul`, `wedge`, `inner`, `reverse`) equals its coordinate form, which is the proof the
maintainer asked for, so it is written as a chain down to the fields. At the bottom of
such a chain the two sides are structures; comparing them field by field is one allowed
last step, `G2.ext` (or `G1.ext`, `G3.ext`) applied as a term to the field equalities,
each of which is `rfl` or a `ring` step with its comment.

Banned in a chain theorem: `simp` without `only`, `ext`, `norm_num`, `decide`, `omega`,
`linarith`, `field_simp`, `<;>`, and any tactic outside the `calc`.

Each step is an equality, so the chain read from the bottom up is the proof that the
coordinate formula implements the definition. No second proof is needed for that
direction.

## The worked chain, as it compiled

The wedge of two vectors of the plane, from H&S eq. 1.22 to `G2.wedge`'s `c12` entry.
Built 2026-12-31 in a scratch file that imported `GacalcProofs.GnG2G3`; the file is not
in the tree. `e₁`, `e₂`, `e₁₂` are local notation for `e {0}`, `e {1}`, `e {0, 1}` in
`Gn 2`.

```lean
/-- Sub-chain: the grade-2 part of the product of two coordinate vectors. -/
theorem gradePart_two_mul_coords (x₁ x₂ y₁ y₂ : ℝ) :
    gradePart 2 ((x₁ • e₁ + x₂ • e₂) * (y₁ • e₁ + y₂ • e₂)) = (x₁ * y₂ - x₂ * y₁) • e₁₂ := by
  calc gradePart 2 ((x₁ • e₁ + x₂ • e₂) * (y₁ • e₁ + y₂ • e₂))
    -- the product distributes over the sums
      = gradePart 2 (x₁ • e₁ * (y₁ • e₁) + x₁ • e₁ * (y₂ • e₂)
          + (x₂ • e₂ * (y₁ • e₁) + x₂ • e₂ * (y₂ • e₂))) := by
        rw [add_mul, mul_add, mul_add]
    -- numbers move to the front
    _ = gradePart 2 ((x₁ * y₁) • (e₁ * e₁) + (x₁ * y₂) • (e₁ * e₂)
          + ((x₂ * y₁) • (e₂ * e₁) + (x₂ * y₂) • (e₂ * e₂))) := by
        rw [smul_mul_smul_comm, smul_mul_smul_comm, smul_mul_smul_comm, smul_mul_smul_comm]
    -- the products of the basis vectors
    _ = gradePart 2 ((x₁ * y₁) • 1 + (x₁ * y₂) • e₁₂
          + ((x₂ * y₁) • -e₁₂ + (x₂ * y₂) • 1)) := by
        rw [e1_mul_e1, e1_mul_e2, e2_mul_e1, e2_mul_e2]
    -- the grade part of a sum, term by term
    _ = (x₁ * y₁) • gradePart 2 1 + (x₁ * y₂) • gradePart 2 e₁₂
          + ((x₂ * y₁) • -gradePart 2 e₁₂ + (x₂ * y₂) • gradePart 2 1) := by
        simp only [gradePart_add, gradePart_smul, gradePart_neg]
    -- keep grade 2: `1` has grade 0, `e₁*e₂` has grade 2
    _ = (x₁ * y₁) • 0 + (x₁ * y₂) • e₁₂ + ((x₂ * y₁) • -e₁₂ + (x₂ * y₂) • 0) := by
        rw [← e_empty, gradePart_e_of_card_ne (by decide), gradePart_e_of_card (by decide)]
    -- collect
    _ = (x₁ * y₂ - x₂ * y₁) • e₁₂ := by module

/-- The wedge of two vectors of the plane, from Hestenes' definition to coordinates. -/
theorem outer_vec_coords {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    outer a b
      = (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) • e₁₂ := by
  have ha0 : gradePart 0 a = 0 := gradePart_of_isVector_of_ne ha (by decide)
  have ha2 : gradePart 2 a = 0 := gradePart_of_isVector_of_ne ha (by decide)
  have hb0 : gradePart 0 b = 0 := gradePart_of_isVector_of_ne hb (by decide)
  have hb2 : gradePart 2 b = 0 := gradePart_of_isVector_of_ne hb (by decide)
  calc outer a b
    -- the definition of the outer product, H&S eq. 1.22, at n = 2
      = ∑ r ∈ range 3, ∑ s ∈ range 3, gradePart (r + s) (gradePart r a * gradePart s b) := rfl
    -- the sum written out
    _ = gradePart (0 + 0) (gradePart 0 a * gradePart 0 b)
          + gradePart (0 + 1) (gradePart 0 a * gradePart 1 b)
          + gradePart (0 + 2) (gradePart 0 a * gradePart 2 b)
        + (gradePart (1 + 0) (gradePart 1 a * gradePart 0 b)
          + gradePart (1 + 1) (gradePart 1 a * gradePart 1 b)
          + gradePart (1 + 2) (gradePart 1 a * gradePart 2 b))
        + (gradePart (2 + 0) (gradePart 2 a * gradePart 0 b)
          + gradePart (2 + 1) (gradePart 2 a * gradePart 1 b)
          + gradePart (2 + 2) (gradePart 2 a * gradePart 2 b)) := by
        rw [sum_range_three, sum_range_three, sum_range_three, sum_range_three]
    -- a and b are vectors: their grade-0 and grade-2 parts are 0
    _ = gradePart (0 + 0) (0 * 0)
          + gradePart (0 + 1) (0 * gradePart 1 b)
          + gradePart (0 + 2) (0 * 0)
        + (gradePart (1 + 0) (gradePart 1 a * 0)
          + gradePart (1 + 1) (gradePart 1 a * gradePart 1 b)
          + gradePart (1 + 2) (gradePart 1 a * 0))
        + (gradePart (2 + 0) (0 * 0)
          + gradePart (2 + 1) (0 * gradePart 1 b)
          + gradePart (2 + 2) (0 * 0)) := by
        rw [ha0, ha2, hb0, hb2]
    -- a product with 0 is 0, its grade part is 0, and adding 0 changes nothing
    _ = gradePart (1 + 1) (gradePart 1 a * gradePart 1 b) := by
        simp only [zero_mul, mul_zero, gradePart_zero, add_zero, zero_add]
    -- a vector is its own grade-1 part
    _ = gradePart 2 (a * b) := by
        rw [gradePart_one_of_isVector ha, gradePart_one_of_isVector hb]
    -- n = 2: a vector in coordinates
    _ = gradePart 2 ((a ({0} : Blade 2) • e₁ + a ({1} : Blade 2) • e₂)
          * (b ({0} : Blade 2) • e₁ + b ({1} : Blade 2) • e₂)) := by
        rw [← vector_eq_coords ha, ← vector_eq_coords hb]
    -- the sub-chain above
    _ = (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2)) • e₁₂ :=
        gradePart_two_mul_coords _ _ _ _

/-- The last link: across `toG2`, onto the coefficient struct of `G2.lean`. -/
theorem toG2_outer_vec {a b : Gn 2} (ha : IsVector a) (hb : IsVector b) :
    toG2 (outer a b) = G2.wedge (toG2 a) (toG2 b) := by
  calc toG2 (outer a b)
      = toG2 ((a ({0} : Blade 2) * b ({1} : Blade 2)
          - a ({1} : Blade 2) * b ({0} : Blade 2)) • e₁₂) := by rw [outer_vec_coords ha hb]
    _ = G2.smul (a ({0} : Blade 2) * b ({1} : Blade 2) - a ({1} : Blade 2) * b ({0} : Blade 2))
          (toG2 e₁₂) := rfl
    _ = G2.smul ((toG2 a).c1 * (toG2 b).c2 - (toG2 a).c2 * (toG2 b).c1) G2.e_12 := by
        rw [toG2_e12]; rfl
    _ = G2.wedge (toG2 a) (toG2 b) := by
        ext <;> simp [G2.wedge, G2.smul, G2.e_12, toG2, ha (∅ : Blade 2) (by decide),
          ha ({0, 1} : Blade 2) (by decide), hb (∅ : Blade 2) (by decide),
          hb ({0, 1} : Blade 2) (by decide)]
```

The last step of `toG2_outer_vec` breaks the rule on purpose (`ext <;> simp`): it is
where the chain meets `G2.wedge`'s coefficient table, and under today's definition
nothing shorter connects the two. It is the leaf "the wedge of two `G2` vectors has
`c12 = a₁*b₂ − a₂*b₁` and nothing else", which `G2.lean` does not state (`G3.lean` has
`wedge_vec_eq_biv`; `G2.lean` has no twin of it).

### The sketch against what Lean required

The task's sketch had 7 lines and one more link. The compiled chain has 13 `calc` steps
and 4 for the link.

| Sketch line | Lean steps | What Lean forced, or let pass |
| -- | -- | -- |
| the definition of the outer product | 1, `rfl` | passes as written; `range (2 + 1)` and `range 3` are the same by definition |
| vectors: the other grades are 0 | 3 | forced apart: write the sum out (9 terms); replace four grade parts by 0; arithmetic with 0 (five names) |
| a vector is its own grade-1 part | 1 | passes; Lean also accepts `gradePart (1 + 1)` for `gradePart 2` here without a step, because `rw` closes the goal by `rfl` |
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
| a multivector is the sum of its grade parts (H&S eq. 1.9) | `Gn.eq_sum_gradePart`; `eq_sum_rVectorPart` | `Gn.lean`; `G1`/`G2`/`G3.lean`, below `rVectorPart` |
| the product, expanded by grades | `Gn.mul_eq_sum_gradePart_mul`; `mul_eq_sum_rVectorPart_mul` | `Gn.lean`; `G1`/`G2`/`G3.lean`, below `mul_add` and `add_mul` |
| write a sum out | `Gn.sum_range_two`, `sum_range_three`, `sum_range_four` | `GnG2G3.lean` |
| specialize `n` over blades | `Gn.sum_blade2`, `sum_blade3`, `univ_blade2`, `univ_blade3` | `GnG2G3.lean` |
| a vector's grade parts | `Gn.gradePart_one_of_isVector`, `gradePart_of_isVector_of_ne` | `Gn.lean`; `gradePart_vec` holds both in one `if` and is a `simp` lemma, not a step |
| a vector in coordinates | `Gn.Dim2.vector_eq_coords`, `Gn.Dim3.vector_eq_coords` | `GnG2G3.lean` |
| the basis products | `Gn.Dim2.e1_mul_e1`, `e1_mul_e2`, …; `Gn.Dim3.e1_mul_e1`, …; `Gn.e_empty : e ∅ = 1` | `GnG2G3.lean`; `Gn.e_mul_e` is the general rule and needs two `decide` facts and a cast |
| linearity of the product | `add_mul`, `mul_add`, `smul_mul_smul_comm` | Mathlib, through `Gn`'s `Ring` and `Algebra` instances |
| linearity of the grade part | `Gn.gradePart_add`, `gradePart_smul`, `gradePart_neg` | `Gn.lean` |
| the grade of a blade | `Gn.gradePart_e_of_card`, `gradePart_e_of_card_ne` | `Gn.lean` |
| linearity of the reverse | `Gn.reverse_add`, `reverse_sub`, `reverse_smul`, `reverse_one` | `Gn.lean` |
| the reverse by grades (H&S eq. 1.19) | `Gn.reverse_eq_sum_gradePart` | `Gn.lean` |
| change of representation | `Gn.toG2_add`/`_sub`/`_neg`/`_smul` (`rfl`), `toG2_mul`, `toG2_one`, `toG2_reverse`, `toG2_normSq`, `toG2_magnitude`, `toG2_scalarProduct`, `toG2_e1`, `toG2_e2`, `toG2_e12`, `toG2_vec`, and the `toG3_` set | `GnG2G3.lean` |
| change of representation, missing | `toG2_gradePart`, `toG2_outer`, `toG2_inner`, the converse of `isVector_toG2`, their `toG3_` twins, all of `G1` | `tasks/lean-bridges-from-gn-for-all-grades-and-g1.md` |

**`Gn.Dim2` and `Gn.Dim3`** are namespaces for the facts whose names would collide: the
basis products and `vector_eq_coords` have the same name in each. Opening one also turns
on its notation for the basis blades (`e₁`, `e₂`, `e₁₂` in `Dim2`; `e₁` to `e₁₂₃` in
`Dim3`), so a chain reads as the page does. Open one at a time.

`toG2_mul` and `toG3_mul` are usable as one step and are themselves close to chains
already: each coefficient is `rw [mul_apply, sum_blade2]`, a `simp only` with the four
symmetric differences, a `simp only` with the four signs, then `push_cast; ring`.

## Which results can have a chain, in teaching order

"Links" names what connects the `Gn` statement to the coordinate one. "Blocked" means
the symbolic end does not exist, so a chain cannot start in `Gn`.

| Result | `Gn` statement | Coordinate statement | Links | State |
| -- | -- | -- | -- | -- |
| the geometric product | `mul_apply` (the definition) | `G2.mul`, `G3.mul` (sums over pairs of blades; `mul_table`) | `toG2_mul`, `toG3_mul` | the definition is the general sum with `n` filled in, and `mul_table` collects it by coefficient; the links exist as table proofs. `G1`: no bridge |
| the grade part | `gradePart` | `rVectorPart` (`GradeProjection.lean`) | `toG2_gradePart` | link built in scratch only |
| the outer product, any grades | `outer` | `G2.wedge`, `G3.wedge` | `toG2_outer` | link built in scratch only, for `n = 2` |
| the wedge of two vectors | `outer_vec`, `wedge` | `G2.wedge` on vectors | the worked chain | compiled in scratch, `n = 2` |
| the dot of two vectors | `scalarProduct`, `scalarProduct_vec` (`∑ i, x i * y i`) | `G2.scalarProduct_vec`, `G3.scalarProduct_vec` | `toG2_scalarProduct`; `toG2 (vec x)` missing | one link missing |
| the inner product, any grades | `inner`; `inner_vec` | none: `G2`/`G3` have no `inner` | `toG2_inner` | needs the definition (the other task) |
| `a*b = a·b + a∧b` | `Gn.mul_eq_scalarProduct_add_wedge` | `G2.mul_eq_scalarProduct_add_wedge`, `G3.mul_eq_scalarProduct_add_wedge` | `toG2_mul`, `toG2_scalarProduct`, `toG2_wedge`, `toG2_add`, `toG2_one`; `ofG2` with the converse of `isVector_toG2` missing | one link missing; then the `G2` theorem follows from the `Gn` one in about six rewrites |
| the reverse | `reverse`, `reverse_mul` | `G2.reverse`, `reverse_mul` | `toG2_reverse` | link exists |
| `\|A\|²`, the magnitude | `normSq`, `normSq_eq_sum` | `G2.normSq`, `normSq_eq_sum_sq` | `toG2_normSq`, `toG2_magnitude` | links exist, and `toG2_normSq` is already four rewrites |
| `I²` | `Gn.I_sq` | `G1.I_sq`, `G2.I_sq`, `G3.I_sq` | `toG2 I = G2.I` missing | one link missing |
| Lagrange, Cauchy–Schwarz | `Gn.lagrange`, `abs_scalarProduct_le` | `lagrange_2d`, `lagrange_property` | the dot and wedge links | after those |
| the angle's cosine and sine | `scalarProduct_eq_magnitude_mul_cos`, `magnitude_wedge_eq_magnitude_mul_sin` | `cos_between`, `sin_between` | `cos_between_toG2`, `sin_between_toG2` and the `toG3` pair | exist, as `rw` then `field_simp` |
| area, volume | `wedgeList`, `magnitude_wedgeList_cons` | `Measures.area`, `volume` | `wedgeVec_eq_outer`, then the outer link | after the outer link |
| the dual | none | `G1`/`G2`/`G3` `dual` | — | blocked |
| the inverse of a vector, of a versor | none (`vec_mul_self` only) | `Sandwich.inverse`, `G1.inverse` | — | blocked |
| projection, rejection | none (`GnAngle.lean` has the decomposition inside `IsAngleBetween`, no operation) | `proj`, `reject`, `project_onto` | — | blocked |
| reflection, the rotation sandwich | none | `reflectVec`, `sandwich` | — | blocked |
| the cross product | none; it exists in 𝒢₃ only | `Cross.cross` | — | starts at `G3`, not `Gn` |

A chain does not have to start in `Gn`. `G2.e_12_sq` starts and ends in `G2`. For the
blocked rows a chain inside `G2` or `G3`, from the operation's definition there to its
coordinate formula, is available now.

## Measurements

One scratch file, built in the project's container on 2026-12-31. `#count_heartbeats`
reports in the unit of `maxHeartbeats`, whose default limit is 200000.

| Proof | Heartbeats |
| -- | -- |
| `gradePart_two_mul_coords` (chain, 6 steps) | 4055 |
| `outer_vec_coords` (chain, 7 steps) | 1864 |
| `toG2_outer_vec` (chain, 4 steps) | 2046 |
| the three together | 7965 |
| `Gn.outer_vec` as it is today (copied under another name) | 1452 |
| `Gn.toG2_wedge` as it is today (copied) | 2127 |
| the two together | 3579 |

The chain costs 2.2 times the heartbeats of the two proofs it would replace, and both
are under 4% of the limit. The whole scratch file (13 shared links, the three chain
theorems and the two copies) built in 4.0 s, of which about 3 s is `import Mathlib`. For
scale, all 43 files of the library build in 67 s on the same machine. Build time is not
a reason to choose either style. The heartbeats of the 13 shared links were not measured
one by one.

The chain is long to read: the three theorems are 82 lines against 21 for the two they
would replace.

A second and third chain were not built. The claim that build time does not matter rests
on this one chain and on the size of the numbers.

## Where chains live, and the other two forms

Decided 2026-12-31: links that speak only of `Gn` go in `Gn.lean`; the facts for one `n`
and the chains go in `GnG2G3.lean`; a chain replaces the proof of the existing theorem;
each chain gets a book page and a notebook
(`tasks/book-pages-for-chains-from-gn-to-coordinates.md`; the first answer, that the
chains stay a Lean matter, was withdrawn the same day, since the chains are how the
book's proofs are drafted: `tasks/reference/lean-for-gacalc.md`, "What these proofs are
for").

- **Placement.** A chain from `Gn` to `G2` needs both. Today `Gn.lean` imports only
  Mathlib, and `GnG2G3.lean` imports `GnAngle` and `Trig` (so `G2`, `G3`). The shared
  links that speak only of `Gn` fit in `Gn.lean` (sections 5 and 6); the `n = 2` facts
  and the chains fit in `GnG2G3.lean`, or in one file per dimension split out of it.
  Nothing has to move ahead of `G2.lean`.
- **One name per statement.** Where a theorem with the chain's statement exists
  (`toG2_wedge`), the chain replaces its proof. `outer_vec_coords` and
  `gradePart_two_mul_coords` are new statements, not second names for old ones.
- **The three forms.** A `calc` step, a `show_equal` step and an `&=` line can
  correspond one to one: the worked chain's comments are already the right-hand column
  of the task's sketch. The `twin:` tag is per theorem; a per-step mark would be new.

## Cross-links

- `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`: the
  investigation, its recommendation and the open questions.
- `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`: what `wedge` is
  defined as decides the last link of this chain. With the nine-term definition measured
  there (`toG2_outer9`), the bridge for all multivectors is the definition, the sum
  written out and three rewrites, and the leaf at the end of `toG2_outer_vec` is not
  needed.
