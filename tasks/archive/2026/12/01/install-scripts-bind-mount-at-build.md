# Bind-mount build-only install scripts into their RUN instead of COPYing them

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-11-26 (William Emerison Six <billsix@gmail.com>)

**Source:** github.com/billsix/runClaudeInContainer
`tasks/reference/build-time-bind-mounts-for-install-scripts.md` (the research and its
measurements)

## What was done

- **The 12 install scripts** (`entrypoint/01-install-base.sh` to
  `08-install-tex-labels.sh`, `install-lean.sh`, `install-epix.sh`,
  `install-epix-stubs.sh`, `install-texexp.sh`) are mounted with
  `RUN --mount=type=bind,source=…,target=/usr/local/bin/…` on the `RUN` that runs each,
  not `COPY`ed: the trial conversion, committed 2026-11-27 (`6308af4a`). The
  maintainer's host `make image` (podman, SELinux enforcing) built all 31 steps that
  day, and the trial built nested with default flags (`make test`: 1412 passed, 3
  skipped).
- **`constraints.txt`** is mounted on the dependency `RUN` instead of `COPY`ed
  (Decisions, item 1): nothing later reads it, since `make update-pins` works on the
  bind-mounted repo. The rebuilt image (2026-12-01) installed the pinned versions and
  holds no copy of the file; `make test` passed (1441, 3 skipped).
- **Kept as `COPY`, with the reason:** `proofs/lean-toolchain`, `proofs/lakefile.toml`
  and `proofs/lake-manifest.json` (the Mathlib bake reads them from
  `/opt/gacalc-proofs/` in a later layer, and the image keeps them there);
  `pyproject.toml`, `setup.py`, `README.md`, `src/` and `tools/` (the package install
  reads them, and a pulled image carries them); `entrypoint/dotfiles/` and
  `entrypoint/entrypoint.sh` (runtime files).
- **GitHub Actions** (`checks.yml` builds the lean image with Docker): every run since
  2026-11-27 built the image with the mounts, and the runs of 2026-11-27 to 2026-11-30
  passed in full; the later `format` failures were the `ty` rule rename
  (`tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`), not the mounts.

## Decisions

1. **`constraints.txt` is bind-mounted, not copied** (William Emerison Six
   <billsix@gmail.com>, 2026-12-01: "what you recommend"), as
   github.com/billsix/Programming3DComputerGraphics's Dockerfile does.
