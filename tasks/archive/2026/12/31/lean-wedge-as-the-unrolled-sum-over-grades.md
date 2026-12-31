# Lean: `wedge` in `G1`/`G2`/`G3` as Hestenes' sum over grades, written out

**Done:** 2026-12-31, on branch `lean-wedge-as-the-unrolled-sum` (on top of
`double-integral-grapher`)

**Source:** `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`,
"Findings (2026-12-31)" and its open questions 1, 2, 5 and 8

**Followed by (proposed):** `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`,
`tasks/archive/2026/12/31/lean-bridges-from-gn-for-all-grades-and-g1.md`

## What was done

`wedge` in `proofs/GacalcProofs/G1.lean`, `G2.lean` and `G3.lean` is H&S eq. 1.22 with
the grades filled in: the nested `add` of
`rVectorPart (r + s) (mul (rVectorPart r a) (rVectorPart s b))` for every `r` and `s`
from 0 to the top grade (4, 9 and 16 terms), grouped by `r`, the grade written as
`(1 + 2)`. `rVectorPart` was moved from `GradeProjection.lean` to above `wedge` in
`G2.lean` and `G3.lean`, and one was written for `G1`. The old coefficient table is the
theorem `wedge_table` directly below each definition, and 88 lemma-list elements in 23
files name `wedge_table` where they named `wedge`. No other proof changed.

What is true now is in `tasks/reference/lean-ga-proof-architecture.md`, "`wedge` is the
sum over grades, written out".

## Go-ahead

The maintainer (William Emerison Six <billsix@gmail.com>, 2026-12-31) went to bed with
this permission: "If you look at them, and you think that you understand my tasking well
enough, that basically I'm not using lean the way I think it's normally intended, but
I'm using it to prove everything ourselves, every step of the way, then I give you
permission to go ahead and implement the task after the investigation is complete."

The agent took it for this task only, and took the recommended answers to the four
questions of the source task that this task depends on. They are the agent's choices
under that permission, for the maintainer to overrule:

- **Question 1, the shape: (a)** the sum unrolled as nested `add`. His request named
  "loop unrolling" first and a bounded summation second.
- **Question 2, the terms: (a)** every term of the double sum (4 in `G1`, 9 in `G2`, 16
  in `G3`), so that nothing is left out by a judgment the reader cannot see.
- **Question 5, the name: (a)** `wedge` is kept.
- **Question 8:** yes.

Questions 3, 4, 6 and 7 of the source task, and all eight of
`tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`, are not
answered; the other follow-on tasks stay proposed. The work is on its own branch,
`lean-wedge-as-the-unrolled-sum`, on top of `double-integral-grapher`, so it can be left
unmerged.

## What differed from the plan

- **`G2` and `G3` are one commit, not two.** Twelve files hold proofs about both, and
  both name a bare `wedge`; splitting them needed the script to track namespaces for no
  gain a reader would see. `G1` is its own commit.
- **Every term was built, in all three algebras.** The investigation had built the
  six-term form across the library and the nine-term form in a spike only. The table
  proofs the plan gave worked unchanged for 4, 9 and 16 terms: `simp only` reduces
  `rVectorPart (2 + 2)` to the zero branch.
- **`GradeProjection.lean` keeps its `G2`/`G3` theorems;** only the two definitions
  moved.

## Checks

- Before any edit: `proofs/check.sh` exit 0, 1411 declarations on the three standard
  axioms.
- After: `proofs/check.sh` exit 0 (`lake build --wfail`, 8968 jobs, no warning; no
  `sorry`; no new `set_option`; 1419 declarations on the three standard axioms).
- The edit was one script, run once per commit; a second run of either mode changed
  nothing. It is deleted with this record's archive commit (it is in the history at
  `a59053f8`, `tasks/adhoc/lean-wedge-as-the-unrolled-sum-over-grades/unroll_wedge.py`).
- `python tools/check_lean_arch_doc_names.py` and `entrypoint/format.sh`: exit 0.
- Not run: `make ci-local` (it would rebuild the image without the cache); the Python
  suite, which no file of this task touches.

## Commits

`3ac6a769` (the go-ahead), `7aa2b53e` (`G1`), `a59053f8` (`G2` and `G3`, the documents),
then this record.
