# `Gn` geometric product: move `decrease_grade` and the entry-to-multivector helper onto `BladeDictionaryEntry`

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

**Done:** 2026-12-04, in the overnight batch, on branch `overnight-2026-12-04` (commit
24b114e0).

## What was done

`Gn._geometric_product` (`src/gacalc/gn.py`) defined two helpers inside itself:
`decrease_grade`, which reduced a concatenated index tuple to a signed canonical blade,
and `blade_dictionary_entry_to_multivector`, which only returned `b.as_multivector()`.

- The reduction became the public method `BladeDictionaryEntry.reduce_grade()`, a
  `match` over the blade tuple (empty, singleton, equal head pair, out-of-order pair,
  ordered pair) with a doctest per case.
- The one-line helper was removed; the product calls
  `BladeDictionaryEntry(blade=(*blade_left, *blade_right), coefficient=scalar_left * scalar_right).reduce_grade().as_multivector()`.
- `CHANGELOG.md` `[Unreleased]` lists the method under Added.

## Decisions

- **Name: `reduce_grade`.** The task suggested `decrease_grade` or `canonical()`; the
  maintainer chose `reduce_grade`, since the method reduces the grade ("it's grade
  reducing, correct? might that be a better name, 'reduce_grade', rather than
  'canonical'"; William Emerison Six <billsix@gmail.com>, 2026-12-04).
- **A module-level method, not a nested helper**: it is a natural operation of the type
  it works on, with doctests (the "What earns pulling code into its own function" rule
  of github.com/billsix/runClaudeInContainer
  `tasks/reference/code-style-conventions.md`).
- The `case _:` default kept only for ty stays, tracked by
  `tasks/archive/2026/12/07/remove-match-defaults-kept-only-for-ty.md`.

## Verification

`make test` passed (1449 tests); `make format` passed on the branch with the formatting
task's commits after it. `Gn`'s behaviour did not change (`tests/test_multivector.py`,
`tests/test_conformance.py`).
