# Lean: `scalarProduct`, `inner` and `dot` named as Python names them, and `reverse` unrolled

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2026-12-31)

**Priority:** 5

**Difficulty:** 6

**Created:** 2026-12-31 (rewritten the same day, after the maintainer's answers)

**Source:** `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`,
"Decisions", answers 4, 6 and 7

**Next:** `tasks/lean-dot-or-scalar-product-in-each-vector-theorem.md`

## BLUF

Lean's `dot` in `G1`, `G2`, `G3` and `Gn` is `(mul a b).s`, which is Python's
`scalar_product`, not Python's `dot`. Rename it `scalarProduct`; add Hestenes' `inner`
(H&S eq. 1.21) to `G1`, `G2` and `G3` as the sum over grades written out; make `dot` a
spelling of `inner`, as `MultiVectorBase.dot` is; and write `reverse` as a signed sum of
grade parts. Done when `make lean` passes, the three names mean in Lean what they mean
in Python, and the documents that cite the old names are corrected.

## Context

Read first:

- `src/gacalc/base.py`: `inner_product` (H&S p. 6, eq. 1.21), `dot` (returns
  `self.inner_product(rhs)`), `scalar_product` (H&S p. 13, eq. 1.44, returns a `Real`).
- `proofs/GacalcProofs/Gn.lean`: `inner`, `inner_vec`, `dot`, `reverse`.
- `proofs/GacalcProofs/G2.lean` and `G3.lean`: `rVectorPart`, `wedge`, `wedge_table`
  (the model for an unrolled definition with its table kept as a theorem), `dot`,
  `reverse`.
- `tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`: how the
  wedge was done, its codemod and what it measured.
- `tasks/reference/lean-ga-proof-architecture.md`, "How each definition is written,
  against `Gn`" and "`wedge` is the sum over grades, written out".
- `tasks/reference/contraction-and-dot-definitions.md`; `CLAUDE.md`, "Dot product for
  vectors, scalar product only where it is meant" and "Prefer `match` / total dispatch".

Where the two operations differ (Python, checked in the docstrings' examples):

| Operands | `dot` (= `inner_product`) | `scalar_product` |
| -- | -- | -- |
| `e_1`, `e_1` | `1` | `1` |
| `e_1`, `e_1 * e_2` | `e_2` | `0` |
| two scalars `2`, `3` | `0` | `6` |

Counted on 2026-12-31: 181 theorems mention `dot` and 89 theorem names contain it; 61
theorems unfold `dot` and 101 unfold `reverse`. `Gn.inner` gives 0 when either grade is
0, so the written-out sum runs over `r` and `s` from 1 to the top grade: one term in
`G1`, four in `G2`, nine in `G3`. The four-term form was built in a scratch file as
`innerUnrolled`, with the bridge to `Gn.inner`; the file was deleted.

`reverse` today: `G1` is `⟨a.s, a.c1⟩`; `G3` is
`⟨a.s, a.c1, a.c2, a.c3, -a.c12, -a.c13, -a.c23, -a.c123⟩`; `Gn` is
`fun S => (sign S S : ℝ) * A S`, a sign for each blade. No unrolled `reverse` has been
built, and what breaks was not measured.

## Decisions (the maintainer's, William Emerison Six <billsix@gmail.com>, 2026-12-31)

- `dot` is not kept as the name of `(mul a b).s`. That is `scalarProduct`.
- `inner` is added, and `dot` is a spelling of it.
- A theorem about vectors that says `dot` today says `scalarProduct` after this task,
  with its proof untouched. Whether it should say the new `dot` is the next task's
  question, not this one's.
- `reverse` is unrolled.
- `mul` stays a table. `signedArea`, `signedVolume`, `signed_sin_between`, the
  contractions and `proj` are left alone; `inner_vb` gets one theorem tying it to
  `inner`.

## The rule: an unrolled definition comes with its proof down to coordinates

The maintainer's rule (William Emerison Six <billsix@gmail.com>, 2026-12-31), restating
his first wording of the tasking: the definition in `G1`, `G2` or `G3` is the general
formula with the grades filled in, and a theorem then proves that this written-out form
equals the coordinate form. The coordinate table is never the definition; it is a
result. `wedge` already has this shape: the definition is the nine-term sum, and
`wedge_table` proves it equal to the four coefficients.

So each definition this task writes has three parts, and a milestone is not done until
all three build:

1. **The definition**, unrolled (`inner`, `reverse`).
2. **`<name>_table`**: the unrolled form equals the coordinate form (the struct with its
   fields written out). For `reverse` the right-hand side is today's definition, moved
   into the theorem. This is the proof the rule asks for; it is required, not a repair
   aid for the lemma lists.
3. **The link from `Gn`**, where `Gn` states the operation. `toG2_reverse` and
   `toG3_reverse` exist and unfold today's `reverse`, so they are proved again against
   the unrolled form. `Gn.reverse` is a sign for each blade, not a sum over grades;
   whether `Gn` gets a theorem stating it by grades is noted for the chain task and not
   done here. The link for `inner` is in
   `tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`.

Read together, the three give the sequence the chain task wants: `Gn`'s definition, the
same formula with the grades filled in, the coordinates. How many steps the `_table`
proof may take in one line (`wedge_table` is one `simp only` and `ext <;> ring`) is
question 3 of `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
not decided here.

## Milestones

Each ends in a commit and passes `proofs/check.sh` (through `make shell-exec`).

1. **Rename, nothing else.** `dot` becomes `scalarProduct` in `G1`, `G2`, `G3` and `Gn`,
   in every statement and lemma list, and a theorem name that contains `dot` and states
   a fact about it takes `scalarProduct` in its place (`dot_comm` becomes
   `scalarProduct_comm`). A codemod under `tasks/adhoc/`, idempotent, matching whole
   words; its second run changes nothing. Read the list of renamed theorem names before
   committing: a name where `dot` means something else stays. The `twin:` tags, the
   architecture document, and the book pages, notebooks and tests that cite a renamed
   theorem follow in the same commit (`tools/check_lean_arch_doc_names.py` lists stale
   names). Check: the declaration count is unchanged and no proof body differs except by
   the name.
2. **`inner`.** In each of `G1`, `G2`, `G3`, below `rVectorPart`: nested `add` of
   `rVectorPart |r − s| (mul (rVectorPart r a) (rVectorPart s b))` for `r` and `s` from
   1 to the top grade, grouped as the double sum unrolls, each grade written as a
   numeral. `inner_table` states its coefficients.
3. **`dot`.** `def dot (a b) := inner a b`, with a doc comment saying it is Python's
   `dot`.
   `inner_vec {a b} (ha : IsVector a) (hb : IsVector b) : inner a b = scalar (scalarProduct a b)`,
   as `Gn.inner_vec` has, and the same in `Gn` if `Gn.dot` is to mean `Gn.inner` there
   too.
4. **`inner_vb`.** In `G3`: `inner_vb a B = inner a B` for a vector `a` and a bivector
   `B`. `inner_vb` and `project_onto` keep their definitions.
5. **`reverse`, measured first.** In a scratch copy, write `reverse` as
   `add (add (add (rVectorPart 0 a) (rVectorPart 1 a)) (neg (rVectorPart 2 a))) (neg (rVectorPart 3 a))`
   in `G3` (grades 0 to 2 in `G2`, 0 to 1 in `G1`), keep the old line as the theorem
   `reverse_table`, and repoint the lemma lists as the wedge's codemod did. Record how
   many proofs break and the build time against an unchanged copy. Then make the change,
   `G1`, `G2`, `G3`, a commit each. Cite Hestenes' statement of the reverse by grade
   from `tasks/sources/hestenes-sobczyk.toml`; add the entry if the outline lacks it,
   with the page marked unverified.
6. **Documents.** The inventory table and coverage map in
   `tasks/reference/lean-ga-proof-architecture.md` (the `inner_product` row no longer
   PARTIAL for `n = 2, 3`), `proofs/README.md`, the doc comments, and `CLAUDE.md` where
   it names a Lean definition.

## Open questions

None blocks a go-ahead. One the work will raise, for the maintainer if the answer is not
plain from the files: whether `Gn.wedge` (two vectors only, `gradePart 2 (a * b)`)
should be treated as `Gn.dot` is here, since `Gn.outer` is the general operation. It is
not in this task.

## Not in this task

Restating any vector theorem with the new `dot`
(`tasks/lean-dot-or-scalar-product-in-each-vector-theorem.md`); rewriting `mul`;
restating the contractions, `signedArea` or `proj`; the bridge `toG2_inner`
(`tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`); any change to the Python.

## What was done

Kept as the work goes; the newest milestone is last.

### Milestone 1: the rename (2026-12-31)

`dot` is `scalarProduct` in `G1`, `G2`, `G3` and `Gn`, and 53 theorem names that had
`dot` as one of their underscore-separated parts have `scalarProduct` there (54 declared
names with the definition; `toG2_dot` is `toG2_scalarProduct`, `mul_eq_dot_add_wedge` is
`mul_eq_scalarProduct_add_wedge`). The list was read: every one states a fact about
`(mul a b).s`, so none was left out.

- **The codemod** is
  `tasks/adhoc/lean-inner-product-in-g2-g3/rename_dot_to_scalar_product.py`. In Lean
  code it renames every identifier part that is exactly `dot`; in a Lean comment it
  renames a name with an underscore anywhere and the bare `dot` only inside inline code,
  so "the dot product" in a sentence stays. Outside the proofs it renames the 53
  compound names wherever they are cited and the qualified `G2.dot` forms, and, in
  `tasks/reference/lean-ga-proof-architecture.md` and
  `tasks/reference/lean-one-step-proof-chains.md` only, the bare `dot` in inline code.
  It skips `tasks/archive/`, `tasks/review/`, `CHANGELOG.md` and the open tasks.
- **Counts:** 989 occurrences in 35 Lean files; 242 outside the proofs, in 38 files (12
  book pages and the proof graph, 11 notebooks, 4 test files, `src/gacalc/frame.py`,
  `CLAUDE.md`, `proofs/README.md`, 6 reference documents).
- **Idempotent:** a second run changed nothing (`git diff | sha1sum` equal before and
  after). The script is written for the tree before milestone 3: run after a new `dot`
  exists, it would rename that too.
- **By hand, after the script:** two inline-code spans that wrap over a line in
  `StudentTrigForms.lean`'s header; two bare `dot` in `proofs/README.md`; the doc
  comments of `G1.scalarProduct` and `Gn.scalarProduct`, which called the definition the
  dot product; `dot(dual B)(dual B)` in the architecture document; three docstring lines
  in `src/gacalc/frame.py` rewrapped to 88 columns; eight notebook paragraphs rewrapped
  by `tools/check_notebook_prose_width.py --fix`. The coverage map's row for Python's
  `dot` is labeled `a.dot(b)` until milestone 6 rewrites it.
- **No proof differs except by the name:** with `scalarProduct` replaced by `dot` in the
  new files, `diff` against the commit before shows only the two rewritten doc comments
  and `G1`'s section heading.
- **Checks:** `proofs/check.sh` exit 0, 1419 declarations on the three standard axioms
  (1419 before); `python tools/check_lean_arch_doc_names.py` exit 0;
  `entrypoint/format.sh` exit 0. The script was run with the sandbox's Python (it
  rewrites text and imports nothing of the project); the gates ran in the project's
  container through `make shell-exec`.
- **Another open task's facts:** `tasks/lean-chains-grade-part-outer-wedge-dot.md` named
  `toG2_dot`, `G2.dot_vec` and `mul_eq_dot_add_wedge` in its plan; they carry the new
  names there now.

### Milestone 2: `inner` (2026-12-31)

`inner` is in `G1.lean`, `G2.lean` and `G3.lean`, directly below `wedge_table`: H&S eq.
1.21 with the grades filled in, one term in `G1`, four in `G2`, nine in `G3`, grouped by
`r` as `wedge` is. `inner_table` below each proves it equal to its coefficients, by the
same one line `wedge_table` uses (`simp only […]; ext <;> ring`).

- **The grade of each term is the numeral that `|r − s|` comes to** (`rVectorPart 1` for
  `r = 1`, `s = 2`), not an expression: natural-number subtraction would need a `max`
  and a `min`, as `Gn.inner` has, and the task asked for a numeral.
- **The tables come from the oracle.** `tools/derive_lean_algebra.py` prints
  `A.inner_product(B)` now, next to the product, the wedge and the reverse; the three
  tables are its output for `n = 1, 2, 3`, run in the container.
- **`MathlibBridge.lean`:** inside `namespace G2` and `namespace G3` a bare `inner` is
  now the new definition, so the two statements that meant Mathlib's write
  `@Inner.inner ℝ _ _`, as `GnMathlibBridge.lean` already did.
- **No Python twin was added.** Python's `inner_product` has its own doctests; a test
  that pins the Lean tables' coefficients against `Gn` is not in this task.
- **Checks:** `proofs/check.sh` exit 0, 1428 declarations (1419 before);
  `tools/check_lean_arch_doc_names.py` and `entrypoint/format.sh` exit 0.

### Milestone 3: `dot` (2026-12-31)

`dot a b := inner a b` is in `G1.lean`, `G2.lean`, `G3.lean` and `Gn.lean`, below
`inner_table` (in `Gn`, below `outer`), with a doc comment saying it is Python's `dot`.
`inner_vec` is in each of `G1`, `G2` and `G3`, above the theorem that splits a product
of two vectors.

- **`Gn.dot` means `Gn.inner` too.** After milestone 1 nothing was named `Gn.dot`, so
  the new definition broke no bridge and no proof; `Gn.inner_vec` was already there.
- **`G1.inner_vec` reads `inner a b = smul (scalarProduct a b) one`,** not
  `scalar (scalarProduct a b)`: `G1` has no `scalar` constructor, its own `vec_mul` is
  written with `smul … one`, and that is also the shape of `Gn.inner_vec`
  (`scalarProduct a b • 1`). `G2` and `G3` use `scalar`, as the task wrote it.
- **No theorem is stated with the new `dot`.** It has a definition and nothing else;
  which vector theorems should name it is
  `tasks/lean-dot-or-scalar-product-in-each-vector-theorem.md`.
- **Section headings** that called the scalar product "the dot" in `G1.lean` and
  `G3.lean` name the scalar product; the product sections' headings list `inner` and
  `dot`.
- **Checks:** `proofs/check.sh` exit 0, 1435 declarations (1428 before);
  `tools/check_lean_arch_doc_names.py` and `entrypoint/format.sh` exit 0.

### Milestone 4: `inner_vb` (2026-12-31)

`inner_vb_eq_inner` in `Projection3D.lean`, directly below `inner_vb`: for a vector `a`
and a bivector `B` (`IsVector a`, `IsBivector B`), `inner_vb a B = inner a B`.
`inner_vb` and `project_onto` keep their definitions, and no proof that unfolds
`inner_vb` changed.

- **Checks:** `proofs/check.sh` exit 0, 1436 declarations (1435 before);
  `tools/check_lean_arch_doc_names.py` and `entrypoint/format.sh` exit 0.

### Milestone 5: `reverse` (2026-12-31)

`reverse a` is the signed sum of the grade parts, `⟨a⟩₀ + ⟨a⟩₁ − ⟨a⟩₂ − ⟨a⟩₃` cut off at
the algebra's top grade, written with `add`, `neg` and `rVectorPart`; the coordinate
form that was the definition is the theorem `reverse_table` below it. One script,
`tasks/adhoc/lean-inner-product-in-g2-g3/unroll_reverse.py`, run once for each algebra,
rewrites the definition and repoints the lemma lists; it reads which namespace a proof
is in, so `G1`, `G2` and `G3` are three commits (the wedge's script could not split `G2`
from `G3`).

**How it was measured.** Not in a second copy of `proofs/`: its `.lake` holds 7.7 GB of
built Mathlib. The working tree, uncommitted, was the scratch copy, one algebra at a
time: run the script, build, count what fails, repair, and only then commit. Build times
are for the 44 modules of `GacalcProofs` from nothing (`rm -rf proofs/.lake/build`, then
`lake build --wfail`, in the container), Mathlib already built.

| State | Lemma-list elements repointed | Proofs that broke after that | Build, 44 modules |
| -- | -- | -- | -- |
| before (milestone 4) |  |  | 92 s |
| `G1` unrolled | 3, in 1 file | 1 | 70 s |
| `G2` unrolled | 39, in 14 files | 0 | 71 s |
| `G3` unrolled | 57, in 14 files | 0 | 70 s |

- **`G1`:** the one proof that broke is `reverse_reverse`, which was `ext <;> rfl` and
  is `simp only [reverse_table]` now: the unrolled sum is not the coordinate form by
  `rfl`, since `a.s + 0` is not `a.s` by computation in `ℝ`. `G1` has no bridge from
  `Gn`.
- **`G2`:** nothing broke. `toG2_reverse` names `G2.reverse_table` in its `simp` list
  where it named `G2.reverse`, and is otherwise the proof it was; the script made that
  change with the others. `G2.reverse_reverse` already unfolded the definition through a
  lemma list.
- **`G3`:** nothing broke; `toG3_reverse` names `G3.reverse_table`, as `toG2_reverse`
  does.
- **In all:** 99 lemma-list elements in 23 files, one proof repaired by hand, and no
  measurable change in build time (the first figure was taken right after 7.7 GB was
  copied, so the file cache was cold; the wedge's record has 67 to 69 s for the same
  build). The task's count of 101 theorems that unfold `reverse` was a text match over
  theorems; the script counts list elements, and a theorem can hold more than one.
- **Whether `Gn` should state the reverse by grades** (`Gn.reverse` is a sign for each
  blade) is not done here, as the task says; it belongs to the chain tasks.
- **A mistake while measuring, repaired:** the first baseline ran `lake clean`, which in
  this Lake version removes the built files of every package, Mathlib included, and the
  build began compiling Mathlib. The agent stopped that container and copied the image's
  baked `.lake` (`/opt/gacalc-proofs/.lake`) back over `proofs/.lake`, the same copy
  `proofs/check.sh` makes on a fresh checkout. Nothing tracked was touched. To time a
  build from nothing, remove `proofs/.lake/build` only.
- **The citation.** `src/gacalc/base.py` cites H&S page 5, equation 1.19, for `reverse`,
  and the outline's entry `reverse` has that page confirmed. That the sign by grade is
  stated on that page, and under which equation number, is not confirmed by anything in
  the repository, so the outline has a new entry, `reverse-sign-by-grade`, with
  `page_verified = false`, and the Lean doc comments cite the page through it and give
  no equation number.

### Milestone 6: the documents (2026-12-31)

- **`tasks/reference/lean-ga-proof-architecture.md`:** a new subsection,
  "`scalarProduct`, `inner`, `dot` and `reverse` (2026-12-31)", next to the wedge's,
  with the table of the three names against Python's and the rule; the inventory rows
  for `scalarProduct`, `inner`/`dot` and `reverse` (all (a) now); "What the two tables
  say" (three tables of a rule, five narrower definitions); the coverage map's
  `inner_product` row (HAS, no longer PARTIAL), a `dot` row that says what `dot` is, the
  `scalar_product` row with the theorems that were listed under `dot`, and
  `reverse_table` in the `reverse` row; its count line (31 HAS, 1 PARTIAL, of 32 rows;
  it said 29 and 2 of 31, one row short of the table).
- **`proofs/README.md`:** the algebra files' entry names `inner`, `dot` and the three
  `_table` theorems; the module count is 44 (it said 42).
- **`CLAUDE.md`:** the `make lean` entry says what the three names mean and that
  `wedge`, `inner` and `reverse` are written out with a `_table` theorem each; the
  sine/cosine section's example names `scalarProduct`. The section the maintainer's
  session added the same day, "What the Lean proofs are for", was read first and not
  edited.
- **`tasks/reference/algebra-teaching-order.md`:** one sentence on what the product
  section holds now.
- **Doc comments,** read against that `CLAUDE.md` section: `inner`'s says in a sentence
  what one term of the sum does; the three `_table` theorems' say what they state (the
  coordinate form, from the oracle) and no longer present themselves as an aid for other
  proofs; `G3.lean`'s header says which formulas are transcribed tables and which are
  written out.
- **`CHANGELOG.md`: no entry.** It records what a consumer of the Python package would
  see; the wedge's change the same day has none, and nothing here changes the Python.
- **Another open task's fact:** `tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`
  said the names would change; it says they have.
- **Checks:** `proofs/check.sh` exit 0, 1439 declarations on the three standard axioms;
  `tools/check_lean_arch_doc_names.py` and `entrypoint/format.sh` exit 0.

### Not done, and left for the maintainer

- **No book page or notebook** shows `inner_table`, `inner_vec` or `reverse_table`. The
  rule "every piece of math comes in three forms" is for new results when asked; this
  task asked for the Lean. The page for a chain is the chain tasks' subject.
- **No bridge `toG2_inner`/`toG3_inner`,** as the task says
  (`tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`).
- **`make ci-local` and the Python suite were not run.** The Python changes are comments
  and docstrings that cite a renamed theorem, and one added line in
  `tools/derive_lean_algebra.py`; `entrypoint/format.sh` (ruff and ty) passed on them.
- **The two scripts stay** under `tasks/adhoc/lean-inner-product-in-g2-g3/` until this
  task is archived; both are one-shot.
- **`mul`:** this task's decision "`mul` stays a table" was replaced the same day, while
  the work ran: `tasks/lean-mul-as-the-sum-over-basis-blades.md` (approved, not started)
  rewrites it. Nothing here touched `mul`; the architecture document says where that
  stands.
- **The open question in this task** (whether `Gn.wedge` should be treated as `Gn.dot`
  was) is still open.
