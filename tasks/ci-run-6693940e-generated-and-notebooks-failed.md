# CI run on 6693940e: the `generated` and `notebooks` jobs failed

**Status:** in progress — the cause needs the job log, which only the maintainer can read
**Priority:** 2
**Difficulty:** 2

## BLUF

The `checks` run on merge commit `6693940e` (branch `pin-ty-and-lean-speed-up`) failed its
`generated` and `notebooks` jobs with exit code 2. The next push, `618f9a23`, passed every job,
and no build input changed between the two commits. So the failure looks transient, during the
image build. Done means: the log names the cause, and either it is transient (record it, nothing
to fix) or it is real (fix it, and prove it with the same `make` target in a fresh image).

## Context

- Workflow: `.github/workflows/checks.yml`. There are four jobs, `format`, `test`, `generated`
  and `notebooks`. Each one is `make <target> MINIMAL_IMAGE=1`, so each builds the lean image
  first.
- Runs on 2026-12-01, read from the public GitHub API (`/actions/runs`, `/runs/<id>/jobs`):

  | run | commit | result | failed step |
  |---|---|---|---|
  | 46567871643 | `8b1ed1bd` | failure | `make check-format` (the `ty` rule rename, fixed and archived in `tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`) |
  | 46619967620 | `5f679ddb` | success | |
  | 46636585055 | `6693940e` | failure | `make check-generated` (so `check-regions` was skipped), `make check-notebooks` |
  | 46639340594 | `618f9a23` | success | |

- **Why it looks transient:**
  - Both failed jobs stopped about 2 min 20 s in (11:27:24 → 11:29:44 and → 11:29:42). The
    passing jobs of the next run took about 7 min, which is how long the image build takes. So
    both died at the same moment, part-way through the image build, before either target's own
    command ran.
  - In the same run, `format` and `test` built the same image on other runners and passed.
  - `git diff --stat 6693940e 618f9a23` touches only `src/gacalc/{transforms,frame}.py`,
    `CHANGELOG.md` and task/reference docs. The build inputs (`Dockerfile`, `entrypoint/`,
    `pyproject.toml`, `constraints.txt`) are unchanged.
  - Locally, against the lean image built this session from the pin-ty tree,
    `make check-generated MINIMAL_IMAGE=1` exits 0 ("generator is deterministic").
  - The image build fetches from the network in several steps: the `dnf` installs, `uv pip`
    against PyPI, and the epix stubs. Two runners failing in the same minute fits a mirror or
    registry outage.
- **What the sandbox cannot see:** the job log. `/actions/jobs/<id>/logs` answers 403 ("Must
  have admin rights") without the maintainer's token. The check-run annotation says only
  "Process completed with exit code 2" (make's own failure code).

## Plan

1. The maintainer reads the failed step's log. Either run `[HOST] gh run view 46636585055
   --log-failed` or open the run on GitHub, then paste the last ~40 lines of the `generated` job
   here.
2. If the log shows a network or registry error during the image build: record it below. Nothing
   to fix. Optionally, "Re-run failed jobs" on the run to turn it green.
3. If it shows a real error: reproduce it with `make check-generated MINIMAL_IMAGE=1` and
   `make check-notebooks MINIMAL_IMAGE=1` in a freshly built image (`podman build --no-cache`),
   fix it, and rerun both.

## Gap this exposed (handled in its own task)

The pin-ty batch ran `make test` and CI's `make check-format` before asking to merge, but not
`check-generated`, `check-regions` or `check-notebooks`, the other two CI jobs. If this failure
had been real, the local gate would have missed it. The general fix (run every CI job's command
before asking to merge, in every project) is a separate task in
github.com/billsix/runClaudeInContainer: `tasks/run-ci-jobs-locally-before-merge.md`.

## Open questions

1. Can you paste the failed step's log from run 46636585055 (`generated` job)? `gh run view
   46636585055 --log-failed` on the host prints it.
