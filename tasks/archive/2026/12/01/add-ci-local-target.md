# Add a local-only `make ci-local` target that runs every CI job

**Archived:** 2026-12-01

**Part of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/01/run-ci-jobs-locally-before-merge.md` (the rule and the tool)

`make ci-local` runs every `make` line in `.github/workflows/checks.yml` and `lean.yml`
the way CI runs it, with each image built without the layer cache
(`BUILDAH_LAYERS=false`; `CACHED=1` reuses the cache), and prints a PASS/FAIL line per
job. No workflow calls it.

- `tools/ci_local.py` is vendored byte-identical from
  github.com/billsix/runClaudeInContainer `tasks/reference/ci_local.py`. It reads the
  workflow files each run, so a new CI job needs no change to the target.
  `pyproject.toml` exempts it from `T201` (it prints its report), like the other
  command-line tools.
- `lean.yml` runs only on a tag push, but it is a check, not a publish, so `ci-local`
  runs it too.
- It was written because CI's `generated` and `notebooks` jobs had never been run
  locally before a merge request
  (`tasks/archive/2026/12/01/ci-run-6693940e-generated-and-notebooks-failed.md`).

## First full run (2026-12-01, nested in the sandbox, no layer cache)

| job | command | time | result |
| -- | -- | -- | -- |
| `checks.yml:format` | `make check-format MINIMAL_IMAGE=1` | 4.2 min | PASS |
| `checks.yml:test` | `make test-full MINIMAL_IMAGE=1` | 32.7 min | PASS |
| `checks.yml:generated` | `make check-generated MINIMAL_IMAGE=1` | 4.7 min | PASS |
|  | `make check-regions MINIMAL_IMAGE=1` | 7.1 min | PASS |
| `checks.yml:notebooks` | `make check-notebooks MINIMAL_IMAGE=1` | 8.7 min | PASS |
| `lean.yml:lean` | `make lean MINIMAL_IMAGE=1 USE_LEAN=1` | 14.9 min | PASS |

About 72 minutes in all, exit 0. Every step ran; none was reported as not run.
