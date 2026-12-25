# One notebook with everything taught in 2D

**Status:** every part asked for is built and committed; the history after the merge
commit was squashed to one commit per piece of work before the quarter-turn work. Next:
the maintainer's read, `make ci-local` before a merge request, the done record and the
archive move.

**Priority:** 2

**Difficulty:** 7

## BLUF

`notebooks/everything-in-2d.py` tells the whole 2D story with few words. The second pass
makes it the CliffsNotes version: someone who already knows the material finds in it
everything they need to understand 2D, with a plot for most things, and for every claim
a derivation and a symbolic check. QR and the reciprocal frame are added. Done means
every row of "What each step has and needs" is settled, the notebook runs at three sets
of plot values, and the maintainer has read it and agrees.

## What the maintainer asked for (William Emerison Six <billsix@gmail.com>, 2026-12-25)

> I want plots for more things, most things. like, as a first example, scalar vector
> multiplication. I want quick math proofs of everything too. I basically want this
> notebook for 2d to be the cliffs notes version - if a person already knows the
> material, that it has everything a person needs to understand, and every proof.

Later the same day, after reading what the evaluation would cover:

> I want qr and reciprical frame in there too. think about it as put derivations as well
> as symbolic checks.

- **Plots for most things**, scaling a vector first.
- **A derivation and a symbolic check of every claim.** The derivation says why, in one
  to four lines of math. The check (`show_difference`) confirms it for all values. This
  replaces the first version's rule of no proofs.
- **QR and the reciprocal frame are in.** This replaces the first version's decision to
  leave them out.
- **The reader already knows the material** and is reviewing it.

## Context

Read first: the notebook; its figures in
`src/gacalc/epixscene/figures/everything_in_2d.py`; `notebooks/README.md`; and
`tasks/reference/demo-and-book-notebooks.md`. For QR and the reciprocal frame:
`notebooks/frame-qr-2d.py`, `notebooks/reference-reciprocal-frame.py`,
`notebooks/proof-reciprocal-frame.py` and
`tasks/reference/frames-qr-and-reciprocal-frames.md`.

The first version is on the branch `everything-in-2d`. It is the maintainer's own
reference and stands alone: `book/docs/conf.py` leaves it out of the book.

### Decisions from the first version that still hold

- **The order:** vectors; project onto and reject from `e_1`, then `e_2`; the quarter
  turn; rotate `e_1` to `a`; rotate `a` to `b`; project, reject and reflect for any `a`;
  the geometric product, its dot and wedge, and the rules for `e_1` and `e_2`; the same
  operations again as products, rejection included; frames; orthogonalizing; a point's
  coordinates in a frame; the dual. It starts from precalculus. The second pass inserts
  steps and moves none.
- **Few words of explanation.** About one short sentence per cell. A derivation adds
  lines of math, not paragraphs.
- **Coordinates in a frame** are found the last coordinate first. The reciprocal frame
  then reads each coordinate with one dot product, as a second method.
- **Symbolic throughout,** with one cell of plot values that the reader changes. No two
  of `a`, `b` and `x` may lie on one line: a figure then has no right angle to draw and
  raises `ZeroDivisionError`.
- **Each step builds on the last.** Only the projection onto `e_1` reads a coefficient.
  The rejection is `x` minus that projection, and later numbers come from the
  projections through `transforms.coordinate_along`. Derivations build the same way:
  each uses only what the notebook has already shown.
- **The dual is given by its formula,** `a * I^-1`, then proved perpendicular to `a` by
  associativity and the grade-0 part.

### Decisions of the evaluation (Claude Fable 5.2, 2026-12-25; the maintainer left the plan's three questions to it)

- **A symbolic check is not a derivation, and each claim gets both** (the maintainer's
  answer, above). Each step is laid out the same way: the claim in bold, its figure,
  **Why** (the derivation), **Check** (the difference that cancels). A reader in a hurry
  reads the bold lines and the figures. A claim that is true by definition gets a
  sentence and no check.
- **What a derivation may assume:** the arithmetic of real numbers; Pythagoras and its
  converse; sine and cosine of any angle, read from a circle; and that two triangles
  with the same three side lengths have the same angles. The first version of this plan
  left out the converse and the triangles, and without them "a rotation keeps right
  angles" has nothing to rest on.
- **Perpendicular is defined before the dot product exists:** `u` and `v` are
  perpendicular when `abs(u + v)^2 = abs(u)^2 + abs(v)^2`. The dot row then shows that
  this is `u . v = 0`.
- **No Lean theorem is named in the prose.** A check cell whose claim has a Lean theorem
  carries the repository's `twin: <qualified Lean name>` comment, so `git grep` finds
  both. No Lean is written in this task; the done record lists the claims that have no
  Lean theorem.
- **`a = 0` is handled once.** The vectors section says that `a` and `b` are not zero
  wherever the notebook divides by a length or names a direction. The product's
  coordinate formula also covers zero.
- **Left out, with the reason:** `exp(theta * I)`, since it is a second name for
  `cos(theta) + sin(theta) * I` and its series is not precalculus; translation and
  scaling as functions and the relative graph paper, since no later step uses them.

## What each step has and needs

"Has" is the first version. Under "Plot", "reuse" names a figure function that exists in
`src/gacalc/epixscene/figures/`; whether its labels fit is checked when building, and a
figure that does not fit is written in `everything_in_2d.py`. "New" is a figure to
write. `quarter(x)` is the quarter turn, `x'` is `x` turned with `a` to `e_1`, and `I`
is `e_1 * e_2`.

### Vectors

| Step | Has | Plot | Why (derivation) | Check |
| -- | -- | -- | -- | -- |
| Add | plot | has | order and grouping do not matter: true of each coordinate | none, by definition |
| Negate, subtract | nothing, yet used from the first rejection on | reuse `vector_addition.difference` | `a - b` is what added to `b` gives `a`; `abs(a - b)` is the distance between the tips | `(a - b) + b` |
| Scale | value only | new: `a`, `2 * a`, a fraction and a negative multiple on one line | `abs(k * a) = abs(k) * abs(a)` from the square root; `k * (a + b) = k * a + k * b` by coordinate. Defines parallel: `b = k * a` | the length |
| Length | value only | reuse `reference_magnitude.pythagoras` | Pythagoras on the two steps; `a / abs(a)` has length 1 by the scale rule | none |

### Projection, turning, reflection

| Step | Has | Plot | Why (derivation) | Check |
| -- | -- | -- | -- | -- |
| Project onto and reject from `e_1`, `e_2` | plots; the sum | has | the sum is the definition; projecting twice changes nothing; the parts are perpendicular because the axes are, so `abs(x)^2` is the sum of their squares; each is linear, since it reads a coordinate | Pythagoras for the parts |
| Coordinates | values | none: the same picture | `x = x_1 * e_1 + x_2 * e_2`, the two projections added | none |
| Quarter turn | plot; twice computed | has; add the half turn to it | linear by construction; keeps lengths (the coordinates swap); `quarter(x)` is perpendicular to `x` by the converse of Pythagoras, `abs(x + quarter(x))^2 = 2 * abs(x)^2`; twice is `-x`, so three more turns undo it | the two lengths; twice |
| Rotate `e_1` to `a` | plot; turning back computed for `a` only | has; new: the turn back | linear; keeps lengths, because the turned axes are perpendicular unit vectors (Pythagoras); so keeps distances, `abs(R(x) - R(y)) = abs(R(x - y))`, so keeps every angle (triangles) and every right angle; the inverse is the same rotation built on `a_1 * e_1 - a_2 * e_2`: apply it to the two turned axes and get `e_1` and `e_2` | length of `R(x)`; the round trip on `x`, both orders |
| Rotate by an angle (new step) | nothing, yet three later derivations need it | reuse `reference_rotation.plane` | with `a / abs(a) = cos(theta) * e_1 + sin(theta) * e_2` the definition reads `R_theta(x) = cos(theta) * x + sin(theta) * quarter(x)`; so every rotation commutes with the quarter turn; so a rotation is fixed by where it sends one vector, since `v` and `quarter(v)` are axes | the blend against `rotation_from_e_1` |
| Rotate `a` to `b` | plot; where `a` lands | has | keeps lengths and angles, as two maps that do; it sends `a` along `b`, so it is `R_theta` for the angle from `a` to `b`; its inverse is the rotation from `b` to `a` | where `a` lands; the round trip |
| Project onto and reject from `a` | plots; the sum | has | the sum, by linearity of the turn back; the projection is along `a` and the rejection perpendicular to it, because the turn keeps lines through the origin and right angles; everything perpendicular to `a` is a multiple of `quarter(a)`; so the split into along and across is the only one (the difference of two splits is both, hence zero) | Pythagoras for the parts; projecting twice |
| Reflect across `a` | plot | has | keeps lengths, by Pythagoras on the same two parts; twice changes nothing, since the projection keeps the part along and drops the part across | the length; twice |

