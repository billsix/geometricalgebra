# `make ci-local` runs the fast suite and scopes the Lean job

**Archived:** 2026-12-19

**Source:** options L and F of github.com/billsix/runClaudeInContainer
`tasks/ci-local-takes-an-hour-options.md`, chosen by the maintainer (William Emerison
Six <billsix@gmail.com>, 2026-12-19), who asked for the change to be made in this repo.

`make ci-local`, the gate before a merge request, took 72 to 97 minutes for a change of
any size. It was made so a change meets a freshly built image and every CI job's own
command, after CI's `format` job failed on three pushes that an older local image passed
(`tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`); rerunning the slow tests
and the Lean build on every branch was not its purpose. The target now decides two jobs
by what the branch changes, and an ordinary branch took 26 minutes.

## What was done

- `Makefile`, `ci-local`: the recipe compares the branch and the working tree with
  `CI_LOCAL_BASE` (default `master`) over two path lists and builds `--skip` arguments
  for `tools/ci_local.py`, which is unchanged (byte-identical to the canonical copy).
  - **`checks.yml:test`** (`make test-full`) is skipped and `make test MINIMAL_IMAGE=1`
    runs after the tool, with the same `BUILDAH_LAYERS` setting and its own PASS or FAIL
    line, unless a file in `CI_LOCAL_SLOW_PATHS` changed.
  - **`lean.yml:lean`** is skipped unless a file in `CI_LOCAL_LEAN_PATHS` changed.
  - `FULL=1` runs everything, and so does a base that cannot be read.
- `CLAUDE.md`: the `make ci-local` entry describes both.
- GitHub's workflows are unchanged: the full suite runs on every push, the Lean job on
  `v*` tags.

## Decisions (the agent's, under the maintainer's "use your discretion")

- **The switch is in the Makefile, not only in `CLAUDE.md`**, so the maintainer's own
  `make ci-local` gets the short run and no one has to remember a rule.
- **`CI_LOCAL_SLOW_PATHS`** is the four test files that hold a `slow` mark, the library
  modules they exercise (`base.py`, `frame.py`, `functions.py`, `gn.py`,
  `transforms.py`), the generator, and `pytest.ini` and `conftest.py`. A new `slow` test
  in another file must be added to the list; nothing checks that.
- **`CI_LOCAL_LEAN_PATHS`** is `proofs`, `Dockerfile`, `.dockerignore`, `entrypoint`,
  `constraints.txt`, `pyproject.toml`, `setup.py` and `.github/workflows/lean.yml`. The
  `Makefile` is not in it, though it passes the build arguments: nearly every branch
  touches it for some other target.
- **An unreadable base means everything runs**, the safe side.

## Checked

- Each branch of the recipe, with stand-ins for `python3` and `$(MAKE)`: clean branch
  (both skips, fast suite, exit 0), `FULL=1` (no skips), an edited
  `proofs/GacalcProofs.lean` with `CACHED=1` (`--cached`, Lean job kept), an edited
  `src/gacalc/gn.py` (full suite, Lean job skipped), a missing base ref (no skips), and
  a failing fast suite (FAIL line, nonzero exit).

- One real run on this branch, 2026-12-19, nested in the sandbox, no layer cache, exit
  0, about 26 minutes:

  | job | result | time |
  | -- | -- | -- |
  | `checks.yml:format` | PASS | 5.2 min |
  | `checks.yml:test` | SKIPPED (`make test` stands in) |  |
  | `checks.yml:generated` | PASS | 5.4 + 4.7 min |
  | `checks.yml:notebooks` | PASS | 4.8 min |
  | `lean.yml:lean` | SKIPPED (no Lean path changed) |  |
  | `make test MINIMAL_IMAGE=1` | PASS, 1,493 passed, 15 deselected, pytest 103 s | about 6.5 min with its image build |

  The same day a full run on another branch took about 97 minutes (`test-full` 38.0 min,
  the Lean job 27.9 min).

- The format gate was not run in the container for this branch: the change is a Makefile
  recipe and prose; `mdformat` was run on the Markdown.

## What is left of the time

About 20 of the 26 minutes are five builds of the same lean image. Building it once per
run, or pulling a prebuilt one, is proposed in github.com/billsix/runClaudeInContainer
`tasks/ci-local-takes-an-hour-options.md` (option A) and
`tasks/prebuilt-project-images-from-a-registry.md`.
