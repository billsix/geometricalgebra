# Book: move "Plotting a table" to follow the quarter turn

**Status:** in progress on the branch `book-plot-a-table-after-the-quarter-turn`
(go-ahead: William Emerison Six <billsix@gmail.com>, 2027-01-02)

**Priority:** 5

**Difficulty:** 5

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/archive/2026/12/26/everything-in-2d-and-the-book.md`, "Unit 2",
proposal 1; `tasks/review/2026/12/26/repo-review.md` §3.2

## BLUF

`book/docs/plotting-a-table.rst` sits after `geometric-product` and writes its turn as a
product, though it needs only the quarter turn. Move it to follow `rotate`, write the
turn as `R_{π/2}`, and keep the product form as the page's last section. Done means the
page, its notebook, the toctree, the graph edge and a Lean twin agree, and the page uses
nothing introduced after it.

## Context

- The proposal in full: the source task, "Unit 2", item 1. The maintainer accepted it as
  its own task (2026-12-26).
- `notebooks/everything-in-2d.py` already plots a table as `x + R_{π/2}(f(x))` and gives
  `x + f(x) * (e_1 * e_2)` later as a remark; its cells are the model.
- The graph draws `rotation_as_product -> plotted_table` today
  (`book/docs/proof-dependencies.dot`); the edge would come from `quarter`.
- Lean: `plotted_point_eq` is stated with the product; a twin stated with `rot90` is
  needed (`proofs/GacalcProofs/`, find it with `git grep -n plotted_point_eq`).
- The review found that the page and `notebooks/plotting-a-table.py:274-277` say "the
  dot product … is 0" four pages before the dot product is introduced, and that
  `orthogonal.rst` credits the quarter turn to this page. Moving the page earlier makes
  the first worse unless that sentence goes.

## Plan

1. Rewrite the page's turn as `R_{π/2}`; move the product form to a closing section that
   points forward to `geometric-product`.
2. Remove the dot product from the page and its notebook; say "perpendicular" by the
   quarter turn alone.
3. Move the page in `book/docs/index.rst`; let `geometric-product` open by pointing back
   at it; fix `orthogonal.rst`'s credit.
4. Redraw the edge; add the Lean twin and its `twin:` tag; run
   `python tools/check_proof_graph.py`.
5. Update `tasks/reference/teaching-order-and-dependencies.md` and
   `tasks/reference/book-outline.md`. Gates: the format gate, `make test`,
   `make check-notebooks`, and `make docs` where a book page or figure changed;
   `make ci-local` before the merge request. `make lean` for the new theorem.
