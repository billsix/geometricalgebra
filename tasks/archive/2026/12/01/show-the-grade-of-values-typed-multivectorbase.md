# Show the reader which values typed `MultiVectorBase` are vectors

**Created:** 2026-11-28 (William Emerison Six <billsix@gmail.com>: "for the reader who
is new, they may not know that for making a matrix, these are all vectors … write up a
task … with the goal of thinking about how to make the code more clear to the initial
reader") · **Done:** 2026-12-01 (decisions and go-ahead from the same, the agent's
recommendation on every question)

## Outcome

The rule is in `tasks/reference/python-coding-standard-gacalc.md`, "A value typed
`MultiVectorBase` still tells the reader its grade", with a pointer from
`tasks/reference/hestenes-variable-notation.md`. A value that comes from outside a
function and must be a vector is checked with `require_vector`/`require_vectors` and a
comment; a value the function builds gets no guard and a name that says its grade,
lengthened with the kind only where the short name misleads.

Applied to the hand-written library modules and `examples/`:

- `transforms.to_matrix`: `origin` and `directions` became `origin_vector` and
  `direction_vectors`, followed by
  `MultiVectorBase.require_vectors([origin_vector, *direction_vectors])` and a comment.
  They are images under the caller's `fn`, and the matrix reads only their grade-1
  coefficients, so a non-vector used to give a wrong matrix silently. That is a
  tightened validation, so `CHANGELOG.md` `[Unreleased]` › Changed has a "Breaking"
  entry.
- `transforms`: `shadow` became `shadow_vector` in `line_to_line_projection`,
  `line_to_line_rejection`, `line_to_plane_projection` and `line_from_plane_rejection`
  (the projection or rejection of `from_vector`).
- `frame.all_wedged_except_the_kth`: `others` became `other_vectors`.

The other 30 bindings in the worklog were left as they are: their names already say the
kind (`plane`, `wedge`, `blade`, `versor`, `rotor`, `unit_pseudoscalar`,
`orthogonal_vectors`, `e_1`..`e_3`, the Hestenes `A_n_inverse`), they are general
multivectors where `MultiVectorBase` is the right word (the `sum(...)` results `inner`,
`outer`, `contraction`, `product`, and `projected`, `rejected`, `conjugated`), or a
comment beside them already says what they are (`product` in `versor_from_vectors`,
"scalar + bivector"; `oriented` in `measure.signed_content`, the signed content;
`projected_in_standard_position`). `examples/` had no such binding. None of the renamed
names sits in a book doc region.

Gates: `make format` clean; `make test` 1441 passed, 3 skipped;
`notebooks/frame-qr-2d.py` and `frame-qr-3d.py` (which call `to_matrix`) run clean.

## Decisions and what was tried

- Option 4, a generic `to_matrix(fn: ComposableFunction[V], cls: type[V])` with
  `origin: V`, was tried and dropped: `ty` reports two errors without a cast.
  `functions.py`'s type variable is unbounded (so `base.py` can import it), and cannot
  satisfy `V`'s bound at `ComposableFunction.to_matrix`; and `tests/test_transforms.py`
  probes an `InvertibleFunction[MultiVectorBase]` in `g3.G`.
- Option 1 (a `Vector` class for `Gn`) stays in `tasks/gn-graded-typing-implement.md`:
  no `Gn`-only call site turned up in the worklog.
- The plan's checkpoint (show the maintainer `to_matrix` before going further) was
  skipped: the go-ahead was for the whole task.
- Tests, the book sources and the notebooks were left out by decision; `nbplotutils.py`
  too (deprecated).
- The worklog came from
  `tasks/adhoc/show-the-grade-of-values-typed-multivectorbase/discover.sh` (35 bindings,
  plus one parameter it matched by accident in `epixscene/line_scene.py`); the script
  and its `data/` were removed at archive, and stay in git history.
