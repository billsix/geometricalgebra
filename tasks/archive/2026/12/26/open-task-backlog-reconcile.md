# Reconciled the open tasks with the tree, and opened tasks for untracked leftovers

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §9.2 F19

Six open tasks stated things the tree contradicted, and six pieces of work that archived
tasks had left open were tracked nowhere.

## Facts corrected in open tasks

- `tasks/proof-projection-book-voice-pass.md` said the draft banners were gone. The
  page's own DRAFT/TODO banners are; the book-wide draft note (added 2026-11-09) is on
  the page, and the task now says the voice pass removes it.
- `tasks/push-delicate-coordinate-core-tier.md` listed a dozen declarations as still on
  their bridges. Two `_coord` declarations remain (`reject_vec_eq_coord`,
  `sin_between_eq_abs_signed_vec_coord`); the closing paragraph now says so and gives
  the command that lists them.
- `tasks/typing-base-return-types-redesign.md` named the `ty` rule
  `invalid-method-override`; it is `incompatible-method-override`.
- `tasks/generalize-reject-reflect-higher-grade.md` quoted `raise Exception("TODO …")`
  and `assert value.is_vector()`. The code raises `ValueError` and calls
  `require_vector` / `require_vectors`; ten passages and one garbled bullet were
  corrected. Its six questions are untouched.
- `tasks/named-basis-vectors.md`: "three steps" is four, its Context describes what is
  built, and its step links are repo-root paths.
- `tasks/show-equal-displays-nothing.md` gives the 2D notebook's two calls by their
  arguments, since their line numbers had moved.
- `tasks/selinux-support-across-containers.md` was left as written: it says not to start
  before a reference doc in github.com/billsix/runClaudeInContainer exists, and that doc
  does not exist yet.

## Decisions carried out

- `tasks/affine-flats-lines-planes-from-points.md` and
  `tasks/parallelogram-foundational-narrative.md` are no longer `blocked`: each is
  "proposed — waiting on the maintainer's answers", and the `Blocked on` / `Recheck`
  lines are gone (a decision is not an outside gate).
- `tasks/adhoc/lean-proofs-fit-review/lean_usage.py` was promoted to
  `tools/lean_usage.py` (its repository-root path and docstring adjusted; it runs and
  reports 892 theorems, 83 mentioned nowhere else).
  `tasks/reference/lean-ga-proof-architecture.md` names it.

## New proposed tasks for the leftovers

- `tasks/book-placeholder-pages-hook-three-dimensions-frames-qr.md` (one question: who
  drafts them);
- `tasks/lean-theorems-left-unstated-2026-12-19.md`;
- `tasks/prove-the-reference-notebook-identities-marked-to-be-written.md`;
- `tasks/pdf-log-missing-character-u007f.md`;
- `tasks/general-inverse-in-python-decision.md` (one question);
- `tasks/epix-mirror-build-py-needs-pythonpath.md` (the work is in another repository).

The overflow checker's `longtable` gap is in
`tasks/archive/2026/12/26/vacuous-gates-fail-when-they-should.md`.

## Suggested to the maintainer, not done

Ratings are his: `push-delicate-coordinate-core-tier` is rated difficulty 8 with two
declarations left, and the agent would rate it 3.
