# Reference docs still taught retired rules and cited names that were gone

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §1.1, §2.1 F10

Several `tasks/reference/` docs told an agent to do what the project had since
forbidden, or cited code that no longer existed. Each was rewritten to state the present
rule and name the present code.

## What changed

- **The subtraction check.** `tasks/reference/book-notebook-teaching-style.md` said in
  four places that a check is both sides and a subtraction that shows 0. Each now says a
  check is a chain of equalities (`show_equal`), as its own rule 14 and `CLAUDE.md` do.
- **Matplotlib in the explorations.** The same doc and
  `tasks/reference/demo-and-book-notebooks.md` said the explorations draw with
  `gacalc.nbplotutils`. Both now say every notebook draws with live ePiX.
- **`show_equal` in reference notebooks.** `demo-and-book-notebooks.md` asked a
  reference notebook to show a hand-written form's equality with `show_equal`, against
  its own rule a few lines above. It now says the equality is asserted in the page's
  test and not shown.
- **Kinds of notebook.** `demo-and-book-notebooks.md` (title and heading) and
  `notebooks/README.md` now say four kinds and one standalone notebook, as `CLAUDE.md`
  does; the README gained the preview's entry.
- **`decrease_grade`.** Renamed to `BladeDictionaryEntry.reduce_grade` in seven
  reference docs and in `notebooks/displaymv.py`'s prose.
  `tasks/reference/geometric-product-associativity.md` now lists the method's five arms
  and its default. `tasks/reference/gn-product-structure-options.md` shows today's
  method in "What the code does today" and keeps the old name only in "What it used to
  do", where it quotes commit `ca31ce5`.
- **Lean names.** The paragraph on `CrossNaturalBasis.lean` in
  `tasks/reference/reduction-to-natural-basis.md` named nine theorems that were never
  declared. It was rewritten from the file's declarations, and now says what the file
  proves: the reduction for the cross product only, with projection and rejection
  reduced in `NaturalBasis.lean`. `tasks/reference/lean-for-gacalc.md` cited `dot_symm`;
  the theorem is `dot_comm`.
- **Generator names.** `construct_type_self` (removed from `tools/astbuild.py`) is gone
  from `code-generator-architecture.md` and `design-decisions.md`; `odd3_extras` is
  `odd_extras`; `ScalarN` is `Scalar` in four docs.

## Checked and left alone

The review listed eight cited paths as missing. Seven are citations of another
repository's files and say so (epix-mirror's and modelviewprojection's archived tasks,
modelviewprojection's `tasks/reference/gl-and-imgui-gotchas.md`); the eighth,
`proofs/definitions` in `tasks/reference/book-outline.md`, is the phrase "OpenStax
proofs/definitions", not a path.

## Verification

`git grep -n decrease_grade -- tasks/reference notebooks` finds only the "What it used
to do" block. Every Lean name in the rewritten paragraph was read from
`proofs/GacalcProofs/CrossNaturalBasis.lean` and `NaturalBasis.lean`. The format gate
passed.
