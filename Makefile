.DEFAULT_GOAL := help

USE_SPYDER ?= 0
# Optional-feature flags. Full image by default; a LEAN image is opt-in with
# MINIMAL_IMAGE=1, which flips each feature but ePiX OFF -- `make image MINIMAL_IMAGE=1`
# drops Emacs, the book's TeX distribution, the Lean theorem-prover toolchain, and the
# Sphinx-book stack, NONE of which the `make test` gate needs (pytest + doctests
# run on the always-installed numpy/sympy/pytest venv). Measured 2027-01-02: lean 4.4 GB vs
# full 17.3 GB. MINIMAL_IMAGE is a BUILD-CONTENT signal and is deliberately SEPARATE
# from NESTED_PODMAN (a RUN-capability signal, used only by PODMAN_RUN_FLAGS below):
# the sandbox does NOT auto-set MINIMAL_IMAGE, so a nested `make image` builds the
# full image unless you ask for lean. Override any single flag too (e.g.
# `make image MINIMAL_IMAGE=1 BUILD_DOCS=1`). A bare `podman build` stays lean
# regardless (each Dockerfile ARG but USE_EPIX defaults to 0). USE_SPYDER stays 0 everywhere.
# Convention: runClaudeInContainer tasks/reference/minimal-nested-images.md.
USE_EMACS   ?= $(if $(filter 1,$(MINIMAL_IMAGE)),0,1)
BUILD_DOCS  ?= $(if $(filter 1,$(MINIMAL_IMAGE)),0,1)
USE_JUPYTER ?= $(if $(filter 1,$(MINIMAL_IMAGE)),0,1)
USE_LEAN    ?= $(if $(filter 1,$(MINIMAL_IMAGE)),0,1)
# ePiX (the book's LaTeX-native figure tool, pinned by the Dockerfile's EPIX_COMMIT ARG).
# On in the lean image too: every figure is drawn with it, so the tests can draw them.
USE_EPIX    ?= 1
# texExpToPng, for the graphing calculators' TeX labels (gacalc.gl.labels).
USE_TEX_LABELS ?= $(if $(filter 1,$(MINIMAL_IMAGE)),0,1)


CONTAINER_CMD ?= $(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker)
CONTAINER_NAME = gacalc

# Extra flags for every container `run`. Auto-set when running nested inside a
# runClaudeInContainer/runCrushInContainer sandbox (which exports NESTED_PODMAN=1,
# making --cgroups=disabled apply so podman-in-podman works); empty — and
# byte-identical behavior — on a normal host. Overridable:
#   make test PODMAN_RUN_FLAGS='--cgroups=disabled --network=host'
# On `run` lines only, never `build` (podman build rejects --cgroups). Convention:
# runClaudeInContainer tasks/reference/nested-podman-design.md.
# Only where the cgroup tree is read-only (an older host stack); elsewhere a nested run keeps
# its cgroup, so --memory, --cpus, --pids-limit and podman stats work.
PODMAN_RUN_FLAGS ?= $(if $(filter 1,$(NESTED_PODMAN)),$(if $(shell test -w /sys/fs/cgroup/cgroup.subtree_control || echo ro),--cgroups=disabled))

TMUX_FILE := $(HOME)/.tmux.conf
TMUX_REAL_PATH := $(shell readlink -f $(TMUX_FILE))
TMUX_MOUNT := $(shell if [ -f $(TMUX_REAL_PATH) ]; then echo "-v $(TMUX_REAL_PATH):/root/.tmux.conf:Z" ; fi)

GITCONFIG_FILE := $(HOME)/.gitconfig
GITCONFIG_REAL_PATH := $(shell readlink -f $(GITCONFIG_FILE))
GITCONFIG_MOUNT := $(shell if [ -f $(GITCONFIG_REAL_PATH) ]; then echo "-v $(GITCONFIG_REAL_PATH):/root/.gitconfig:Z" ; fi)


# Mount ~/.pypirc (read-only) into the upload targets when it exists, so twine
# reads your saved PyPI/TestPyPI tokens and uploads without prompting.
PYPIRC_FILE := $(HOME)/.pypirc
PYPIRC_REAL_PATH := $(shell readlink -f $(PYPIRC_FILE))
PYPIRC_MOUNT := $(shell if [ -f $(PYPIRC_REAL_PATH) ]; then echo "-v $(PYPIRC_REAL_PATH):/root/.pypirc:ro,z" ; fi)



