# Install the image's Python packages with pip, not uv

**Status:** in progress (go-ahead from William Emerison Six <billsix@gmail.com>, 2026-12-01)
**Priority:** 3
**Difficulty:** 3
**Part of:** github.com/billsix/runClaudeInContainer `tasks/replace-uv-with-pip-in-python-image-advice.md` (the decision and the new rule)

## BLUF

Replace every `uv` call in the image build, the entry scripts and `make update-pins` with pip, per
runClaudeInContainer `tasks/reference/python-coding-standard.md` ("Pin direct dependencies"):
`pip install --force-reinstall -c constraints.txt` for packages, plain `pip install --no-deps
--no-index --no-build-isolation -e .` for gacalc itself, and `update-pins` as a `pip freeze` of a
clean venv. Done means no `uv` in the build, and `make ci-local` passes.

## Context

- uv sites: `Dockerfile` (the early setuptools/wheel install, the pinned dependency layer, the
  gacalc install, `UV_LINK_MODE`), `entrypoint/{shell,jupyter,docs,install-epix}.sh`, the
  `update-pins` recipe, `uv` in `entrypoint/01-install-base.sh`.
- **The one thing pip cannot do directly:** the dependency layer ran `uv pip install -r
  pyproject.toml --extra dev --extra notebooks --extra jupyter --extra gl`, which installs the
  dependencies without gacalc (src/ is not copied yet at that layer). pip has no such option. A
  small script, `entrypoint/pyproject_requirements.py`, prints the dependency lists as a
  requirements file for pip; `update-pins` uses it too.
- Docs that name uv: `CLAUDE.md` (the pins paragraph), `tasks/reference/book-and-docs-pipeline.md`,
  `tasks/reference/emacs-lsp-setup.md`. `tasks/reference/design-decisions.md` mentions it as history.

## Plan

1. Switch every install, keeping the pins. `constraints.txt` stays as it is.
2. `make image`, then `make ci-local`; run `make update-pins` once to check the recipe, then restore
   the committed `constraints.txt`.
