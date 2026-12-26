# The build context, the fetch scripts' prompts and the `ci_local.py` copy

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §8.2, §5.3 F21

Three small gaps in the build layer against the shared conventions of
github.com/billsix/runClaudeInContainer.

## What changed

- **`.dockerignore`** leaves out `proofs/.lake` (8.0 GB here), `output/` (143 MB),
  `book/docs/_build/` (141 MB) and `gacalc-*.tar`. The image never copied them; the
  build only sent them.
- **`entrypoint/install-epix.sh` and `entrypoint/install-texexp.sh`** set
  `GIT_TERMINAL_PROMPT=0` and an empty `GIT_ASKPASS`, and fetch with
  `-c credential.helper=`. Both keep their executable bit.
- **`tools/ci_local.py`** is the canonical copy again (it had three hand-added trailing
  commas). `pyproject.toml` has a `[tool.ruff.format]` `exclude` naming it and
  `tools/check_sphinx_regions.py`, with a comment naming the upstream, so the formatter
  leaves both as they are.

## Decision recorded

The PyPI upload stays in the container: `make upload`, `upload-test` and `release` may
mount `~/.pypirc` and pass `TWINE_PASSWORD`. "This is an exception to my normal rule"
that no publish credential enters a container (William Emerison Six <billsix@gmail.com>,
2026-12-26). `CLAUDE.md` records it beside `make dist`. A `git push` credential still
never enters a container.

## Checked

In the project's container, each script run as the image build runs it:

| Run | Result |
| -- | -- |
| `install-texexp.sh`, a repository that does not exist | exit 128 after 1 s, "terminal prompts disabled" |
| `install-epix.sh`, a repository that does not exist | exit 128 at once, the same message |
| `install-texexp.sh`, the pinned commit | installed `texExpToPng`, 5 s |
| `install-epix.sh`, the pinned commit | fetched `fd02850e…`, built and installed epix 1.2.22, 23 s |

`ruff format --check` leaves the two vendored tools alone, and `cmp` shows
`tools/ci_local.py` identical to the canonical file. The format gate passed.

## Not done

- No `make image` was run for this task alone: the scripts are bind-mounted into the
  build, so the next full image build picks them up, and the batch builds the images
  once at its end. The time the smaller context saves was not measured.
- `ci_local.py` exits at import when PyYAML is missing. That belongs in the canonical
  copy, in github.com/billsix/runClaudeInContainer.
- `make docs` runs in no CI job; the review lists that as a decision for the maintainer.
