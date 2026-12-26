# `check_epix_keywords.py` never scans the figure modules

**Status:** proposed — needs go-ahead

**Priority:** 4

**Difficulty:** 3

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.2 F8

## BLUF

The gate that requires keyword arguments in ePiX calls globs `src/gacalc/epixscene/*.py`
without recursing, so the 58 modules of `src/gacalc/epixscene/figures/` are never
checked. Pointed at them on 2026-12-26 it reported 38 positional arguments and 70
unknown callees. Done means the default run covers the figure modules, its other blind
spots are closed, and it passes.

## Context

- `tools/check_epix_keywords.py`: the non-recursive `HELPERS.glob("*.py")`; it skips any
  callee deeper than `name.attr(...)`, which hides `epix.camera.at(camera)` in
  `src/gacalc/epixscene/frame_scene.py` and `scene3d.py`; it drops unknown callees in
  notebooks; it crashes on a relative path argument when there are findings; its `KNOWN`
  table is short for two helpers, so `--fix` could write a syntax error.
- All 38 positional findings are `with_basis_names(r"…")`.
- The rule it enforces and the helpers: `tasks/reference/book-and-docs-pipeline.md`
  (ePiX figures) and `CLAUDE.md`.
- `tasks/move-generic-figure-helpers-to-epix.md` is open on the same helpers; read it
  before changing `KNOWN`.

## Plan

1. Make the default scan recursive; fix the relative-path crash; complete `KNOWN` from
   the helpers' signatures (read them with `ast`, so the table cannot fall behind).
2. Decide the 70 unknown callees: add each to the table or exempt it by name with a
   reason.
3. Fix the 38 positional arguments and the two `epix.camera.at` calls.
4. `make docs` and look at a sample of figures: the output should not change.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.
