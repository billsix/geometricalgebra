# Replace the generated `Scalar` with `G.from_real` (`G1.from_real`, `G2.from_real`, …)

**Status:** proposed — needs go-ahead (open questions; scope first)

**Priority:** 5

**Difficulty:** 7

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

The maintainer prefers `Gn.from_real(x)` to the generated `Scalar(x)` and asked to
remove `Scalar` from the generated code, writing `G1.from_real`, `G2.from_real`, and so
on instead. `Scalar` is more than a constructor, so the first step is to settle what
goes. Done means the agreed spelling is the only one in the generated modules, the
library, tests, notebooks and book, with a CHANGELOG entry flagged breaking.

## Context

- What `Scalar` is now: the generator's grade-0 type in every algebra
  (`TypeSpec("Scalar", ((),), n, TypeKind.SCALAR)`, `tools/gen_specialized.py:3974`; 195
  mentions there). Grade-0 results are typed `Scalar` (`-> Scalar` returns, overloads
  such as `Scalar.wedge(Scalar) -> Scalar`), and the `CLAUDE.md` convention writes a
  symbolic coefficient as `Scalar(s_1) * e_1` so pyright does not type the product as
  `sympy.Expr` (`tasks/reference/pyright-sympy-coefficient-typing.md`).
- `from_real` is a classmethod on `MultiVectorBase` (`src/gacalc/base.py:760`) returning
  `Self`: `G.from_real(3)` is a general `G`, `Scalar.from_real(3)` a `Scalar`, and
  `Gn.from_real` the general `Gn`. It raises on a graded type without a scalar part.
- 303 `Scalar(` uses outside the generated files; 228 `.from_real(` uses.
- History to read first: `tasks/archive/*/*/*/per-algebra-scalar-types.md`,
  `consider-renaming-scalar-to-real.md`, `class-one-replaces-scalar-one.md`,
  `scalar-product-typing-overloads.md`, `graded-scalar-constructors-silent-drop.md`, and
  `tasks/reference/scalar-vs-real-naming.md`.

## Open questions

1. Scope: (a) remove the grade-0 type itself, so grade-0 results become the general `G`
   and lose their precise type, or (b) keep the type and replace only the construction
   spelling, so code writes `G2.from_real(s_1)` where it now writes `Scalar(s_1)`?
   Recommendation: (b), unless the type itself is what you want gone. Under (a) every
   `-> Scalar` overload needs a new return type.
2. The coefficient convention: `G2.from_real(s_1) * e_1` gives a general `G`, while
   `Scalar(s_1) * e_1` gives a `Vector` under the overloads. Accept the general type
   there, or keep `Scalar` for that one use?
3. `G1`, `G2` in your message: the general class is named `G` in each module
   (`g2.G.from_real`). Mean `g2.G.from_real`, or rename the classes `G1`, `G2`, …?
