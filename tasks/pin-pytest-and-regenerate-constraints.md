# Pin `pytest`, and regenerate `constraints.txt` with `make update-pins`

**Status:** proposed — needs go-ahead

**Priority:** 2

**Difficulty:** 3

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §8.1 F5

## BLUF

The test gate's runner is the one gate tool that is not pinned: `pytest` comes from dnf,
so CI's fresh image can get a different version from a local one. And `constraints.txt`
still carries a `uv pip compile` header that `make update-pins` has not written since
2026-12-01. Done means `pytest` is installed in `/venv` from a pin, the dnf line is
gone, `constraints.txt` is this project's `pip freeze`, and `make ci-local` passes.

## Context

- `entrypoint/01-install-base.sh` installs `python3-pytest`; `pytest` is in no extra and
  not in `constraints.txt`; there is no `/venv/bin/pytest`.
- `CLAUDE.md` ("pinned gate tools") gives the reason: "a dnf package cannot be pinned,
  and CI's fresh image would get a newer gate than a local one". The incident that rule
  came from: `tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`.
- `constraints.txt` last changed in `e4108196` (2026-12-03); how that edit was made is
  not known. `make update-pins` (`Makefile`) writes a `pip freeze` with its own header.
- The shared rule (github.com/billsix/runClaudeInContainer `CLAUDE.md`, "Python deps in
  a container image"): `pip install --force-reinstall` every package into `/venv`, pin
  the whole resolved set. `sympy`, `pandas`, `setuptools` and `wheel` are also installed
  from dnf and shadowed by venv copies (the review's §8.4).
- A doctest plugin or `pytest` option the suite relies on may behave differently in the
  pinned version: compare the collected test count before and after (2,077 passed for
  `make test` on 2026-12-26).

## Plan

1. Add `pytest` to the `dev` extra or `entrypoint/image-requirements.in`; remove
   `python3-pytest` from the dnf list.
2. `make update-pins`; read the diff of `constraints.txt` (expect the header to change
   and versions to move); `make image`.
3. Confirm `/venv/bin/pytest` exists and is the one `make test` runs.
4. Update `CLAUDE.md` where it lists the pinned tools.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request. Here
`make ci-local FULL=1`, since the image changed.
