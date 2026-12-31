# Verify two Hestenes and Sobczyk citations: the reverse's sign by grade, and the sum of grade parts

**Status:** blocked

**Blocked on:** the maintainer reading two equations in his hardcover copy (five
minutes)

**Recheck:**
`grep -n -A3 'id = "reverse-sign-by-grade"' tasks/sources/hestenes-sobczyk.toml`;
cleared when it shows `page_verified = true`

**Priority:** 8

**Difficulty:** 1

**Created:** 2026-12-31 (asked for by William Emerison Six <billsix@gmail.com>,
2026-12-31)

## BLUF

Two citations the Lean proofs now lean on were never read from the book: the equation
that gives the reverse's sign for each grade, and the equation that writes a multivector
as the sum of its grade parts. This task says what each equation states, where the agent
thinks it is, and what to change once the maintainer has looked. Done when both entries
in `tasks/sources/hestenes-sobczyk.toml` are `page_verified = true` and every citation
of them carries the page and number he read.

## Context

- The outline of the book is `tasks/sources/hestenes-sobczyk.toml`; its header says
  which pages were read from the maintainer's copy on 2026-12-30. The rules (own words
  only, never the book's statement of an equation) are in the
  external-source-outlines.md reference document of
  github.com/billsix/runClaudeInContainer.
- The agent has no copy of the book. Everything under "what the agent thinks" below is
  from memory of the book's first section and may be wrong; that is why this task
  exists.
- The older task `tasks/hestenes-sobczyk-bibliography-and-pages.md` still has page 8
  (parity) and equations 3.1 and 3.2 (page 27) unverified. They are not part of this
  task, but the same sitting with the book can close them.

## Citation 1: the reverse's sign for each grade

- **What the equation states, in this project's notation:** the reverse of a multivector
  keeps its grade-`r` part up to a sign, and the sign depends only on `r`:
  `⟨Ã⟩_r = (-1)^(r * (r - 1) / 2) * ⟨A⟩_r`. So grades 0 and 1 keep their sign, grades 2
  and 3 change it, grades 4 and 5 keep it.
- **Why it matters:** `reverse` in `proofs/GacalcProofs/G1.lean`, `G2.lean` and
  `G3.lean` is now defined as exactly this, written out: `⟨a⟩₀ + ⟨a⟩₁ − ⟨a⟩₂ − ⟨a⟩₃`.
  The definition's doc comment cites the book for it.
- **What is cited today:** the outline entry `reverse-sign-by-grade`, page 5,
  `page_verified = false`, no equation number. The page was copied from the entry
  `reverse` (page 5, verified), because `src/gacalc/base.py`'s `reverse` docstring says
  "page 5, equation 1.19".
- **What the agent thinks:** page 5 is right. The number is probably **1.20** (possibly
  printed with a letter, 1.20a), not 1.19. From memory, the reversion is introduced by
  its rules numbered 1.17 (the reverse of a product, of a sum, of a scalar, of a
  vector), then the reverse of a product of vectors as the same vectors in the opposite
  order, and after that the statement with the sign `(-1)^(r(r-1)/2)` for the grade-`r`
  part. If so, `base.py`'s "equation 1.19" is the product-of-vectors one, which is what
  that docstring's first sentence describes, and the sign by grade is the next number.
- **What to look for:** on page 5, the displayed equation containing the exponent
  `r(r − 1)/2`.

## Citation 2: a multivector is the sum of its grade parts

- **What the equation states, in this project's notation:**
  `A = ⟨A⟩₀ + ⟨A⟩₁ + ⟨A⟩₂ + …`, the sum over every grade `r` of the grade-`r` part. -
  **Why it matters:** it is the first step of every chain that breaks a product down
  (`tasks/lean-chain-shared-links.md`), and the book page on the product starts from it
  (`tasks/book-geometric-product-by-grades-then-distribution.md`). - **What is cited
  today:** the maintainer gave it as "page 3 equation 1.9" in conversation on
  2026-12-31. The outline has no entry for it; its header says only that grades are
  introduced on page 3, with the grade-`r` part on page 4. The Lean theorems
  (`Gn.sum_gradePart`, `rVectorPart_complete`) cite nothing. - **What the agent
  thinks:** page 3 and 1.9 agree with its memory of the book, with one doubt: the header
  puts the grade-`r` part's notation on page 4, and an equation written with `⟨A⟩_r`
  would be expected at or after the page that introduces the notation. So it may be page
  4, or 1.9 may be written with another notation for the parts (`A_r` with a bar). -
  **What to look for:** equation 1.9, and which page it is printed on.

## What the agent does with the answers

1. `tasks/sources/hestenes-sobczyk.toml`: set `reverse-sign-by-grade` to the page read,
   `page_verified = true`, and add its number under the equations listing; add an entry
   `sum-of-grade-parts` with its page and number; correct the header comment.
2. `src/gacalc/base.py`, the `reverse` docstring: keep or correct "equation 1.19", and
   cite the sign's own equation for the sentence about the sign.
3. The doc comments of `reverse` in the three Lean files, and of the decomposition
   theorems once `tasks/lean-chain-shared-links.md` has stated them: page and number.
4. `/source-coverage hestenes-sobczyk` for the two entries; the format gate; one commit.

## Questions for the maintainer

1. On page 5, what is the number of the equation with the exponent `r(r − 1)/2`, and is
   it on page 5?
2. Is `src/gacalc/base.py`'s "page 5, equation 1.19" for `reverse` the equation that
   reverses a product of vectors, or something else?
3. Which page is equation 1.9 printed on, and does it state the sum of the grade parts?
