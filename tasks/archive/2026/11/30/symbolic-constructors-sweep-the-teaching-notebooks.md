# Sweep the teaching and demo notebooks to the symbolic constructors

**Done:** 2026-11-30; asked for on 2026-11-29 by William Emerison Six
<billsix@gmail.com> as the follow-up to the reference notebooks, and started on the
maintainer's instruction of 2026-11-30 to work through the tasks discussed

**Related:**
`tasks/archive/2026/11/29/symbolic-constructor-to-replace-repeated-symbol-setup-in-notebooks.md`

## What was asked

The 18 reference notebooks build their symbolic vectors with
`G.symbolic_vector(prefix="p")`. The other notebooks declared each symbol and assembled
each vector by hand. Move the ones that read better in the short form; leave the ones
that teach the long form or work with single coordinates throughout.

## What was done

- **24 notebooks converted** (281 lines removed, 168 added): `bootstrap-product`,
  `bootstrap-projection-from-product`, `bootstrap-rotation-from-product`,
  `bootstrap-rotation-from-projection`, `displayg2areas`, `displayg3measures`, `dual`,
  `dual-3d`, `geometric-product`, `orthogonal`, `plotting-a-table`,
  `product-from-projection`, `projection`, `projection-rejection-3d`, `proof-cross`,
  `proof-projection`, `proof-projection-3d`, `reflection`, `reflection-3d`,
  `relative-graph-paper`, `rotate`, `rotation-from-vectors`, `vector-addition`,
  `vectors-as-number-lines`. In each, a vector `a: Vector = Scalar(a_1) * e_1 + …` whose
  coordinates are named nowhere else in the code became
  `a: Vector = G.symbolic_vector(prefix="a")`, its symbol declarations went, and its
  plot-value pairs became `*values_for(a, [...])`.
- **The rule that decided each vector** is mechanical: a vector keeps the long form when
  any of its coordinate symbols appears in another line of code. So a converted notebook
  can still hold a long-form vector beside a short one.
- **Left in the long form on purpose**, not offered to the codemod: `defining-g2` (it
  teaches how a symbolic vector is built) and the six notebooks whose code uses single
  coordinates on most lines (`frame-qr-2d`, `frame-qr-3d`, `bootstrap-rotation`,
  `one-dimension`, `proof-rotate-from-a-to-b`, `proof-reciprocal-frame`).
- **Left in the long form by the rule**, because their code names coordinates: every
  hand-built vector in `bootstrap-projection`, `displayvectorcalc`,
  `geometry-from-vectors`, `levels-of-abstraction`, and some vectors in
  `bootstrap-product`, `bootstrap-projection-from-product`,
  `bootstrap-rotation-from-projection`, `geometric-product`, `product-from-projection`,
  `proof-cross`, `proof-projection-3d`, `rotate`.
- **The codemod** that converted the reference notebooks matched module-qualified names
  (`g3.Vector`, `g3.Scalar`). It was extended to the bare names the teaching notebooks
  import (`Vector`, `Scalar`, `e_1`, `Vector.e_1`), to add `G` to the notebook's
  `from gacalc.g2 import …`, and to add `values_for` to whichever of `gacalc.nbdisplay`
  and `gacalc.nbplotutils` the notebook imports from. A second run changes nothing. It
  was removed at archive.
- A blank line before a cell marker, lost where a removed declaration block ended a
  cell, was restored.
- `tasks/reference/demo-and-book-notebooks.md` no longer says the teaching notebooks use
  the long form.

## Options considered and what was decided

- **Which notebooks?** (a) Every notebook, including the ones that work with single
  coordinates, each such coordinate rebuilt with `sympy.Symbol("p_1", real=True)`;
  rejected, since a notebook that names coordinates on most lines reads worse that way.
  (b) The mechanical rule above plus the seven exclusions the task named; **chosen** (by
  the agent, as the task's own guidance; the maintainer gave no further instruction).
- **Prose.** The sentences that introduce the vectors ("have symbolic coordinates", "the
  symbols are declared real") stay true of the constructor and were left as they are.

## Verification

All 24 notebooks format, lint, type-check (ty and pyright) and execute, with the same
number of figures as before. The full gates and the book build were run at the end of
the overnight batch.
