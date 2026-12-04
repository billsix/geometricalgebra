# Replace the generated `Scalar` with `G.from_real` (`G1.from_real`, `G2.from_real`, …)

**Status:** ready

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
4. How `Vector` is kept: the generator gives each general class `G` its own `from_real`
   returning that module's `Scalar`, so `g2.G.from_real(s_1) * e_1` is typed `Vector`
   through `Scalar`'s `__mul__` overloads. `G.from_real(x)` then returns a `Scalar` at
   run time too: a breaking change, flagged in the CHANGELOG (William Emerison Six
   <billsix@gmail.com>, 2026-12-04). The other option, writing `Scalar.from_real(s_1)`
   with no generator change, was declined.

## Plan constraints

- **gacalc's own code calls `cls.from_real` where `cls` may be `G`, and those calls must
  keep producing a `G`.** Today: `MultiVectorBase.one()` (`src/gacalc/base.py`,
  `return cls.from_real(1)`), the coercion helper that ends `return cls.from_real(x)`
  (`base.py`, near line 4211), `product + type(product).from_real(scale)` in the versor
  builder (near line 3589), and `type(self).from_real(n)` in `__mul__`/`__rmul__` (near
  lines 1096 and 1130). With the override, `G.one()` would become a `Scalar` while typed
  `Self`. Give those calls a constructor that keeps the class
  (`cls.from_blade_dict({(): x})`, or a private `Self`-returning helper), and list
  `git grep -n "from_real(" -- src tools` again after the change for any new one.
- Check the override with basedpyright (the gate after
  `tasks/remove-match-defaults-kept-only-for-ty.md` moves it): a classmethod narrowing
  `Self` to a sibling class may be reported as an incompatible override; suppress it
  narrowly at the site, with the reason, if so.
- The one downstream user is github.com/billsix/Programming3DComputerGraphics; its
  follow-up is that repo's `tasks/check-gacalc-g-from-real-returns-scalar.md`.
