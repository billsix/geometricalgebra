# One notebook with everything taught in 2D

Done 2026-12-25, on the branch `everything-in-2d`. All of it was asked for and decided
by the maintainer, William Emerison Six <billsix@gmail.com>, on that date; where he took
the agent's recommendation, the decision is listed as his.

## What was built

`notebooks/everything-in-2d.py` is the maintainer's own review of 2D geometric algebra:
a reader who already knows the material finds every step in it, each built from the ones
before. It stands alone; `book/docs/conf.py` leaves it out of the book. It is 2,747
lines, with 65 figures and 92 symbolic checks.

Every claim is laid out the same way: the claim in bold, its figure, **Why** (a
derivation of one to four lines), and **Check** (`show_difference`: the two sides
subtracted with symbols for the coordinates, every term cancelling). A claim true by
definition has a sentence and no check. One cell holds the plot values; the reader
changes them and reruns.

The sections, in order:

01. Vectors: add, subtract, scale, length.
02. Project onto `e_1` and `e_2`, and reject from them.
03. The quarter turn.
04. Rotate from `e_1` to `a`.
05. Rotate by an angle.
06. Rotate from `a` to `b`.
07. Project onto `a`, reject from `a`.
08. Reflect across `a`.
09. The geometric product, its dot and its wedge.
10. The rules for `e_1` and `e_2`, and more than two factors.
11. The same operations, as products.
12. A frame, and making it perpendicular.
13. QR.
14. The dual.
15. The reciprocal frame.
16. The frame's inverse, four ways.
17. The algebra, in one place: its rules, its laws, and its kinds of element.

Its figures are in `src/gacalc/epixscene/figures/everything_in_2d.py` (40 functions) and
in the book notebooks' figure modules, which it calls directly.

## The requests, in the order they came

01. **A first version:** the whole 2D story with few words, in the order above up to the
    dual, without QR or the reciprocal frame, and with no proofs.
02. **A second pass.** "I want plots for more things, most things ... I want quick math
    proofs of everything too. I basically want this notebook for 2d to be the cliffs
    notes version." Then: "I want qr and reciprical frame in there too. think about it
    as put derivations as well as symbolic checks."
03. **A third pass.** The second "summarizes too much": "anything in the book that has a
    sequence of plots to show the derivation of something in the book should have
    equivalent sequence of plots here."
04. **The book's function interface:** `project` and `reject` "like project and reject
    in the main book, with returning a lambda".
05. **Equal angles marked:** the figure of the rotation from `e_1` to `a` "should show
    the theta angles being the same", and anything else like it.
06. **Ties to gacalc:** whether the notebook "ever shows the actual api and the actual
    math values, after rederiving it".
07. **The algebra defined in one place,** with the grades growing and shrinking, the
    three laws, and the subsets of the algebra.
08. **The frame's inverse by more than one method,** "the way I've done in the python
    code".
09. **Plotting code moved out of the notebook,** and labels on the rotation grid.
10. **The quarter turn from precalculus,** "with plots", and then linearity as a result
    in the two other places that had assumed it.

## Decisions and why

### What a derivation rests on

- **A symbolic check is not a derivation, and each claim has both.**
- **Taken as known:** arithmetic; Pythagoras and its converse; sine and cosine of any
  angle, read from a circle; two triangles with the same three sides have the same
  angles, and so do two with the same two sides and the angle between them. The last was
  added for the rotation's argument in request 10.
- **Perpendicular is defined before the dot product exists,** by Pythagoras:
  `abs(u + v)^2 = abs(u)^2 + abs(v)^2`. The dot section then shows this is `u . v = 0`.
- **Each step uses only what came before it.** Only the projection onto `e_1` reads a
  coefficient; later numbers come from the projections through
  `transforms.coordinate_along`.
- **`a = 0` is handled once:** the vectors section says `a` and `b` are not zero
  wherever the notebook divides by a length or names a direction.
- **No Lean theorem is named in the prose.** The first code cell carries a
  `twin: <qualified Lean name>` comment for each check that has a Lean theorem.
- **A property comes out of the derivation.** An operation is defined by its geometric
  or precalculus meaning, its formula is derived, and linearity is read off the formula
  with a reason and a check. The maintainer called this "something very important to
  me"; it is now a rule in `tasks/reference/book-notebook-teaching-style.md` (the
  section of that name) and in `CLAUDE.md`.

### The order, and what was put in or left out

- **The order of the first version held,** and later passes inserted steps and moved one
  section. "Rotate by an angle" was added after the rotation from `e_1` to `a`, because
  the dot's cosine, the wedge's sine and the rotation as a product all need the blend
  `cos(theta) * x + sin(theta) * R_{pi/2}(x)`. "Two reflections make a rotation by twice
  the angle" was added after the rotation as a product, since it is the form 3D uses.
- **QR comes before the dual and the reciprocal frame,** and the frame's inverse after
  them, because its reciprocal method needs the dual.
