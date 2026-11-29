# Notebooks: one call for a symbolic vector, in place of the repeated symbol setup

**Status:** proposed — needs go-ahead (an investigation first; it reports before any notebook changes)
**Priority:** 4
**Difficulty:** 5
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)

## BLUF

Most notebooks open with ten or more lines that declare sympy symbols and assemble a symbolic vector from them,
and the student reads that block again in every notebook. Find out whether one call, such as the existing
`symbolic_multivector` followed by a grade projection, or a new constructor that takes the letter ("a", "b"),
can replace it. Done = a written recommendation with a before/after of one notebook, the maintainer's decision,
and, if approved, the constructor plus the sweep over the notebooks with the usual gates passing.

## The request (2026-11-29, the maintainer's words)

> take a look at stuff like this [the block below], and see if it could be better to just call the symbolic
> multivector method or whatever, and call a grade on it, so that we don't have to have the student see the code
> to create symbolic versions over and over again. You could parameterize the beginnings like "a" or "b" I think.

```python
p_1: sympy.Symbol
p_2: sympy.Symbol
p_3: sympy.Symbol
w_1: sympy.Symbol
w_2: sympy.Symbol
w_3: sympy.Symbol
p_1, p_2, p_3, w_1, w_2, w_3 = sympy.symbols("p_1 p_2 p_3 w_1 w_2 w_3", real=True)
p: g3.Vector = (
    g3.Scalar(p_1) * g3.e_1 + g3.Scalar(p_2) * g3.e_2 + g3.Scalar(p_3) * g3.e_3
)
w: g3.Vector = (
    g3.Scalar(w_1) * g3.e_1 + g3.Scalar(w_2) * g3.e_2 + g3.Scalar(w_3) * g3.e_3
)
p
```

## Context (facts checked 2026-11-29)

- Size: 116 `sympy.symbols(` calls across 56 files in `notebooks/`.
- `MultiVectorBase.symbolic_multivector(n, prefix)` exists (`src/gacalc/base.py`; the generated `g2`/`g3`
  classes carry it with `n` optional). It cannot be dropped in as is, for four reasons:
  1. its symbols are named `a0, a1, …` by blade position, so in space the bivector coefficients are `a4…a6`,
     where the book writes `a_1, a_2, a_3` for a vector and `B_{12}` and so on for a bivector;
  2. the symbols are not created with `real=True`, which the notebooks rely on for simplification;
  3. it returns a general multivector, and whether `.grade(1)` on it is typed `g3.Vector` for pyright and ty
     has to be checked;
  4. the notebooks use the symbols themselves afterwards: the plot values are a list of `(symbol, number)`
     pairs for `nbdisplay.at_values`, and hand-written coordinate forms are built from `a_1`, `b_2`.
- Every binding in a notebook is annotated (`tasks/reference/demo-and-book-notebooks.md`), which is why the
  block above is as long as it is.
- The first notebooks a student meets teach how a symbolic vector is built; those should keep the long form
  once.

## What to investigate

1. A constructor on the graded classes, for example `g3.Vector.symbolic("p")`, giving
   `p_1 * e_1 + p_2 * e_2 + p_3 * e_3` with real symbols, and the matching ones for `Bivector`, `Scalar`,
   `Rotor`. It is generated code: change the generator, not `g2.py`/`g3.py`
   (`tasks/reference/code-generator-architecture.md`).
2. How the notebook then names a coordinate for the plot values and the hand forms. Candidates: unpack from the
   vector (`p_1, p_2, p_3 = p.coefficients()`), let `at_values` take a vector and its numbers
   (`(p, (1, 0.5, 0))`), or recreate the symbol by name with `sympy.Symbol("p_1", real=True)`.
3. Whether the short form reads better to a student or hides something they need; compare one reference
   notebook and one teaching notebook before and after.
4. Which notebooks keep the long form on purpose.

## Open questions

None until the investigation reports.
