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

## What was done (2026-12-19)

- `Makefile`, `ci-local`: the target passes `--skip checks.yml:test=...` to
  `tools/ci_local.py` and then runs `make test MINIMAL_IMAGE=1` itself, with the same
  `BUILDAH_LAYERS` setting the tool uses, and prints its own PASS or FAIL line. The tool
  is unchanged (it stays byte-identical to the canonical copy).
- The full suite runs instead when `FULL=1` is given, when `git diff` against
  `CI_LOCAL_BASE` (default `master`) or the working tree touches a file in
  `CI_LOCAL_SLOW_PATHS`, or when that comparison fails (no such ref).
- `CLAUDE.md`: the `make ci-local` entry describes the swap.

## Decisions (the agent's, under the maintainer's "use your discretion")

- **The switch is in the Makefile, not only in `CLAUDE.md`**, so the maintainer's own
  `make ci-local` gets the short run too, and no one has to remember a rule.
- **`CI_LOCAL_SLOW_PATHS`** is the four test files that hold a `slow` mark, the library
  modules they exercise (`base.py`, `frame.py`, `functions.py`, `gn.py`,
  `transforms.py`), the generator, and `pytest.ini` and `conftest.py`. A new `slow` test
  in another file must be added to the list; nothing checks that.
- **`CI_LOCAL_LEAN_PATHS`** is `proofs`, `Dockerfile`, `.dockerignore`, `entrypoint`,
  `constraints.txt`, `pyproject.toml`, `setup.py` and `.github/workflows/lean.yml`. The
  `Makefile` is not in it, though it passes the build arguments: nearly every branch
  touches it for some other target.
- **An unreadable base means the full suite**, the safe side.

## The Lean job runs only when proofs or the image changed (added 2026-12-19)

The maintainer (William Emerison Six <billsix@gmail.com>, 2026-12-19): "yes, skip the
Lean job when proofs and the image are unchanged" (option F of the source task). The
target now builds its `--skip` arguments from two comparisons: `checks.yml:test` as
above, and `lean.yml:lean` unless a file in `CI_LOCAL_LEAN_PATHS` changed. `FULL=1` and
an unreadable base run both. The tool reports the left-out job as SKIPPED with its
reason.

## Checked

Each branch of the recipe was run with stand-ins for `python3` and `$(MAKE)`: clean
branch (both skips passed, fast suite, exit 0), `FULL=1` (no skips), an edited
`proofs/GacalcProofs.lean` with `CACHED=1` (`--cached`, Lean job kept, fast suite), an
edited `src/gacalc/gn.py` (full suite, Lean job skipped), a missing base ref (no skips),
and a failing fast suite (FAIL line, nonzero exit). `python3 tools/ci_local.py --list`
with the skip shows `checks.yml:test` as SKIPPED and the other four jobs planned.
`mdformat` was run on the two Markdown files; the format gate was not run in the
container, since the change is a Makefile recipe and prose.

**Owed:** one real `make ci-local` with the new target, for its time and summary.