- **The algebra is gathered at the end, not defined at the start.** The maintainer first
  proposed the start, "knowing that it won't make sense at first". At the end the
  product and its rules are already derived, so the section is a summary and the product
  keeps one definition; and anti-commutativity can be stated for any two perpendicular
  vectors.
- **Left out:** `exp(theta * I)` (a second name for `cos(theta) + sin(theta) * I`, and
  its series is not precalculus); translation, scaling as a function and the translated
  graph paper (no later step uses them); points, segments, lines and midpoints; the
  number-line pages.

### What the plan's evaluation found

Before the second pass a fresh reader checked the plan (archived as
`tasks/archive/2026/12/25/evaluate-everything-in-2d-plan.md`). The order was sound. The
gaps it found, all fixed in the second pass:

- nothing defined perpendicular or angle before the dot product, yet four steps proved
  "keeps the right angle";
- rotation by an angle was missing;
- the split into along and across was never shown to be the only one, so "the product
  formula is the projection" did not follow;
- "distributing says how to multiply more than two vectors" is a definition, and
  grouping must be checked on the four basis elements, not on `e_1` and `e_2`;
- seven claims were made in passing with nothing under them, such as subtraction and the
  inverse rotation's recipe.

### The functions (request 4)

- `project(onto=a)(x)`, `reject(away_from=a)(x)` and `reflect(across=a)(x)` take the
  vector they hold constant and return a labelled function, a
  `functions.ComposableFunction` or `InvertibleFunction` wrapping a lambda, so each
  prints as `proj_a` and composes with `@`. A bare lambda was the alternative.
- The base cases keep their names (`project_onto_e_1`, ...) and are labelled function
  objects. Python cannot hold a base case and a general function under one name, and
  folding the base case into the general one would hide the order the notebook teaches.
- `rotate_90_degrees()(x)`, `frame_map(a, b)(x)` and
  `rotation_from_to(from_vector=a, to_vector=b)(x)` follow the library's forms.
  `rotation_by(theta)` keeps its name: the library's `rotate` is a method on a vector.
- Every rotation's label is built from its arguments.

### The figures (requests 3, 5, 9)

- **Where the book derives with a sequence of figures, the notebook draws the same
  sequence,** and the sequence replaces Why prose that says the same thing. Rotation by
  an angle has five steps, not the book's eight.
- **The QR and peel figures are this notebook's own functions.** The decision was to
  give `figures/frame_qr_2d.py` label arguments; its functions have fixed scene corners
  and print that notebook's formulas in `w` and `v`, so that could not work, and the
  file is unchanged.
- **Left out of the sequences:** QR's shadow and base-times-height figures (the
  notebook's `split` and `sheared` draw them) and
  `bootstrap_rotation_from_projection.second` (it repeats the blend with crowded text).
- **Equal angles carry marks, with the same letter where there is room.**
  `frame_scene.turn_mark` (a signed turn with an arrowhead) and `equal_turns` (several
  at stepped radii) are new, and are described in
  `tasks/reference/book-and-docs-pipeline.md`. The marks also went into seven of the
  book notebooks' figure modules, because one function draws both. Three pairs carry no
  letter for lack of room: the first turn of `a` onto `e_1`, the turned frame in QR, and
  the reflection.
- **Plotting code in the notebook.** Reading all the figure cells found one piece: the
  sixteen grid points, their images and three drawn moves. `points_turned` and
  `sheet_turned` now take the rotation and build them. Arguments computed inside figure
  calls (`project(onto=a)(b)` and the like) stayed, since they are results of the
  notebook's own functions; so did the plot values and the nineteen figure-module
  imports, each alias naming the book notebook a figure comes from.
- **The rotation grid labels three points at both ends** with their coordinate pair, the
  same pair at the ring and at the dot, because the claim is that a point keeps its
  coordinates on the turned sheet. All sixteen would be 32 labels among points a third
  of a unit apart. `(1, 0)` was dropped from the second figure: its labels fell on `e_1`
  and `R(e_1)`.

### Ties to gacalc (request 6)

After an operation is rederived, a sentence starting "In gacalc" names the library's
call, and a check subtracts the derived result from it: `Vector.project`, `reject` and
`reflect` (the factory form in the check, the method named beside it),
`x.rotate_90_degrees()`, `x.rotate(theta)`, `standardposition.rotation_from_to`,
`versor_rotation`, `projection_rotation`, `a.signed_area(b)`, `a.dual()`, and
`Frame((a, b))` with its perpendicular vectors, coefficient table, map, both inverses
and reciprocal vectors. Where a formula is gacalc's own definition, the text says so.

One comparison is partial by necessity: `Frame.orthonormal_vectors()[1]` follows the
rejection, so for a clockwise frame it is the negative of the notebook's `u_2`, the
quarter turn of `u_1`. Only the first unit vector is checked, and the text says why.

### The frame's inverse (request 8)