FILES_TO_MOUNT = -v $(shell pwd):/gacalc/:Z \
		-v ./entrypoint/entrypoint.sh:/entrypoint.sh:Z \
		-v ./entrypoint/jupyter.sh:/usr/local/bin/jupyter.sh:Z \
		-v ./entrypoint/percentToIpynb.sh:/usr/local/bin/percentToIpynb.sh:Z \
		-v ./entrypoint/spyder.sh:/usr/local/bin/spyder.sh:Z \
		-v ./entrypoint/format.sh:/format.sh:Z \
                $(TMUX_MOUNT) \
                $(GITCONFIG_MOUNT)

# Publish JupyterLab's port on the host's loopback interface only. jupyter.sh runs
# the server with no token, no password and XSRF checks off, so a publish on every
# interface (-p 8888:8888) would let anyone who can reach this host run code in the
# container, which has the repo mounted read-write. Inside the container the server
# still listens on 0.0.0.0, which the published port needs.
EXPOSE_PORT = -p 127.0.0.1:8888:8888


X_FLAGS_FOR_CONTAINER = -e DISPLAY=$(DISPLAY) \
	-v /tmp/.X11-unix:/tmp/.X11-unix \
	--security-opt label=type:container_runtime_t

# PYGLFW_LIBRARY points the glfw Python package at Fedora's libglfw (one build with
# both X11 and Wayland, from entrypoint/07-install-gl.sh). It loads first, so
# imgui_bundle binds the same library, and GLFW picks Wayland at run time from
# WAYLAND_DISPLAY. The glfw package's own Wayland-only library would leave
# imgui_bundle without its X11 symbol (modelviewprojection hit this first).
#
# The host's Wayland socket, by itself, in a runtime directory of the container's own.  Never
# the host's whole XDG_RUNTIME_DIR: it also holds the ssh and gpg agents' sockets.  realpath
# follows WSL's link into /mnt/wslg, and is empty when there is no socket; programs then use X11.
CONTAINER_RUNTIME_DIR := /run/user/0
host_socket = $(if $(and $(XDG_RUNTIME_DIR),$(1)),$(realpath $(XDG_RUNTIME_DIR)/$(1)))
WAYLAND_SOCKET := $(call host_socket,$(WAYLAND_DISPLAY))
WAYLAND_FLAGS_FOR_CONTAINER = -e XDG_RUNTIME_DIR=$(CONTAINER_RUNTIME_DIR) \
	--tmpfs $(CONTAINER_RUNTIME_DIR):rw,mode=0700 \
	-e PYGLFW_LIBRARY=/usr/lib64/libglfw.so.3 \
	$(if $(WAYLAND_SOCKET),-e XDG_SESSION_TYPE=wayland -e WAYLAND_DISPLAY=wayland-0 -v $(WAYLAND_SOCKET):$(CONTAINER_RUNTIME_DIR)/wayland-0)


# USE_EMACS=1 (the default) bind-mounts the vendored host elpa tree into the
# `shell`/`shell-exec`/`jupyter` containers so Emacs can *use* the vendored packages
# (:U chowns it to the container user, :z relabels for SELinux). The image build
# never mounts it: the packages are not baked (.dockerignore excludes them).
# To *refresh* the vendored packages, use `make update-emacs-packages` below.
ifeq ($(USE_EMACS), 1)
  ELPA_MOUNT= -v $(CURDIR)/entrypoint/dotfiles/.emacs.d/elpa:/root/.emacs.d/elpa:U,z
else
  ELPA_MOUNT=
endif

.PHONY: all
all: image shell ## Build the image and go into the shell

.PHONY: image
image: ## Build the OCI image
	$(CONTAINER_CMD) build -t $(CONTAINER_NAME) \
                         --build-arg USE_SPYDER=$(USE_SPYDER) \
                         --build-arg USE_EMACS=$(USE_EMACS) \
                         --build-arg BUILD_DOCS=$(BUILD_DOCS) \
                         --build-arg USE_JUPYTER=$(USE_JUPYTER) \
                         --build-arg USE_LEAN=$(USE_LEAN) \
                         --build-arg USE_EPIX=$(USE_EPIX) \
                         --build-arg USE_TEX_LABELS=$(USE_TEX_LABELS) \
                         .


# --- shell / shell-exec share ONE container invocation, defined here so the two
# targets can never drift. Scoped to this pair ONLY. See runClaudeInContainer
# tasks/add-shell-exec-target.md for the design.
SHELL_RUN_FLAGS = \
		--entrypoint /bin/bash \
		$(FILES_TO_MOUNT) \
		-v ./entrypoint/shell.sh:/shell.sh:Z \
		$(X_FLAGS_FOR_CONTAINER) \
		$(WAYLAND_FLAGS_FOR_CONTAINER) \
		$(EXPOSE_PORT) \
		$(ELPA_MOUNT)

