# Low cleanups left after the 2026-12-26 follow-up batch

**Status:** proposed — needs go-ahead

**Priority:** 8

**Difficulty:** 6

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §4.3, §5.4, §6.3, §3.6, §3.8, §7.1,
§7.2

## BLUF

The Low items of the 2026-12-26 review that its follow-up batch did not reach, gathered
in one place. None gives a wrong answer. Done means each list below is worked through or
struck with a reason, and the gates pass. It is several days of unrelated small edits;
split it by folder before starting.

## Context

- `tasks/archive/2026/12/26/low-code-cleanups-and-licence-headers.md` did the license
  headers, sorted `grades()` and annotated 19 rows, and says which "dead code" findings
  did not hold. The lists below are what it and four other tasks of the batch left; each
  list names the task that left it.
- The review record holds every `path:line`; find each site by its text, since line
  numbers have moved.
- Standard: `tasks/reference/python-coding-standard-gacalc.md`.

## What is left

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

1. Split by folder: `src/gacalc` docstrings and comments; cayley and `gl`; the
   generator; tests; notebooks and book pages; Lean comments.
2. Work each part with its own gate run.

Gates: the format gate, `make test`, `make check-notebooks`, `make lean` for the Lean
part, and `make docs` where a book page or figure changes.

## Open questions

1. `MultiVectorBase.identity` and `gn.sym_vec_plane` have no caller in this repository
   but are public names. Remove them in the next release that breaks compatibility
   (recommended), or keep them?
2. May the `gl` builders with no caller here be removed, or does another project of the
   maintainer's use them? (Recommended: ask
   github.com/billsix/Programming3DComputerGraphics's sources first, with `git grep`.)