The section states the rule both of gacalc's methods share
(`Frame.to_invertible_function` in `src/gacalc/frame.py`): a coordinate is read through
a vector `n` perpendicular to the other frame vector, `s = (n . x) / (n . a)`. Then four
ways: peeling from the last vector (`n` is the rejection, then `a`), the reciprocal
frame (`n = a^1`, `n = b^1`), ratios of areas, and `Q` and `R` solved from the last row.
Each is made an inverse function of the frame's map, with both round trips checked and
the four checked against each other.

Eleven theorems of `proofs/GacalcProofs/ReciprocalFrame2D.lean` gained a `twin:` comment
so the notebook can cite them. No statement or proof changed.

### The quarter turn and linearity (request 10)

The quarter turn had been defined by what it does to `e_1` and `e_2`, extended linearly.
It is now defined as adding `pi/2` to a vector's angle, following
`book/docs/bootstrap-rotation.rst`: `x` by its length and angle; the triangle of the
cosine and sine; the same triangle a quarter turn on, standing on the `e_2` axis, which
is `cos(beta + pi/2) = -sin(beta)` and `sin(beta + pi/2) = cos(beta)`; and the formula
`-x_2 * e_1 + x_1 * e_2`. The book states the two identities and draws nothing for them,
so the figures `angle_triangle`, `angle_triangles` and `quarter_turn_legs` are new. They
find the point a quarter turn on from the angle itself (`math.atan2`), not from the
formula being derived.

The projection onto `e_1` and the rotation from `e_1` to `a` were changed the same way.
The projection is the shadow straight under `x`'s tip. The rotation adds `a`'s angle to
every angle and keeps lengths, and `x` keeping its coordinates on the turned axes is
argued from a triangle that turns as one piece.

## What was verified

- **The notebook,** start to finish, at three sets of plot values for `a`, `b`, `x`:
  `(2, 1)`, `(1, 2)`, `(2, 3)`; `(3, 1)`, `(-1, 2)`, `(1, 3)`; and `(1, 2)`, `(3, 1)`,
  `(-1, 2)`, a clockwise frame. No cell raised, and the output of each of the 92 check
  calls ends in `= 0`. Counts reported during the work ("69", "70") read only the last
  line of each cell and missed checks written across several lines; the final count
  reads every cell of the executed notebooks.
- **The figures** were looked at on contact sheets at the default values after each
  piece of work, and the new ones at all three sets.
- **Gates, after the last change:** `bash entrypoint/format.sh` exited 0;
  `pytest -m "not slow"`, 2,048 passed; `basedpyright notebooks/`, 0 errors;
  `tools/check_annotations.py` listed nothing for the notebook or its figure module.
- **Lean:** `bash proofs/check.sh` passed after the `twin:` comments (the build with
  warnings as errors, no `sorry`, the axioms gate over 1,396 declarations).
- **The eight book notebooks** whose figure modules gained angle marks ran start to
  finish.
- **`make ci-local`** passed on the third pass's commit (`8fd603bd`): `format`,
  `generated`, `notebooks` and the fast suite, with the full suite and the Lean job left
  out by its rules. On the second pass's commit (`04602815`) its `format` job had failed
  only on the notebook header's kernel name, which a Jupyter save had changed to
  `Python 3 (ipykernel)`.

Not verified: `make docs` was not run, so the book's own figures with the new angle
marks were not seen in the built book; and the renderings of the eight book notebooks
were not looked at, only run.

## Known limits

- With plot values where `x` is steep or past the `e_2` axis, a short leg's label crowds
  the angle mark in the three quarter-turn figures, and some labels crowd in figures
  from the first version (the product, the dot, the reciprocal frame). The geometry is
  right at all three sets.
- No two of `a`, `b` and `x` may lie on one line: a figure then has no right angle to
  draw and raises `ZeroDivisionError`. The plot-values cell says so.
- ePiX applies one label-mask colour to a whole figure, so the rotation grid's masked
  labels put a background-coloured box behind the basis vectors' labels too.
- Checks with no tagged Lean theorem: the inverse rotation's round trip, a rotation
  commuting with the quarter turn, the half sum and half difference, the inverse of a
  product, the two reflections, `Q(R(x)) = f(x)` and the diagonal's product.

## The history

The commits after the merge commit `b39b47ff` were squashed to one per piece of work,
each `tasks:` commit folded into the work it describes, because one work commit would
have held a 4,700-line diff. The merge commit and everything before it (the first
version and the 0.3.0 release's archive) were left as they were.

## Follow-ons

- `tasks/move-generic-figure-helpers-to-epix.md`, proposed, on its own branch
  `move-generic-figure-helpers-to-epix` off master: figure helpers that know nothing
  about gacalc, and three gaps in ePiX found here.
- `tasks/frame-qr-2d-q-flips-for-a-clockwise-frame.md`, proposed: a finding about
  another notebook, made while writing QR here.
