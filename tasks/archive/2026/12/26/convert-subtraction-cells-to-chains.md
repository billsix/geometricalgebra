# Checks that displayed a difference are equality chains

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.5 F12

The rule of 2026-12-26 says a check is a chain of equalities, `left = … = right`. The
review counted 48 cells in 15 notebooks that displayed a difference (or a sum) that is
`0`. All are now chains with both ends named.

## What changed

- **44 cells became `show_equal(left_name, left, right, right_name)`** in
  `levels-of-abstraction` (7), `reflection-3d` (6), `frame-qr-2d` (4), `frame-qr-3d`
  (2), `projection` (3), `rotation-from-vectors` (2), `dual-3d` (2), `bootstrap-product`
  (1), `displayg2` (1), `displayg2areas` (7), `displayg2transforms` (1), `displaygraded`
  (1), `displayg3` (4) and `displayg3measures` (3). A cell that showed a sum equal to
  `0` now shows one side equal to minus the other (`mirror = -B * x * B^{-1}`). The
  sentence above each cell says "equals" where it said "minus".
- **Three cells compare matrices**, which `show_equal` does not take: `frame-qr-2d`
  (`Q * R` beside `f`'s matrix) and `proof-reciprocal-frame` (the two delta tables
  beside the identity) display `sympy.Eq(left, right, evaluate=False)`, the two matrices
  side by side with `=` between.
- `levels-of-abstraction`'s `cos(θ)^2 + sin(θ)^2` cell and its "minus 1" twin were one
  check in two cells; the second cell is gone with its lead-in. That makes 47 cells
  rewritten for the review's 48.
- `canonical-form`'s `Rational(cracker_decimal) - Rational(5, 6)` (not in the review's
  list) displays the comparison, `True`.
- The two sentences: `vector-addition.py` no longer says its checks are chains (its
  equalities are read off two results and said in a sentence, which
  `tasks/reference/book-notebook-teaching-style.md` item 14 allows);
  `everything-in-2d.py` describes a check as a chain.

## What still subtracts, on purpose

Eleven cells display a difference that is the result itself, not a check: `a - b` in
`vector-addition`, `defining-g2` and `everything-in-2d`; the sides and midpoints in
`geometry-from-vectors`; `projection - rejection`, which is the reflection, in
`reflection.py`; and two "what is left over" cells in `everything-in-2d`.

## Found on the way, not fixed here

- Three of the new chains in `reflection-3d` print only their two names
  (`proj_B(x) = rej_n(x)`): both values are too wide to print. The equality is still
  checked.
- `reflection-3d`'s older unnamed chain, `show_equal(B * x * B.inverse(), …)`, displays
  nothing; it is one of the six in `tasks/show-equal-displays-nothing.md`.
- Where one side is a `G` and the other a graded value, a negative coefficient prints
  two ways in one chain: `5 - 1e_12 = 5 -1e_12` (`displayg2areas`, `displayg3`).
- The two round trips in `frame-qr-2d` and `frame-qr-3d` call their vector `y` in the
  prose and print it with `x` coordinates, as before.

`tasks/show-equal-displays-nothing.md` and
`tasks/archive/2026/12/27/show-equal-match-terms-truncates-long-products.md` were not done first: neither
is approved. Their fixes will re-render these chains; no call needs to change.

## How

The cells were found with an `ast` scan for a cell whose last expression is a
difference, and by the review's list for the sums. Each new cell was written by hand
from its prose and applied by a one-shot script (both scripts lived under
`tasks/adhoc/convert-subtraction-cells-to-chains/` and were removed with the archive
commit).

## Checked

All 17 edited notebooks ran start to finish in the container (`jupytext --execute`); a
chain that is not an equality raises, so each run is the check. Every new chain's
rendered LaTeX was read. `basedpyright notebooks/`: 0 errors. The format gate passed. No
book page or figure changed, so `make docs` was not run.
