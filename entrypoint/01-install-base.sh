#!/usr/bin/env bash
#
# 01-install-base.sh -- the always-needed Fedora packages for this project.
#
# One package group per script, no options: WHICH optional groups also get installed is
# decided by the Dockerfile's ARG `if` blocks (or by a human choosing which scripts to
# run). Same packages during `podman build`, on a bare Fedora host, or in a guest with
# no container runtime. `dnf upgrade` stays in the Dockerfile (it runs in its own earlier
# layer, before the dotfiles COPY). Emacs is NOT here -- it is its own optional group
# (05-install-emacs.sh) gated by the USE_EMACS ARG, so a lean image can skip it.
#
# Several dnf calls, so accumulate a non-zero exit if any fails.
set -uo pipefail

if ! command -v dnf >/dev/null 2>&1; then
    echo "01-install-base.sh: needs 'dnf' (this installs Fedora packages), not found." >&2
    echo "Run on a Fedora host/guest, or inside the project's Fedora-based image." >&2
    exit 1
fi

status=0

# ruff and ty are NOT here: they install into /venv from pyproject.toml's dev extra,
# pinned in constraints.txt, so every image runs the same format gate (a dnf package
# cannot be pinned).
dnf install -y \
    python3 \
    python3-setuptools \
    python3-sympy \
    python3-pandas \
    python3-pytest \
    python3-wheel \
    diffutils \
    tmux \
    uv \
    which || status=1

dnf install -y pinentry || status=1

# pyright: the Emacs LSP server (lsp-pyright) and the `make check-notebooks` gate.
# Installed from npm, which bundles the whole language server into the image, so it
# runs offline. (The pip `pyright` package is only a launcher that downloads Node and
# the server on first use in every fresh container, and fails without network.)
dnf install -y nodejs npm || status=1
npm install -g pyright@1.1.414 || status=1

exit $status
