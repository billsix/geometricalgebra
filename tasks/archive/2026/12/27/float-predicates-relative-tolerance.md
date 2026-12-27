# The float predicates use a tolerance relative to the operands

**Completed:** 2026-12-27, on branch `ten-task-batch-2026-12-27`.

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.1 F3

## What was wrong

With float input, `(1e-3 * g2.e_1).is_orthogonal_to(1e-3 * g2.e_1)` was `True`,
`(1e-3 * g2.e_1).is_parallel_to(1e-3 * g2.e_2)` was `True`, and a frame of two
perpendicular vectors of length 0.003 was rejected as dependent. `is_orthogonal_to`,
`is_parallel_to` (`src/gacalc/base.py`) and `are_linearly_independent`
(`src/gacalc/frame.py`) tested a product against 0 with `atol=1e-5`, which ignores the
operands' size. Large vectors failed the other way: two vectors of length 1e6 a hair
apart were never parallel.

## Decision

A zero vector with float input keeps its answer; the predicates did not start raising
for it (William Emerison Six <billsix@gmail.com>, 2026-12-27; the agent's
recommendation, accepted). The existing `ValueError` for an operand equal to zero stays.

## What was done

- `base.is_negligible_product(product, operands)`:
  `|product| <= 1e-5 * |v_1| * … * |v_k|`. For an inner product of two vectors that is
  `|cos(θ)| <= 1e-5`, for the wedge `|sin(θ)| <= 1e-5`. It compares with `<=` and never
  divides, so when the lengths' product is zero (or rounds to zero) the product is zero
  too and the answer is `True`, which is what each predicate answered before.
- The three predicates call it; their docstrings state the rule. `numpy` is no longer
  imported by `frame.py`.
- `tests/test_float_predicates_scale.py`: each predicate at scales 1e-6, 1e-3, 1, 1e3
  and 1e6, true and false cases; the three reported cases; and a pin on the float-zero
  and vanishing-length answers, written and passing before the code changed.
- `CHANGELOG.md` `[Unreleased]`, Fixed, marked breaking;
  `tasks/reference/numeric-symbolic-mode.md` names the helper.

## Checks

- Before the change 11 of the 17 new tests failed and the zero-operand pin passed; after
  it all 17 pass.
- `pytest -m "not slow"`: 2699 passed, 2 skipped. The format gate: clean.
