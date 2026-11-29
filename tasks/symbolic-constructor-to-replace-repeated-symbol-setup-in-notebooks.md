# Notebooks: one call for a symbolic vector, in place of the repeated symbol setup

**Status:** go-ahead given 2026-11-29; decisions below; in progress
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

## Investigation result (2026-11-29)

Measured and prototyped; no notebook or library file was changed.

- **Size.** 56 notebooks declare 442 symbols on 441 `name: sympy.Symbol` lines, before the `sympy.symbols(...)`
  call and the line that assembles each vector. In most of the 18 reference notebooks the symbols are used for
  nothing else except the list of plot values.
- **"Symbolic multivector, then take a grade" does not work as hoped.** `g3.G.symbolic_multivector(prefix="p")`
  returns the general type `G`, and its grade projection `r_vector_part(1)` also returns `G`, not
  `g3.Vector`. So `p.projected_onto(...)`, the typed products and the display of a vector would all change.
  Its symbols are also `p0 … p7` by blade position and not real.
- **A constructor on each graded class works.** Prototype (a free function over the class's own constructor
  parameters, run in the image): `symbolic(g3.Vector, "p")` gives `g3.Vector` with `p_1, p_2, p_3`;
  `symbolic(g3.Bivector, "B")` gives `B_{12}, B_{13}, B_{23}`; a versor gets `R_0, R_{12}, …`. All symbols
  real. The LaTeX display is the same as today's.
- **A symbol made again by name is the same symbol.** `sympy.Symbol("p_1", real=True)` equals the coefficient
  inside the constructed vector, and the vector equals the hand-assembled one. A notebook that needs one
  coordinate by name can therefore still get it.
- **Plot values need no symbols.** Iterating a vector yields its coefficients, so
  `list(zip(p, [2, 0.5, 0]))` is already the `(symbol, number)` list that `at_values` takes.

## Recommendation

Add a generated classmethod `symbolic(prefix)` to every graded class of `g1`, `g2`, `g3` (and the `gn`
equivalent), and a small `nbdisplay.values_for(p, [2, 0.5, 0])` so the plot-value cell reads plainly. The block
in the request becomes:

```python
p: g3.Vector = g3.Vector.symbolic("p")
w: g3.Vector = g3.Vector.symbolic("w")
p
```

and its plot values:

```python
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [2, 0.5, 0]),
    *values_for(w, [0.25, -0.75, 1.5]),
]
```

Sweep the reference notebooks and the later teaching notebooks to this form. Keep the long form in the
notebooks that teach how a symbolic vector is built (`defining-g2`, the first of the bootstrap pages) and in
the ones whose prose works with individual coordinates on nearly every line (`frame-qr-2d`, 57 such lines;
`bootstrap-rotation`, 31; `frame-qr-3d`, 22).

Costs: a public API addition (`CHANGELOG.md`), a generator change
(`tasks/reference/code-generator-architecture.md`; never edit `g2.py`/`g3.py` by hand), new generated
doctests, and a diff across roughly 40 notebooks that must each be re-executed.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-11-29)

- The constructors go on the general class `G`, as a family beside `symbolic_multivector`:
  `g3.G.symbolic_vector(prefix="p")`, and the same for scalar, bivector, trivector, versor. Each returns its
  graded class. This supersedes the `g3.Vector.symbolic("p")` spelling in the recommendation above; the reason
  is that one spelling then works in `g1`, `g2`, `g3` and, later, `gn`. Only one spelling is offered.
- Symbols are numbered by blade and real: `p_1, p_2, p_3`; `B_{12}, B_{13}, B_{23}` (braces, so the
  subscript renders as two digits).
- `symbolic_multivector` is renumbered the same way and made real, flagged as a breaking change in
  `CHANGELOG.md`.
- The sweep covers the 18 reference notebooks first. The rest is its own task:
  `tasks/symbolic-constructors-sweep-the-teaching-notebooks.md`.
- Typed grade projections on `G` are a separate task: `tasks/g-grade-projections-return-graded-types.md`.
