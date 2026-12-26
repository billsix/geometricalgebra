# `Gn`: structural equality, sympy floats from float input, mutable constants

**Status:** approved 2026-12-26; not started

**Priority:** 4

**Difficulty:** 5

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.2 F15

## BLUF

`Gn` differs from the generated classes in ways a user meets as wrong answers: `==` is
structural, a float magnitude comes back as a sympy `Float`, the module's basis
constants can be rebound, and the constructor stores a non-canonical key. Done means
`Gn` agrees with g2 and g3 on each, with conformance tests.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- Reproduced in the container:
  `Gn.from_real((x + 1)**2) * e_1 == Gn.from_real(x**2 + 2*x + 1) * e_1` is `False` (the
  same in g2 is `True`); `is_scalar`, `is_vector` and the zero tests use `==`.
- `(3.0*gn.e_1 + 4.0*gn.e_2).magnitude()` is a sympy `Float`, against "float-in,
  float-out" in `CLAUDE.md`.
- `gn.e_5.coefficient_of_blade = {…}` rebinds a shared constant; `Gn({(2, 1): 1})`
  stores the key as given.
- `measure.signed_content` on `Gn` raises for a dependent pair where its docstring
  promises 0 (`src/gacalc/measure.py`).
- Read first: `tasks/reference/symbolic-equality.md`, `numeric-symbolic-mode.md`,
  `blade-dict-interchange.md` (its line 122 says `__eq__` simplifies, which is true only
  of the generated classes).
- `tests/test_conformance.py` is where g2, g3 and `Gn` are held to one behaviour.

## Plan

1. Conformance rows first, failing: equality of equal-but-unsimplified values, float
   magnitude type, a dependent pair's signed content.
2. Give `Gn` the `__eq__` the generated classes have; check the cost on the slow
   symbolic tests.
3. Keep floats as floats in `magnitude`; canonicalize or reject keys in the constructor;
   freeze the class or its constants.
4. `CHANGELOG.md`: equality and the frozen class are breaking for `Gn` users.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
- `Gn` is made immutable, as the generated classes are; a breaking change, recorded in
  the changelog.
