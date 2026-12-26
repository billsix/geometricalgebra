# `Gn` agrees with the generated classes on equality, floats, keys and immutability

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26, who chose to make `Gn` immutable.

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2 F16

`Gn` differed from g2 and g3 in four ways a user meets as a wrong answer. Each was
reproduced in the container, then changed in `src/gacalc/gn.py`.

## What changed

|  | Before | Now |
| -- | -- | -- |
| `Gn.from_real((x + 1)**2) * e_1 == Gn.from_real(x**2 + 2*x + 1) * e_1` | `False` | `True` |
| `(3.0 * e_1 + 4.0 * e_2).magnitude()` | a `sympy.Float` | a `float` |
| `Gn({(2, 1): 1})` | stored the key | `ValueError` |
| `gn.e_5.coefficient_of_blade = {}` | rebound the shared constant | `FrozenInstanceError` |

- **Equality.** `Gn.__eq__` compares blade by blade with `base._coef_eq`, the helper the
  generated classes use: plain numbers exactly, symbolic coefficients by simplifying the
  difference. `is_scalar`, `is_vector` and the zero tests call `==`, so they follow.
  `Gn` stays unhashable (`__hash__ = None`), since equal values can print differently.
- **Floats.** `__post_init__` stores a floating-point coefficient as a Python `float`.
  `MultiVectorBase.magnitude` and `inverse` already return floats for float input.
  Integers still become `sympy.Integer`, so `(2 * e_1).inverse()` is `1/2` exactly.
- **Keys.** The constructor calls `_require_canonical_blades`, as `from_blade_dict` did.
- **Immutability.** The dataclass is `frozen=True`; `__post_init__` sets the field
  through `object.__setattr__`.

`CHANGELOG.md` records all four as breaking. `CLAUDE.md`,
`tasks/reference/design-decisions.md` and `frames-qr-and-reciprocal-frames.md` no longer
call `Gn`'s equality structural.

## `signed_content` on `Gn`: documented, not changed

`signed_content([1 * gn.e_1, 2 * gn.e_1])` raises, and the review read the docstring as
promising 0. Both statements in the docstring hold: `Gn` infers the dimension from the
largest basis index used (here 1), and two vectors in a one-dimensional space are the
wrong count. Returning 0 would mean guessing the dimension from the number of vectors,
which would also turn `[e_1, e_2, e_1 + e_2]` (three vectors in the plane, an error
today) into 0. The docstring now says so and shows the pair raising on `Gn` and giving 0
as `g2` vectors (the agent's judgment; the maintainer may prefer the other reading).

## Checked

`make test`'s suite in the container: 2111 passed, 2 skipped (the first run, before the
new tests were corrected, had 2109 passing and the two new rows failing on a method name
the test got wrong). New tests: three in `tests/test_conformance.py` (equal polynomials
across `Gn`, g2 and g3; immutable and unhashable; the non-canonical key) and two in
`tests/test_numeric_magnitude.py`. The code generator runs on `Gn` and regenerated g1 to
g3 without change in behaviour. The slow symbolic tests run in `make ci-local` at the
end of the batch (`src/gacalc/gn.py` is in its slow-path list).