# In-container repo mount path (matches FILES_TO_MOUNT: -v $(pwd):/gacalc/).
REPO_MOUNT = /gacalc

# shell-exec payload: cd to the repo root (independent of shell.sh's own cd), then
# run the inline CMD, else the repo-relative SCRIPT. Prefers CMD when both are set.
SHELL_EXEC_ARGS = -c 'cd $(REPO_MOUNT) && $(if $(CMD),$(CMD),exec bash $(SCRIPT))'

.PHONY: shell
shell:  ## Get Shell into a ephermeral container made from the image
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) -it --rm $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /shell.sh

.PHONY: shell-exec
# First line of a target that runs in the image and must not build it: say what to run
# when the image is absent.
REQUIRE_IMAGE = @$(CONTAINER_CMD) image exists $(CONTAINER_NAME) || \
	{ echo "no '$(CONTAINER_NAME)' image: run 'make image' first"; exit 2; }

shell-exec: ## Run a script/command in the container env (no TTY): make shell-exec SCRIPT=path | CMD='...'
	$(if $(strip $(SCRIPT)$(CMD)),,$(error usage: make shell-exec SCRIPT=<repo-relative path> | CMD="..."))
	$(REQUIRE_IMAGE)
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm $(SHELL_RUN_FLAGS) $(CONTAINER_NAME) /shell.sh $(SHELL_EXEC_ARGS)


.PHONY: jupyter
jupyter: image ## Launch JupyterLab on http://127.0.0.1:8888, opened in notebooks/ (every notebook lives there)
	@[ "$(USE_JUPYTER)" = 1 ] || { \
	  echo 'ERROR: make jupyter needs JupyterLab,'; \
	  echo '       gated by the build-time flag USE_JUPYTER (currently USE_JUPYTER=$(USE_JUPYTER)).'; \
	  echo ''; \
	  echo 'Enable it persistently, then rebuild and run:'; \
	  echo "  echo 'export USE_JUPYTER=1' >> ~/.bashrc && source ~/.bashrc"; \
	  echo '  make image'; \
	  echo '  make jupyter'; \
	  echo ''; \
	  echo '(This session only: run  export USE_JUPYTER=1  instead of the echo/source line.)'; \
	  exit 2; }
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) -it --rm \
		--entrypoint /bin/bash \
		$(FILES_TO_MOUNT) \
		$(X_FLAGS_FOR_CONTAINER) \
		$(WAYLAND_FLAGS_FOR_CONTAINER) \
		$(EXPOSE_PORT) \
                $(ELPA_MOUNT) \
		$(CONTAINER_NAME) \
		/usr/local/bin/jupyter.sh

.PHONY: spyder
spyder: image ## Launch the Spyder IDE on the repo (needs an image built with USE_SPYDER=1)
	@[ "$(USE_SPYDER)" = 1 ] || { \
	  echo 'ERROR: make spyder needs Spyder,'; \
	  echo '       gated by the build-time flag USE_SPYDER (currently USE_SPYDER=$(USE_SPYDER)).'; \
	  echo ''; \
	  echo 'Enable it persistently, then rebuild and run:'; \
	  echo "  echo 'export USE_SPYDER=1' >> ~/.bashrc && source ~/.bashrc"; \
	  echo '  make image'; \
	  echo '  make spyder'; \
	  echo ''; \
	  echo '(This session only: run  export USE_SPYDER=1  instead of the echo/source line.)'; \
	  exit 2; }
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) -it --rm \
		--entrypoint /bin/bash \
		$(FILES_TO_MOUNT) \
		$(X_FLAGS_FOR_CONTAINER) \
		$(WAYLAND_FLAGS_FOR_CONTAINER) \
		$(CONTAINER_NAME) \
		/usr/local/bin/spyder.sh

# Convert the notebooks (jupytext percent-format .py) to .ipynb, beside the
# sources, for sharing or exporting. JupyterLab opens the .py files directly, so
# this is only needed to hand someone an .ipynb. NOTEBOOKS= limits it to some files.
.PHONY: notebooks-ipynb
notebooks-ipynb: image ## (container) convert notebooks/*.py to .ipynb; NOTEBOOKS='displaymv.py ...' for a subset
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		--entrypoint /bin/bash \
		$(FILES_TO_MOUNT) \
		$(CONTAINER_NAME) \
		/usr/local/bin/percentToIpynb.sh $(NOTEBOOKS)