### The geometric product

| Step | Has | Plot | Why (derivation) | Check |
| -- | -- | -- | -- | -- |
| Product, definition | plot; value | has | two readings of the one definition. Coordinates: `b'_1 = (a_1 * b_1 + a_2 * b_2) / abs(a)` and `b'_2 = (a_1 * b_2 - a_2 * b_1) / abs(a)`, from the inverse rotation. Angle: `b' = abs(b) * (cos(theta) * e_1 + sin(theta) * e_2)`, since the turn keeps length and angle. So `a * b = abs(a) * abs(b) * (cos(theta) + sin(theta) * I)` | has, against `show_mult` |
| Dot | value | reuse `reference_dot_product.vectors` | `a . b = abs(a) * abs(b) * cos(theta)`, which is `abs(a)` times the signed length of `b`'s projection; the same in either order; `abs(a + b)^2 = abs(a)^2 + abs(b)^2 + 2 * (a . b)`, so it is 0 exactly when the two are perpendicular | the expansion of `abs(a + b)^2` |
| Wedge | value | reuse `reference_wedge_product.plane`, in both orders | `abs(a) * abs(b) * sin(theta)` is base times height, the parallelogram's area; the sign is the way round; swapping flips it; 0 exactly when `b'` lies on the `e_1` axis, which is `b` parallel to `a`; so `a ^ a = 0` | `(a ^ b) + (b ^ a)` |
| Swapping the factors (new row) | only for `e_1` and `e_2` | none: the wedge's two figures | `b * a = a . b - a ^ b`; so the dot is half the sum of the two orders and the wedge half the difference; `(a . b)^2` plus the area squared is `abs(a)^2 * abs(b)^2`, from `cos^2 + sin^2 = 1` | the half sum and half difference |
| Rules for `e_1` and `e_2` | computed | the wedge figure at `e_1`, `e_2`, each way round | put the unit vectors in the definition | none |
| Distributing | checked late | new: the shadows of `b`, `c` and `b + c` on `a` | the coordinate formula is linear in each vector | `a * (b + c)` |
| More than two factors (corrected row) | "distributing says how", which is not a derivation | none: the table of the four products | this is a definition. The elements are a number, a vector and an area added; `1`, `e_1`, `e_2` and `I` multiply by the three rules, and sums by distributing. Grouping does not matter for sums once it holds for those four, by linearity; for those four it is a finite list, and the check runs it | has: `(x * a) * b` against `x * (a * b)` |
| `x * I` | computed | none: the quarter turn's figure | distribute, then the rules; `I * x = -(x * I)`; `I * I = -1`, the half turn | `I * x + x * I` |
| Inverse | value | reuse `reference_inverse.plane` | `a * a = abs(a)^2` straight from the definition (`a'` is `abs(a) * e_1`), so divide; `I^-1 = -I`, so an area has an inverse too; `(a * b)^-1 = b^-1 * a^-1` | `a * a^-1` |

### The same operations, as products

No new figures here: each is the picture already drawn for the same operation, and the
check says so.

| Step | Has | Why (derivation) | Check |
| -- | -- | -- | -- |
| Projection and rejection | checked | `x = x * a * a^-1 = (x . a) * a^-1 + (x ^ a) * a^-1`. The first part is along `a`. The second is a number times `I * a`, a quarter turn of `a`, so it is across. The split is the only one, so these are the projection and the rejection | has |
| Reflection | checked | `a` commutes with the part along it and changes sign past the part across (`a . r = 0`, so `a * r = a ^ r = -(r * a)`); so `a * (p + r) * a^-1 = p - r` | has |
| Rotation | checked | `a * b / (abs(a) * abs(b)) = cos(theta) + sin(theta) * I`, and `x` times that is `cos(theta) * x + sin(theta) * quarter(x)`, which is `R_theta(x)` | has |
| Two reflections (new step) | nothing | new figure: two mirrors and the turned vector. `b * (a * x * a^-1) * b^-1 = x * (a * b)^2 / (abs(a) * abs(b))^2`, because a number plus an area moves past a vector with the area's sign flipped: the turn by twice the angle between the mirrors | the sandwich against the rotation applied twice |

### Frames

| Step | Has | Plot | Why (derivation) | Check |
| -- | -- | -- | -- | -- |
| Frame | plot; area value | has | a definition, `a ^ b != 0`. The claim that every `x` has exactly one `s` and `t` moves to the coordinates row, where it is derived | none |
| Orthogonalizing | plots; two of three checked | has | subtracting the projection and rotating are the rejection by its definition; `a * b = a . b + a ^ b`, so `b = a^-1 * (a . b) + a^-1 * (a ^ b)`, the first part is the projection, so the second is the rejection; Hestenes' `a * (a ^ b)` is that times `abs(a)^2`, since `a = abs(a)^2 * a^-1`; `quarter(a)` is across but ignores `b` | has; add Hestenes' against `abs(a)^2` times the rejection |
| Area unchanged | checked | reuse `frame_qr_2d.base_height` | `a ^ (b - k * a) = a ^ b`, since `a ^ a = 0`: sliding along the base keeps base times height | has |
| QR (new) | nothing | reuse `frame_qr_2d.forward`, `r_map`, `qr` | `f(x) = x_1 * a + x_2 * b` sends `e_1` to `a` and `e_2` to `b`. `Q` is the rotation from `e_1` to `a`, already built. `R = Q^-1 . f` sends `e_1` to `a' = abs(a) * e_1` and `e_2` to `b'`, both already computed: the triangle's entries are `abs(a)`, `(a . b) / abs(a)` and the signed height `(a ^ b) / abs(a)`. The diagonal's product is the area | `Q(R(x))` against `f(x)` |
| Coordinates in a frame | plot; rebuilt, checked | has | wedging with `a` shows `t` can only be `(a ^ x) / (a ^ b)`; then `x - t * b` has wedge 0 with `a`, so it is `s * a`: exactly one `s` and `t`. This is `R` undone from its last row | has |
| Dual | plot; proved | has | his proof stays. The dot row now supplies the cosine formula it uses. Add: `a * I^-1 = -(a * I)`, the quarter turn the other way, so `abs(a * I^-1) = abs(a)`, which the bottom of the fraction uses | has; add the length |
| Reciprocal frame (new) | nothing | reuse `reference_reciprocal_frame.plane`, `proof_reciprocal_frame.rebuilt` | wanted: `a^1` with `a^1 . a = 1` and `a^1 . b = 0`, and `b^1` likewise, so that dotting `x = s * a + t * b` with `a^1` leaves `s`. `a^1` is perpendicular to `b`, so a multiple of `b`'s dual; `a . (b * I^-1)` is the grade-0 part of `(a . b + a ^ b) * I^-1`, the signed area; so `a^1 = b * (a ^ b)^-1` and `b^1 = -a * (a ^ b)^-1`. `b^1` is also the rejection of `b` over its length squared | the four dot products; `s` and `t` against the coordinates row |

