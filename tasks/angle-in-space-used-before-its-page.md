# The angle between vectors in space is used before the page that defines it

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

## BLUF

Part II uses the cosine of the angle between two vectors in space before
`angle-in-any-dimension` (the last page of Part II) says what that angle is: `dual-3d`
proves "both cosines are zero", and `proof-cross` states the cross product's length as
`|a| * |b| * sin(θ)`. In the plane the angle comes from `product-from-projection`'s
`eq-angle-measure`, which needs a picture to turn in. Done means no Part II page uses an
angle in space before the book has defined it.

## Context

- Found by the proof dependency graph review:
  `tasks/reference/teaching-order-and-dependencies.md` ("Known gaps in the teaching
  order"). The graph has no node for "the angle in space" before
  `angle-in-any-dimension`, so `tools/check_proof_graph.py` cannot see the gap.
- `book/docs/angle-in-any-dimension.rst` defines the angle from a right triangle (needs
  only lengths, projection and rejection); only its last section ("More than two
  vectors") uses `frames-qr`.
- The Lean side has no gap: `Trig.lean` defines the cosine and sine by the dot and wedge
  formulas in 𝒢₂ and 𝒢₃, and `GnG2G3.lean` shows they are the triangle's angle.
- Teaching order of Part II (`book/docs/index.rst`): `three-dimensions`,
  `blade-square-sign`, `projection-rejection-3d` (with `proof-projection-3d`,
  `proof-cross`), `dual-3d`, `reflection-3d`, `frames-qr`, `angle-in-any-dimension`.

## Plan

1. Decide the fix (open question 1).
2. Make the change, update `book/docs/proof-dependencies.dot` (arrows from the angle
   node to the pages that now use it), and run `python tools/check_proof_graph.py` and
   `make docs`.

## Open questions

1. Which fix: (a) move `angle-in-any-dimension` to right after
   `projection-rejection-3d`'s child pages (before `dual-3d`), with its last section
   pointing forward to `frames-qr` for the height; (b) keep the order and have `dual-3d`
   state its result as dot products being zero (the orthogonal test of `orthogonal`,
   `eq-orthogonal`) with no cosine, and drop the sine from `proof-cross`'s goal; or (c)
   leave it and say on those pages that the angle in space is defined later?
   Recommendation: (a), since the page needs only projection, rejection and the product
   in space, all taught before `dual-3d`.