# Run ruff + ty over the source INSIDE the container (the image's pinned toolchain).
# The g*.py are gitignored, so regenerate them first (so ty can resolve
# them), then run entrypoint/format.sh (ruff check --fix, ruff format, ty check).
.PHONY: format
format: image ## (container) regenerate, then ruff + ty over the source (entrypoint/format.sh)
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		--entrypoint /bin/bash \
		$(FILES_TO_MOUNT) \
		$(CONTAINER_NAME) \
		-c 'set -e; source /venv/bin/activate; cd /gacalc; python tools/gen_specialized.py; bash /format.sh'

# CI check: run `format` (regenerate + ruff --fix/format + ty + changelog check),
# then fail if it changed any TRACKED file -- i.e. the code was not already
# formatted.  The generated modules are gitignored, so they don't trip the diff.
# One make target = the whole format gate, so CI is a thin wrapper (checkout ->
# `make check-format`) and it reproduces exactly what CI does locally.  Run lean:
# `make check-format MINIMAL_IMAGE=1` (what CI runs).
.PHONY: check-format
check-format: format ## (CI) run format, then fail if it changed any tracked file
	git diff --exit-code


# Build the Sphinx book (HTML + PDF) INSIDE the container and copy it to the
# bind-mounted ./output/. Needs an image built with BUILD_DOCS=1 (the default).
# entrypoint/docs.sh generates the algebras + editable-installs so autodoc can
# import gacalc, then runs the book build.
.PHONY: docs
docs: image ## (container) build the book -> HTML + PDF into ./output/gacalc/
	@{ [ "$(BUILD_DOCS)" = 1 ] && [ "$(USE_EPIX)" = 1 ]; } || { \
	  echo 'ERROR: make docs needs the Sphinx/TeX docs toolchain (BUILD_DOCS) and ePiX figures (USE_EPIX);'; \
	  echo '       currently BUILD_DOCS=$(BUILD_DOCS), USE_EPIX=$(USE_EPIX).'; \
	  echo ''; \
	  echo 'Enable them persistently, then rebuild and run:'; \
	  echo "  echo 'export BUILD_DOCS=1' >> ~/.bashrc"; \
	  echo "  echo 'export USE_EPIX=1'   >> ~/.bashrc && source ~/.bashrc"; \
	  echo '  make image'; \
	  echo '  make docs'; \
	  echo ''; \
	  echo '(This session only: run  export BUILD_DOCS=1 USE_EPIX=1  instead of the echo/source lines.)'; \
	  exit 2; }
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		--entrypoint /bin/bash \
		$(FILES_TO_MOUNT) \
		-v ./entrypoint/docs.sh:/docs.sh:Z \
		-v ./output/:/output/:Z \
		$(CONTAINER_NAME) \
		/docs.sh


