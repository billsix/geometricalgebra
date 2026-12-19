# `make ci-local` runs the fast suite in place of `test-full`

**Status:** in progress

**Priority:** 2

**Difficulty:** 2

**Created:** 2026-12-19 (William Emerison Six <billsix@gmail.com>)

**Source:** option L of github.com/billsix/runClaudeInContainer
`tasks/ci-local-takes-an-hour-options.md`; the maintainer chose it on 2026-12-19 and
asked for the change to be made here, in geometricalgebra.

## BLUF

`make ci-local`, the gate before a merge request, takes about 75 minutes, and about 30
of them are the 15 tests marked `slow`. The gate was made so a change meets a freshly
built image and every CI job's own command, after CI's `format` job failed on three
pushes that an older local image passed
(`tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`); rerunning the slow tests
was not its purpose. Done means `make ci-local` runs `make test` in place of the `test`
job's `make test-full`, runs the full suite when asked or when the code the slow tests
exercise changed, says in its output which it ran, and `CLAUDE.md` describes it.

## Context

- The target and its comment are in `Makefile` (`ci-local`); the tool is
  `tools/ci_local.py`, vendored and not to be edited here; its `--skip FILE:JOB=REASON`
  leaves a job out and reports it as SKIPPED.
- `make test` is `pytest -m "not slow"`; `make test-full` is the whole suite and is what
  `.github/workflows/checks.yml` runs, unchanged by this task.
- Measured 2026-12-19: `make test` 1,494 tests in 106 s; `test-full` 1,508 tests in
  1,903 s.
