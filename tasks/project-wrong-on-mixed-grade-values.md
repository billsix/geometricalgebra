# `project` returns zero for a mixed-grade value, and accepts a bad `onto`

**Status:** proposed — needs go-ahead

**Priority:** 2

**Difficulty:** 3

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.1, §4.2 F2

## BLUF

`Gn.project(onto=e_1)(2 + 1 * e_1)` returns zero, though projection is labelled linear
and the parts project to `2` and `e_1`. Done means `project` sums the per-grade
projection over the value's grades, validates `onto` as `reject` and `reflect` do, and
tests hold both.

## Context

- Reproduced in the container on 2026-12-26: `Gn.project(onto=e_1)(2 + 1 * e_1)` and
  `Gn.project(onto=e_1)(1 * e_1 + (e_1 ^ e_2))` both return zero.
- The code: `project` in `src/gacalc/base.py` (find the grade test with
  `git grep -n "def project" src/gacalc/base.py`). The 2026-11-08 review's §4.1 fix
  covered pure grades; this is its mixed-grade remainder.
- `onto` is not validated: `project(onto=zero)` returns zero where `reject` and
  `reflect` raise; `project(onto=Gn.from_real(5))` returns zero; `project(onto=[])`
  raises `TypeError`; a list holding a bivector is accepted, because
  `outer_product_of_vectors` never calls `require_vectors`.
- Guards are written with `@validation_guard` and raise from the code that discovers the
  fault (`tasks/reference/python-coding-standard-gacalc.md`).
- `tasks/generalize-reject-reflect-higher-grade.md` is the open task on the neighbouring
  functions; read it so the two agree.

## Plan

1. Failing tests first: linearity over a mixed-grade value in `Gn`, g2 and g3, numeric
   and symbolic; each bad `onto`.
2. Sum the per-grade branch over `grades()`.
3. Add the `onto` guards; call `require_vectors` in `outer_product_of_vectors`.
4. A doctest on `project` showing a mixed-grade input. `CHANGELOG.md`: Fixed.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.
