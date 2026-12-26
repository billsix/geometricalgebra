# Name the basis vectors (time, distance), in printing and in plots

**Status:** in progress (steps 1, 2 and 4 built 2026-12-26; step 3 awaits a display
check)

**Priority:** 4

**Difficulty:** 6

## BLUF

Let a user name `e_1`, `e_2`, … (for example "time" and "distance"), so that printed
LaTeX, local variables and every plot's axis labels use those names. Done means the four
steps below have landed.

## Context (read first)

- `set_blade_symbols` in `src/gacalc/base.py` already renames blades in printed LaTeX:
  one map for the whole session, display only, one entry per blade (`e_12` needs its
  own). `notebooks/displayvectorcalc.py` uses it for i, j, k;
  `tests/test_blade_symbols.py` pins it.
- `set_basis_names` (same file) names the basis vectors; printed LaTeX and the ePiX
  figures follow it (a basis blade typed into a figure label goes through
  `base.with_basis_names`). The graphers' axis labels follow it in code; only a look at
  them on a real display remains (step 3).
- Unit asides already exist as plain text examples: `gram_fe = e_1`, `mol_fe = e_2` in
  `notebooks/displaymv.py` and `displayg2.py`.
- epix-mirror needs no change: `epix.label` takes any LaTeX string.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-26)

- Names only ("time", "distance"), not units (seconds, meters).
- Local variables are named after them (`time = e_1`, `distance = e_2`). `CLAUDE.md`'s
  "No local aliases" rule carries that exception.
- All plots.
- One set of names at a time, for now.
- Notebook cells are always run in order. So the names may be changed partway through a
  notebook, provided what follows builds its own values and functions.
- `notebooks/everything-in-2d.py` gets examples: relative number lines stacked
  vertically, `f(x) = m * x + b`, and temperature conversion (step 4).

## Steps

- [x] 1. Names and printing:
  `tasks/archive/2026/12/26/named-basis-vectors-step-1-printing.md`
- [x] 2. ePiX figures:
  `tasks/archive/2026/12/26/named-basis-vectors-step-2-epix-figures.md`
- [ ] 3. Graphers: `tasks/named-basis-vectors-step-3-graphers.md`
- [x] 4. Examples in the 2D notebook:
  `tasks/archive/2026/12/26/named-basis-vectors-step-4-2d-notebook.md`

## Changing the names later in a session

Calling `set_blade_symbols` again replaces the map. With cells run in order, a change
shows only where something made before it is used after it: an old value prints under
the new names (it stores no names), an old function keeps its old label (`proj_a`,
`R_a^b` are labelled when made), and a local such as `time` is still `e_1`. Tests and
doctests share the map, so each resets it.

Two sets of names at once is the large change: each value or algebra would have to carry
its names through every operation of the generated classes.

## Out of scope

Units and dimensional checking. The algebra will rotate a "time" component into a
"distance" one, which has no physical meaning; nothing here prevents that.
