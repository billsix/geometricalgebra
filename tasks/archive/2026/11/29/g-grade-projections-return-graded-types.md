# `G`'s grade projections return the graded type

**Done:** 2026-11-29 (requested by William Emerison Six <billsix@gmail.com>)

## What was asked

During the symbolic-constructor work the maintainer asked whether the generated classes
could return the correct type for each grade, and then to implement it in the same
batch.

## What was found

On the general class `G` of `g1`, `g2`, `g3`, `r_vector_part`, `even_part` and
`odd_part` were declared to return `G` and did return a `G` at runtime, holding only the
selected grades. The graded classes already returned graded types.

## What was done

- **Generator** (`tools/gen_specialized.py`, `generate_class`): `G.r_vector_part`
  constructs the grade's own class and has one `Literal` overload per grade
  (`0 -> Scalar`, `1 -> Vector`, `2 -> Bivector`, `3 -> Trivector`; any other `int` is
  typed `MultiVectorBase`). A grade the algebra does not have gives the zero `Scalar`,
  as on the graded classes. `G.even_part()` returns `Versor` (`Scalar` in `g1`);
  `G.odd_part()` returns `Vector` in `g1` and `g2` and `Odd` in `g3`. The values equal
  the old ones.
- **One suppression:** `G.r_vector_part`'s implementation carries
  `# ty: ignore[invalid-method-override]`, because `MultiVectorBase.r_vector_part`
  declares `-> Self`. Making the base declaration true is the parked
  `tasks/typing-base-return-types-redesign.md`.
- **Notebooks whose annotations assumed `G`:** `displayg2`, `displayg3`,
  `displayg3measures` (their `a_vec: G = G.symbolic_multivector(...).r_vector_part(1)`
  is now annotated `Vector`; one wedge in `displayg3` is annotated `Bivector`).
- `CHANGELOG.md`: a BREAKING entry under Changed.
  `tasks/reference/code-generator-architecture.md` notes it.

## Verification

Test added in `tests/test_graded.py`. The demo notebooks that call these methods were
executed. `entrypoint/format.sh`, `pyright notebooks/`, `pytest -m "not slow"` and the
full book build passed.
