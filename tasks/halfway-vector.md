# A public halfway vector, for lighting

**Done:** 2026-12-27, on the branch `halfway-vector`.

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-27: "if
geometricalgebra doesn't have a way to make a halfway vector, make a task in
geometricalgebra to make it ... we do have a way to calculate it for the sandwich
product, but for graphics, I need a halfway vector for lighting".

**Wanted by:** github.com/billsix/Programming3DComputerGraphics
`tasks/interesting-geometry-scene.md` and `tasks/lighting-types-and-visualization.md`
(Blinn-Phong: the vector halfway between the direction to the light and the direction to
the eye).

## What was there

gacalc 0.3.0 had no function that returned the halfway vector. The formula
`h = |b| * a + |a| * b` was in the derivation in `versor_from_vectors`' docstring, which
returns `b * a + |a| * |b|` without building `h`, and it was written out by hand in a
test and a notebook. `src/gacalc/gl/lit_surface.frag` computed `H = normalize(L + V)` in
GLSL, so no Python code could compute the vector a lighting visualization draws. Lean
had the unnormalized `bisector` and `cos_between_bisector`, and nothing for the unit
vector.

## What was added

On `MultiVectorBase` (`src/gacalc/base.py`), so on every type:

| Call | Result |
| -- | -- |
| `Vector.halfway_vector(a, b)`, `a.halfway_to(b)` | `\|b\| * a + \|a\| * b`: equal angles with `a` and `b`, length `2 * \|a\| * \|b\| * cos(θ/2)`; the zero vector for opposite vectors |
| `Vector.halfway_vector_normalized(a, b)`, `a.halfway_to_normalized(b)` | that vector at length 1, Blinn-Phong's `H`; `ValueError` when no direction is halfway (a zero vector, or opposite vectors) |

The classmethods return their arguments' type (a type variable), and the instance
methods return `typing.Self` and call the classmethods.

Lean, `proofs/GacalcProofs/HalfwayVector.lean`, in 𝒢₂ and 𝒢₃: the definition
`halfwayVectorNormalized a b = normalizeVec (bisector a b)` and the theorems
`magnitude_halfwayVectorNormalized` (length 1), `cos_between_halfwayVectorNormalized`
(equal angles with `a` and `b`) and `halfwayVectorNormalized_eq_normalizeVec_add` (it is
`â + b̂` normalized, the shader's `normalize(L + V)`). Their Python twins are in
`tests/test_right_triangle.py`, checked with numbers: the symbolic unit vector nests one
square root in another, which sympy does not simplify to zero.

Also: `test_bisector_makes_equal_angles` and `notebooks/everything-in-2d.py` call
`halfway_to` where they wrote the formula out; `versor_from_vectors`' docstring and the
two Lean `bisector` comments name the method; `CHANGELOG.md`, `CLAUDE.md` ("Operators")
and `tasks/reference/lean-ga-proof-architecture.md` have their entries.

## Decisions

William Emerison Six <billsix@gmail.com>, 2026-12-27:

1. **Two functions, both public.** "make a halfway_vector and a
   halfway_vector_normalised method".
2. **Each as a classmethod and as an instance method, the instance one calling the class
   one.** "you could make both, where the instance one calls the class one".

The agent's calls, for the maintainer to confirm or change before a release:

- **The second name is spelled `halfway_vector_normalized`**, with a z: the project
  writes American English in new identifiers, and the existing method is `normalize`.
- **The instance methods are `halfway_to` and `halfway_to_normalized`.** One class
  cannot hold a classmethod and an instance method of one name.
- **Lean keeps the name `bisector`** for the unnormalized vector.
- **`halfway_vector` accepts opposite and zero vectors** and returns the zero vector,
  since the formula is defined there; only the normalized form raises.
- **Not done:** the figure function `half_vector` in
  `src/gacalc/epixscene/figures/everything_in_2d.py` takes `h` from the notebook, so it
  did not change. The book pages were not changed: they already derive the unnormalized
  `h`, and no page teaches lighting. `lit_surface.frag` was not changed.

## Checks

In the project's container, 2026-12-27: the format gate (`entrypoint/format.sh`: ruff,
ty, the changelog and notebook checks, mdformat) passed; `pytest -m "not slow"` gave
2257 passed, 2 skipped; `proofs/check.sh` built all 8968 jobs with no `sorry`, and the
axioms gate passed for 1411 declarations; `basedpyright` on the changed notebook
reported 0 errors. Not run: `make test-full` (the slow tests; none exercises this code)
and `make ci-local`.
