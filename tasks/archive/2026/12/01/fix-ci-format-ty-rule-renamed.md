# CI's format job fails: ty 0.0.107 renamed the rule the generator suppresses

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "when I push to
github … it complains that the format check failed")

## What was found

The GitHub Actions `format` job (`make check-format MINIMAL_IMAGE=1`) failed on the
pushes of `0961412d`, `32d225b7` and `72b50303` (the API at
`https://api.github.com/repos/billsix/geometricalgebra/actions/runs` lists them; the job
logs need a login). Reproduced by running `entrypoint/format.sh` on a clean checkout of
`origin/master` in a freshly built lean image
(`make image MINIMAL_IMAGE=1 CONTAINER_NAME=gacalc-lean`): `ty check` reported 138
`warning[renamed-rule-in-ignore-comment]`, one per
`# ty: ignore[invalid-method-override]` the generator writes into `g1.py`–`g3.py`, and
exited nonzero. The same tree passed in the maintainer's 4-day-old full image.

The cause: `ty` comes from Fedora's `ty` package (`entrypoint/01-install-base.sh`),
which `constraints.txt` does not pin, so every fresh build takes Fedora's current
version. CI builds fresh and got ty 0.0.107, which renamed the rule to
`incompatible-method-override`; the local image had ty 0.0.99. Neither spelling passes
both: 0.0.99 reports the new name as unknown.

## What was done

The generator (`tools/gen_specialized.py`), `tools/astbuild.py`'s docstring,
`tests/test_generator.py` and the reference docs
(`tasks/reference/code-generator-architecture.md`, `generated-product-typing.md`,
`design-decisions.md`) use the new name. In the lean image the whole format gate was
then clean and the generator tests passed. A local image built before ty 0.0.107 now
fails `make format` until `make image` rebuilds it; the overnight batch rebuilt the full
image for `tasks/archive/2026/12/01/bump-epix-mirror-to-newest.md`.

The lasting fix, pinning `ty` (and `ruff`, also from dnf) in the venv like every other
Python tool, is a change to what the image ships, so it is a separate task for the
maintainer's go-ahead: `tasks/archive/2026/12/01/pin-ty-and-ruff-in-constraints.md`. The
cross-project rule that came out of this (run the format gate before every commit, and
once per batch the way CI runs it, in a fresh image) is
github.com/billsix/runClaudeInContainer
`tasks/archive/2026/12/01/format-gate-before-every-commit.md`.
