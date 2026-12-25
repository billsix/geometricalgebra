# The 2D notebook: a test for parallel and a test for perpendicular, given three times

Done 2026-12-25, on the branch `everything-in-2d-half-angle-versor`. Asked for and
decided by the maintainer, William Emerison Six <billsix@gmail.com>, that day: "add a
task to make a parallel and perperdicular test for vectors. This is easy once we have
project and reject, and can then be done again once we have the geometric product."

## What was missing

`notebooks/everything-in-2d.py` defined parallel (`b = k * a`) and perpendicular (by
Pythagoras) in its first section, and later said in passing that the wedge is `0` for
parallel vectors and the dot is `0` for perpendicular ones. It never stated a test: a
computation that is zero exactly when the definition holds.

## What was built

The definitions did not change. Each test is given three times, each time derived from
the one before.

1. **On the `e_1` axis** (in "Project onto `e_1` and `e_2`"). `b` is parallel to `e_1`
   exactly when its rejection from `e_1` is zero, and perpendicular exactly when its
   projection is zero. The reasons are `b = b_1 * e_1 + b_2 * e_2` and
   `|b + e_1|^2 = |b|^2 + 1 + 2 * b_1`. Three cells show the zero rejection of
   `k * e_1`, the zero projection of `k * e_2`, and the `2 * b_1`.
2. **For any `a`** (at the end of "Project onto `a`, reject from `a`"). `b` is parallel
   to `a` exactly when `rej_a(b) = 0`, and perpendicular exactly when `proj_a(b) = 0`,
   by turning `a` to `e_1` and using the first tests. A new figure,
   `parallel_and_perpendicular`, draws `a`, a parallel vector, a perpendicular one, and
   a general `b` with both parts. Each test is then brought down to one number: how many
   of `R_{pi/2}(a)` the rejection is, `(a_1 * b_2 - a_2 * b_1) / |a|^2`, and how many of
   `a` the projection is, `(a_1 * b_1 + a_2 * b_2) / |a|^2`.
3. **As products** (in "The geometric product", after the half sum and half difference).
   The wedge's number and the dot are those two numbers times `|a|^2`, each with a
   check. Read as an angle: `sin(theta) = 0` and `cos(theta) = 0`. Read on the product:
   parallel vectors commute and perpendicular ones change sign, with a check each.
   gacalc's `a.is_parallel_to(b)` and `a.is_orthogonal_to(b)` are shown beside the
   notebook's functions.

## Decisions

- **Both forms of each test.** A sentence with the computed vector or number shown, and
  the functions `is_parallel(a, b)` and `is_perpendicular(a, b)` returning a `bool`. The
  functions are defined at the second time, as "the rejection is the zero vector" and
  "the projection is the zero vector".
- **Where the `bool` functions are called.** On `k * a` and `k * R_{pi/2}(a)`, where
  sympy decides the answer for every value (`True`), and on the plot values (`False` at
  all three sets). For symbolic `a` and `b` in general the answer depends on the
  coordinates; the text says a yes or no cannot give it and that the two numbers do.
  gacalc's two methods answer the same in all four calls.
- **The first time, on the `e_1` axis, went in.**
- **The later perpendicular checks stayed on `show_perpendicular`.**

## What else changed in the notebook

- The first section gained a paragraph saying a test for each definition comes three
  times, and where; it also says the zero vector passes both tests.
- "Everything perpendicular to `a` is a multiple of `R_{pi/2}(a)`", and the uniqueness
  of the split, are now consequences of the second tests, in three lines.
- The dot's and the wedge's "it is `0` exactly when" each got a reason that points to
  the projection or the rejection. The dot keeps its Pythagoras expansion and check.
- "A frame" says "not parallel, `a ^ b != 0` by the test for parallel".
- The closing section's two statements about swapping point back to the third tests.
  Their checks stay.

## Departures from the plan

- **No `twin:` comments.** `wedge_eq_zero_iff_parallel`, `parallel_of_wedge_eq_zero`,
  `wedge_parallel_smul` (`proofs/GacalcProofs/Predicates2D.lean`) and
  `vec_anticomm_perp`, `normSq_add_of_perp` (`proofs/GacalcProofs/G2.lean`) carry no
  `twin:` tag, and no Lean file was edited.
- **"Making the frame perpendicular" got no sentence about the dot test,** and the
  plot-values cell was not changed: it has no sentence about vectors on one line to
  attach the test to.

## Verification

- The notebook ran start to finish at the three sets of plot values. Counted from the
  executed notebooks, all 106 `show_difference` and `show_perpendicular` calls end in
  `= 0` (102 before), and there are 68 figures (67 before).
- The cells that show a bare value were read from the executed notebooks at all three
  sets: the four zero vectors, `2 * b_1`, the two factored numbers, and the eight `True`
  or `False` answers.
- The new figure was looked at at all three sets.
- Gates: `bash entrypoint/format.sh` exited 0; `pytest -m "not slow"`, 2,048 passed;
  `basedpyright notebooks/`, 0 errors; `tools/check_annotations.py` listed nothing for
  the notebook or its figure module. `make ci-local` was not run: the maintainer said
  not to today for task, reference-doc and notebook work.
