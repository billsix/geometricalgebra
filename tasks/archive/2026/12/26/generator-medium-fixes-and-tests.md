# Generator: fallbacks fixed, ruff's result checked, emitters tested

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.3 F16

The review listed medium faults in `tools/gen_specialized.py` and emitters with no test.
Each fault was reproduced in the container first.

## Fixed

- **`Versor.sandwich`'s fallback** rebuilt its result as the full class `G`. It now
  rebuilds it as the operand's own type, as the closed-form arms do, so a `Gn` operand
  comes back a `Gn`.
- **A zero versor** raised a bare "division by zero". `base._reciprocal` now raises
  `ZeroDivisionError("cannot invert a zero magnitude")` for an `int`, a `float` or a
  symbolic value sympy knows is zero (a symbolic zero used to return `zoo`).
- **The `__rmul__` fallback** of every graded type computed `self * lhs`, the product in
  the wrong order. It returns `NotImplemented`, as `MultiVectorBase.__rmul__` does. One
  visible change: `fractions.Fraction(1, 2) * v` returned a `G` holding `Fraction`
  coefficients (typed `Vector`), and now raises `TypeError`. It is in the changelog as
  breaking.
- **ruff's result is checked.** A missing ruff stops the generation, and after
  `ruff check --fix` and `ruff format` a second `ruff check` (ignoring `E501`, the
  docstring lines the formatter may not rewrap) fails it on any finding.
- **Template locals** `plane` and `d` are annotated.
- **Docstring examples** write a symbolic coefficient through `G.from_real` and compare
  with `1 * Vector.e_1`, not a bare blade or the keyword constructor. `v * e_12` stays
  in the quarter turn's examples: the blade is the operator there, as in the page's own
  formula.
- **The three nested functions** of 𝒢₂'s `rotate_90_degrees` have docstrings.
- **`Odd`'s class docstring** says "the odd part (grades 1, 3)" where it said "a graded
  part". The review's "names 𝒢₃ in every dimension" was not reproduced: the class
  docstring takes its dimension from the type, and the method texts that say 𝒢₃ are used
  for g1 to g3 only.

## Structure and tests

- `generate_constants`, `generate_quarter_turn` and `inject_method_docstrings` are at
  module level; with that change alone g1 to g3 came out byte-identical.
- `tests/test_generator.py` gained ten tests: those three, `selected_dims`, `eq_method`,
  `class_header_stmts`, `product_overload_stubs`, `dispatch_method` and
  `inject_region_markers`. `tests/test_degenerate_input.py` gained three for the
  fallbacks.

## Not done

- `generate_graded_type` is still about 1,600 lines.
- The full classes' binary methods rebind their `rhs` parameter, nine rows a module in
  the shared `check_local_annotations.py`.
- Both are recorded in `tasks/low-code-cleanups-and-licence-headers.md`.
- `Scalar.from_blade_dict`'s missing key check belongs to
  `tasks/graded-value-with-higher-dimension-operand-drops-blades.md`, which is not
  approved; only its local was annotated here.
- The review's "nine more" untested emitters were not all given tests.

## Checked

In the container: the generator run twice gives identical files; both region checks
pass; `ty check tests tools src` is clean; `pytest -m "not slow"` 2145 passed, 2
skipped. `make test-all-dims` (g1 to g5, about 1.5 hours) was started on this commit in
a copy of the tree; its result is in the branch's merge request.
