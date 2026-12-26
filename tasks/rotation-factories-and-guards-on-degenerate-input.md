# One documented behaviour for each degenerate input

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2 F15

The review found the from/to rotation factories answering opposite vectors four ways,
and four other functions failing or misleading on edge input. Each case was reproduced
in the container, pinned by a test written first (`tests/test_degenerate_input.py`, 13
tests), then fixed.

| Input | Before | Now |
| -- | -- | -- |
| `versor_from_vectors(a, -a)` | the zero versor | `ValueError`, "opposite directions" |
| `rotor_from_vectors(a, -a)`, `versor_rotation(a, -a)` | bare `ZeroDivisionError` | the same `ValueError` |
| `projection_rotation` of two parallel symbols of unknown sign | `ValueError` "opposite directions" | `ValueError` saying it cannot tell |
| `3 @ identity()` | `RecursionError` | `TypeError` |
| `project_nb` / `reject_nb` with an `e_4` coordinate | the coordinate dropped | `ValueError` |
| `project_nb` / `reject_nb` on a 𝒢₂ value | an unpacking `ValueError` | `ValueError` naming three dimensions |
| `normalize` of `(sin(x)^2 + cos(x)^2 - 1) * e_1` | `0/0`, `nan` once simplified | `ZeroDivisionError` |
| `scale_non_uniform(2.0, 4.0)` on floats | `sympy.Float` | Python `float` |

## How

- **`MultiVectorBase.require_not_opposite`** (`src/gacalc/base.py`), a
  `@validation_guard`: raises when the product `b * a` has no bivector part and a
  negative scalar part. `versor_from_vectors` calls it, so `rotor_from_vectors` and
  `versor_rotation` get it; `projection_rotation` calls it in its parallel branch.
- **Unknown sign is not opposite.** For `s * e_1` and `t * e_1` the versor
  `s * t + |s| * |t|` is a value and is returned. `projection_rotation` has to choose
  between the identity and an error, so it raises and says the symbols need a sign.
- **The 𝒢₂ `rotation_from_to` is left alone:** in the plane a half turn is well defined,
  so the guard is separate from `require_rotation_endpoints`, which it shares.
- `__matmul__` and `__rmatmul__` return `NotImplemented` for an operand that is not a
  `ComposableFunction`.
- `normalize` tests its magnitude with `_coef_eq`, which simplifies a symbolic one. The
  everyday suite took 126 s with it, as before.
- `scale_non_uniform` converts its answer to Python floats when it was given plain
  numbers with a float among them. The conversion is in a nested `keeping_floats`,
  outside the body region the book prints.

## Docs

`CHANGELOG.md` `[Unreleased]`, Fixed (five entries).
`tasks/reference/transform-and-composable-function-layer.md` has the opposite-vectors
rule beside the zero-vector rule. `tasks/reference/unit-bivector-and-rotors.md` named
`ZeroDivisionError` for `i(a, b)` on parallel vectors; it raises `ValueError`.

## Not done here

`a.projected_onto(B)` for a zero bivector `B` returns the zero vector while
`reflected_across(B)` raises (found in
`tasks/archive/2026/12/26/state-missing-conditions-on-proof-pages.md`). It is not in the
review's list and has no task yet.

## Checked

The 13 new tests failed before the change in the ways the table's "Before" column says
(the reproduction run) and pass now. The everyday suite: 2127 passed, 2 skipped. The
format gate passed. The slow tests run with `make ci-local` before the merge request.
