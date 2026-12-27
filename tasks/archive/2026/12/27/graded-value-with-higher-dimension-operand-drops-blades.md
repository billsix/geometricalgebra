# A graded value combined with a higher-dimension operand drops blades

**Completed:** 2026-12-27, on branch `ten-task-batch-2026-12-27`.

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.1 F1

## What was wrong

`(1 * g2.Vector.e_1) * Gn(e_3)` returned the zero `g2.G`, `+` lost the `e_3` term, and
`g2.Scalar.from_real(2) * (1 * g3.Vector.e_3)` returned zero: wrong answers with no
error. The `case _` arm of the generated dispatch methods coerced both operands to the
dimension's full class `G` through `G.from_blade_dict`, which dropped every blade `G`
has no field for.

## Decision

The mixed operation widens to `Gn`, as the full class `G` does; it does not raise
(William Emerison Six <billsix@gmail.com>, 2026-12-27; the agent's recommendation,
accepted). Raising would have made the graded types stricter than the full class they
stand for.

## What was done

- **The fallback arm.** `tools/gen_specialized.py`, `dispatch_method`: the arm still
  coerces `self` to `G`, and passes the other operand through the new
  `base._coerce_operand`, which leaves a value of another representation (a `Gn`, a
  class of another dimension's module) as it is. `G`'s own method then widens both
  operands to `Gn`, the path that was already right.
- **`from_blade_dict` raises on a blade the class has no field for**, in every generated
  class, through the new `base._require_own_blades`
  (`Vector cannot hold the basis blade e_12; use the full class`;
  `G cannot hold the basis blade e_4; use Gn`). This also closes the review's §5.3
  (`g2.Scalar.from_blade_dict({(2, 1): 5})` now raises on the non-canonical key as
  before, and on a foreign canonical one too).
- **`unit_pseudoscalar` and `bases`** in `base.py` build each blade with
  `cls.from_blade_dict({blade: 1})`, so a graded type that cannot hold one raises there
  with the same message as before; `_require_holds_blade`, which detected the silent
  zero afterwards, is removed.
- **Tests.** `tests/test_mixed_representation.py`: every type of g2 and g3 against a
  `Gn` value with a blade beyond the dimension, and every g2 type against every g3 type,
  for `+`, `-`, `*`, `^`, `dot`, `inner_product` and both contractions, in both orders,
  compared with the same computation done wholly in `Gn` (424 cases).
  `tests/test_blade_dict.py`: the test that pinned the silent drop now pins the raise.
- **Docs.** `CHANGELOG.md` `[Unreleased]` (two entries under Fixed, both marked
  breaking); `tasks/reference/blade-dict-interchange.md` §4;
  `tasks/reference/code-generator-architecture.md` (the fallback arm); one line each in
  `CLAUDE.md` and `tasks/reference/design-decisions.md`.

## Checks

- The 424 new cases failed before the generator change for the graded types and pass
  after it.
- `pytest -m "not slow"`: 2681 passed, 2 skipped.
- The format gate, the generator's determinism check, `tools/check_doc_regions.py`,
  `tools/check_sphinx_regions.py` and `basedpyright notebooks/`: clean.
- `make test-all-dims` (g4 and g5) is run once for the whole branch, after the last
  generator change on it; its result is in the branch's merge request.
