# Rename "standard position" to the natural basis, everywhere

**Status:** proposed — needs go-ahead (and answers to the open questions)

**Priority:** 4

**Difficulty:** 6

## BLUF

Stop calling the construction "reduction to standard position" and word it in terms of
the natural basis, in every tracked file, archived tasks included (William Emerison Six
<billsix@gmail.com>, 2026-12-26). Done means no "standard position" is left in any
wording or identifier, apart from what the open questions below exempt, and the gates
pass.

## Context (read first)

- Theme doc: `tasks/reference/reduction-to-standard-position.md`.
- Code: `src/gacalc/standardposition.py` (`project_sp`, `reject_sp`, `rotation_from_to`,
  `in_plane`), `tests/test_standardposition.py`,
  `proofs/GacalcProofs/{StandardPosition,StandardPosition2D,CrossStandardPosition}.lean`.
- **The two terms are not synonyms.** The natural (standard) basis is the set `e_1`,
  `e_2`, `e_3`. "Standard position" is a placement: the figure after rotating it so one
  vector lies along `e_1`. "Rotate `b` to standard position" cannot become "rotate `b`
  to natural basis"; each sentence needs rewording.
- The book already says "natural basis" for `e_1`, `e_2`
  (`book/docs/geometric-product.rst`, `tasks/reference/book-outline.md`). `frame.py` and
  two pages or docs about frames say "standard basis" for the same thing.

## Size

578 hits in 142 tracked files (the vendored Emacs tree excluded), counted across line
breaks on 2026-12-26.

| Area | Hits |
| -- | -- |
| `tasks/archive/` | 164 |
| `tasks/reference/` | 91 |
| `tasks/review/` | 87 |
| `proofs/` | 78 |
| `notebooks/` | 44 |
| `book/docs/` | 43 |
| open tasks | 20 |
| `src/` | 19 |
| `CLAUDE.md`, `CHANGELOG.md`, `README.md` | 19 |
| `tests/`, `book/figures/` | 13 |

The count does not include the `SP` / `_sp` abbreviation (`project_sp`, `reject_sp`,
`projectSP`, `rejectSP`, `alignSP`, `unalignSP`, their derived theorem names, and the
figures `book/figures/epix/sp1.py` to `sp5.py`).

## Proposed wording (not yet agreed)

| Now | Becomes |
| -- | -- |
| "reduction to standard position" | "reduction to the natural basis" |
| "rotate `b` to standard position" | "rotate `b` onto `e_1`" |
| "`b` in `a`'s standard position" | "`b` measured with `a` rotated onto `e_1`" |
| module `standardposition`, `StandardPosition*.lean` | `naturalbasis`, `NaturalBasis*.lean` |
| suffix `_sp` / `SP` | `_nb` / `NB` |

## Plan

1. Save the discovery command and its hit list under
   `tasks/adhoc/rename-standard-position-to-natural-basis/`. Search across line breaks:
   six hits wrap between "standard" and "position".
2. Rename identifiers and files with `git mv`: module, tests, Lean files and the imports
   in `proofs/GacalcProofs.lean`, notebook variables such as `by_standard_position` and
   the `standard_position` function in
   `notebooks/bootstrap-rotation-from-projection.py`, figures and their `.rst`
   references, `book/docs/api.rst`, and the reference doc's file name.
3. Reword the prose by hand, sentence by sentence, then fix every pointer to a renamed
   file.
4. `CHANGELOG.md` `[Unreleased]`: the public module and function names change, which is
   breaking (0.3.0, so the next release is a minor bump).
5. Verify: the search finds only the exempted hits; `make format`, `make test`,
   `make check-regions`, `make check-notebooks`, `make lean`, `make docs`.

## Open questions

1. Is the wording in "Proposed wording" right, in particular "onto `e_1`" for the
   sentences about placement?
2. Do the code names change too (module, functions, Lean files and theorems), which
   breaks anyone importing `gacalc.standardposition`?
3. Do the dated review records under `tasks/review/` (87 hits) stay as they are? They
   are frozen by convention; recommended: leave them.
4. Do released `CHANGELOG.md` entries keep the old names? Recommended: yes, since those
   releases shipped them.
