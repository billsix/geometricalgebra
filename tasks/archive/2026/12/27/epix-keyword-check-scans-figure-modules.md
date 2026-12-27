# `check_epix_keywords.py` never scans the figure modules

**Completed:** 2026-12-27

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.2 F8

## What was done

The maintainer asked for the work on 2026-12-27 ("make a branch, do the work").

- `tools/check_epix_keywords.py` scans `src/gacalc/epixscene/` at every depth, so the
  figure modules under `figures/` are checked.
- The helpers' parameter names are read from their source with `ast`; the hand-kept
  rows for them are gone. A helper call is recognized through the file's own imports
  from `gacalc.epixscene`, because gacalc has functions with the same bare names
  (`in_plane`, `rotation_from_e_1`): matching by name reported 80 false findings in the
  notebooks.
- Dotted callees are followed, so `epix.camera.at(...)` is checked.
- An `epix` call the table does not list is reported in every file, notebooks included.
  The 70 "unknown callees" of the review were `sympy`, gacalc and local calls, not
  figure calls; they are no longer reported.
- A path given relative to the working directory, or outside the repository, no longer
  crashes the report.
- 40 positional arguments now carry their keyword: 38 `with_basis_names(latex=...)` in
  the figure modules and the two `epix.camera.at(at=camera)` in `frame_scene.py` and
  `scene3d.py`.

## Checks

The tool exits 0 on the tree. A probe file with a positional helper call (bare and
through its module), a positional `epix.camera.at` and an unlisted `epix` call was
reported on every line. The format gate (which runs the tool) and
`pytest -m "not slow"` (2245 passed, 2 skipped) passed.

## Not done

- Methods of helper classes and nested functions are not checked; only module-level
  functions are.
- `make docs` was run once for the whole branch, not for this task alone.
