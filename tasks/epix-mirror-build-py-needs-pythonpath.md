# epix-mirror: `build_py.sh` assumes `epix` is importable

**Status:** proposed — needs go-ahead

**Priority:** 8

**Difficulty:** 1

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §9.2 F19;
`tasks/archive/2026/11/19/epix-type-stubs-for-pyright.md`, "Left for the maintainer"

## BLUF

In github.com/billsix/epix-mirror, `entrypoint/build_py.sh` runs
`nanobind.stubgen -m epix._epix` and assumes `epix` can be imported. That holds in
epix-mirror's own image and failed in gacalc's build; gacalc works around it. Done means
the upstream script runs that step with `PYTHONPATH=python`, gacalc's `EPIX_COMMIT`
moves to that commit, and the workaround is removed or left with a comment saying it is
no longer needed.

## Context

- The work is in another repository; it needs that repository mounted. The maintainer
  pushes there.
- gacalc's side: `entrypoint/install-epix.sh` and the `EPIX_COMMIT` ARG in the
  `Dockerfile`; the stubs for an image without ePiX: `entrypoint/install-epix-stubs.sh`.
- The source task says the workaround stays harmless once the upstream fix exists, so
  nothing breaks if this waits.

## Plan

1. In epix-mirror: set `PYTHONPATH=python` for the stubgen step; build its image.
2. In gacalc: bump `EPIX_COMMIT`, `make image`, `make docs`, `make check-notebooks`.