## What the evaluation found (2026-12-25)

The plan's order and most of its proof ideas were sound. These were the gaps, all
corrected in the table above:

- **Nothing defined perpendicular or angle before the dot product,** yet four rows
  proved "keeps the right angle". Perpendicular is now defined by Pythagoras, and the
  triangle assumption carries angles.
- **Rotation by an angle was missing.** The dot's cosine, the wedge's sine and the
  rotation as a product all need `R_theta(x) = cos(theta) * x + sin(theta) * quarter(x)`
  and the fact that a rotation is fixed by where one vector goes.
- **The split into along and across was never shown to be the only one.** Without that,
  "the product formula is the projection" does not follow from "it is along `a`".
- **"Distributing also says how to multiply more than two vectors" is a definition, not
  a consequence,** and "check grouping on `e_1` and `e_2`" was too little: the four
  basis elements are what must be checked.
- **Claims made in passing with no row:** subtraction; the inverse rotation's recipe;
  `b * a`; the inverse of an area and of `I`; `abs(a * I^-1) = abs(a)`; "what is left
  lies along `a`"; "the same line" for `quarter(a)`.
- **The frame's "exactly one `s` and `t`" was claimed two sections before it was
  derived.**
- **QR costs little here:** its `R` is the frame turned to `e_1`, whose two columns the
  notebook has already computed for the turn back and for the product.
- **Plots:** the "optional" figures for the operations as products are dropped (the same
  pictures again). Distributing gets one. About 19 figures are added to the 16 the
  notebook has, 4 of them new (scaling, the turn back, the shadows, the two mirrors) and
  the rest reused.
- **Length:** about 750 lines grow to about 1,500, and 16 figures to about 35. It stays
  a review only through the fixed layout (bold claim, figure, Why, Check) and a list of
  the sections at the top. The two `e_1` and `e_2` projection sections merge into one.

One thing outside this notebook, not verified by a run: `notebooks/frame-qr-2d.py` calls
`Q` a rotation, and with `u_2 = w_2 / abs(w_2)` that holds only when the frame is
counterclockwise. For a clockwise frame that `Q` also flips. Its plot values are
counterclockwise. Here `Q` is always the rotation and the sign stays in `R`'s corner.

## What can be reused

- **Figures** in `src/gacalc/epixscene/figures/`: those named in the tables, and
  `bootstrap_product.quarter`, `geometric_product.rotor`, `frame_qr_2d.orthogonal`,
  `shadow`, `step_0` to `step_3` and `reciprocal`. Scaling needs its own figure
  (`reference_scaling_translation.plane` also draws a translation).
- **Proofs written out for readers:** `notebooks/proof-rotate.py`,
  `notebooks/proof-rotate-from-a-to-b.py`, `notebooks/proof-projection.py`,
  `notebooks/proof-reciprocal-frame.py`, `notebooks/bootstrap-product.py`,
  `notebooks/bootstrap-projection-from-product.py` and
  `notebooks/bootstrap-rotation-from-product.py`.
- **Lean proofs** in `proofs/GacalcProofs/`, for the shape of an argument and the `twin`
  comments: `G2.lean` (`mul_assoc`, `dot_is_sym_part`, `wedge_is_antisym_part`,
  `vec_anticomm_perp`, `normSq_add_of_perp`), `Rotation2D.lean` (`rot_eq_blend`,
  `rot_comm`, `rot_normSq`, `sandwich_rotor_eq_rot`), `StandardPosition2D.lean`
  (`rotPlane_preserves_dot`, `rotPlane_inv`, `proj_perp_reject`,
  `mul_eq_magnitude_smul_alignSP`), `Bootstrap2D.lean` (`mul_proj_eq_dot`,
  `mul_reject_eq_wedge`), `RightTriangle.lean` (`proj_eq_magnitude_mul_cos`,
  `area_eq_base_mul_height`), `Predicates2D.lean` (`wedge_eq_zero_iff_parallel`,
  `dual_perp_dot`), `Reflect.lean` (`reflectVec_eq_sandwich`, `reflectVec_twice`,
  `normSq_reflectVec`), `ReciprocalFrame2D.lean` (`dot_recip_kronecker`, `reconstruct`,
  `recip2_eq_reject_div`, `invReciprocal_eq_invPeel`, `hestenes_second`,
  `hestenes_inverse_second`), `VolumeChange2D.lean` (`slide_keeps_side`) and `Trig.lean`
  (`lagrange_property`).
- **Displays** in `src/gacalc/nbdisplay.py`: `show_mult`, `show_difference`,
  `show_cancellation`.

## Answers to the open questions (William Emerison Six <billsix@gmail.com>, 2026-12-25)

"Go with your recommendations", to all four that the evaluation asked:

1. The order of the last sections is frames; orthogonalizing; QR; coordinates; the dual;
   the reciprocal frame.
2. A step "Rotate by an angle" goes in after "Rotate `e_1` to `a`".
3. "Two reflections make a rotation by twice the angle" goes in after the rotation as a
   product.
4. Points, segments, lines and midpoints stay out.

## Plan

01. Done: the plan evaluated by a fresh reader.
02. Done: the maintainer answered the open questions.
03. Done: figures, derivations and checks (record below).
04. Done: the notebook run at three sets of plot values.
05. Done: the format gate, `make test`'s suite, the notebook type check; then
    `make ci-local`.
06. Done: the maintainer read the second pass, and asked for the third.
07. The third pass, then the same runs and gates. Done.
08. The notebook's functions take the book's form ("The book's function interface"
    below).
09. The maintainer reads it.
10. Mark the equal angles in the figures ("Equal angles, marked" below).
11. Tie each rederived operation to gacalc's own ("Each operation tied to gacalc's own"
    below).
12. Add the closing section ("The algebra, gathered at the end" below).
13. Rework the coordinates section ("The frame's inverse, four ways" below).
14. Evaluate which plotting code in the notebook should move out of it, into
    `src/gacalc/epixscene/figures/everything_in_2d.py` or a shared helper module, as
    most plotting code already has (William Emerison Six <billsix@gmail.com>,
    2026-12-25). See "Last part" below. An evaluation: report the list and wait before
    moving anything.
15. Then the done record and the archive move.

## The book's function interface (William Emerison Six <billsix@gmail.com>, 2026-12-25)

The maintainer: "anywhere in the notebook where you define a general project or reject,
I want it to be like project and reject in the main book, with returning a lambda", and
the same for anything else whose interface differs from the rest of the book.

The book's form puts what a function holds constant in first and gets a function back,
as the notation `proj_a(x)` reads: `Vector.project(onto=a)(x)`,
`Vector.reject(away_from=a)(x)`, `Vector.reflect(across=a)(x)` (`src/gacalc/base.py`).
The first two return a `ComposableFunction`; `reflect` returns an `InvertibleFunction`
that is its own inverse. Each carries a LaTeX label built by
`gacalc.functions.function_label` from the constant's own LaTeX.

What the notebook had, and what it becomes (the maintainer took the agent's
recommendation on each of six questions, "go with your recommendations"):

