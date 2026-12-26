# Low code cleanups in `src/` and `tools/`, and missing licence headers

**Status:** approved 2026-12-26; not started

**Priority:** 8

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.3, §5.4 F26

## BLUF

Small upkeep the review listed as Low: dead code, docstrings that misstate the code,
history in comments, standard slips in the cayley and `gl` modules, and ten Python files
without the licence header. Done means the lists in §4.3 and §5.4 are worked through and
the gates pass.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.

- Licence header missing on nine tools and `entrypoint/pyproject_requirements.py`
  (`CLAUDE.md` requires it on every `.py`); `tools/ci_local.py` is vendored and keeps
  its upstream's header.

- Dead code: `MultiVectorBase.identity`, `gn.sym_vec_plane`,
  `_project_via_natural_basis`; in the generator, `ROTATE_90_METHOD_DOC` and
  `ROTATE_METHOD_DOC` text, always-identity `cast` parameters,
  `astbuild.return_construct`'s cast branch. Some `gl` builders have no in-repo caller
  (LEAD: another project may use them; ask before removing).

- `grades()` returns an unordered list while docstrings show sorted ones.

- Docstrings that misstate the code, history in comments, doctests that write a bare
  symbolic coefficient (the gate misses them because the symbols are imported), bare
  `assert` for narrowing, `typing.List` and bare generics in cayley and `gl`,
  duplication between the two graphers: the lists in §4.3.

- Unannotated locals: `tools/check_annotations.py` (93 rows) and
  `tasks/reference/type-annotation-exemptions.md`, whose floor is stale.

- `nbplotutils` and the dead display code are removed
  (`tasks/archive/2026/12/26/remove-dead-subtraction-display-code.md`).

- Standard: `tasks/reference/python-coding-standard-gacalc.md`.

- Added 2026-12-26 while refreshing `tasks/reference/type-annotation-exemptions.md`:
  `python tools/check_annotations.py --full` lists 16 rows nobody has classified, 11 in
  `tools/find_hand_built_symbolic.py`, 5 in `tools/check_proof_graph.py`, and one each
  in `src/gacalc/epixscene/figures/displaygraded.py` and
  `tests/test_draw_mesh_frustum.py`. Annotate them and update that doc's count.

- Added 2026-12-26 by `tasks/archive/2026/12/26/generator-medium-fixes-and-tests.md`,
  which left two things: `generate_graded_type` in `tools/gen_specialized.py` is still
  about 1,600 lines (split it by the groups of methods it emits, checking that g1 to g3
  come out byte-identical), and the full classes' binary methods rebind their `rhs`
  parameter to narrow it (nine rows a module in the shared `check_local_annotations.py`;
  a new local, `other: G = …`, would clear them).

- Added 2026-12-26 by
  `tasks/archive/2026/12/26/tests-for-display-and-figure-helpers-and-weak-tests.md`,
  which left the low items of the review's §6.3 for the tests: the helpers written out
  in several test files (`is_zero` in 4, `assert_same` in 5 with three bodies,
  `tolerant` in 3), 13 comments that tell history, the empty section header in
  `tests/test_generator.py`, `tests/test_matrix_template.py`'s test named for two cases
  and testing one, and the 14 plain value asserts that could be doctests.

- Added 2026-12-26 by
  `tasks/archive/2026/12/26/notation-sweep-notebooks-and-figure-labels.md`, which left
  the review's §3.8 items and the book-prose items of §3.6: the code rules in
  explorations (hand-built trigonometric versors in `notebooks/reference-rotation.py`,
  symbolic coefficients not through `from_real` in `displayrotations.py`,
  `displaygraded.py` and `displaymv.py`, aliases outside the carve-outs, hand-built
  symbolic vectors the gate does not see, an `==` check in `displayrotations.py`);
  notebook against page (`product-from-projection.py`, `projection-rejection-3d.py`,
  `rotation-from-vectors.py`, `dual-3d.py`, `frame-qr-2d.py`); stale cross-references in
  seven notebooks; reflow-damaged Markdown in `displaymv.py` and `displayrotations.py`,
  whose three top-level titles should be one; `README.md`'s layout list. On book pages:
  the Unicode name of the algebra in `rotation-from-vectors.rst` and
  `proof-dependencies.rst`, the dense em dashes on five pages, a sentence in
  `proof-cross.rst`, and the reciprocal-frame row of `reference-card.rst`.

- Added 2026-12-26 by
  `tasks/archive/2026/12/26/lean-cleanups-after-the-2026-12-26-review.md`, which left
  these of the review's §7.1 and §7.2: four doc comments that say more than their
  statement (`Sandwich.sandwich_preserves_wedge`, `Measures.lean`, `G1.lean`,
  `proofs/README.md`); about 30 more unused declarations, a LEAD from
  `python tools/lean_usage.py`; products written side by side and the middle dot as
  multiplication in doc comments; history and plans in comments; stale pointers and two
  empty section headers; the `if … else if` chains in `GnG2G3.lean`.

## Plan

1. Headers first (mechanical).
2. Dead code, each confirmed with `git grep` across
   `src tools tests notebooks book examples`.
3. Docstrings and comments, a module at a time; sort `grades()`.
4. Cayley and `gl` standard slips; the graphers' shared code into one module only if it
   removes more than it adds.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
