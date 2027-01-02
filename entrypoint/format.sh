#!/usr/bin/env bash

# Activate the venv so ty/ruff resolve deps from it (the venv is
# --system-site-packages, so it also sees the dnf-installed base packages).
export VIRTUAL_ENV_DISABLE_PROMPT=1
[ -f /venv/bin/activate ] && source /venv/bin/activate

# The intentionally-vendored Emacs tree under entrypoint/ is excluded from both
# commands via `extend-exclude` in pyproject.toml [tool.ruff], so this formats the
# real project source without churning third-party files.
#
# Every step runs (one pass reports all the red), but the script exits nonzero
# if ANY step failed -- otherwise `make format` reports only the LAST command's
# status, and a `ty check` failure in an earlier step is silently masked (this
# actually happened: 3 ty errors sailed through a green gate, 2026-07-29).
status=0
ruff check . --fix || status=1
ruff format --line-length=88 || status=1

# --no-respect-ignore-files: the generated g*.py are gitignored, so a plain `ty check src`
# would skip them; `make format` regenerates g1--g3 first, so this type-checks them too.
ty check --no-respect-ignore-files src || status=1
ty check tests || status=1
ty check tools || status=1
# The notebooks (the demo ones and the book's companions) are hand-written, fully-typed
# Python too (CLAUDE.md, "Coding standard (Python)").
ty check notebooks || status=1
ty check examples || status=1

# Version <-> changelog consistency: fails when pyproject.toml's version has no
# heading in CHANGELOG.md (0.0.19 shipped unlogged that way, 2026-09-05).
python tools/check_changelog.py || status=1

# The book's ePiX figure files pass every argument by keyword (CLAUDE.md, "ePiX in the
# image"); the checker exits 1 on a positional argument (`--fix` inserts the names).
python tools/check_epix_keywords.py || status=1

# The book's notebooks and figure scripts are exempt from E501 (an inline math span can't
# be broken), so this checks their Markdown prose paragraphs instead (`--fix` rewraps).
python tools/check_notebook_prose_width.py || status=1
# A symbolic vector comes from a constructor (`G.symbolic_vector`), not from declared
# sympy symbols summed by hand, unless a coordinate is used by name (CLAUDE.md,
# "Conventions the agent must obey"); the checker exits 1 on one with no reason to stay.
python tools/find_hand_built_symbolic.py || status=1
# OpenGL bindings and capabilities are set through gacalc.gl.gl_state's context
# managers (tasks/reference/gl-toolkit.md); the checker exits 1 on a direct call.
python tools/check_gl_state_calls.py || status=1
# The book's proof dependency graph names pages, an order and Lean theorems that exist
# (tasks/reference/teaching-order-and-dependencies.md, "Keeping the graph true"); the
# checker exits 1 on a renamed page or theorem, or a result used before it is proved.
python tools/check_proof_graph.py || status=1
# The repo's Markdown (mdformat, configured by the root .mdformat.toml).
bash entrypoint/format-markdown.sh || status=1
exit $status
