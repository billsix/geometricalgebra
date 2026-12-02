# CI run on 6693940e: the `generated` and `notebooks` jobs failed (transient)

**Archived:** 2026-12-01

The `checks` run 46636585055 on merge commit `6693940e` (branch
`pin-ty-and-lean-speed-up`) failed its `generated` and `notebooks` jobs with exit code
2\. The failure was transient: nothing in the tree caused it, and nothing was changed.

## Evidence

- Runs on 2026-12-01, read from the public GitHub API (`/actions/runs`,
  `/runs/<id>/jobs`):

  | run | commit | result | failed step |
  | -- | -- | -- | -- |
  | 46567871643 | `8b1ed1bd` | failure | `make check-format` (the `ty` rule rename, `tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`) |
  | 46619967620 | `5f679ddb` | success |  |
  | 46636585055 | `6693940e` | failure | `make check-generated` (so `check-regions` was skipped), `make check-notebooks` |
  | 46639340594 | `618f9a23` | success |  |

- Both failed jobs stopped about 2 min 20 s in, part-way through the image build (which
  takes about 7 min on a runner), before either target's own command ran. `format` and
  `test` built the same image in the same run and passed.

- `git diff --stat 6693940e 618f9a23` touches no build input (`Dockerfile`,
  `entrypoint/`, `pyproject.toml`, `constraints.txt` unchanged), and `618f9a23` passed
  every job.

- At `6693940e`, in a worktree, `make check-generated`, `check-regions` and
  `check-notebooks` (each `MINIMAL_IMAGE=1`) exited 0.

- On branch `ci-local` (same build inputs), `make ci-local` built every image without
  the layer cache and passed all five CI jobs, including `generated` and `notebooks`
  (`tasks/archive/2026/12/01/add-ci-local-target.md`).

- The job log was not read: `/actions/jobs/<id>/logs` answers 403 without an admin
  token, and the maintainer chose to have the agent settle it without the log (William
  Emerison Six <billsix@gmail.com>, 2026-12-01). The image build fetches from dnf
  mirrors, PyPI and the epix stubs, so a network or mirror error is the likely cause,
  unconfirmed.

## What followed

The gap it exposed (no local run of `check-generated`, `check-regions` or
`check-notebooks` before a merge request) is closed by `make ci-local`, and by the rule
in github.com/billsix/runClaudeInContainer
`tasks/reference/git-workflow-conventions.md`, "Run every CI job locally before asking
to merge".
