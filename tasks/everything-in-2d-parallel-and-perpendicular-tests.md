# The 2D notebook: a test for parallel and a test for perpendicular, given three times

**Status:** decided, not started (the maintainer asked for the task to be updated, not
built)

**Priority:** 3

**Difficulty:** 3

**Source:** asked for by the maintainer, William Emerison Six <billsix@gmail.com>,
2026-12-25: "add a task to make a parallel and perperdicular test for vectors. This is
easy once we have project and reject, and can then be done again once we have the
geometric product. investigate how you would go about doing that multiple times, and
come up with a plan to put them in, and any content you would change in that notebook
once it is in".

## BLUF

`notebooks/everything-in-2d.py` defines parallel (`b = k * a`) and perpendicular (by
Pythagoras) in its first section, and later says in passing that the wedge is `0` for
parallel vectors and the dot is `0` for perpendicular ones. It never states a test:
given `a` and `b`, compute this, and it is zero exactly when they are parallel. Done
means the notebook states both tests three times, each derived from the one before (on
the `e_1` axis, with projection and rejection, with the geometric product), with a
figure, a check each way, and gacalc's own tests beside them, and the passages listed
under "What else changes" are reworded to use them.

## Context

Read first:

- The notebook: the first section (the definitions, and `show_perpendicular`); "Project
  onto `e_1` and `e_2`"; "Project onto `a`, reject from `a`", which ends with
  "Everything perpendicular to `a` is a multiple of `R_{pi/2}(a)`, so `x` splits into a
  part along and a part across in only one way"; the dot and the wedge in "The geometric
  product"; and the closing section's "swapping", stated three ways.
- gacalc's own tests, `MultiVectorBase.is_parallel_to` (the wedge is zero) and
  `is_orthogonal_to` (the dot is zero), in `src/gacalc/base.py`. Their docstrings give
  the sine and cosine reading the repository prefers for students (`CLAUDE.md`,
  "Presenting to students").
- Lean: `proofs/GacalcProofs/Predicates2D.lean` (`wedge_parallel_smul`,
  `parallel_of_wedge_eq_zero`, `wedge_eq_zero_iff_parallel`) and
  `proofs/GacalcProofs/G2.lean` (`normSq_add_of_perp`, `mul_eq_wedge_of_perp`,
  `vec_anticomm_perp`).
- The notebook's rules: `tasks/reference/demo-and-book-notebooks.md` (the standalone
  notebook's paragraph) and `tasks/reference/book-notebook-teaching-style.md`, "A
  property comes out of the derivation". Its record:
  `tasks/archive/2026/12/25/everything-in-2d-notebook.md`.

The definitions do not change: parallel is `b = k * a` for some number `k`, and
perpendicular is `|u + v|^2 = |u|^2 + |v|^2`. A test is a computation that is zero
exactly when the definition holds, so each test needs both directions argued.

## The three times

### 1. On the `e_1` axis (in "Project onto `e_1` and `e_2`")

The base case, as the notebook does for every operation.

- **`b` is parallel to `e_1` exactly when its rejection from `e_1` is zero,** which is
  `b_2 = 0`. Why: `b = b_1 * e_1 + b_2 * e_2`, and that is `k * e_1` only with
  `b_2 = 0`.
- **`b` is perpendicular to `e_1` exactly when its projection onto `e_1` is zero,**
  which is `b_1 = 0`. Why: `|b + e_1|^2 = |b|^2 + 1 + 2 * b_1`, the computation the
  notebook already makes later for "everything perpendicular to `a`".
- Checks: `reject_from_e_1(k * e_1)` and `project_onto_e_1(k * e_2)`, each against zero.

### 2. With projection and rejection (at the end of "Project onto `a`, reject from `a`")

- **`b` is parallel to `a` exactly when `rej_a(b) = 0`,** and **perpendicular to `a`
  exactly when `proj_a(b) = 0`.**
- Why: turn `a` onto `e_1`. A rotation keeps lines through the origin and right angles
  (both already shown), so `b` is parallel or perpendicular to `a` exactly when the
  turned `b` is to `e_1`, and the first test applies. Turned back, its two parts are
  `proj_a(b)` and `rej_a(b)`. This is the passage "everything perpendicular to `a` is a
  multiple of `R_{pi/2}(a)`" told as a test; that passage moves here and the uniqueness
  of the split follows from it as it does now.
- Shown symbolically: `rej_a(b)` for symbolic `a` and `b`. Every coordinate carries the
  factor `a_1 * b_2 - a_2 * b_1`, and `proj_a(b)` carries `a_1 * b_1 + a_2 * b_2`. The
  text points at the two factors and says they will come back.
- Checks: `rej_a(k * a)` against zero; `proj_a(k * R_{pi/2}(a))` against zero; and for
  the other direction, `b - proj_a(b)` against `rej_a(b)` is the definition, so a
  sentence.
