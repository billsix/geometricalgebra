# Pin `ty` and `ruff` in the venv, so a fresh image runs the same gate as an old one

**Created:** 2026-12-01 (from
`tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`) · **Done:** 2026-12-01
(go-ahead from William Emerison Six <billsix@gmail.com>, answering "install `ty` and
`ruff` into the venv, pinned in `constraints.txt`": "yes")

## Outcome

The format gate's `ty` and `ruff` now come from `/venv` at the versions in
`constraints.txt` (ty 0.0.107, ruff 0.17.4), and neither is installed from dnf, so a
fresh CI image and an older local one run the same gate. `make format` in the rebuilt
full image and `make check-format MINIMAL_IMAGE=1` (CI's command, built as
`CONTAINER_NAME=gacalc-lean` so the full image's tag was kept) both passed with no
changes.

## What changed

- `pyproject.toml`: `ty` joined `ruff` in the `dev` extra. `ruff` was already there and
  already pinned at 0.17.4; the dnf copy was only shadowed by the venv's. The task had
  planned `entrypoint/image-requirements.in`, but the `dev` extra is where the image's
  other gate tools live and the Dockerfile installs it with no extra step.
- `constraints.txt`: re-resolved with `uv pip compile … -P ty==0.0.107` (the
  `make update-pins` command plus the one pin). uv kept every existing pin; the only
  change is the added `ty==0.0.107`.
- `entrypoint/01-install-base.sh`: `ruff` and `ty` dropped from the dnf list, with a
  comment saying where they come from.
- `CLAUDE.md` ("Pinned image dependencies"): says the gate tools are pinned through the
  `dev` extra.

The full image was rebuilt nested (`make image`); the changed install script reran its
layer and everything after it.
