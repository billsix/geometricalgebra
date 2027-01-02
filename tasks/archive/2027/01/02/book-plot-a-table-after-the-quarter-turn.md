# Book: "Plotting a table" follows the quarter turn

**Status:** done 2027-01-02 (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-02)

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26

**Source:** `tasks/archive/2026/12/26/everything-in-2d-and-the-book.md`, "Unit 2",
proposal 1; `tasks/review/2026/12/26/repo-review.md` §3.2

**Commit:** `616b69fd`

`book/docs/plotting-a-table.rst` comes right after the page that builds the quarter
turn, and turns each output with `R_{π/2}`. It used to sit after `geometric-product` and
write the turn as a product, though it needed only the quarter turn. The product form is
now its last section and points forward to `geometric-product`, which points back.

- The page and its notebook say "perpendicular" by the quarter turn alone. The dot
  product, which is taught later, is gone from both.
- In the proof graph the arrow to `plotted_table` comes from `quarter`.
- The Lean twin is `plotted_point_eq_rot90` in
  `proofs/GacalcProofs/NaturalBasis2D.lean`, with `rot90_smul_e1` as its step. The
  product form's theorem, `plotted_point_eq`, stays for the last section.
- `orthogonal.rst` no longer credits the quarter turn to this page.

**Checked:** the Lean gate, the proof graph, the notebook type check, and the book's web
and PDF builds.

The order of the pages, with its reasons, is in
`tasks/reference/teaching-order-and-dependencies.md` and
`tasks/reference/book-outline.md`.
