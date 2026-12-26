# Named basis vectors, step 1: names and printing

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 4

**Part of:** `tasks/named-basis-vectors.md`

**Next:** `tasks/named-basis-vectors-step-2-epix-figures.md`

## BLUF

One call names the basis vectors, and every printed value and function label uses the
names. Done means the call exists, is tested, and a notebook shows it with `time` and
`distance`.

## Plan

1. Add the call in `src/gacalc/base.py` on top of `set_blade_symbols`, taking the plain
   names in order (`"time"`, `"distance"`); proposed name `set_basis_names`. Give a way
   to ask for one vector's current LaTeX, for steps 2 and 3, and a way to reset.
2. Higher blades print from the names, as the book writes them, a product of the basis
   vectors (`time * distance`), with no entry of their own.
3. Check `latex_visible_length` still breaks long lines correctly with long names.
4. A notebook example with `time: Vector = e_1` and `distance: Vector = e_2`, every
   binding typed.
5. Tests beside `tests/test_blade_symbols.py`, resetting the map after each;
   `CHANGELOG.md` `[Unreleased]`.
