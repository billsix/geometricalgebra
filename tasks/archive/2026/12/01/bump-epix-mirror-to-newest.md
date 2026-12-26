# Bump `EPIX_COMMIT` to the newest epix-mirror

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task in
geometricalgebra and Programming3DComputerGraphics to update to newest epix-mirror")

## What was done

`ARG EPIX_COMMIT` in the `Dockerfile` moved from `5f7a8c2` (2026-11-19) to
`fd02850e3f398c4888e010037965616442d915df`, epix-mirror's `master` after the maintainer
pulled it on 2026-12-01 (2026-11-30, 78 commits later). `make image` rebuilt the ePiX
layers and everything below them, nested.

**What the commits changed** (read from the local checkout): a naming-and-scope pass
(`6626442`, behaviour unchanged by its harness); 20 libepix bug fixes that can change a
figure (`4654658` zero counts, `a1fa7aa` natural splines, `a4a0300` log grids,
`259147b`/`3501e15` axis labels, `935831a` surface culling, `32e05c3` hatching, and
numeric fixes); `unique_ptr` ownership with a leak-checking sanitizer gate;
`RenderError`; new bindings for log axes, splines, TikZ and PSTricks. `h_axis`/`v_axis`
lost the `n=10` default and `plot`/`envelope` need `n`; nothing here calls them.
`-Werror` applies only inside epix-mirror's own image.

**Check:** the 50 prebuilt figures in `book/docs/_static/epix/`, saved from a
`make docs` on the old pin, were compared with a `make docs` on the new one: all 50
pixel-identical. The book (HTML and PDF) built with no figure that failed to render and
no equation past the margin. `tasks/reference/book-and-docs-pipeline.md` records the new
pin.

**Noticed:** the rebuilt full image still has `ty` 0.0.99, because podman reused the
cached base-package layer; CI's fresh lean image has 0.0.107. See
`tasks/archive/2026/12/01/fix-ci-format-ty-rule-renamed.md` and
`tasks/archive/2026/12/01/pin-ty-and-ruff-in-constraints.md`.

Programming3DComputerGraphics took the same commit: its
`tasks/archive/2026/12/01/bump-epix-mirror-to-newest.md`.
