# Verified two Hestenes and Sobczyk citations: the reverse's sign by grade, and the sum of grade parts

**Status:** complete

**Completed:** 2026-12-31

**Created:** 2026-12-31 (asked for by William Emerison Six <billsix@gmail.com>)

## What was asked

Two citations the Lean proofs rest on had never been read from the book. The maintainer
read both from his hardcover copy on 2026-12-31.

## What the book says

| Statement, in this project's notation | Equation | Page | Outline entry |
| -- | -- | -- | -- |
| `A = ⟨A⟩₀ + ⟨A⟩₁ + ⟨A⟩₂ + …`, a multivector is the sum of its grade parts | 1.9 | 3 | `sum-of-grade-parts` (added) |
| `⟨Ã⟩_r = (-1)^(r * (r - 1) / 2) * ⟨A⟩_r`, the reverse's sign for each grade | 1.19 | 5 | `reverse-sign-by-grade` (now verified) |

Equation 1.19 is the definition of the reverse, and the sign is part of it; the formula
is not discussed on its own. So `src/gacalc/base.py`'s "page 5, equation 1.19" for
`reverse` was right and was not changed.

## What the agent had guessed, and got wrong

That the sign by grade was equation 1.20, with 1.19 being only the reverse of a product
of vectors. It also doubted page 3 for equation 1.9, because the outline puts the
grade-part notation on page 4. Both guesses were from memory, with no copy of the book.
One answer had to be asked twice: asked for equation 1.9's page, the maintainer first
answered "page 5", which was about 1.19.

## What changed

`tasks/sources/hestenes-sobczyk.toml`: `reverse-sign-by-grade` carries number 1.19 and
`page_verified = true`; `sum-of-grade-parts` is a new entry, number 1.9, page 3,
verified; the header comment says so.

## Still owed, tracked elsewhere

- "eq. 1.19" in the doc comments of `reverse` in `G1.lean`, `G2.lean` and `G3.lean`:
  `tasks/archive/2026/12/31/lean-chains-from-gn-to-coordinates.md`, "Known flaws".
- "p. 3, eq. 1.9" in the decomposition theorems when they are stated:
  `tasks/archive/2026/12/31/lean-chain-shared-links.md` already asks for it.
- Page 8 (parity) and equations 3.1 and 3.2 (page 27) are still unverified:
  `tasks/hestenes-sobczyk-bibliography-and-pages.md`.
