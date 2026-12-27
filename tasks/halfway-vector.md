# A public halfway vector, for lighting

**Status:** proposed — needs go-ahead and the answers below

**Priority:** 3

**Difficulty:** 3

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-27: "if
geometricalgebra doesn't have a way to make a halfway vector, make a task in
geometricalgebra to make it ... we do have a way to calculate it for the sandwich
product, but for graphics, I need a halfway vector for lighting".

**Wanted by:** github.com/billsix/Programming3DComputerGraphics
`tasks/interesting-geometry-scene.md` and `tasks/lighting-types-and-visualization.md`
(Blinn-Phong: the vector halfway between the direction to the light and the direction to
the eye).

## BLUF

gacalc has no function that returns the halfway vector of two vectors. The formula
exists only inside a derivation and in callers that write it out by hand. Add one public
method, use it where the formula is written out today, and release it so that the
graphics course can compute Blinn-Phong's `H` from `L` and `V` with gacalc. Done means
the method exists on every vector type with doctests, the hand-written copies call it,
its Lean twin is named, and `CHANGELOG.md` has the entry.

## Context

Checked 2026-12-27 on `master`, gacalc 0.3.0 (`git grep -i` for `halfway`,
`half_vector`, `bisect` over `src`, `tests`, `notebooks`).

- **No public method.** `MultiVectorBase` has `normalize` and `versor_from_vectors`, but
  nothing that returns the bisector.
- **The formula is in a docstring only.** `MultiVectorBase.versor_from_vectors`
  (`src/gacalc/base.py`) derives the versor from `h = |b| * a + |a| * b`, then returns
  `b * a + |a| * |b|` without ever building `h`.
- **Written out by hand in three places:**
  - `tests/test_right_triangle.py`, `test_bisector_makes_equal_angles`;
  - `notebooks/everything-in-2d.py`, the binding `h` under the half-angle versor;
  - `src/gacalc/epixscene/figures/everything_in_2d.py`, `half_vector`, which takes `h`
    as a parameter from its caller.
- **In GLSL only for lighting:** `src/gacalc/gl/lit_surface.frag` computes
  `H = normalize(L + V)`. No Python code can compute the same vector, so a visualization
  that draws `H` has nothing to call.
- **Lean already has it:** `bisector` in `proofs/GacalcProofs/Versor2D.lean` (𝒢₂) and
  `proofs/GacalcProofs/Rotation3D.lean` (𝒢₃), with `cos_between_bisector` in
  `proofs/GacalcProofs/RightTriangle.lean` (it makes equal angles with both vectors).
- **The book explains it:** `book/docs/bootstrap-rotation-from-product.rst` and
  `book/docs/rotation-from-vectors.rst`.

Read first: `CLAUDE.md` on the generated modules (`g*.py` are generated; the method goes
on `MultiVectorBase` in `src/gacalc/base.py`, or in the generator if it needs a precise
`Vector -> Vector` type), and `tasks/reference/generated-product-typing.md`.

## The two forms

For `a` and `b` of different lengths these point the same way, and differ in length:

| Form | Formula | Length | Square roots |
| -- | -- | -- | -- |
| the one the sandwich derivation uses | `\|b\| * a + \|a\| * b` | `2 * \|a\| * \|b\| * cos(θ/2)` | two |
| the one lighting uses | `(â + b̂)` normalized | 1 | three |

Lighting passes unit vectors and wants a unit result, so it needs the second. The first
stays exact for symbolic vectors longer, which is why the versor derivation uses it.
`a + b` alone is the halfway direction only when `|a| = |b|`.

## Plan

1. Add the method on `MultiVectorBase` beside `versor_from_vectors`, with the checks
   that method already makes: both arguments are vectors (`require_rotation_endpoints`),
   and opposite vectors are an error (`require_not_opposite`), since their bisector is
   the zero vector and names no direction.
2. Doctests: `e_1` and `e_2` give the direction of `e_1 + e_2`; lengths do not change
   the direction (`e_1` and `3 * e_2`); equal angles with both arguments; opposite
   vectors raise. One lighting example: `L` and `V` in, `H` out, and `N · H`.
3. Tag the test with its twins (`GacalcProofs.G2.bisector`, `GacalcProofs.G3.bisector`).
4. Replace the three hand-written copies listed in Context with the call. Leave the
   docstring derivation in `versor_from_vectors`, and have it name the method.
5. `CHANGELOG.md` `[Unreleased]`, under Added. Not breaking.
6. Gates: `make format`, `make type-check`, `make test`, and `make ci-local` before the
   merge request.

The three forms (`CLAUDE.md`, "Every piece of math comes in three forms"): the Lean
definition and its equal-angles theorem exist, and the book's two rotation pages already
derive the unnormalized form, so this task adds the Python and cites the others. A unit
`bisector` in Lean is written only if question 1 picks the unit form and the maintainer
wants its twin.

Not in this task: any change to `lit_surface.frag`, and the release that the graphics
course would pin (the maintainer tags and publishes).

## Open questions

1. Which result should the method return: (a) the unit halfway vector, as lighting
   wants, or (b) `|b| * a + |a| * b`, as the versor derivation writes it, with the
   caller normalizing? (Recommended: (a), with (b) reachable as a second method only if
   question 2 says so.)
2. Should the unnormalized form `|b| * a + |a| * b` also be public, so that the
   notebook, the test and the figure call it by name? (Recommended: yes; it is the one
   whose symbolic form the book prints.)
3. What name: `a.halfway_to(b)`, `Vector.halfway_vector(a, b)` as a classmethod like
   `versor_from_vectors`, or `angle_bisector`? (Recommended: a classmethod
   `halfway_vector(a, b)`, the lighting term, with `angle_bisector` for the unnormalized
   one if question 2 is yes.)
