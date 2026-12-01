# Add a local-only `make ci-local` target that runs every CI job

**Status:** in progress
**Priority:** 3
**Difficulty:** 2
**Part of:** github.com/billsix/runClaudeInContainer `tasks/run-ci-jobs-locally-before-merge.md` (the rule and the tool)

## BLUF

Vendor the shared `tools/ci_local.py` and add `make ci-local`. The target runs every `make` line in
`.github/workflows/checks.yml` and `lean.yml`, with each image built without the layer cache, and
prints a pass/fail summary per job. Done means the target exists and one full run is recorded here.

## Context

- Before this, the batch gate before a merge request was `make test` plus CI's `make check-format
  MINIMAL_IMAGE=1`. The `generated` and `notebooks` jobs had no local run
  (`tasks/ci-run-6693940e-generated-and-notebooks-failed.md`).
- The tool's rules (what it runs, what it reports as not run, `BUILDAH_LAYERS=false`) are in
  runClaudeInContainer `tasks/reference/git-workflow-conventions.md`, "Run every CI job locally before
  asking to merge".
- `lean.yml` runs only on a tag push, but it is a check, not a publish, so `ci-local` runs it too.

## Plan

1. Copy `tools/ci_local.py` byte-identically from the canonical. Exempt it from `T201` in
   `pyproject.toml`, like the other command-line tools.
2. Add the `ci-local` target next to the other CI targets.
3. Run `make ci-local` and record the summary and timings.
