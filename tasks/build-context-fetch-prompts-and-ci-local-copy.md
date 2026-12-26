# Build layer: `.dockerignore`, fetch scripts that can prompt, the `ci_local.py` copy

**Status:** approved 2026-12-26; not started

**Priority:** 5

**Difficulty:** 2

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §8.2, §5.3 F21

## BLUF

Three small build-layer gaps against the shared conventions. Done means the build
context leaves out the large generated trees, the two fetch scripts cannot ask for
credentials, and `tools/ci_local.py` is byte-identical to the canonical copy as
`pyproject.toml` says.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- `.dockerignore` omits `proofs/.lake` (7.6 GB on the review's machine), `output/`,
  `book/docs/_build/` and the `gacalc-*.tar` that `make image-export` writes. Nothing is
  baked into the image; the cost is sending the context.
- `entrypoint/install-epix.sh` and `entrypoint/install-texexp.sh` run `git fetch`
  without `GIT_TERMINAL_PROMPT=0`, an empty `GIT_ASKPASS` and a cleared
  `credential.helper` (the shared rule "A fetch script never asks for credentials",
  github.com/billsix/runClaudeInContainer `tasks/reference/shell-and-gate-scripts.md`).
- `tools/ci_local.py` differs from the canonical copy in three trailing-comma rewraps;
  it also calls `sys.exit` at import when PyYAML is missing, which belongs upstream.
- After editing a script, restore its executable bit
  (`git ls-files -s -- 'entrypoint/*.sh'`).
- The review's other §8.2 items are decisions, not in this task: the PyPI credential in
  the container (its question 2) and `make docs` in no CI job.

## Plan

1. Add the four entries to `.dockerignore`; time `make image`'s context step before and
   after.
2. Add the three settings to both fetch scripts; `make image` with a fresh cache for
   those layers.
3. Copy `ci_local.py` from the canonical repository and exclude it from ruff's format
   step, with a comment naming the upstream.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
- The PyPI upload stays in the container: `make upload`, `upload-test` and `release` may
  mount `~/.pypirc` and pass `TWINE_PASSWORD`. "This is an exception to my normal rule"
  that no publish credential enters a container (William Emerison Six
  <billsix@gmail.com>, 2026-12-26). `CLAUDE.md` records it.