- Figure, new: `a`; a vector on `a`'s line with nothing across; a vector on the line of
  `R_{pi/2}(a)` with nothing along and the right-angle square; and a general `b` with
  both parts, from the existing `split` figure's drawing.

### 3. With the geometric product (after the dot and the wedge)

- **The same two tests, each now one number.** `a . b` is `|a|` times the signed length
  of `proj_a(b)`, and the wedge's coefficient is `|a|` times the signed length of
  `rej_a(b)` (both already in the product's definition, as `b'_1` and `b'_2`). With `a`
  not zero, the dot is `0` exactly when the projection is, and the wedge exactly when
  the rejection is. The two factors of the second time are these two numbers.
- **Read as an angle:** `cos(theta) = 0` for perpendicular, `sin(theta) = 0` for
  parallel.
- **Read as a product:** parallel vectors have `a * b = a . b`, a number, so they
  commute, `a * b = b * a`; perpendicular vectors have `a * b = a ^ b`, an area, so they
  change sign, `a * b = -(b * a)`. Each is also a test: `a * b - b * a = 2 * (a ^ b)`
  and `a * b + b * a = 2 * (a . b)`, which the notebook already checks as the half sum
  and half difference.
- Checks: `a ^ (k * a)`; `a . (k * R_{pi/2}(a))`; the wedge's coefficient against `|a|`
  times the rejection's signed length.
- **In gacalc:** `a.is_parallel_to(b)` and `a.is_orthogonal_to(b)`, which return a
  `bool`. Shown as cells that print `True` for the constructed parallel and
  perpendicular vectors and `False` for the plot values' `a` and `b`. Whether they
  decide a vector built with the symbol `k` is to be found by running them; if not, the
  cells use the plot values.

## What else changes

- **The first section:** after each definition, one sentence that a test for it comes
  three times, naming the sections.
- **"Project onto `e_1` and `e_2`":** gains the first test.
- **"Project onto `a`, reject from `a`":** "everything perpendicular to `a`" becomes the
  second test's derivation; the uniqueness of the split stays as its consequence.
- **The dot ("It is `0` exactly when the two are perpendicular") and the wedge ("It is
  `0` exactly when the two are parallel"):** each keeps its claim and its Why shortens
  to the link with the second test. The wedge's "so `a ^ a = 0`" stays.
- **"A frame":** "two vectors that are not parallel, `a ^ b != 0`" cites the third test.
- **"Making the frame perpendicular":** its checks that the pair is perpendicular stay
  on `show_perpendicular`; one sentence says the dot test would serve too.
- **The plot-values cell:** "no two of `a`, `b` and `x` on one line" can name the test
  that says so.
- **The closing section, "swapping":** its three statements point back to the third test
  instead of rederiving.
- **The first code cell:** `twin:` comments for the checks that have a Lean theorem.
  `wedge_eq_zero_iff_parallel` and `vec_anticomm_perp` carry tags if they already have
  one; adding a tag to a Lean file is a comment line and makes `make ci-local` run the
  Lean job.
- **The list of sections at the top** is unchanged: no section is added.

## Constraints

- The definitions stay; each test is argued in both directions.
- `a` not zero is assumed as the notebook already says; the zero vector is parallel and
  perpendicular to everything by both tests, and one sentence says so.
- Verify as the record describes: three sets of plot values, checks counted from the
  executed notebook, the new figure looked at, then the gates.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-25)

1. **Both forms.** Each test is a sentence with the computed vector or number shown, and
   the notebook also defines `is_parallel(a, b)` and `is_perpendicular(a, b)`, each
   returning a `bool` ("for 1, both a and b").
2. **The first time, on the `e_1` axis, goes in** (the agent's recommendation, taken).
3. **The later perpendicular checks stay on `show_perpendicular`** (the agent's
   recommendation, taken); the frame's section gets one sentence about the dot test.

How the two `bool` functions fit the three times, the agent's reading of decision 1, to
be confirmed by a run before building on it:

- They are defined at the second time, from what exists then: `is_parallel(a, b)` is
  "`rej_a(b)` is the zero vector" and `is_perpendicular(a, b)` is "`proj_a(b)` is the
  zero vector", each compared after `.simplified()`.
- At the third time the notebook shows that the wedge and the dot give the same answers,
  and that gacalc's `a.is_parallel_to(b)` and `a.is_orthogonal_to(b)` do.
- They are called on vectors where the answer is decided: `k * a` and `k * R_{pi/2}(a)`
  built with the symbol `k` if sympy simplifies those to zero, the plot values
  otherwise. For symbolic `a` and `b` in general the answer depends on the coordinates,
  so there the sentence form with the factor shown carries the test, and the text says a
  `bool` cannot.
- Their names differ from gacalc's methods on purpose (`is_perpendicular`, the word the
  notebook uses; gacalc's is `is_orthogonal_to`), and the gacalc cell says which is
  which.
