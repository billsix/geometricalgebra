# State the conditions the proof pages and notebooks leave out

**Status:** approved 2026-12-26; not started

**Priority:** 5

**Difficulty:** 3

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.4 F13

## BLUF

Several pages claim a result for "every" vector where the construction fails for some (a
vector along `e_3`, a parallel pair, the zero vector). Done means each page and notebook
states its condition where the claim is made, and says what happens outside it.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- `notebooks/proof-projection-3d.py` (near 38, 262) and
  `book/docs/proof-projection-3d.rst`: step 1 raises when `a` lies along `e_3`.
- `notebooks/proof-cross.py` (near 39, 273) and `book/docs/proof-cross.rst`: the same,
  and `b` must not be parallel to `a`.
- `book/docs/proof-rotate.rst`: divides by `|x|` without the zero vector (the bootstrap
  page does address it).
- `notebooks/dual-3d.py:322-335`: for parallel `a` and `b` the dual is zero and the
  cosine raises.
- `notebooks/reference-rotation.py` (near 45, 236): `R = b * a + |a| * |b|` is zero for
  opposite vectors; `reference-inverse.py:32` omits "nonzero".
- LEADs to read before acting: `angle-in-any-dimension.py:114`,
  `projection-rejection-3d.py`, `reflection-3d.py:289`.
- Not here: the clockwise frame in `frame-qr-2d.py` is
  `tasks/frame-qr-2d-q-flips-for-a-clockwise-frame.md`.
- How the reduction handles its excluded cases:
  `tasks/reference/reduction-to-natural-basis.md`.

## Plan

1. For each site, run the excluded case in the container to confirm what happens.
2. State the condition in the sentence that makes the claim; where the proof can cover
   the excluded case by another route, say which.
3. Check each Lean theorem the page names carries the same hypothesis.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
