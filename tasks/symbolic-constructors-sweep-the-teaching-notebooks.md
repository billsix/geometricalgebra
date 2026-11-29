# Sweep the teaching and demo notebooks to the symbolic constructors

**Status:** proposed — needs go-ahead (the maintainer asked for this follow-up on 2026-11-29, to be decided
after seeing the reference notebooks)
**Priority:** 5
**Difficulty:** 4
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)
**Depends on:** `tasks/archive/2026/11/29/symbolic-constructor-to-replace-repeated-symbol-setup-in-notebooks.md`
(done: the constructors and the sweep of the 18 reference notebooks)

## BLUF

The 18 reference notebooks build their symbolic vectors with `g3.G.symbolic_vector(prefix="p")` and its
siblings. The other notebooks, about 38 of them, still declare each symbol and assemble each vector by hand.
Move the ones that read better in the short form; leave the ones that teach the long form or work with single
coordinates throughout. Done = each remaining notebook is either converted or listed here with the reason it
keeps the long form, and `make format`, `make check-notebooks`, `make test`, `make docs` pass.

## Context

- Find them: `bash -c "grep -lc 'sympy.symbols(' notebooks/*.py"` and exclude `reference-*.py`.
- Keep the long form, at least: `defining-g2` (it teaches how a symbolic vector is built) and the notebooks
  whose prose and code use single coordinates on most lines (counted 2026-11-29: `frame-qr-2d` 57 lines,
  `bootstrap-rotation` 31, `frame-qr-3d` 22, `one-dimension` 18, `proof-rotate-from-a-to-b` 16,
  `proof-reciprocal-frame` 15).
- A notebook that needs one coordinate by name after using the constructor writes
  `sympy.Symbol("p_1", real=True)`: a symbol made again with the same name and assumptions is the same symbol.
- Plot values: `nbdisplay.values_for(p, [2, 0.5, 0])`.
- The codemod that converted the reference notebooks is
  `tasks/adhoc/symbolic-constructor-to-replace-repeated-symbol-setup-in-notebooks/use_symbolic_constructors.py`.
  It handles vectors only and leaves alone any vector whose coordinates are used by name; it is reusable here,
  and is removed when this task is archived.
- Notebook rules: `tasks/reference/demo-and-book-notebooks.md`.

## Open questions

1. Go ahead, after looking at the converted reference notebooks?
