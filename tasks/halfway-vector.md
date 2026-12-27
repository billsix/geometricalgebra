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

## Lean: what exists and what this task adds

Checked 2026-12-27. The unnormalized `bisector` is defined in both algebras, and
`cos_between_bisector` proves that it makes equal angles with its two vectors. **The
unit halfway vector that lighting uses has no Lean definition and no theorem.** Add, in
𝒢₂ and 𝒢₃ (a new file `proofs/GacalcProofs/HalfwayVector.lean`, imported by the root
module):

- `halfwayVector a b`, defined as
  `normalizeVec (add (normalizeVec a) (normalizeVec b))`, the formula the Python method
  and the shader compute;
- `halfwayVector_eq_normalizeVec_bisector`: it is the `bisector` scaled to length 1, so
  the two forms in "The two forms" name one direction;
- `magnitude_halfwayVector`: its length is 1, for nonzero `a` and `b` that are not
  opposite (stated as `bisector a b` having nonzero `normSq`);
- `cos_between_halfwayVector`: it makes equal angles with `a` and `b`, from
  `cos_between_bisector`.

Each carries a `twin:` comment shared with its Python test. Gate: `make lean`.

## Decisions

William Emerison Six <billsix@gmail.com>, 2026-12-27, answering the three questions this
task first listed:

1. **Two functions, both public.** "make a halfway_vector and a
   halfway_vector_normalised method". `halfway_vector` is `|b| * a + |a| * b`, the one
   the versor derivation writes; the normalized one is that vector at length 1, which is
   Blinn-Phong's `H`.
2. **Each exists as a classmethod and as an instance method, the instance one calling
   the class one.** "you could make both, where the instance one calls the class one".

The agent's calls, each cheap to reverse before a release:

- **The second name is spelled `halfway_vector_normalized`**, with a z: the project
  writes American English in new identifiers, and the existing method is `normalize`.
- **The instance methods are `a.halfway_to(b)` and `a.halfway_to_normalized(b)`.** One
  class cannot hold a classmethod and an instance method of the same name, so the
  instance pair needs its own; the classmethods are `Vector.halfway_vector(a, b)` and
  `Vector.halfway_vector_normalized(a, b)`, beside `versor_from_vectors`.
- **The three hand-written copies call `halfway_vector`** (plan step 4).
- **Lean keeps the name `bisector`** for the unnormalized vector, and its doc comment
  names the Python method; the new definition is `halfwayVectorNormalized` (the section
  above calls it `halfwayVector`).
