# `Gn` geometric product: move `decrease_grade` and the entry-to-multivector helper onto `BladeDictionaryEntry`

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 2

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

`Gn._geometric_product` (`src/gacalc/gn.py:301`) defines two helpers inside itself that
operate on a `BladeDictionaryEntry` (a blade and its coefficient, `gn.py:55`):
`decrease_grade` (reduce a concatenated index tuple to a signed canonical blade) and
`blade_dictionary_entry_to_multivector`. The maintainer wants both on the class. Done
means `BladeDictionaryEntry` has a canonicalizing method, the product calls it and
`as_multivector()` directly, and `make test` and `make format` pass.

## Context

- `blade_dictionary_entry_to_multivector(b)` only returns `b.as_multivector()`, a method
  the class already has, so that helper goes away and its call becomes
  `.as_multivector()`.
- `decrease_grade` recurses on the entry (a `match` over the blade tuple: empty,
  singleton, equal head pair, out-of-order pair, ordered pair), so it reads as a method
  `entry.decrease_grade()` (or a name for what it does, such as `canonical()`), with a
  doctest per case. The shared rule nests a one-caller helper inside its caller; a
  helper that is a natural operation of the type it works on, with a doctest, is the
  module-level case of that rule (github.com/billsix/runClaudeInContainer
  `tasks/reference/code-style-conventions.md`, "What earns pulling code into its own
  function").
- Its `case _:` default exists only for ty:
  `tasks/remove-match-defaults-kept-only-for-ty.md`.
- `Gn` is the slow reference oracle; behaviour must not change
  (`tests/test_multivector.py`, `tests/test_conformance.py`). The method is public on a
  public NamedTuple; add a CHANGELOG `[Unreleased]` entry under Added.
- The name: `BladeDictionaryEntry` is the class (the maintainer called it
  "BladeDictionary"); there is no separate `BladeDictionary` class.
