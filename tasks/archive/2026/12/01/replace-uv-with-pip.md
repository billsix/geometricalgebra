# Install the image's Python packages with pip, not uv

**Archived:** 2026-12-01

**Part of:** github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/01/replace-uv-with-pip-in-python-image-advice.md` (the decision
and the new rule)

The image no longer uses uv. Per runClaudeInContainer
`tasks/reference/coding-standards/python-coding-standard.md` ("Pin direct
dependencies"), the `Dockerfile` installs packages into the `--system-site-packages`
`/venv` with `pip install --force-reinstall -c constraints.txt` (the early
setuptools/wheel install, the pinned dependency layer, nanobind and sphinx), and gacalc
itself with plain `pip install --no-deps --no-build-isolation .`. The entry scripts'
editable installs (`entrypoint/shell.sh`, `jupyter.sh`, `docs.sh`, `install-epix.sh`)
are plain `pip install --quiet --no-deps --no-index --no-build-isolation -e .`. The pip
cache mount is `/root/.cache/pip`, `UV_LINK_MODE` is gone, the image sets
`PIP_DISABLE_PIP_VERSION_CHECK=1`, and `uv` left `entrypoint/01-install-base.sh`.

pip cannot install a pyproject's dependencies without the project, and the dependency
layer runs before `src/` is copied. `entrypoint/pyproject_requirements.py` (bind-mounted
at build) prints `[project] dependencies` plus the named extras as a requirements file;
the layer and `make update-pins` both use it. `update-pins` now writes `constraints.txt`
as a `pip freeze --all` (minus pip) of a clean venv. `CLAUDE.md`,
`tasks/reference/book-and-docs-pipeline.md`, `tasks/reference/emacs-lsp-setup.md` and
the `install-lean.sh` comments say pip. `constraints.txt` is unchanged.

**Checked 2026-12-01 (nested):** `make format` changed nothing. `make ci-local`:
`checks.yml` format, test, generated and notebooks passed; `lean.yml` failed once when
curl could not reach raw.githubusercontent.com (exit 7), and passed on a rerun with
`--only lean.yml`. `make update-pins` produced the same package set as the committed
lock (it differs only in dropping uv's `# via` comments and spelling `jaraco.classes`
with a dot); the committed file was restored, so no version moved in this change.
