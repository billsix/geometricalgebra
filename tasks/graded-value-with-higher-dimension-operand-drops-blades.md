# A graded value combined with a higher-dimension operand drops blades

**Status:** approved, not started (decision recorded 2026-12-27)

**Priority:** 2

**Difficulty:** 4

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.1 F1

## BLUF

`(1 * g2.Vector.e_1) * Gn(e_3)` returns the zero `g2.G`, and `+` loses the `e_3` term: a
wrong answer with no error. The generated fallback for graded types coerces the other
operand to the dimension's full class, which discards blades it cannot hold. Done means
the mixed operations either give the right `Gn` value or raise, in both operand orders,
with tests.

## Start here (cold start)

- Nothing of this task is started: no code, test or page has changed for it.
- Branch off `master` (which holds the 2026-12-26 review batch and the fixes for
  follow-ups F2, F4, F5 and F8), commit unsigned (`git commit --no-gpg-sign`), run the
  format gate before each commit, and `make ci-local` before asking for the merge.
- Run project code in the container: `make shell-exec EXPOSE_PORT= CMD="..."`. The
  everyday tests are `make shell-exec EXPOSE_PORT= CMD='pytest -m "not slow" -q'` (2245
  passed, 2 skipped on 2026-12-27).
- `make ci-local` leaves a lean image tagged `gacalc:latest`. Tag the full image first
  (`podman tag localhost/gacalc:latest localhost/gacalc:full-before-ci-local`) and tag
  it back afterwards, or ePiX and Lean are missing from later runs.
- The gate tools are pinned in `constraints.txt` (`ty` 1.5.0, `ruff` 0.17.8, `pytest`
  9.2.0).
- Read first: `tools/gen_specialized.py`, function `dispatch_method` (its `case _` arm
  is the fallback) and the nested helper `coerce_pair_gn` further down, which builds the
  `left/right: Gn = Gn.from_blade_dict(...)` pair the full class uses; then
  `tasks/reference/code-generator-architecture.md`.
- Regenerate g1 to g3 with
  `make shell-exec EXPOSE_PORT= CMD="python tools/gen_specialized.py"`;
  `make check-generated` proves the generator deterministic. `make test-all-dims`
  generates g1 to g5 and takes about 1.5 hours: run it in the background to a log.
- Related: `tasks/test-g4-g5-before-dist.md` (the gate that would catch this fault) and
  `tasks/archive/2026/12/27/project-wrong-on-mixed-grade-values.md` (F2, which made
  `project` raise on a bad `onto`; a model for the changelog wording of a new error).

## Context

- Reproduced in the project's container on 2026-12-26:
  - `(1 * g2.Vector.e_1) * Gn(e_3)` → zero `g2.G`; the reversed order → `Gn` holding
    `-e_13` (right);
  - `(1 * g2.Vector.e_1) + Gn(e_3)` → `g2.G(coeff_e_1=1)`; `g2.G.e_1 + Gn(e_3)` is
    right;
  - `g2.Scalar.from_real(2) * (1 * g3.Vector.e_3)` → zero.
- Cause: `tools/gen_specialized.py`, the `case _` arm of `dispatch_method`, with the
  coercion helper above it (find them with `git grep -n "def dispatch_method"`). The arm
  calls `G.from_blade_dict`, and `G.from_blade_dict({(3,): 9})` returns zero without
  raising. The full class's own fallback goes through `Gn`.
- The generated modules `src/gacalc/g1.py` … are never edited by hand: change the
  generator and regenerate (`CLAUDE.md`, the output → source mapping;
  `tasks/reference/code-generator-architecture.md`).
- `tests/test_generator.py` does not cover `dispatch_method`.
- A second, smaller hole on the same path: `g2.Scalar.from_blade_dict({(2, 1): 5})`
  returns `Scalar(0)` where `Vector` raises (the review's §5.3).

## Plan

1. Write the failing tests first: each graded type of g2 and g3 against a `Gn` value and
   against a graded value of the other dimension, for `+`, `-`, `*`, `^` and the dot, in
   both orders, compared with the same computation done wholly in `Gn`.
2. Change the fallback to widen to `Gn` (decision 1); make `from_blade_dict` raise on a
   key the class cannot hold, in every generated class.
3. Regenerate; `make check-generated`.
4. `CHANGELOG.md` `[Unreleased]`: a Fixed entry (a result type changes for these mixes).

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.
`make test-all-dims` once, since the generator changed.

## Decisions

1. **The mixed operation widens to `Gn`**, as the full class `G` does; it does not
   raise. A graded value of one dimension combined with a `Gn` value, or with a value of
   a higher dimension, returns the `Gn` result of the same computation done wholly in
   `Gn`, in both operand orders. (William Emerison Six <billsix@gmail.com>, 2026-12-27;
   the agent's recommendation, accepted.)
   - Why: `g2.G.e_1 + Gn(e_3)` already widens, and the reversed order of the failing
     product already returns the right `Gn`; raising would make the graded types
     stricter than the full class they stand for.
   - `from_blade_dict` raising on a key the class cannot hold (plan step 2) is not part
     of this question and stays in the plan; it is a breaking change for a caller who
     relied on the silent zero, so mark it so in `CHANGELOG.md`.

## Open questions

None.
