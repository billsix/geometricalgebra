# False statements and mislabeled chains on reader pages

**Completed:** 2026-12-27, on branch `ten-task-batch-2026-12-27`.

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.2 F7

## Decision

`book/docs/defining-g2.rst` keeps "versor" for a scalar plus a bivector, and the
sentence that this agrees with "a product of vectors" in the plane went (William
Emerison Six <billsix@gmail.com>, 2026-12-27; the agent's recommendation, accepted).
Every other page and the library use the word this way.

## What was corrected

False statements:

| Where | Was | Now |
| -- | -- | -- |
| `notebooks/canonical-form.py` | "It equals 5/6" above a cell that prints `False` | "Is it equal to 5/6? It is not" |
| `notebooks/levels-of-abstraction.py`, the signed sine | the wedge dotted with the unit of area, over the lengths (minus the sine) | the wedge times the inverse of the unit of area, over the lengths |
| `notebooks/levels-of-abstraction.py`, "The fundamental identity" | a versor compared with the sum of its own grade parts, which cannot fail | `a * b` compared with `a.dot(b) + (a ^ b)`, each computed by itself |
| `notebooks/displaymv.py` | a chain labeled `B^{-1} * (B * a)` | `B^{-1} * B`, the value computed |
| `notebooks/reference-reciprocal-frame.py` | the first reciprocal vector's formula under the second | each formula under its own vector, the second with `recip2_vec` |
| `notebooks/reference-geometric-product.py` | "is the other basis vector" above a cell that prints `-e_1` | "`e_1` turns to `e_2`", "`e_2` turns to `-e_1`" |
| `notebooks/displayg2.py`, `displayg3.py` | "every value in this notebook is a G" | the clause is gone |
| `notebooks/reference-magnitude.py`, `reference-angle-area-volume.py` | "Each squared number is the area of its shadow" | "each number that is squared is the area of its shadow" |
| `book/docs/rotate.rst` | the companion runs `versor_rotation(...)` | `naturalbasis.rotation_from_to(a, b)`, which it does |
| `book/docs/defining-g2.rst` | the two meanings of "versor" agree in the plane | this page's versors are the products of an even number of vectors |

Mislabeled chains:

- `notebooks/orthogonal.py`: "the turn · x" is now "a · its quarter turn".
- `notebooks/product-from-projection.py`: "a times x" and "a times y" are now
  `|a| * b'_1` and `|a| * b'_2`, the names the cells above them use.
- `notebooks/proof-reciprocal-frame.py`: `v^1` and `v^3` are now `b^1` and `b^3`.

The other chains: all 353 `show_equal` calls in `notebooks/` were listed with each label
beside the expression it names and read; no other label names something its argument is
not.

`tests/test_reference_notebook_identities.py` asserts the corrected reference forms that
it did not already: `e_1 * e_12 = e_2`, `e_2 * e_12 = -e_1`, and the squared magnitude
of a bivector in space as the sum of the squared shadow areas. Both reciprocal-vector
formulas were asserted there already.

## Checks

- The twelve touched notebooks ran from top to bottom (`jupyter nbconvert --execute`);
  the canonical-form cell prints `False` and the two product cells print `e_2` and
  `-e_1`.
- `tests/test_reference_notebook_identities.py`: 29 passed. The format gate: clean.
- `make docs`: built, with the margin check passing.