| Was | Becomes |
| -- | -- |
| `project(onto, x)`, `reject(away_from, x)` | `project(onto=a)(x)`, `reject(away_from=a)(x)`: a `ComposableFunction` wrapping a lambda, labelled `proj_a`, `rej_a` |
| `reflect(across, x)` | `reflect(across=a)(x)`: an `InvertibleFunction`, its own inverse, labelled `ref_a` |
| `frame_map(a, b, x)` | `frame_map(a, b)(x)`: a `ComposableFunction` (its inverse is what the later sections derive) |
| `project_onto_e_1(x)`, `reject_from_e_1(x)` and the `e_2` pair, as `def`s | the same names, as labelled function objects that print `proj_{e_1}`, `rej_{e_1}`. The names stay because Python cannot hold the base case and the general case under one name, and the notebook teaches the base case first |
| `quarter_turn(x)` | `rotate_90_degrees()(x)`, the library's name and factory form, an `InvertibleFunction` labelled `R_{pi/2}` |
| `rotation_by(theta)`, printing as `R_{e_1}^{a}` | the same name (the library's `rotate` is a method on a vector, not a factory), labelled `R_theta` |
| `rotation_from_e_1(a)`, its label saying `a` for any argument | the label built from the argument |
| `rotation_from_to(a, b)` | `rotation_from_to(from_vector=a, to_vector=b)`, the library's keywords, labelled `R_a^b` |

Built 2026-12-25. The notebook ran start to finish at the three value sets with the same
44 checks ending `= 0` and the same 60 figures; `bash entrypoint/format.sh` exited 0;
`python -m pytest -q -m "not slow"`: 2048 passed, 2 skipped; `basedpyright notebooks/`:
0 errors; `tools/check_annotations.py`: no rows for the notebook. `make ci-local` on the
third pass's commit (`8fd603bd`) had passed before this change: `format`, `generated`,
`notebooks` and the fast suite (2047 passed in the lean image); the full suite and the
Lean job were left out by its rules.

Not changed: `coordinate_1`, `coordinate_2`, `show_perpendicular`, and `ratio` (a helper
with no counterpart in the book; the maintainer was told and did not ask for a change).

## Equal angles, marked (William Emerison Six <billsix@gmail.com>, 2026-12-25)

The maintainer, on the figure of the rotation from `e_1` to `a`: "it should show the
theta angles being the same". It draws `e_1`, `a`, `x` and the turned `x` with no angle
marked, so nothing in the picture says that the angle from `e_1` to `a` is the angle
from `x` to its image. He asked for every other figure like it to be found.

Found by looking at all 60 figures of the run at the default plot values. The helper is
`frame_scene.angle_mark(first=..., second=..., text=..., turn=True)`.

In this notebook's own module, `src/gacalc/epixscene/figures/everything_in_2d.py`:

| Figure | Function | Angles that are equal and unmarked |
| -- | -- | -- |
| Rotate `e_1` to `a` | `rotation_from_e_1` | `e_1` to `a`, and `x` to its image |
| The whole sheet turns | `sheet_turned`, `points_turned` | `e_1` to its image, and each drawn point to its image (the moves are straight dashed arrows, not arcs) |
| The second turn | `second_turn` | `e_1` to `b`, and `x'` to the result |
| Rotate `a` to `b`, the two together | `rotation_from_a_to_b` | `a` to `b`, and `x` to the result |
| Two mirrors | `two_mirrors` | `theta` between the mirrors is marked; `2 * theta` from `x` to the result is not |
| The turned frame, and `R`'s cell turned by `Q` | `turned_frame`, `cell_turned` | `a'` to `a` (marked `Q` in the second only), and `b'` to `b` |

In the book notebooks' modules, which this notebook calls and the book draws with too:

| Figure | Function | Angles that are equal and unmarked |
| -- | -- | -- |
| Two rotations in either order | `proof_rotate_from_a_to_b.commute` | `theta_1` twice (from `x`, and from `x` turned by `theta_2`), and `theta_2` twice |
| The two given directions | `proof_rotate_from_a_to_b.given` | the angle from `a` to `b`, the one the rotation turns by |
| The first turn, in three sections | `bootstrap_projection.rotated` | `a` to `a'`, and `x` to `x'` |
| The blend at `x`'s length | `bootstrap_rotation.blend` | `theta` from `x` to its image, the angle the unit triangle before it marks |
| The flip | `reflection.flip` | `x'` above the axis and its image below it |
| The reflection, turned back and as parts | `reflection.back`, `reflection.parts` | `x` to the mirror line, and the mirror line to the reflection |
| The one-sided product | `bootstrap_rotation_from_product.one_sided` | `a` to `b`, and `x` to the product |
| The sandwich | `bootstrap_rotation_from_product.sandwich` | `a` to the bisector and the bisector to `b`; and `a` to `b` against `x` to the result |
| `b` against `a` as a triangle | `bootstrap_rotation_from_projection.first` | `theta` is printed with no arc under it |

Two right angles with no square, against the rule that every right angle gets one:
`u_hat` to `w_hat` in `proof_rotate.frame` and in this module's `turn_in_frame` and
`unit_triangle`.

Not judged from a rendering: the same figures at the other two value sets, where a mark
may collide with a label.

Decisions (the maintainer took the agent's recommendation on each, "go with your
recommendations", 2026-12-25):

1. The equal angles are marked in this notebook's own module.
2. They are marked in the book notebooks' modules too, so the book's figures change with
   them and one set of code draws both.
3. Both angles of a pair carry the same letter (`theta` twice). No tick-mark helper.

Built 2026-12-25. Two helpers were added to `src/gacalc/epixscene/frame_scene.py`:
`turn_mark(start, angle)`, a sector for a turn by a signed angle (it follows the sense
of the turn, passes a half turn, and draws nothing for no angle, so parallel vectors are
safe), and `equal_turns(pairs, text)`, one such mark per pair, each larger than the last
so that overlapping ones are both seen. Every figure in the two tables has its marks,
and the three right angles have their squares.

Where the build departs from decision 3: three pairs carry no letter, because no name
for the angle is right in every notebook that draws the figure. They are the first turn
(`bootstrap_projection.rotated`), the turned frame (`turned_frame`) and the reflection's
two equal angles (`reflection.flip`, `back`, `parts`). `cell_turned` labels both of its
marks `Q`. The rotation figures say `theta` twice, and the commute figure says `theta_1`
and `theta_2` twice each.

Checks: this notebook at the three value sets (exit 0, the same 44 checks ending `= 0`,
60 figures, each looked at on contact sheets at the default values); the eight book
notebooks that draw with a changed module ran start to finish (`bootstrap-projection`,
`bootstrap-rotation`, `bootstrap-rotation-from-product`,
`bootstrap-rotation-from-projection`, `proof-rotate`, `proof-rotate-from-a-to-b`,
`reflection`, `reference-reflection`); `bash entrypoint/format.sh` exited 0;
`pytest -m "not slow"`: 2048 passed; `basedpyright notebooks/`: 0 errors. Not done:
looking at the eight book notebooks' own renderings of the changed figures, and
`make docs`.

## Each operation tied to gacalc's own (William Emerison Six <billsix@gmail.com>, 2026-12-25)

The maintainer asked whether the notebook "ever shows the actual api and the actual math
values, after rederiving it. For instance, project and reject have gacalc
implementations, defined like (a dot b) * b^-1."

What was found: after rederiving an operation the notebook checks it against the formula
written with `*`, `^`, `.dot` and `.inverse()`, and never calls gacalc's named
operation. None of these appear in its code: `Vector.project`, `Vector.reject`,
`Vector.reflect`, `projected_onto`, `rejected_away_from`, `reflected_across`, `rotate`,
the method `rotate_90_degrees`, `standardposition.rotation_from_to`, `signed_area`,
`Frame`, `make_orthogonal_frame`, `dual`, `reciprocal_frame`. Connected already: the
product `*`, `dot`, `^`, `magnitude`, `inverse`, `coefficient`, `coordinate_along`. No
formula is named as gacalc's definition, and `x * I` as the quarter turn is drawn but
not checked.

Decisions (the maintainer took the agent's recommendation on each of five questions,
"what you recommend for each", 2026-12-25):

1. Each rederived operation ends with a cell that calls gacalc's own operation and
   checks it against the derived one, with a sentence naming the call.
2. The check uses the factory form (`Vector.project(onto=a)(x)`); the sentence names the
   method form too (`x.projected_onto(a)`).
3. Where a formula is gacalc's definition, the text says so, in one clause.
4. Each frame section ends with a short block that builds `Frame((a, b))` and checks its
   results against the ones derived by hand.
5. The quarter turn gets a check against `x * I`, not only a figure.

Built 2026-12-25: 21 checks against gacalc's own operations, each after a sentence that
starts "In gacalc" and names the call. By section: the projection and rejection onto
`e_1` (`Vector.project`, `Vector.reject`); the quarter turn (`x.rotate_90_degrees()`),
and `x * I` against it where `I` is introduced; rotation by an angle
(`x.rotate(theta)`); rotation from `a` to `b` (`standardposition.rotation_from_to`, and
in the products section `versor_rotation` and `projection_rotation`); projection and
rejection onto `a`; reflection (`Vector.reflect`); the signed area (`a.signed_area(b)`);
and for frames `Frame((a, b))` with `orthogonal_vectors()`, `orthonormal_vectors()`,
`coefficients()`, `to_invertible_function()` forward and inverse by both methods, and
`reciprocal_vectors()`; the dual (`a.dual()`).

Named as gacalc's definition: `(x . a) * a^-1` for `project`, `(x ^ a) * a^-1` for
`reject`, projection minus rejection for `reflect`, the blend for `rotate`, `x * I` for
`rotate_90_degrees`, and `a * I^-1` for `dual`.

One comparison is partial by necessity: gacalc's second unit vector follows the
rejection, so for a clockwise frame it is the negative of this notebook's `u_2` (the
quarter turn of `u_1`). The text says so, and only the first unit vector is checked.

Checks: the three value sets (exit 0, 65 checks ending `= 0`, was 44; 60 figures);
`bash entrypoint/format.sh` exited 0; `pytest -m "not slow"`: 2048 passed;
`basedpyright notebooks/`: 0 errors; `tools/check_annotations.py`: no rows for the
notebook. The notebook is 2,162 lines.

## The algebra, gathered at the end (William Emerison Six <billsix@gmail.com>, 2026-12-25)

The maintainer asked about defining the algebra in this notebook the way it is defined
elsewhere: how two `e_n`'s interact, examples of the grades growing and shrinking,
associativity, anti-commutativity and distributivity, and the subsets of the algebra
(vector, bivector, versor). He first proposed it for the beginning, "knowing that it
won't make sense at first", then asked whether the end would be simpler.

Decided: it goes at the end, as the notebook's last section. Why the end: by then the
product and its rules are derived, so the section is a summary of results and the
product keeps one definition; nothing that exists moves or is reworded; and
anti-commutativity can be stated for any two perpendicular vectors, since the dot
product exists by then. At the beginning the rules would have been a second definition
of the product, with the geometric one either rewritten as a result or the opening
marked as a preview.

What the section holds, with no figures:

- the rules for `e_1` and `e_2`, and the 4 by 4 table, restated (they stay where they
  are derived as well);
- the three laws, each with a pointer to the section that showed it and its check;
- the grades growing and shrinking: what times what gives what;
- the subsets of the algebra: scalar, vector, bivector, versor and the full `G`.

Decisions on the two questions asked ("go with your recommendations"):

1. The subsets part shows gacalc's type for each product with the `kind` / `show`
   helpers of `src/gacalc/nbdisplay.py`, as the exploration notebooks do.
2. A sentence at the top of the notebook says that `Vector`, `Bivector` and `Versor` are
   explained in the last section, since the code uses them from the first cell.

Built 2026-12-25 as section 17, "The algebra, in one place", with three parts: the kinds
of element (a table of `Scalar`, `Vector`, `Bivector`, `Versor` and `G`, and one of each
shown with `show`), grades growing and shrinking (six products and two sums, each
printed with its kind), and the three laws. The laws' checks use mixed kinds, which the
earlier sections' checks do not: distributing with a versor times a sum, grouping with a
vector, a versor and an area. Swapping is stated three ways, each with a check:
perpendicular vectors change sign, parallel vectors commute, and any two keep the dot
and flip the wedge. The opening list gained item 17 and the sentence about the kinds.

Checks: the three value sets (exit 0, 70 checks ending `= 0`, was 65; 60 figures);
`bash entrypoint/format.sh` exited 0; `pytest -m "not slow"`: 2048 passed;
`basedpyright notebooks/`: 0 errors; `tools/check_annotations.py`: no rows for the
notebook. The notebook is 2,317 lines.

## The frame's inverse, four ways (William Emerison Six <billsix@gmail.com>, 2026-12-25)

The maintainer asked whether the notebook derives the frame's inverse by more than one
method, "the way I've done in the python code, and you probably did with lean".

What was found. The notebook had one derivation, in "Coordinates in a frame": `t` as a
ratio of two wedges, `x` slid back along `b`, `s` read from what was left. It had two
cross-checks (against the triangle `R`, and `a^1 . x`, `b^1 . x` in the reciprocal
section) and gacalc's two inverses called and checked. It lacked:

- the rule both of gacalc's methods share (`Frame.to_invertible_function` in
  `src/gacalc/frame.py`): a coordinate is read by projecting onto a vector `n`
  perpendicular to the other frame vector, `x_i = (n . y) / (n . v_i)` (Lean
  `coord1_of_perp`, `coord2_of_perp` in `proofs/GacalcProofs/ReciprocalFrame2D.lean`);