.PHONY: clean
clean: ## Remove the built book (output/ contents and book/docs/_build/)
	rm -rf output/* book/docs/_build


# Refresh the vendored Emacs packages. Forces USE_EMACS=1 and rebuilds the image
# first (so it doesn't matter whether the last `make image` set USE_EMACS). Then,
# in the container, wipes the elpa tree and reinstalls from MELPA into the host's
# bind-mounted entrypoint/dotfiles/.emacs.d/elpa (the current
# install-melpa-packages.el is mounted read-only, so edits to it take effect
# without a rebuild). Finally strips compiled *.elc/*.eln (regenerated,
# machine-specific build artifacts) and force-stages the whole tree (git add -A
# -f overrides .gitignore's *.elc/*.eln/... patterns) so the vendored tree is
# ready to commit. Needs network access.
.PHONY: update-emacs-packages
update-emacs-packages: ## USE_EMACS=1: rebuild image, wipe+reinstall elpa, strip *.elc/*.eln, git add -f
	$(MAKE) image USE_EMACS=1
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR)/entrypoint/dotfiles/.emacs.d/elpa:/root/.emacs.d/elpa:U,z \
		-v $(CURDIR)/entrypoint/dotfiles/.emacs.d/install-melpa-packages.el:/root/.emacs.d/install-melpa-packages.el:ro,z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'set -e; find /root/.emacs.d/elpa -mindepth 1 -delete; \
		    emacs --batch --load /root/.emacs.d/install-melpa-packages.el'
	cd $(CURDIR)/entrypoint/dotfiles/.emacs.d/elpa && \
		find . \( -iname '*.elc' -o -iname '*.eln' \) -delete && \
		git add -A -f .
	@echo "Done: reinstalled packages, stripped *.elc/*.eln, staged elpa -- review and commit."



GENERATED = src/gacalc/g1.py \
            src/gacalc/g2.py \
            src/gacalc/g3.py

# g4/g5 are expensive (g4 ~5 min, g5 ~87 min) so they are release-only: dev
# generates only g1--g3, while `dist`/`release` and the opt-in targets below set
# GACALC_DIMS to the full set.  See tasks/reference/generated-algebra-generation-cost.md.
ALL_DIMS := 1,2,3,4,5

.PHONY: generate
generate: ## Generate the specialized algebras (g1/g2/g3.py -- the dev default) -- needs sympy
	python3 tools/gen_specialized.py

.PHONY: generate-all
generate-all: ## Generate ALL algebras incl. g4/g5 (SLOW: g5 ~87 min) -- release/CI
	GACALC_DIMS=$(ALL_DIMS) python3 tools/gen_specialized.py

# What identifies the tree a gate ran on: the commit, and a hash of the tracked
# changes not yet committed.  `test-all-dims` records it when it passes, and
# `release` refuses to upload from any other tree.
TREE_ID = $$(git rev-parse HEAD) $$(git diff HEAD | git hash-object --stdin)
ALL_DIMS_STAMP := $(CURDIR)/output/test-all-dims.passed
# The test files that build g4/g5 cases when those modules are present.
HIGH_DIMENSION_TESTS := tests/test_sandwich_grades.py tests/test_conformance.py \
	tests/test_odd.py

.PHONY: test-all-dims
# The full-dim gate: generate every algebra (g1--g5), type-check them in full context
# (ty over src/ including the gitignored generated modules), then run the suite.
# GACALC_REQUIRE_DIMS makes a test file fail, not skip, if g4 or g5 did not import.
# The stamp reads "running" until the suite has passed, so a failed run leaves no pass.
test-all-dims: image ## (container) full-dim gate: generate g1..g5, ty-check them, run the suite (SLOW ~1.5h); `make release` needs it to have passed on the same tree
	mkdir -p $(dir $(ALL_DIMS_STAMP))
	echo running > $(ALL_DIMS_STAMP)
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR):/gacalc:Z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'set -e; source /venv/bin/activate; cd /gacalc; GACALC_DIMS=$(ALL_DIMS) python tools/gen_specialized.py; ty check --no-respect-ignore-files src; GACALC_REQUIRE_DIMS=4,5 python -m pytest'
	echo "$(TREE_ID)" > $(ALL_DIMS_STAMP)

.PHONY: require-test-all-dims
require-test-all-dims: ## (host) fail unless `make test-all-dims` passed on this exact tree
	@[ -f $(ALL_DIMS_STAMP) ] && [ "$$(cat $(ALL_DIMS_STAMP))" = "$(TREE_ID)" ] \
		|| { echo "make test-all-dims has not passed on this tree (this commit and its uncommitted changes); run it first (about 1.5 hours)"; exit 1; }

# Run INSIDE the container (like `test`): both steps need sympy to regenerate the
# g*.py, which a bare CI runner lacks -- so `image` is a prerequisite and the work
# happens in the image's pinned toolchain. Reproducible locally via nested podman.
.PHONY: check-regions
check-regions: image ## (container) verify doc-region markers are unique/prefix-free/balanced (regen first), and the book's includes
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR):/gacalc:Z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'set -e; source /venv/bin/activate; cd /gacalc; python tools/gen_specialized.py; status=0; python tools/check_doc_regions.py || status=1; python tools/check_sphinx_regions.py book/docs || status=1; exit $$status'

.PHONY: check-changelog
check-changelog: ## Verify CHANGELOG.md has a heading for pyproject.toml's version
	python3 tools/check_changelog.py

# Run INSIDE the container (like `test`): regenerating the g*.py needs sympy, absent
# on a bare CI runner -- hence the `image` prerequisite. The regen-twice + cmp loop
# runs as one in-container command (state must persist across the two generations);
# it lives on a single physical line because make would treat a `\`-continuation
# inside the single-quoted `-c '...'` as a literal backslash.
.PHONY: check-generated
check-generated: image ## (container) verify tools/gen_specialized.py is deterministic (regen twice, compare)
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR):/gacalc:Z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'set -e; source /venv/bin/activate; cd /gacalc; python tools/gen_specialized.py; mkdir -p /tmp/gen0; cp $(GENERATED) /tmp/gen0/; python tools/gen_specialized.py; for f in $(GENERATED); do cmp -s "$$f" "/tmp/gen0/$$(basename "$$f")" || { echo "ERROR: tools/gen_specialized.py is non-deterministic ($$f differs between runs)."; exit 1; }; done; echo "generator is deterministic"'

# basedpyright type gate over notebooks/, a second checker beside the `ty check
# notebooks` that `make format` runs.
# basedpyright lives only in the image's /venv, so this runs in-container, mirroring
# `test`'s minimal invocation (NOT shell-exec).  Regenerates the gitignored g*.py
# first so the notebooks' gacalc.g2/g3 imports resolve, then runs basedpyright over
# notebooks/.  pyrightconfig.json scopes it to notebooks/, sets pyright's "standard"
# rule set (basedpyright's own default, "recommended", is far stricter) and turns
# two rules off there: reportUnusedExpression (the display cells emit those
# deliberately) and reportRedeclaration (each cell re-annotates the names it binds,
# and basedpyright reports even a same-type re-annotation);
# basedpyright exits nonzero on ERRORS only.  Kept SEPARATE from `make test` so a
# version bump can't redden the test gate.  (basedpyright is pinned in
# constraints.txt, from entrypoint/image-requirements.in.)
# Regenerate constraints.txt, the exact versions the image installs into /venv (from
# pyproject.toml's dependencies + extras and entrypoint/image-requirements.in), resolved
# for the image's own Python: installed into a clean venv (no --system-site-packages, so
# nothing is skipped) and frozen, minus pip itself. Needs the network; then `make image`
# and the gates.
.PHONY: update-pins
update-pins: ## (container, network) re-resolve constraints.txt, the image's pinned Python versions
	$(REQUIRE_IMAGE)
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR):/gacalc:Z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'cd /gacalc && \
			python3 entrypoint/pyproject_requirements.py dev notebooks jupyter gl > /tmp/requirements.txt && \
			python3 -m venv /tmp/lock && \
			/tmp/lock/bin/pip install --quiet -r /tmp/requirements.txt -r entrypoint/image-requirements.in && \
			{ echo "# Generated by make update-pins (pip freeze of a clean venv). Do not edit."; \
			  /tmp/lock/bin/pip freeze --all | grep -v "^pip=="; } > constraints.txt'

.PHONY: check-notebooks
check-notebooks: image ## (container) basedpyright gate over notebooks/ (type regressions fail the build)
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR):/gacalc:Z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'set -e; source /venv/bin/activate; cd /gacalc; python tools/gen_specialized.py; basedpyright notebooks/'

# Every `make` line in .github/workflows/ (checks.yml and the tag-only lean.yml),
# run here the way CI runs it, each image built without the layer cache, then a
# PASS/FAIL line per job. Local only: no workflow calls it. tools/ci_local.py reads
# the workflow files each run, so a new CI job needs no change here. Run it before
# asking to merge; CACHED=1 reuses the layer cache for a quick rerun. Rule:
# github.com/billsix/runClaudeInContainer tasks/reference/git-workflow-conventions.md.
#
# Two jobs depend on what the branch changes against CI_LOCAL_BASE (the working
# tree counts too); FULL=1 runs everything, and so does a base that cannot be read.
# - checks.yml:test (`make test-full`, about 32 min, 30 of them the 15 tests marked
#   slow): `make test` (about 2 min) runs in its place, built the same way, unless a
#   file in CI_LOCAL_SLOW_PATHS changed (the code the slow tests exercise, and
#   those tests). GitHub runs the full suite on every push.
# - lean.yml:lean (15 to 28 min; GitHub runs it on v* tags only): left out unless
#   a file in CI_LOCAL_LEAN_PATHS changed (the proofs and what the image is built
#   from).
CI_LOCAL_BASE ?= master
CI_LOCAL_SLOW_PATHS = src/gacalc/base.py src/gacalc/frame.py src/gacalc/functions.py \
	src/gacalc/gn.py src/gacalc/transforms.py tools/gen_specialized.py \
	tests/test_angle_any_dimension.py tests/test_frame.py tests/test_frame_class.py \
	tests/test_line_and_plane.py pytest.ini conftest.py
CI_LOCAL_LEAN_PATHS = proofs Dockerfile .dockerignore entrypoint constraints.txt \
	pyproject.toml setup.py .github/workflows/lean.yml
CI_LOCAL_FLAGS = $(if $(filter 1,$(CACHED)),--cached)
.PHONY: ci-local
ci-local: ## (local only) Run the CI jobs' make commands, images built fresh; the fast suite stands in for test-full and the Lean job runs only when proofs or the image changed (FULL=1 runs all; CACHED=1 reuses the cache)
	@changed_in() { \
	  { git diff --name-only $(CI_LOCAL_BASE)...HEAD -- "$$@" \
	    && git diff --name-only HEAD -- "$$@"; } 2>/dev/null \
	    || echo "(could not compare with $(CI_LOCAL_BASE))"; \
	}; \
	slow=$$(changed_in $(CI_LOCAL_SLOW_PATHS)); \
	lean=$$(changed_in $(CI_LOCAL_LEAN_PATHS)); \
	if [ "$(FULL)" = 1 ]; then slow="FULL=1"; lean="FULL=1"; fi; \
	set --; fast=0; \
	if [ -n "$$slow" ]; then \
	  echo "ci-local: the full suite runs (" $$slow ")"; \
	else \
	  fast=1; set -- "$$@" --skip "checks.yml:test=make test stands in for it below; FULL=1 runs it"; \
	fi; \
	if [ -n "$$lean" ]; then \
	  echo "ci-local: the Lean job runs (" $$lean ")"; \
	else \
	  set -- "$$@" --skip "lean.yml:lean=nothing under CI_LOCAL_LEAN_PATHS changed against $(CI_LOCAL_BASE); FULL=1 runs it"; \
	fi; \
	status=0; \
	python3 tools/ci_local.py $(CI_LOCAL_FLAGS) "$$@" || status=1; \
	if [ $$fast = 1 ]; then \
	  echo "== make test MINIMAL_IMAGE=1, in place of checks.yml:test"; \
	  if BUILDAH_LAYERS=$(if $(filter 1,$(CACHED)),true,false) $(MAKE) test MINIMAL_IMAGE=1; then \
	    echo "PASS  make test (the fast suite; the full suite was NOT run here)"; \
	  else \
	    echo "FAIL  make test (the fast suite)"; status=1; \
	  fi; \
	fi; \
	exit $$status

# Run the suite INSIDE the container (the image's pinned toolchain), like `dist`.
# The generated g*.py are gitignored, so regenerate them first (into the
# bind-mounted tree), then run pytest.  Exit 0 on success; on failure the inner
# command's nonzero status propagates out (make reports it as a recipe failure).
# `test` is the everyday suite: it skips the tests marked `slow` (over 10 s each,
# mostly the 3D symbolic frame tests; the marker is registered in pytest.ini).
# `test-full` runs everything and is what CI runs.
.PHONY: test
test: image ## Run the everyday test suite (skips tests marked slow) INSIDE the container
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR):/gacalc:Z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'set -e; source /venv/bin/activate; cd /gacalc; python tools/gen_specialized.py; python -m pytest -m "not slow"'

.PHONY: test-full
test-full: image ## (CI) Run the whole test suite, slow tests included, INSIDE the container
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR):/gacalc:Z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'set -e; source /venv/bin/activate; cd /gacalc; python tools/gen_specialized.py; python -m pytest'

.PHONY: lean
lean: image ## Build + verify the Lean proofs (proofs/); nonzero if any proof rests on an axiom beyond propext/Classical.choice/Quot.sound (e.g. sorryAx). Needs an image with USE_LEAN=1 (the default full image).
	@[ "$(USE_LEAN)" = 1 ] || { \
	  echo 'ERROR: make lean needs the Lean 4 / Mathlib toolchain,'; \
	  echo '       gated by the build-time flag USE_LEAN (currently USE_LEAN=$(USE_LEAN)).'; \
	  echo ''; \
	  echo 'Enable it persistently, then rebuild and run:'; \
	  echo "  echo 'export USE_LEAN=1' >> ~/.bashrc && source ~/.bashrc"; \
	  echo '  make image'; \
	  echo '  make lean'; \
	  echo ''; \
	  echo '(This session only: run  export USE_LEAN=1  instead of the echo/source line.)'; \
	  exit 2; }
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR):/gacalc:Z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		/gacalc/proofs/check.sh

# Releasing runs inside the container (the image's pinned toolchain -- python,
# build, and twine, all baked in via the dev extras).  `dist` builds the
# sdist+wheel into $(DIST_DIR) on the host through a bind mount; `upload` runs
# `twine upload` in an INTERACTIVE (-it) container.  Auth uses an API token
# (TWINE_USERNAME=__token__), resolved in three ways, in order: (1) your
# ~/.pypirc -- mounted read-only when present (PYPIRC_MOUNT), the no-fuss path;
# (2) `export TWINE_PASSWORD=pypi-...` on the host (passed through via
# `-e TWINE_PASSWORD`, the CI-standard way); (3) pasted at the prompt.  `upload`
# uses the [pypi] section, `upload-test` the [testpypi] section (via `--repository
# testpypi`).  Nothing credential-bearing is stored in the image.  The ONLY
# host-side step is `git tag` in `release` -- git stays on the host, per the
# author's workflow.  Needs the image built (`make image`).
#
# NB: a 403 from PyPI/TestPyPI is almost always account-side, not a Makefile bug
# -- most often an UNVERIFIED account email (you must verify it before any upload)
# or a token for the wrong index (pypi.org and test.pypi.org are separate
# accounts/tokens).  Re-run the recipe's twine command with --verbose for the
# server's exact reason.
DIST_DIR ?= $(CURDIR)/dist
VERSION := $(shell python3 -c "import tomllib; print(tomllib.load(open('pyproject.toml','rb'))['project']['version'])")

# `make upload VERBOSE=1` (or upload-test / release) appends --verbose to twine,
# which prints the full request/response -- use it to see the server's exact
# reason for a 403.
VERBOSE ?=
TWINE_VERBOSE := $(if $(VERBOSE),--verbose)

.PHONY: dist
dist: image ## Build sdist + wheel INSIDE the container -> $(DIST_DIR) on the host
	mkdir -p $(DIST_DIR)
	rm -f $(DIST_DIR)/*.whl $(DIST_DIR)/*.tar.gz   # drop stale builds so upload only sees this version
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm \
		-v $(CURDIR):/gacalc:Z \
		-v $(DIST_DIR):/dist:Z \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'set -e; source /venv/bin/activate; cd /gacalc; \
		    GACALC_DIMS=$(ALL_DIMS) python tools/gen_specialized.py; \
		    GACALC_REQUIRE_DIMS=4,5 python -m pytest -p no:cacheprovider -m "not slow" $(HIGH_DIMENSION_TESTS); \
		    python -m build --no-isolation --outdir /dist'

.PHONY: upload
upload: dist ## (container) twine check + interactive token upload of $(DIST_DIR)/* to PyPI
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm -it \
		-v $(DIST_DIR):/dist:Z \
		$(PYPIRC_MOUNT) \
		-e TWINE_USERNAME=__token__ \
		-e TWINE_PASSWORD \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'source /venv/bin/activate; twine check /dist/* && twine upload $(TWINE_VERBOSE) /dist/*'

# Rehearse the whole build+upload flow against TestPyPI (a separate index with its
# own account/token -- get a token at https://test.pypi.org/manage/account/token/).
# --repository-url is passed explicitly so it needs no ~/.pypirc in the container.
.PHONY: upload-test
upload-test: dist ## (container) upload $(DIST_DIR)/* to TestPyPI to rehearse; -it, paste your TestPyPI token
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm -it \
		-v $(DIST_DIR):/dist:Z \
		$(PYPIRC_MOUNT) \
		-e TWINE_USERNAME=__token__ \
		-e TWINE_PASSWORD \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'source /venv/bin/activate; twine check /dist/* && twine upload $(TWINE_VERBOSE) --repository testpypi /dist/*'

.PHONY: release
release: require-test-all-dims dist ## (host) full-dim gate + version-tag guards, (container) upload, (host) git tag
	@git rev-parse "v$(VERSION)" >/dev/null 2>&1 \
		&& { echo "tag v$(VERSION) already exists -- bump version in pyproject.toml"; exit 1; } \
		|| true
	$(CONTAINER_CMD) run $(PODMAN_RUN_FLAGS) --rm -it \
		-v $(DIST_DIR):/dist:Z \
		$(PYPIRC_MOUNT) \
		-e TWINE_USERNAME=__token__ \
		-e TWINE_PASSWORD \
		--entrypoint /bin/bash \
		$(CONTAINER_NAME) \
		-c 'source /venv/bin/activate; twine check /dist/* && twine upload $(TWINE_VERBOSE) /dist/*'
	git tag "v$(VERSION)"
	@echo "Released $(VERSION). Push the tag with:  git push origin v$(VERSION)"


.PHONY: image-export
image-export: ## export the OCI image to a timestamped tar in the repo root
	$(CONTAINER_CMD) save $(CONTAINER_NAME) -o $(CONTAINER_NAME)-$(shell date +%m-%d-%Y_%H-%M-%S).tar

.PHONY: image-import
image-import: ## import an OCI image tar: make image-import FILE=foo.tar
	$(CONTAINER_CMD) load -i $(FILE)

# Lists each target whose line carries a "## description" comment, such as
# "image: ## Build the image". The pattern matches a target name (letters, digits,
# "_", "-") and a colon, then "## " and the text; awk splits each match at
# ":...## " into the name and the description.
.PHONY: help
help:
	@grep --extended-regexp '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'
