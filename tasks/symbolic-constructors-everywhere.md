# Symbolic vectors come from a constructor, in notebooks, tests and examples alike

**Status:** in progress

**Priority:** 2

**Difficulty:** 3

**Created:** 2026-12-19 (William Emerison Six <billsix@gmail.com>)

## BLUF

The page `notebooks/angle-in-any-dimension.py`, written 2026-12-19, declares a sympy
symbol per coordinate and assembles each vector by hand, although
`tasks/reference/demo-and-book-notebooks.md` has said since 2026-11-29 that a symbolic
vector comes from a constructor. Done means every hand-built symbolic vector whose
coordinates are not used by name is built by a constructor, a tool lists any that
remain, and the reference doc states the rule for all code, not only for the reference
notebooks.

## Context

- The constructors: `G.symbolic_vector(prefix="p")` and its siblings in the generated
  `src/gacalc/g2.py` and `src/gacalc/g3.py`; for the dimension-free `Gn`,
  `Gn.symbolic_multivector(n, prefix)` in `src/gacalc/base.py`, whose grade-1 part
  (`.r_vector_part(1)`) is the vector `prefix_1 * e_1 + … + prefix_n * e_n`. Every
  symbol they make is declared real.
- The rule and its exceptions: `tasks/reference/demo-and-book-notebooks.md` ("Symbolic
  vectors come from the constructors"). The earlier sweep:
  `tasks/archive/2026/11/30/symbolic-constructors-sweep-the-teaching-notebooks.md`. It
  left whole notebooks alone when most of their code named single coordinates, so
  vectors in them whose coordinates are never named stayed hand-built.
- What the maintainer asked (2026-12-19): find the reference document, update it so this
  does not happen again, and fix every instance in the codebase where coefficients are
  made by hand "in cases where we clearly don't need to".

## Plan

1. A scan, `tasks/adhoc/symbolic-constructors-everywhere/find_hand_built_symbolic.py`:
   every assignment whose value is a sum of `symbol * e_i` terms, the symbols bound from
   `sympy.symbols` or `sympy.Symbol` in the same file, in code and in doctest examples.
   A hit is **clear** when each symbol is named `<prefix>_<i>` for its basis vector and
   is used nowhere but in such sums.
2. Convert the clear hits. Leave a hit where a coordinate is used by name, where the
   symbol's name is not `<prefix>_<i>` on a page that shows it, and where the page
   teaches the assembly (`notebooks/defining-g2.py`).
3. Promote the scan to `tools/` and name it in the reference doc and in `CLAUDE.md`.
4. Gates: format, the test suite, and the book build for the changed notebooks.
