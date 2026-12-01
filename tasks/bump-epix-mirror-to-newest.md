# Bump `EPIX_COMMIT` to the newest epix-mirror

**Status:** ready — go-ahead given (William Emerison Six <billsix@gmail.com>, 2026-12-01: "your recommendation to all"), to be done before Programming3DComputerGraphics's bump; not started
**Priority:** 6
**Difficulty:** 3
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task in geometricalgebra and
Programming3DComputerGraphics to update to newest epix-mirror")

## BLUF

The Dockerfile pins github.com/billsix/epix-mirror at `5f7a8c2` (2026-11-19). epix-mirror's master is now `fd02850`
(2026-11-30, `fd02850e3f398c4888e010037965616442d915df`), 78 commits later, with 20 libepix bug fixes that can change a
figure. Done = `EPIX_COMMIT` moved to `fd02850`, the image rebuilt, the book's figures rendered and every change in them
looked at and explained, the notebook type gate green, and github.com/billsix/Programming3DComputerGraphics bumped to
the same commit (its `tasks/bump-epix-mirror-to-newest.md`; its `CLAUDE.md` says the two pins move together).

## Context

- The pin: `Dockerfile`, `ARG EPIX_COMMIT` (the one place). It feeds `entrypoint/install-epix.sh` (the full build) and
  `entrypoint/install-epix-stubs.sh` (the lean image's type stubs). Pin history and what each feature needs:
  `tasks/reference/book-and-docs-pipeline.md` ("ePiX figures"); `CLAUDE.md`'s "or later" notes (`275adef…`, `797b944…`)
  still hold.
- **What the first six commits change**, `5f7a8c2` to `16033e4` (read from the local checkout of epix-mirror, 2026-12-01):
  `6626442` applies the 2026-11-06 naming and scope rules to epix-mirror: 38 one-caller helpers nested (34 in its
  notebooks, 2 in `python/epix/render.py`, 2 in `tools/one_process_check.py`), `fit_bounds`' size inlined. Its message
  says behaviour is unchanged (its byte-identity harness passes the same 79 notebooks, `one_process_check` 80/80). The
  rest are task commits and an entrypoint tidy (`1ac107a`). No public `epix` API changed.
- **What the 72 commits from `16033e4` to `fd02850` change** (the two review follow-up merges, `092ec0a` and
  `fd02850`, read 2026-12-01 after the maintainer pulled epix-mirror):
  - **libepix bug fixes that can change a figure** (20 fixes, `d4d5405` adds a regression program for them): an
    arrow or plot with a count of zero draws nothing (`4654658`); a natural spline is natural at its right end
    (`a1fa7aa`); a log grid draws its top edge (`a4a0300`); axis labels lose a stray thousands separator after a minus
    sign (`259147b`) and cope with log ranges holding no integer (`3501e15`); `surface`'s `scenery::draw()` honours
    `cull()` (`935831a`); a hatch fill computes its scan lines once per pass (`32e05c3`); `path_data::data()` keeps
    the first point (`9be7a1a`); a size string without units is in points (`6a2dd0f`); and numeric fixes in `frac`,
    `Complex` (`SinhC`), `affine::invert`, `acsch`, `interval`, circle intersections.
  - **Ownership and leaks:** `unique_ptr` throughout, global state as function-local statics, a sanitizer gate with
    leak detection (`818fdd8`). Behaviour is meant to be unchanged.
  - **Python binding:** `RenderError`, so a failed render says why (`de8b660`); the binding checks fractal's seed and
    takes its defaults from C++ (`296a80d`); new bindings for log axes and grids, splines, and TikZ and PSTricks
    output (`9b624d4`). `h_axis`/`v_axis` lost the `n=10` default (now `h_axis(n, align=…)` or `h_axis(align=…)`),
    and `plot`/`envelope` with `t_min, t_max` now need `n`. Neither this repo nor Programming3DComputerGraphics calls those
    (`git grep` over the figures, `epixscene` and notebooks, 2026-12-01).
  - **Build:** `cropping.cc`/`cropping.h` removed from the library (dead code, `7355105`). `-Werror` applies only
    inside epix-mirror's own image (`7dcae98`: `build_py.sh` adds it only when `EPIX_WERROR` is set), so a consumer's
    build only warns.
- The sandbox cannot reach the remotes; the maintainer pulled the local checkout on 2026-12-01, which is where
  `fd02850` was read.

## Plan

1. [ ] Confirm `fd02850` is still master (`git log -1 github/master` in the maintainer's epix-mirror checkout). If it
   moved, read the new commits for API or rendering changes and note them here.
2. [ ] Before bumping, keep the current figures as the oracle: copy `book/docs/_static/epix/` (after a `make docs` on the
   old image) to a scratch folder.
3. [ ] Set `ARG EPIX_COMMIT` to the new commit; `make image` (nested; the ePiX layer and everything below rebuild).
4. [ ] `make docs`; compare the new `_static/epix/*.png` with the oracle. A difference is expected only where a
   figure uses something a bug fix touched (a spline, a log grid or axis, a hatch fill, a zero count); look at every
   changed figure and explain it here, and report one that looks wrong rather than accept it. Also run the live-figure
   notebooks (`notebooks/frame-qr-*.py` and the other `bootstrap_live` ones) through `make docs`. `make check-notebooks`, `make test`.
5. [ ] Record the new pin and date in `tasks/reference/book-and-docs-pipeline.md`. Bump Programming3DComputerGraphics to
   the same commit (its task).

## Open questions

None.
