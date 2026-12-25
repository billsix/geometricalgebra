# The 2D notebook: the rotation split into two half angles, and the half-angle versor

**Status:** in progress, on the branch `everything-in-2d-half-angle-versor`

**Priority:** 3

**Difficulty:** 4

**Source:** asked for by the maintainer, William Emerison Six <billsix@gmail.com>,
2026-12-25: "did you put anything in the everything 2d notebook about the splitting the
rotation into two half angles, and how we derive the half vector to make the half angle
versor that we invert? if not, make a task to put that in".

## BLUF

`notebooks/everything-in-2d.py` shows the rotation from `a` to `b` as a sandwich only as
two mirrors, `h * (a * x * a^-1) * h^-1`, with one line on why `h` bisects. It never
builds the half-angle versor `R`, never says a sandwich turns by twice its versor's
angle, and never shows why `R^-1` is on the right. Done means the notebook derives, with
figures and checks, the half vector `h`, the versor `R = h * a / |a|`, the split of the
rotation into two half turns, and `R * x * R^-1`, and ties it to gacalc's
`versor_from_vectors`.

## Context

Read first:

- The notebook's section "The same operations, as products", from "Two reflections make
  a rotation by twice the angle between the mirrors" to the end of the section. It is
  what exists today: `h`, `sandwich`, the figure `rotor_figures.sandwich`, a check
  against the rotation, and the gacalc ties (`versor_rotation`, `projection_rotation`).
- How gacalc builds the versor, with the derivation this task brings into the notebook:
  the docstring of `MultiVectorBase.versor_from_vectors` in `src/gacalc/base.py`.
- Related notes in the library, to keep the notebook's wording in step with: in
  `src/gacalc/base.py`, the comment in the body of `versor_from_vectors` (the scalar
  part `|from| * |to|` makes it the half-angle versor), the docstring of
  `rotor_from_vectors`, and the "Mind the half angle" note (the sandwich `R * v * R⁻¹`
  turns by twice the versor's angle); in `src/gacalc/transforms.py`, the docstrings of
  `plane_rotation`, `bivector_rotation` and `versor_rotation`.
- The book: `book/docs/bootstrap-rotation-from-product.rst` ("The one-sided form", "The
  sandwich", "The two forms agree") and its notebook
  `notebooks/bootstrap-rotation-from-product.py`; `book/docs/rotation-from-vectors.rst`
  and `notebooks/rotation-from-vectors.py`. Their figures are in
  `src/gacalc/epixscene/figures/bootstrap_rotation_from_product.py` and
  `rotation_from_vectors.py`.
- Lean: `proofs/GacalcProofs/Versor2D.lean` (`versor_mul_from_eq_bisector`,
  `R*a = |a|*h`; `from_mul_versor_eq_bisector`, `b*R = |b|*h`) and
  `proofs/GacalcProofs/Rotation2D.lean` (`sandwich_rotor_eq_rot`).
- The notebook's rules: `tasks/reference/demo-and-book-notebooks.md` (the standalone
  notebook's paragraph), and `tasks/reference/book-notebook-teaching-style.md`, "A
  property comes out of the derivation". The record of the notebook:
  `tasks/archive/2026/12/25/everything-in-2d-notebook.md`.

What the notebook already has that the derivation can use: the rotation as a one-sided
product, `x * (a * b) / (|a| * |b|)`;
`a * b = |a| * |b| * (cos(theta) + sin(theta) * I)`; rotation by an angle as the blend;
two rotations in either order; "a number plus an area moves past a vector with the
area's sign flipped" (used for the two reflections); `(a * b)^-1 = b^-1 * a^-1`;
`I^-1 = -I`.

## What to add, in order

Each step in the notebook's layout: the claim in bold, a figure, **Why**, **Check**.

1. **The half vector.** `h = |b| * a + |a| * b`. Why it bisects, drawn: `|b| * a` and
   `|a| * b` have the same length `|a| * |b|`, so their sum is the diagonal of a
   rhombus. Figure: the two scaled vectors, the rhombus, `h`, and `theta / 2` marked
   twice with `equal_turns`. Check: the cosine of the angle from `a` to `h` minus the
   cosine from `h` to `b` (through the dot product, which exists by then).
2. **The half-angle versor.** A product of two vectors turns by the angle between them
   (the one-sided rotation, already shown), so the product of `h` and `a` turns by
   `theta / 2`. Multiply it out as the docstring does:
   `h * a = |a| * (|a| * |b| + b * a)`, so `R = b * a + |a| * |b|`. Check: `R * a` minus
   `|a| * h` (twin: `GacalcProofs.G2.versor_mul_from_eq_bisector`), and `b * R` minus
   `|b| * h` (twin: `GacalcProofs.G2.from_mul_versor_eq_bisector`).
3. **The rotation, split into two half turns.** Turning by `theta` is turning by
   `theta / 2` twice. Figure: `x`, `x` turned by half, `x` turned by the whole, the two
   half angles marked equal. Check: the one-sided half turn applied twice minus the
   rotation from `a` to `b`.
4. **One half moves to the other side, inverted.** The reason the sandwich has `R` on
   the left and `R^-1` on the right: moving a number plus an area past a vector flips
   the area's sign, and for a versor that is its inverse up to the length squared. So
   `R * x * R^-1` is the two half turns. Check: `R * x * R^-1` minus the rotation.
5. **Why invert, and not reverse.** `R` is not of length 1, so `R * x * reverse(R)` also
   scales by `|R|^2`; the inverse divides that out. Check: the reverse sandwich minus
   `|R|^2` times the rotation.
6. **In gacalc.** `G.versor_from_vectors(from_vector=a, to_vector=b)` minus the `R`
   above, and `versor_rotation(from_vector=a, to_vector=b)(x)` (already checked there).
7. **The two mirrors, restated.** The existing bisector sandwich becomes a result:
   `h * a` is `|a| * R`, so reflecting across `a` and then `h` is this sandwich.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-25: "go with your recommendations")

1. It goes into "The same operations, as products", replacing the paragraph about the
   mirror on the bisector.
2. The half turn is defined through the vectors `h` and `a`, never through `theta / 2`
   as a number.
3. "The angle was scaffolding" gets one sentence.

## Constraints

- Every claim gets a derivation and a `show_difference` check; a property is read off
  the derived formula, never assumed.
- Figures go in `src/gacalc/epixscene/figures/everything_in_2d.py` or come from the two
  book notebooks' modules where the labels already read `a`, `b`, `x`, `h`.
- The case `b = -a` (a half turn) has `h = 0`: say so once, as the docstring does.
- Verify as the record describes: run the notebook at the three sets of plot values,
  count the checks from the executed notebook, look at the new figures at all three,
  then the format gate, `pytest -m "not slow"`, `basedpyright notebooks/` and
  `tools/check_annotations.py`.
