# Pin `pytest`, and regenerate `constraints.txt` with `make update-pins`

**Completed:** 2026-12-27

**Source:** `tasks/review/2026/12/26/repo-review.md` §8.1 F5

## What was done

The maintainer asked for the work on 2026-12-27 ("make a branch, do the work").

- `pytest` is in the `dev` extra of `pyproject.toml` and `python3-pytest` is gone from
  `entrypoint/01-install-base.sh`. The image has `/venv/bin/pytest` (9.2.0) and no
  `/usr/bin/pytest`.
- `constraints.txt` is `make update-pins`' `pip freeze` again (158 pins, 163 before),
  with that target's header in place of the `uv pip compile` one.
- The regeneration moved 48 packages. The two large jumps are `ty` 0.0.107 to 1.5.0 and
  `PyOpenGL` 3.1.10 to 4.0.0. `matplotlib` and its dependencies, `pandas`, `bleach` and
  `httpx` left the set; `pytest` and its dependencies joined it.
- `PyOpenGL` 4 ships type stubs, which raised two findings in `src/gacalc/gl/`: an
  unused `ty: ignore` in `cayley_gl.py` (removed) and a draw mode typed
  `int | Constant` in `grapher2d.py` (now `int`, which a GL constant is).
- `CLAUDE.md` names `pytest` among the pinned gate tools.

## Checks

A full `make image` on the new pins. The format gate passed. `pytest -m "not slow"`
collected the same tests as before the change: 2245 passed, 2 skipped.
`basedpyright notebooks/`: 0 errors. `make docs` and `make ci-local FULL=1` were run
for the branch after this commit; their results are in the merge request.

## Not done

- No window was opened with `PyOpenGL` 4: the graphers and the Cayley viewer are
  checked by their headless tests only.
- `sympy`, `pandas`, `setuptools` and `wheel` are still installed from dnf as well
  (the review's §8.4). `pandas` is no longer in the pinned set, so the dnf copy is the
  only one. No open task covers these.
