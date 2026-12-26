# Tests: helpers with none, tests that cannot fail, and slow cases without the mark

**Completed:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §6.2, §6.3 F26 F27

## What was done

The tests the review named as unable to fail now fail when their property breaks, the
projection tests have expected values typed in by hand, and the helpers and methods the
review found untested have tests. The maintainer approved the task on 2026-12-26 with
"go with your recommendations".

## Tests that could not fail

- `tests/test_isclose.py::test_symmetric` compared 1 with 1.0000001, which the one-sided
  formula also accepts in both orders. It now compares 1 with 2 at a relative tolerance
  of 0.6; numpy's one-sided `isclose` answers True one way and False the other for those
  values (checked), and the test requires True both ways.
- `tests/test_bivector_rotation.py::test_symbolic_angle_keeps_clean_half_angle_form`
  used a positive symbol, for which sympy drops the absolute value whichever way the
  rotor is built. It now uses a real symbol and asserts that no coefficient holds `Abs`
  or `sqrt`. A second test shows the contrast: `exp` of the same bivector does carry
  `Abs(theta)`.
- `tests/test_focus_to_matrix.py::test_focus_matrix_is_invertible` asserted nothing; it
  now checks that the inverse times the matrix is the identity.

## Expected values not built with the operation under test

One hand-worked case each in `tests/test_line_to_line_projection.py`,
`tests/test_line_to_line_rejection.py` (the line of `3 * e_1 + 4 * e_2` against the
`e_1` axis) and `tests/test_line_and_plane.py` (the line of
`1 * e_1 + 2 * e_2 + 3 * e_3` against the plane of `e_1` and `e_2`), forward and
inverse. The existing round-trip tests stay; their expected value comes from
`projected_onto`.

## Symbolic tests over positive numbers only

Three of the four sites now use real symbols and still pass:
`tests/test_graded.py::test_versor_sandwich_equals_rotate_symbolic_2d` and two in
`tests/test_rotor_from_vectors.py`. The fourth,
`test_rotor_from_unit_vectors_is_the_half_angle_rotor_symbolic`, fails without
`positive=True`, and correctly: `sqrt(|R|²) = 2c` holds for `c > 0` only. It keeps the
assumption, with a comment that gives the reason.

## New tests

- `tests/test_conformance.py`: rows for `magnitude`, `normalize`, `scalar_product`,
  `cosine`, `abs_sin` (with the zero vector refused) and `sandwich`, each generated
  class against `Gn`.
- `tests/test_equality_chain.py`: `show_equal` displays the chain once, displays nothing
  when the values differ, and with `match_terms=True` displays each side.
- `tests/test_validation_guard.py`: a guard's error names its caller and call site, a
  guard that calls a guard still names the real caller, and a new guard is skipped by
  `describe_caller`.
- `tests/test_sandwich_grades.py`: the sandwich keeps the dot product, in 2D and 3D, for
  symbolic vectors (the Lean theorem `sandwich_preserves_dot` had no Python twin).
- `# twin:` lines above the nine tests that cited a Lean theorem in prose only
  (`tests/test_frame.py`, `test_frame_class.py`, `test_plane_rotation.py`,
  `test_rotor_from_vectors.py`, `test_sandwich_grades.py`). The Lean side's matching
  comments belong to
  `tasks/archive/2026/12/26/lean-cleanups-after-the-2026-12-26-review.md`.

## Findings that did not hold

- **No unmarked case takes over 10 seconds.** The task said five unmarked
  `gn-3d-symbolic` cases in `tests/test_frame.py` took 29, 27, 19, 12 and 9 seconds.
  That timing was run without `-m "not slow"`, so it timed the cases that already carry
  the mark. In the everyday suite's own run the slowest case is
  `tests/test_angle_any_dimension.py::test_wedge_is_base_times_height[4d]` at 10.0 s,
  then the unmarked `gn-3d-symbolic` case at 9.0 s; nothing was marked. The suite took
  131 s before and after. `tests/test_frame.py` is in `CI_LOCAL_SLOW_PATHS`.
- **`at_values` has doctests for both overloads** in `src/gacalc/nbdisplay.py`.
- **`nbplotutils`** no longer exists.

## Left

- `gacalc.gl.cayley_gl` and `gacalc.gl._pipeline` still have little coverage: their
  functions need a GL context, and the suite opens no window.
- `gacalc.epixscene` got its first tests in
  `tasks/archive/2026/12/26/figure-helpers-degenerate-values-and-label-colour.md`; the
  lean CI image still skips its doctests, since ePiX is not in that image.
- The low items of §6.3 (duplicated helpers, history comments, doctest candidates) were
  added to `tasks/low-code-cleanups-and-licence-headers.md`.

## Checks

`pytest -m "not slow"` and the format gate passed.
