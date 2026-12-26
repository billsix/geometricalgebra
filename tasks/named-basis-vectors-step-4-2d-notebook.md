# Named basis vectors, step 4: examples in the 2D notebook

**Status:** proposed — needs go-ahead and answers to the open questions

**Priority:** 4

**Difficulty:** 4

**Part of:** `tasks/named-basis-vectors.md`

**Depends on:** steps 1 and 2, for the named labels. The number lines themselves do not.

## BLUF

`notebooks/everything-in-2d.py` shows basis names at work: `f(x) = m * x + b` on
relative number lines stacked vertically, and temperature conversion. Done means the
section runs, its figures use the names, and each claim has its **Why** and **Check**.

## What exists (researched 2026-12-26)

- `notebooks/one-dimension.py` does `f(x) = m * x + b`: a table, one row on two number
  lines, all rows stacked, then `f = T_b ∘ S_m` on three relative number lines. Its
  figures are in `epixscene/figures/one_dimension.py`; the drawing helpers
  (`relative_lines_scene`, `relative_number_line`, `count_across`) are in
  `epixscene/line_scene.py`. Line names are plain `text` arguments.
- Temperature is in github.com/billsix/Programming3DComputerGraphics:
  `assignments/demo02/vec1.py` and `book/docs/ch02.rst`, "Temperature Conversion". It
  has `celsius_to_kelvin = translate(273.15)`,
  `fahrenheit_to_celsius = scale(5/9) ∘ translate(-32)`, and the rest by inverse and
  composition. Three conversions there are left for students to write.
- The 2D notebook has no translate or scale function yet, and its figures are in
  `epixscene/figures/everything_in_2d.py`.

## Plan

1. A section after "Vectors", using only what that section has: `S_m`, `T_b`, both
   inverses, and `f = T_b ∘ S_m`, all along `e_1`.
2. The table, then the stacked rows, then the relative number lines.
3. Temperature as three relative number lines (Celsius, Fahrenheit, Kelvin), one reading
   counted straight across them; conversions by composition and inverse.
4. A time and distance example with the names set.

## Open questions

1. Celsius, Fahrenheit and Kelvin are three number lines along the same `e_1`, but one
   set of names holds one name for `e_1`. Should each line's name be its own figure text
   (recommended), with the basis names used only in the time and distance example?
2. In the time and distance example, `m * x + b` takes a time and gives a time. To get a
   distance out, should the slope be the multivector `speed * time⁻¹ * distance`, so the
   product turns the time axis onto the distance axis (recommended), or should the two
   number lines simply be labelled "time" and "distance"?
3. Should the temperature conversions that the graphics book leaves as exercises be
   written out here? Recommended: yes, this notebook is your reference.