- the peel in that form, `n` being `b`'s rejection from `a` and then `a`
  (`peelLast_eq_coordinate`, `peelFirst_eq_coordinate`);
- the reciprocal method in that form, `n = a^1` and `n = b^1` (`recip1_eq_normal_div`,
  `recip2_eq_normal_div`);
- an inverse as a function, with both round trips for each method and the methods
  agreeing (`invPeel_frameMap`, `frameMap_invPeel`, `invReciprocal_frameMap`,
  `frameMap_invReciprocal`, `invReciprocal_eq_invPeel`);
- back-substitution through `Q` and `R`, which the docstring names as what the peel is.

Decisions (the maintainer took the agent's recommendation on each, "go with your
recommendations for all"):

1. All four methods go in: peel, reciprocal frame, wedge ratios, QR.
2. The section moves to after "The reciprocal frame", since the reciprocal method needs
   the dual. The dual and the reciprocal frame keep their order.
3. The Lean inverse theorems get `twin:` tags, so the notebook's checks can cite them.
   It is a comment line per theorem and changes no proof, but it edits `proofs/`, so
   `make ci-local` runs the Lean job.

The section, in order: the reading rule; by peeling; by the reciprocal frame; by wedge
ratios; by QR; then `frame_map(a, b)` as an `InvertibleFunction` for each method, with
both round trips and the methods checked against each other.

Built 2026-12-25. "Coordinates in a frame" is gone, and "The frame's inverse" is section
16, after the dual and the reciprocal frame. Its parts:

- **The rule for reading one coordinate**, with `read_coordinate(x, along, normal)` and
  two checks that build a point from `sigma` and `tau` and read each back through any
  vector perpendicular to the other frame vector (`k` times a dual).
- **By peeling:** `t` read with the rejection, `t * b` taken away, `s` read with `a`;
  the four peel figures; why the order is forced.
- **By the reciprocal frame:** `a^1 . x` and `b^1 . x`. These two checks moved here from
  "The reciprocal frame", which no longer uses `s` and `t`.
- **By ratios of areas:** both wedge ratios (`s` is new).
- **By `Q` and `R`:** turned back, then the triangle solved from its last row.
- **The inverse as a function:** `by_peeling`, `by_reciprocal_frame`, `by_areas`,
  `by_triangle`, and `invertible_frame_map(a, b, method=...)`, an `InvertibleFunction`;
  both round trips for each (8 checks) and each of the other three against the peel.
- gacalc's two inverses, each checked against the notebook's function of the same
  method.

The values `s` and `t` are now the peel's, read by the rule; before they came from a
wedge ratio and `coordinate_along`.

Eleven theorems in `proofs/GacalcProofs/ReciprocalFrame2D.lean` got a `twin:` comment
(the list is in the notebook's twin cell); no statement or proof changed.

Checks: the three value sets (exit 0, 69 `show_difference` calls, every one ending
`= 0`; 61 figures, the turned frame being drawn a second time);
`bash entrypoint/format.sh` exited 0; `pytest -m "not slow"`: 2048 passed;
`basedpyright notebooks/`: 0 errors; `tools/check_annotations.py`: no rows for the
notebook. The notebook is 2,567 lines.

Lean: `bash proofs/check.sh` in the full image passed (the build with warnings as
errors, no `sorry`, and the axioms gate over 1,396 declarations).

## Last part: what plotting code should leave the notebook

Asked for by the maintainer (William Emerison Six <billsix@gmail.com>, 2026-12-25):
"evaluate what plotting code in the notebook should be pushed out of the notebook and
into a helper module, like a lot of plotting code is."

The rule it is measured against is "Figure modules" in
`tasks/reference/demo-and-book-notebooks.md`: a figure cell is one keyword call, and the
math stays in the notebook.

What to look at in `notebooks/everything-in-2d.py`:

- Cells that build values only a figure uses, such as the sixteen grid points and their
  images, the three moves drawn among them, and the names passed as LaTeX strings to
  `figures.unit_square_to`.
- Figure calls whose arguments are computed in the call, such as
  `G.from_real(sympy.cos(theta)) * u_hat` and `G.from_real(1 / h.magnitude()) * h`.
- The plot values (`values`, `values_for`) and the twelve figure-module imports at the
  top.
- Helpers in the figure module that repeat one another or a book notebook's module, such
  as the unit square and cell drawn by both `unit_square_to` and `frame_qr_2d.forward`.

For each: whether it is math the reader should see (it stays), plotting detail (it
moves), and where it would go. Output: a list with a recommendation per item, then the
maintainer's answer, then the moves, the three-value-set run and the gates.

### The evaluation and the decision (2026-12-25)

The maintainer then said to go ahead and move the plotting code to the library, without
a report first. The evaluation, made by reading every figure cell (61 calls):

Moves to `src/gacalc/epixscene/figures/everything_in_2d.py`:

- **The grid.** The sixteen grid points, their images and the three moves drawn among
  them were built in a notebook cell and passed in. Which points sample the sheet is
  plotting detail. `points_turned` and `sheet_turned` take the rotation itself,
  `turn=rotation_from_e_1(a)`, and build the points; the vector along the turned sheet
  is `turn(1 * e_1)`.

Changes in place, so that a figure cell is one call:

- Three cells bound a value and drew it in the same cell (`turned_direction`, `blend`,
  and `h` with `sandwich`). Each is split: the value in its own cell, shown, then the
  figure cell.

Stays in the notebook, with the reason:

- **Arguments computed in a figure call** (41 of them, such as `project(onto=a)(b)`,
  `G.from_real(sympy.cos(theta)) * u_hat`, `a.inverse()`): each is a result of the
  notebook's own functions, which is the math the figure draws. The module cannot
  compute them without importing the notebook's definitions.
- **`G.from_real(1 / h.magnitude()) * h`**: the bisector at length 1 for
  `bootstrap_rotation_from_product.sandwich`, a function the book's notebook shares;
  scaling inside it would change the book's figure.
- **The plot values**: the reader is told to change them and rerun.
- **The figure-module imports** (20 lines): each alias names the book notebook a
  borrowed figure comes from. One module re-exporting all of them would need new names
  for nine functions that collide (`plane` three times, `given` three times, `product`
  twice, `frame`).
- **The LaTeX names passed to `unit_square_to`**: the two calls differ only in them, and
  they are what the figure labels.
- **`unit_square_to` beside `frame_qr_2d.forward`**: kept apart, as recorded in the
  third pass (fixed scene corners and `w`, `v` labels there).
- **`show_perpendicular`, `ratio`, `read_coordinate`, `coordinate_1`, `coordinate_2`**:
  math helpers, not plotting.

Built 2026-12-25. Checks: the three value sets (exit 0, 69 checks all ending `= 0`, 61
figures; the two grid figures viewed at the default values and unchanged);
`bash entrypoint/format.sh` exited 0; `pytest -m "not slow"`: 2048 passed;
`basedpyright notebooks/`: 0 errors; `tools/check_annotations.py`: no rows for either
file.

### Labels on the rotation grid (William Emerison Six <billsix@gmail.com>, 2026-12-25)

The maintainer asked whether the two graph-paper figures (`points_turned`,
`sheet_turned`) could label some or all of the input and output points. Nothing but the
three arrows said which dot came from which ring. Decisions (the agent's
recommendations, taken):

1. Some, not all: three pairs in the first figure, the ones with arrows (`(3, 0)`,
   `(0, 3)`, `(2, 2)`), and those plus `(1, 0)` in the second. All sixteen would be 32
   labels among points that land a third of a unit apart, and which ones collide changes
   with the plot values.
2. The labels are coordinate pairs, the same pair on a ring and on its dot, because the
   claim is that each point keeps its two coordinates, read on the turned sheet.
3. The image carries the bare pair in the turned colour (blue beside the arrows, the
   turned sheet's brown in the second figure), not `R(3, 0)`: a function's argument is
   one name in this book.

Built 2026-12-25. The labels are `footnotesize` and masked in the figure's background
colour, a ring's pair under it and a dot's pair over it. One departure from decision 1:
`(1, 0)` is not labelled in the second figure, because its ring's label fell on the
`e_1` label and its dot's on `R(e_1)`, which already names that point. The mask colour
is one setting per figure in ePiX, so the basis vectors' labels are masked in the
background colour too. Checks: the three value sets run (exit 0) and both figures were
viewed at each; the format gate, `pytest -m "not slow"` and `basedpyright notebooks/` as
recorded in the commit.

## The quarter turn, from precalculus (William Emerison Six <billsix@gmail.com>, 2026-12-25)

The maintainer: "the rotate 90 degrees in the notebook doesn't show any of the pre-calc
derivation, I want that all in there, with plots."

What was found. The notebook's section says the turn takes `e_1` to `e_2` and `e_2` to
`-e_1`, builds the function from the coordinates, and goes to the properties. The book's
derivation is in `book/docs/bootstrap-rotation.rst` ("The base case: the quarter turn"):

1. a vector by its length and angle, `x_1 = |x| * cos(beta)`, `x_2 = |x| * sin(beta)`;
   rotating adds to `beta` and keeps `|x|`;
2. `cos(beta + pi/2) = -sin(beta)` and `sin(beta + pi/2) = cos(beta)`;
3. so `R_{pi/2}(x) = |x| * (-sin(beta), cos(beta)) = (-x_2, x_1)`.

`notebooks/bootstrap-rotation.py` has one figure for it (`figures.quarter`: `x` and its
quarter turn at a right angle) and one check (a vector of length `r` at angle `beta`,
quarter-turned, minus the vector at `beta + pi/2`). `book/docs/plotting-a-table.rst`
("Why it turns 90°") gives the three properties the notebook already has, with no
figure. The book states the two shifted-angle identities and draws nothing for them.

The section proposed, with five figures, two of them new:

1. `x` by its length and angle `beta` (the existing `length_and_angle` figure);
2. the unit triangle at `beta`, legs `cos(beta)` and `sin(beta)` (new);
3. the same triangle a quarter turn on, standing on its other leg, with both triangles
   and the equal angles marked: the picture of the two identities (new);
4. scaled by `|x|`: the legs are `x_2` and `x_1`, which gives `(-x_2, x_1)`;
5. the book notebook's check;
6. then what the section has now, as results.

### Questions asked

1. Should the quarter turn be defined as "add `pi/2` to the angle", with the `e_1` and
   `e_2` statement as a result? Recommended: yes, the book's order.
2. Should the two identities get the new two-triangle figure, or be stated as known?
   Recommended: the figure.
3. For step 4, the book's `quarter` figure, or a new one with the legs `x_1` and `x_2`
   labelled on both triangles? Recommended: the new one, since the book's shows the
   right angle but not where `-x_2` and `x_1` come from.
4. Should the length-and-angle figure also stay as step 1 of "Rotate by an angle"?
   Recommended: yes, so that sequence reads from its start.

### Decisions

The maintainer took the recommendation on all four ("go with your recommendations"):

1. The quarter turn is defined as "add `pi/2` to the angle". That it takes `e_1` to
   `e_2` and `e_2` to `-e_1`, and that it is linear, become results read off the
   formula.
2. The two identities get the new two-triangle figure.
3. Step 4 gets a new figure with the legs `x_1` and `x_2` labelled on both triangles.
4. The length-and-angle figure also stays as step 1 of "Rotate by an angle".

On decision 1 the maintainer added that linearity coming out of the derivation is what
he wants more of. It is recorded as a rule in
`tasks/reference/book-notebook-teaching-style.md` ("A property comes out of the
derivation") and in `CLAUDE.md`. When building, look for the same shape elsewhere in the
notebook: the projections onto `e_1` and `e_2`, and `rotation_from_e_1`, each say "it is
linear" of something defined through coordinates.

### Built (2026-12-25)

The section now runs: `x` by its length and angle (`length_and_angle`); the triangle of
the cosine and sine (`angle_triangle`, new); the vector of length `r` at angle `beta` in
symbols; the same triangle a quarter turn on, standing on the `e_2` axis
(`angle_triangles`, new), with the two identities and why it is the same triangle; the
vector at `beta + pi/2`; the formula `-x_2 * e_1 + x_1 * e_2` and the function; the two
triangles at `x`'s own length with legs `x_1` and `x_2` (`quarter_turn_legs`, new); the
check of the formula against the vector at `beta + pi/2`. Then, as results read off the
formula: `e_1` to `e_2` and `e_2` to `-e_1` (computed), linearity (a reason and a new
check, `R(k * a + b)`), and what was there before (length, right angle, twice, gacalc).

`u_hat` is defined here now, and "Rotate by an angle" uses it and still draws the
length-and-angle figure as its step 1. The three new figures find the point a quarter
turn further on from the angle itself (`math.atan2`), not from the formula being
derived.

The two other places that asserted linearity were then changed the same way (asked for
by the maintainer, 2026-12-25):

- **The projection onto `e_1`** is introduced as the shadow of `x` on the axis, the
  point straight under its tip, and `x_1 * e_1` follows because the second leg of `x` is
  perpendicular to the axis. Linearity is stated after, with its reason (vectors add and
  scale one coordinate at a time) and a check each for the projection and the rejection.
- **The rotation from `e_1` to `a`** is defined as adding `a`'s angle `alpha` to every
  angle and keeping lengths. Where `e_1`, `e_2` and their multiples go follows, with the
  quarter turn's new definition giving the second. That `x` keeps its coordinates on the
  turned axes is argued from the triangle `0`, `x_1 * e_1`, `x` (two sides and the angle
  between them are kept). A check compares the formula with the vector at
  `beta + alpha`, sympy expanding the sum's cosine and sine. Linearity is a result, with
  a reason and a check.

"Taken as known" at the top gained: two triangles with the same two sides and the same
angle between them have the same angles. The rotation's argument needs it.

A limit of the new figures: when `x` is steep or past the `e_2` axis (the second and
third value sets), a leg is short and its label crowds the angle mark. They are clear at
the default values.

Checks: the three value sets (exit 0, every `show_difference` ending `= 0`, 65 figures,
was 61); the new figures viewed at all three; the gates as in the commit.

## The squash, planned (William Emerison Six <billsix@gmail.com>, 2026-12-25)

The maintainer wants a history that can be inspected later, and judged that one work
commit would not be enough for this much work. Decided: the commits after the merge
commit `b39b47ff` ("Merge branch 'archive-release-0.3.0' into everything-in-2d") are
squashed to one per piece of work, each `tasks:` commit folded into the work it
describes. The merge commit and everything before it stay as they are. The agent does
the squash when the maintainer asks, after his read.

1. The second pass: a derivation and a check per claim (with the plan's evaluation, its
   archive and the answers).
2. The third pass: the book's figure sequences.
3. Functions in the book's form.
4. Equal angles marked.
5. Each operation checked against gacalc's own.
6. The closing section on the algebra.
7. The frame's inverse four ways.
8. Plotting code moved out, and the grid labels.

Then the done record and the archive move, a commit each. The backup is the branch
`backup-everything-in-2d-2026-12-25`; the rebuilt tree must equal it byte for byte
before the branch moves.

A proposed follow-on, on its own branch `move-generic-figure-helpers-to-epix` off
master: `tasks/move-generic-figure-helpers-to-epix.md`.

## Third pass: the book's figure sequences (William Emerison Six <billsix@gmail.com>, 2026-12-25)

After reading the second pass:

> so it's looking really good, however, take a look at detail of the plots in the book
> and notebooks for the book for all the 2d rotate proofs. some of those have really
> good plots that are missing here - the new notebook summarizes too much on those.
> furthermore, anything in the book that has a sequence of plots to show the derivation
> of something in the book should have equivalent sequence of plots here.

The second pass kept one figure per step, usually the last frame of the book's sequence,
and drew nothing for the operations as products. Where the book derives something with a
sequence of figures, the notebook now draws the same sequence, and the sequence replaces
Why prose where it says the same thing.

### What goes in

| Derivation | The book's sequence | Had | Add |
| -- | -- | -- | -- |
| Rotate by an angle | `book/docs/proof-rotate.rst`, 10 figures | `x` and `R_theta(x)` | five steps: `x` by its length and angle; its direction and that direction's quarter turn, a tilted frame; the turn by `theta` read in that frame; the triangle, `cos(theta)` along and `sin(theta)` across; the same triangle at `x`'s length |
| Turning the graph paper | `book/docs/rotation-graph-paper.rst`, 5 figures | the turned sheet | grid points turned one at a time; then the whole sheet |
| Rotate `a` to `b` | `notebooks/proof-rotate-from-a-to-b.py`, 5 figures | the result | given; `a` swung onto `e_1` with `x` riding along; `e_1` turned to `b`; two turns in either order, with "a rotation commutes" |
| Project onto `a` | `notebooks/proof-projection.py`, 4 figures | turned, split, back, the turned one moved to another section | all four together: given, turned, split on the axis, turned back |
| Reflect | `notebooks/reflection.py`, 4 figures | the parts | given; the flip in the turned picture; turned back; the parts |
| The product | `notebooks/product-from-projection.py` | the parallelogram | `b` turned with `a` to `e_1`, `b'_1` and `b'_2` marked, before it; the triangle whose area is half the wedge |
| `x * I` | `notebooks/geometric-product.py` | nothing | `x`, `x * I` and `x` times a rotor |
| Projection as a product | `notebooks/bootstrap-projection-from-product.py` | nothing | the dot part and the wedge part, each times `a^-1` |
| Rotation as a product | `notebooks/bootstrap-rotation-from-projection.py`, `bootstrap-rotation-from-product.py` | nothing | `b` measured against `a` as a triangle; the same triangle on `x`; the one-sided product; the sandwich with the bisector, beside the two mirrors |
| QR | `notebooks/frame-qr-2d.py`, 6 figures | the turned frame | the orthogonal and unit sets; the shadow; base times height; the unit square to the frame's cell; the unit square under `R`; `R`'s cell turned by `Q` |
| Coordinates in a frame | `notebooks/frame-qr-2d.py`, the peel, 4 figures | the rebuilt point | setup; the last coordinate as a ratio of heights; slid back along `b`; rebuilt |

### Decisions ("go with your recommendations", to the four questions asked)

1. In: every rotation sequence, projection, reflection, the product, QR and the peel.
   Left out as optional: adding in either order and `a + (-b)`; the reciprocal frame's
   rebuilt vector and its last vector beside the rejection.
2. Rotation by an angle gets five steps, not the book's eight.
3. A figure function whose labels say `v`, `w`, `u` gets label arguments that default to
   those labels, so the book's notebook and this one draw with the same code. It is not
   copied into this notebook's module.
4. A prebuilt book figure with no live version gets a live function in
   `src/gacalc/epixscene/figures/everything_in_2d.py`. The book's own figures stay.

Still out: the number-line pages, points and lines, the translated graph paper.

## Record of the third pass (2026-12-25)

The notebook went from 1,541 lines and 31 figures to 1,874 lines and 60 figures.
Thirteen figure functions were added to
`src/gacalc/epixscene/figures/everything_in_2d.py`; the other new figures are calls to
the book notebooks' modules.

What each derivation got:

- **Rotate by an angle:** five figures replace the two lines of prose:
  `length_and_angle`, `proof_rotate.frame`, `turn_in_frame`, `unit_triangle`,
  `bootstrap_rotation.blend`.
- **The graph paper:** `points_turned` (sixteen grid points as rings, their images as
  dots, three moves drawn) and `sheet_turned`, after the first rotation figure.
- **Two rotations in either order:** a new claim with `proof_rotate_from_a_to_b.commute`
  and a check, before the rotation from `a` to `b`.
- **Rotate `a` to `b`:** given, the first turn, the second turn (`second_turn`), the two
  together.
- **Project, reflect:** the four figures of each, in order.
- **The product:** `product_from_projection.landed` before the parallelogram, and
  `half_area` for the triangle.
- **The operations as products:** the projection's two parts times `a^-1`; for the
  rotation, the triangle on `b`, `x * I` beside `x` times the rotor, the one-sided
  product, and the sandwich with the bisector, as a new claim with a check.
- **QR:** the unit square to the frame's cell, the perpendicular and unit pairs, the
  unit square under `R`, and `R`'s cell turned by `Q`.
- **Coordinates:** the setup, the two heights, and the slide back along `b`, before the
  rebuilt point.

Where the build departs from the decisions above:

- **Decision 3 was not followed.** The functions of
  `src/gacalc/epixscene/figures/frame_qr_2d.py` have fixed scene corners and notes that
  print that notebook's formulas in `w` and `v`, so a label argument could not make them
  this notebook's. The five QR and peel figures are functions of this notebook's own
  module (`unit_square_to`, `cell_turned`, `orthogonal_sets`, `peel_setup`,
  `peel_heights`, `peel_slide`), and `frame_qr_2d.py` is unchanged.
- **Left out:** QR's shadow and base-times-height figures (the notebook's `split` and
  `sheared` already draw them), and `bootstrap_rotation_from_projection.second` (it
  repeats the blend with a `y` label and crowded text).

Checks: the notebook ran start to finish at the three value sets of the second pass
(exit 0, about 30 s each, no cell errors, every `show_difference` ending `= 0`), and
every figure was looked at on contact sheets. `bash entrypoint/format.sh` exited 0;
`python -m pytest -q -m "not slow"`: 2048 passed, 2 skipped, 15 deselected;
`basedpyright notebooks/`: 0 errors; `tools/check_annotations.py`: no rows for the two
files.

`make ci-local` on the second pass's commit (`04602815`): `generated` and `notebooks`
passed, the fast suite passed, and `format` failed only at `git diff --exit-code`, on
the notebook header's kernel name, which a Jupyter save in the working tree had changed
to `Python 3 (ipykernel)`. The third pass writes `Python 3` back. That run tagged the
lean image over the full one in the nested store; the lean copies were removed
afterwards.

## Record of the second pass (2026-12-25)

- **Built in one commit,** not one per group of steps: the notebook was written whole
  from the table and then run.
- **The notebook** grew from 748 lines to 1,541, and from 16 figure cells to 31. Seven
  figures are new in `src/gacalc/epixscene/figures/everything_in_2d.py`: `scaled`,
  `turns`, `area`, `shadows`, `two_mirrors`, `sheared` and `turned_frame`. Six come from
  other notebooks' modules, where the labels already read `a`, `b` and `x`:
  `vector_addition.difference`, `reference_magnitude.pythagoras`,
  `reference_rotation.plane`, `reference_dot_product.vectors`, `reference_inverse.plane`
  and `reference_reciprocal_frame.plane`. The QR figures of `frame_qr_2d` label their
  vectors `v`, `w` and `u`, so QR and the cell made a rectangle got figures of their
  own.
- **Differences from the table:** the turn back is drawn with
  `bootstrap_projection.rotated`, which the first version already called later; the two
  wedge figures and the two unit squares are one function, `area`; the reciprocal frame
  has one figure, not two; "everything perpendicular to `a` is a multiple of its quarter
  turn" has a derivation and no check.
- **Three runs, start to finish, about 16 seconds each:** `a`, `b`, `x` at `(2, 1)`,
  `(1, 2)`, `(2, 3)`; at `(3, 1)`, `(-1, 2)`, `(1, 3)`; and at `(1, 2)`, `(3, 1)`,
  `(-1, 2)`, a clockwise frame. No cell raised, every difference shown cancels, and
  every figure was looked at. The geometry is right in all of them. At the second and
  third sets some labels crowd each other, in figures the first version already had (the
  product, the dot, the reciprocal frame).
- **Twin tags:** the first code cell carries the eleven `twin:` tags whose Lean theorems
  already had one. No Lean file was edited. Claims checked here with no tagged Lean
  theorem: the inverse rotation's round trip, a rotation commuting with the quarter
  turn, the half sum and half difference, the inverse of a product, the two reflections,
  `Q(R(x)) = f(x)` and the diagonal's product, and the reciprocal frame's four dot
  products (`dot_recip_kronecker` and `reconstruct` exist in
  `proofs/GacalcProofs/ReciprocalFrame2D.lean` without a tag).
- **Gates, in the full image:** `entrypoint/format.sh` clean; `pytest -m "not slow"`,
  2,048 passed; `basedpyright notebooks/`, 0 errors; `tools/check_annotations.py` lists
  nothing for the notebook or its figure module.

## Record of the first version (2026-12-25)

- **Orthogonalizing, compared.** `b - proj_a(b)`, rotating to `e_1` to drop the first
  coordinate, and `a^-1 * (a ^ b)` are equal. `a * (a ^ b)` is `|a|^2` times longer. The
  quarter turn of `a` lies on the same line but ignores `b`'s side and length. Keeping
  `b` instead of `a` gives a different pair.
- The notebook ran from start to finish at two sets of plot values, and every difference
  it shows cancels. With the second set some figure labels crowd each other; the
  geometry is right.
- The format gate and the everyday tests passed in the full image, and `make ci-local`
  passed with the full test suite and the Lean job skipped. The book was not rebuilt.
