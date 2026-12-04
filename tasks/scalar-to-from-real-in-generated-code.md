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

## Decisions

1. Scope (b): the grade-0 type stays; only the way code builds a value changes (William
   Emerison Six <billsix@gmail.com>, 2026-12-04).
2. The general classes keep their name `G`; code writes `g2.G.from_real(x)`, not a
   renamed `G2` (William Emerison Six <billsix@gmail.com>, 2026-12-04).
3. A requirement: `Scalar(s_1) * e_1` is typed `Vector` today, and the new spelling must
   keep that type. If it cannot, this task stops (William Emerison Six
   <billsix@gmail.com>, 2026-12-04).

## Open questions

1. How to keep `Vector`: `from_real` is a classmethod on `MultiVectorBase` returning
   `Self`, so `G.from_real(s_1)` is typed `G`, and `G` has no `__mul__` overloads of its
   own (it inherits `MultiVectorBase.__mul__ -> Self`), so `G * Vector` is `G`. The
   graded `Scalar` class carries the overload `__mul__(Vector) -> Vector`. Options under
   discussion with the maintainer: (a) `Scalar.from_real(s_1) * e_1`: already typed
   `Vector`, no generator change; the spelling changes, the class name stays. (b) the
   generator gives `G` a `from_real` override returning `Scalar` (the generator already
   overrides `from_real` per type: graded types without a scalar part return
   `NoReturn`); `g2.G.from_real(3)` would then be a `Scalar` at run time as well, a
   breaking change.
