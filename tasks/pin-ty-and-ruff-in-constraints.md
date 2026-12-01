# Pin `ty` and `ruff` in the venv, so a fresh image runs the same gate as an old one

**Status:** ready — go-ahead given 2026-12-01
**Priority:** 4
**Difficulty:** 2
**Created:** 2026-12-01 (from `tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md`)

## BLUF

`ty` and `ruff` are installed from Fedora's packages (`entrypoint/01-install-base.sh`), not pinned, so CI's fresh image
and a developer's older image run different versions of the format gate, and a rename in a new `ty` broke CI on
2026-12-01. The cross-project convention (the python-coding-standard reference doc of github.com/billsix/runClaudeInContainer,
"Pin direct dependencies") is to `uv pip install` every Python package into `/venv` and pin the resolved set in
`constraints.txt`. Done = `ty` and `ruff` come from `/venv` at the versions in `constraints.txt` (added to
`entrypoint/image-requirements.in`, regenerated with `make update-pins`), dropped from the dnf list, the image rebuilt, and
`make check-format MINIMAL_IMAGE=1` and the full-image `make format` both clean.

## Context

github.com/billsix/Programming3DComputerGraphics already pins both in its `requirements.txt` (that repository's `CLAUDE.md`,
"Python dependencies — how they are pinned"). The pin should be the version CI uses today, ty 0.0.107 and ruff 0.17.4, so
the generator's `incompatible-method-override` suppression stays valid.

## Decisions

- Pin both `ty` and `ruff` in the venv and remove them from the dnf list: yes (William Emerison Six
  <billsix@gmail.com>, 2026-12-01, answering "install `ty` and `ruff` into the venv, pinned in `constraints.txt`").

## Open questions

None.
