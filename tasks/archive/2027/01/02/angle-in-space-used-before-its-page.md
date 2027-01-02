# The angle between vectors in space is defined before a page uses it

**Status:** done 2027-01-02 (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-02)

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

**Commit:** `1c3a4729`

`book/docs/angle-in-any-dimension.rst` comes right after `blade-square-sign` in Part II.
It was the last page of that part, after two pages that already used an angle in space:
`dual-3d` ("both cosines are zero") and `proof-cross` (the cross product's length,
`|a| * |b| * sin(θ)`). Both now cite its two formulas.

- The page needs only lengths, projection and rejection, all taught by then. Its last
  section, on more than two vectors, points forward to `frames-qr`.
- In the proof graph, arrows run from `angle_any_dimension` to `cross` and to
  `dual_of_plane`, and the one from `frames` is gone, so
  `python tools/check_proof_graph.py` now sees this dependency.
- The gap is removed from "Known gaps in the teaching order" in
  `tasks/reference/teaching-order-and-dependencies.md`, which holds the order and its
  reasons.

**Checked:** the format gate, the proof graph, and the book's web and PDF builds.

## Decision

The page moves, and the pages that use the angle are not rewritten without it (William
Emerison Six <billsix@gmail.com>, 2027-01-02). The approved place was "before
`dual-3d`". It went two places further up, before `projection-rejection-3d`, because
that page's child `proof-cross` also uses the sine of the angle.
