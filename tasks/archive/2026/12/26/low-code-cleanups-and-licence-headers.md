# Low code cleanups in `src/` and `tools/`, and missing license headers

**Completed:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.3, §5.4 F26

## What was done

The mechanical items of the review's Low lists were done, and the rest moved to one
proposed task. The maintainer approved the task on 2026-12-26 with "go with your
recommendations".

- **License headers:** eight tools and `entrypoint/pyproject_requirements.py` now start
  with the project's header, copied from `tests/test_rotate_90_degrees.py`
  (`tools/ci_local.py` is vendored and keeps its upstream's). `tools/check_changelog.py`
  had a bare copyright line, now replaced. `tests/test_lean_twins.py`, added earlier in
  this batch with a paraphrased header, got the exact one.
- **`grades()`** returns its list in increasing order, with a doctest for a value of
  three grades (`CHANGELOG.md`, Fixed).
- **Annotations:** the 19 rows nobody had classified are gone: 16 loop variables
  declared in `tools/find_hand_built_symbolic.py`, `tools/check_proof_graph.py` and
  `tests/test_draw_mesh_frustum.py`, and four read-only parameters typed `Mapping` or
  `Sequence`. `python tools/check_annotations.py --full` reports 80 rows in 22 files (99
  in 26 before); `tasks/reference/type-annotation-exemptions.md` has the new count.

## Findings that did not hold

- `_project_via_natural_basis` is called by `naturalbasis.project_nb`; it is not dead.
- `ROTATE_90_METHOD_DOC` and `ROTATE_METHOD_DOC` are both passed to `class_doc_stmt` in
  the generator; the review's "dead text" was not found.
- `MultiVectorBase.identity` and `gn.sym_vec_plane` have no caller here, but they are
  public names and `identity` has a doctest. Removing them is a breaking change and is a
  question in the new task.

## Left

Everything else: `tasks/low-cleanups-left-after-the-2026-12-26-batch.md` (proposed),
which carries the lists this task had gathered from the review's §4.3 and §5.4 and from
four other tasks of the batch.

## Checks

`pytest -m "not slow"`: 2234 passed, 2 skipped. The format gate passed.
