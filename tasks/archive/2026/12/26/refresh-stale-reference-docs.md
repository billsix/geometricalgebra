# Reference docs corrected against the code

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §1.1, §1.2, §2.2 F18

The review listed about forty places where a reference doc was stale or said something
the code contradicts. Each was read beside the code and corrected. One part was not done
and has its own task (last section).

## Rewritten

- **`tasks/reference/galgebra-comparison.md`** went from 406 lines to a capability table
  of 23 rows and a link to github.com/pygae/galgebra, as decided. gacalc's column was
  read from `src/gacalc/` and galgebra's from its 0.6 source; three of the old doc's
  claims about galgebra were wrong and are corrected in the table (it has no grade
  involution or Clifford conjugate, and its `inv` handles only a multivector whose
  square or product with its reverse is a scalar). The research it replaces is in the
  file's git history. Three docs that cited it by row number cite rows by name.
- **`tasks/reference/lean-ga-proof-architecture.md`**: 42 modules; 𝒢₂'s product split is
  in `G2.lean`; frames and the general-n algebra are recorded as covered in every place;
  the coverage count is 29 HAS and 2 PARTIAL of 31 rows; two table cells cut at a `|`
  were restored (one from git history, one from the theorems).
- **`tasks/reference/book-outline.md`**: `proof-rotate` has a companion notebook, no
  notebook is a stub, the preview is in Part I's list, and a paragraph mdformat had
  mangled is rewritten.

## Corrected claims

- `lean-for-gacalc.md`: the gate is described as it runs (`lake build --wfail`, the
  axioms check), not as planned; no test count; the "add URLs" note is gone.
- `proofs/README.md` and the two Lean docs name the one open item, the general inverse
  in Python (`tasks/general-inverse-in-python-decision.md`).
- `code-generator-architecture.md`: file sizes, the dataclass flags, `Odd` in the
  registry. `generated-product-typing.md` and `graded-subspaces-vs-subalgebras.md`:
  `Odd` is emitted for every `n >= 3`.
- `design-decisions.md`: the generator annotates parameters and `cse` temporaries; the
  dot of two vectors is `a.dot(b).scalar_part()`; the Python floor is 3.15; the
  `pgzero_gl` sentence no longer says a final type is subclassed.
- `transform-and-composable-function-layer.md`: two factories use the shared rotor
  factory, not four; the line-to-line maps are listed.
- `book-and-docs-pipeline.md`: `api.rst`'s modules, seven scene helpers, where
  `TABLE_CELL_WIDTH` lives. `frames-qr-and-reciprocal-frames.md`: the 3D symbolic tests
  are marked `slow`. `generated-algebra-generation-cost.md`: the gate is
  `make test-all-dims`; module sizes. `gl-toolkit.md`: thirteen shaders.
  `python-coding-standard-gacalc.md` and a `Makefile` comment: the notebooks are in the
  `ty` gate. `pyright-sympy-coefficient-typing.md`: basedpyright is the pinned checker.
  `high-school-geometry-objects.md`: `rejected_away_from`.
- Status lines: `pseudoscalar-square-sign.md`, `scalar-vs-real-naming.md`,
  `symbolic-equality.md`, `numeric-symbolic-mode.md`, `reduction-to-natural-basis.md`,
  `unit-bivector-and-rotors.md`, and the "Last updated" headers of `design-decisions.md`
  and `generated-product-typing.md`.
- `type-annotation-exemptions.md`: the count is 104 rows in 25 files, split into
  classified-out, vendored, listed and 16 unclassified rows. The 16 are named in
  `tasks/low-code-cleanups-and-licence-headers.md`.

## Links and damage

- 21 `[[slug]]` links in five docs are repo-root paths.
- The two orphans are linked: `emacs-lsp-setup.md` from `CLAUDE.md`,
  `gn-product-structure-options.md` from `geometric-product-associativity.md`.
- mdformat damage repaired in `contraction-and-dot-definitions.md`,
  `equality-chain-layout.md`, `book-outline.md` and `book-and-docs-pipeline.md`.

## Decisions harvested

Each was confirmed in its archived task first: the four-part test for keeping a Lean
theorem (`lean-ga-proof-architecture.md`, "Program decisions"); push a release tag on
its own and the two rotation helpers deliberately not restored (`design-decisions.md`);
no widgets (`demo-and-book-notebooks.md`). "A label prints its constants' values" was
already in `function-notation.md`.

## Already fixed by earlier tasks of this batch

The retired-rule passages (§1.1), `CLAUDE.md` (§1.2, §2.2), `Gn` equality, the exception
`i(a, b)` raises, and the coding-standard citations.

## Not done

The six passages that narrate history in present-state docs (§1.2) are longer rewrites
and are `tasks/reference-docs-history-narration.md`, proposed. It also holds the
colour-rule lead, which no archived task records as a decision.

## Checked

`python tools/check_lean_arch_doc_names.py` ran; each Lean name written into the doc
exists in `proofs/GacalcProofs/`. The format gate passed. One test file gained two
annotations (`tests/test_degenerate_input.py`).
