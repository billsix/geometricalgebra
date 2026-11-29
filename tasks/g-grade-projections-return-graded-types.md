# `G`'s grade projections return the graded type

**Status:** go-ahead given 2026-11-29 (William Emerison Six <billsix@gmail.com>, 2026-11-29); not started
**Priority:** 5
**Difficulty:** 4
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)

## BLUF

On the general multivector class `G` of the generated modules (`gacalc.g1`, `g2`, `g3`), `r_vector_part(r)`,
`even_part()` and `odd_part()` are declared to return `G`. The graded classes already do better: on `Vector`,
`Bivector` and `Versor`, `r_vector_part` has one overload per grade and returns `Scalar`, `Vector`, `Bivector`
or `Trivector`. Give `G` the same, in annotation and at runtime. Done = `g3.G(...).r_vector_part(1)` is a
`g3.Vector` for pyright, ty and `isinstance`; the notebooks that call these methods still execute; the change
is in `CHANGELOG.md` as a changed return type; `make format`, `make check-notebooks`, `make test` pass.

## Context

- The classes are generated: change `tools/gen_specialized.py`, never `src/gacalc/g2.py` or `g3.py`
  (`tasks/reference/code-generator-architecture.md`). The graded classes' overloads are the pattern to copy;
  the generator's docstring table calls the method `rvp`.
- Today, read from `src/gacalc/g3.py` on 2026-11-29: `G.r_vector_part(self, r: int) -> G`,
  `G.even_part(self) -> G`, `G.odd_part(self) -> G`. What class they return at runtime was not checked; that
  is step 1.
- Convention already in the graded classes: a grade the value cannot have comes back as a zero `Scalar`
  (`Vector.r_vector_part(2) -> Scalar`).
- Callers on 2026-11-29: about ten notebooks (`displaymv`, `reference-grade-projection`,
  `reference-even-odd-parts`, `displayg2`, `displayg3`, `defining-g2`, `levels-of-abstraction`,
  `three-dimensions`, `displayg3measures`, `displayrotations`, `reference-wedge-product`), plus the tests.
- Related, parked, and not the same job: `tasks/typing-base-return-types-redesign.md` (the return types on
  the shared base class `MultiVectorBase`).

## Plan

1. Check what the three methods return at runtime on `G` in each dimension.
2. Generate on `G`: `r_vector_part` overloads per grade (`Literal[0] -> Scalar`, `Literal[1] -> Vector`, …,
   `int ->` the general type); `even_part() -> Versor`; `odd_part() ->` the class holding the odd grades where
   one exists (in the plane that is `Vector`; in space the odd part is a vector plus a trivector, which has no
   class, so it stays `G`).
3. Make the runtime match: construct the graded class.
4. Re-execute the calling notebooks; where one annotated a result as `G`, tighten the annotation.
5. `CHANGELOG.md`: a changed return type is a breaking change for a consumer.

## Open questions

None.
