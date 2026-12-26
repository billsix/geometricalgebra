# Notebooks: one call for a symbolic vector, in place of the repeated symbol setup

**Done:** 2026-11-29 (requested and decided by William Emerison Six <billsix@gmail.com>)

## What was asked

> take a look at stuff like this \[eleven lines declaring six symbols and assembling two
> vectors\], and see if it could be better to just call the symbolic multivector method
> or whatever, and call a grade on it, so that we don't have to have the student see the
> code to create symbolic versions over and over again. You could parameterize the
> beginnings like "a" or "b" I think.

## What was found

- 56 notebooks declared 442 symbols on 441 `name: sympy.Symbol` lines.
- "Symbolic multivector, then take a grade" did not give a vector:
  `G.symbolic_multivector(...)` and its `r_vector_part(1)` both returned the general
  type `G`, with symbols `p0 … p7` numbered by position and not real. (The grade
  projection now returns the graded type:
  `tasks/archive/2026/11/29/g-grade-projections-return-graded-types.md`.)
- A symbol made again by name with the same assumptions is the same symbol, and
  iterating a vector yields its coefficients, so neither single coordinates nor plot
  values need the declarations.

## Decisions (the maintainer, 2026-11-29)

- A family of classmethods on the general class `G`, beside `symbolic_multivector`, and
  no second spelling on the graded classes: one spelling then works in `g1`, `g2`, `g3`
  and can later be added to `gn`.
- Symbols named by blade and real: `p_1, p_2, p_3`; `B_{12}, B_{13}, B_{23}`, braced so
  the subscript renders as two digits.
- `symbolic_multivector` renamed the same way and made real, as a flagged breaking
  change.
- The 18 reference notebooks first; the rest is
  `tasks/archive/2026/11/30/symbolic-constructors-sweep-the-teaching-notebooks.md`.

## What was done

- **Library** (generated; the change is in `tools/gen_specialized.py`,
  `symbolic_factory_defs`): `G.symbolic_scalar`, `symbolic_vector`, `symbolic_bivector`,
  `symbolic_trivector`, `symbolic_versor`, `symbolic_odd`, each present where the
  dimension has that type and each returning it. The scalar coefficient is `p_0`, or the
  bare prefix when it is the type's only coefficient.
  `MultiVectorBase.symbolic_multivector` (`src/gacalc/base.py`) and the generated one
  use the same names.

- **`gacalc.nbdisplay.values_for(value, numbers)`**: the plot-value pairs of one
  symbolic value.

- **The 18 reference notebooks**, by the codemod
  `tasks/adhoc/symbolic-constructor-to-replace-repeated-symbol-setup-in-notebooks/use_symbolic_constructors.py`
  (kept for the follow-up sweep,
  `tasks/archive/2026/11/30/symbolic-constructors-sweep-the-teaching-notebooks.md`): 538
  lines removed, 132 added. The block in the request is now

  ```python
  p: g3.Vector = g3.G.symbolic_vector(prefix="p")
  w: g3.Vector = g3.G.symbolic_vector(prefix="w")
  ```

- **Kept in the long form:** the plane sections of `reference-projection-rejection` and
  `reference-reflection`, whose hand-written forms use `a_1`, `b_2` by name; and the
  symbols that are not vector coordinates (`theta`, `m`, `m_1 … m_3`).

- **Two notebooks needed a second plot-value list**, because a vector must now exist
  before a list names it: `reference-dot-product` (`values_with_v`) and
  `reference-projection-rejection` (`values_with_q`), each with a one-line Markdown
  lead-in.

- **Rule** for reference notebooks: `tasks/reference/demo-and-book-notebooks.md`.
  Generator note: `tasks/reference/code-generator-architecture.md`. `CHANGELOG.md`: two
  Added entries, one BREAKING.

- **Not done:** the same family for `gacalc.gn`, which has no graded classes to return.

## Verification

Tests added in `tests/test_graded.py`. All 18 reference notebooks executed.
`entrypoint/format.sh`, `pyright notebooks/`, `pytest -m "not slow"` and the full book
build passed.
