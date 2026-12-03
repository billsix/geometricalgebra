# Reference notebooks: lookup only, without the cells that show two things are equal

**Done:** 2026-11-30, asked for the same day by William Emerison Six <billsix@gmail.com>

**Rule:** `tasks/reference/demo-and-book-notebooks.md` ("A reference page states; it
does not demonstrate")

## What was asked

The 18 reference notebooks (`notebooks/reference-*.py`) were scoped as lookup pages, yet
13 of them held 37 cells that demonstrated an identity by showing a difference cancel to
zero. The maintainer did not want those on a reference page ("I don't care to see things
cancel to know they are equal"). The checks came from the archived rule "Hand-written
forms are checked, not trusted"
(`tasks/archive/2026/11/29/reference-notebooks-per-operation-replace-cheat-sheets.md`):
they guarded hand-written formulas against being wrong.

## What was done

- **All 37 `show_difference` cells are gone from the pages**, and the term-by-term
  expansion (`show_mult`) from `reference-geometric-product`. Each sentence that
  introduced a check now states the identity, where short as a formula, and ends with
  where it is proved.
- **The guard moved to the test suite:** `tests/test_reference_notebook_identities.py`,
  one test per page (13 tests, 37 assertions), each assertion under a comment naming the
  heading it guards.
- **Where a section would have shown nothing**, the page shows an equivalent call's
  output instead (decision 3): `w.dot(cross)`, `(v * turn).simplified()`, `height`,
  `w.reflected_across(p)`, `b * a`, `R_space.reverse()`, `v * g2.e_12`, the two
  contractions, `w.signed_volume(p, q)`.
- **The rule** is in `tasks/reference/demo-and-book-notebooks.md`, with one line in
  `CLAUDE.md`.
- No heading was removed, so `book/docs/reference-card.rst` is unaffected.

## Identities without a proof

Seven statements carry the placeholder `(proof: to be written)`; the maintainer expected
none. Each is asserted by the test suite, so it is checked, not proved:

| Page | Statement |
| -- | -- |
| `reference-dot-product` (plane, vector and bivector) | `v . B` is `v` turned a quarter turn times the number in `B` |
| `reference-dot-product` (space, vector and bivector) | `w . (p ^ q) = (w . p) * q - (w . q) * p` |
| `reference-projection-rejection` (plane) | the rejection is one number times `a` turned a quarter turn |
| `reference-reciprocal-frame` (space) | the first reciprocal vector is `q x w` over the signed volume |
| `reference-rotation` (quarter turn) | `v.rotate_90_degrees()` is `v * e_12` |
| `reference-scalar-product-contractions` (plane and space) | a vector contracted into a bivector is their dot product |
| `reference-wedge-product` (three vectors) | the sign of `w ^ p ^ q` against `w.signed_volume(p, q)`; the squares are proved |

Proofs cited that are definitions, not theorems, in the Lean development: the cross
product as the dual of the wedge (`cross`), the reflection in a plane (`reflectPlane`).
The citations name the definition.

## Findings

- `reference-exponential` takes `theta` positive; with a merely real `theta` the
  exponential's output keeps `Abs(theta)` and the identity does not simplify. The test
  uses a positive symbol, as the page does.
- The count this task started from was first written as "37 on `master` plus two from
  the figure batch"; 37 was the total, counted from a working tree that already held the
  batch.
- How it was done: a one-shot codemod listing, per page, the cell, the new prose and the
  code that replaces the check; removed at archive.

## Verification

The 13 changed notebooks format, lint, type-check and execute; the new tests pass; the
full gates and the book build were run at the end of the overnight batch (recorded in
the last task archived that night).

## Options considered and what was decided

Decided by William Emerison Six <billsix@gmail.com>, 2026-11-30; each item lists every
option that was on the table.

1. **What replaces a removed check on the page?**
   - (a) The identity stays as one formula line in Markdown, with a link to the teaching
     page or Lean theorem that proves it. **Chosen**, with the maintainer's addition:
     where there is no proof yet, put a placeholder in; there should not be any such
     case.
   - (b) The identity goes too, unless it is the page's defining formula. Rejected.
2. **Where does the correctness check go?**
   - (a) Into the test suite, one assertion per hand-written formula. **Chosen**: the
     formulas stay guarded and the reader does not see the guard.
   - (b) A hidden cell in the notebook. Rejected.
   - (c) Nowhere. Rejected.
3. **May a page show the output of an equivalent form beside the operation's own
   output** (for example `R.reverse()` and then `b * a`)?
   - (a) No, only the operation's own call and output. Rejected.
   - (b) Yes, where the equivalent form is a gacalc call a reader might want.
     **Chosen.**
4. **Where does the rule live?**
   - (a) In the reference-notebook rules of
     `tasks/reference/demo-and-book-notebooks.md`, with one line in `CLAUDE.md`.
     **Chosen** (the maintainer left the choice to the recommendation).
   - (b) A new reference doc for reference notebooks alone. Rejected: the rules for
     these pages are already in that doc, and a second home would split them.
5. **Term-by-term expansions** (`show_mult` on `reference-geometric-product`):
   - (a) Remove them as lesson content. **Chosen.**
   - (b) Keep them, since that page is where the product rules are looked up. Rejected.
6. **The two checks the figure batch added** (`a * rej_a(b)` against `a ^ b` on
   `reference-magnitude`; the squared parts against the squared lengths on
   `reference-geometric-product`):
   - (a) Leave them for this task, so the figure batch stays as specified. **Chosen.**
   - (b) Have the figure batch drop them before it is merged. Rejected.

Earlier choices:

- **Demonstrating by cancellation** is what the pages did. Rejected by the maintainer,
  2026-11-30: "I don't care to see things cancel to know they are equal."
- **Where the task was made:** on its own branch, apart from the figure batch, as asked.
  Both are merged into `master` now, so the work starts from `master`.
