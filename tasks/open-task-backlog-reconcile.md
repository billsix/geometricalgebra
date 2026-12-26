# Reconcile the open tasks with the tree, and open tasks for untracked leftovers

**Status:** approved 2026-12-26; not started

**Priority:** 4

**Difficulty:** 3

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §9.2 F19

## BLUF

Six open tasks state things the tree contradicts, and eight pieces of work that archived
tasks left open are tracked nowhere. Done means each stale fact is corrected and each
leftover has a proposed task (the maintainer decided on 2026-12-26 that this task writes
them).

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- `tasks/proof-projection-book-voice-pass.md` says the draft banners are gone;
  `book/docs/proof-projection.rst:17` has one.
- `tasks/push-delicate-coordinate-core-tier.md` (near 249-262) lists a dozen
  declarations as remaining; its own lines 57-63 and the tree say two
  (`NaturalBasis2D.lean`, `TrigEquiv.lean`). Difficulty 8 no longer fits.
- `tasks/typing-base-return-types-redesign.md` names the old `ty` rule;
  `tasks/generalize-reject-reflect-higher-grade.md` quotes changed code and has garbled
  Markdown near line 180.
- `tasks/named-basis-vectors.md`: "three steps" above four; a stale Context; links
  relative to the doc.
- `tasks/show-equal-displays-nothing.md:36`: two line numbers in
  `notebooks/everything-in-2d.py` moved.
- `tasks/selinux-support-across-containers.md` depends on a doc that does not exist in
  github.com/billsix/runClaudeInContainer.
- Leftovers with no task: the placeholder pages `hook` and `three-dimensions` and the
  prose of `frames-qr`; the overflow checker's `longtable` gap (now in
  `tasks/vacuous-gates-fail-when-they-should.md`); the "Not done" Lean list of
  `tasks/archive/2026/12/19/lean-general-gn-product-and-hestenes-dot-wedge.md`; the six
  "(proof: to be written)" identities; "Missing character U+007F" in the PDF log;
  whether Python adopts the general inverse; the upstream `build_py.sh` fix
  (`tasks/archive/2026/11/19/epix-type-stubs-for-pyright.md`).
- Only facts are corrected in another task; its status, priority and decisions are the
  maintainer's, so report those.

## Plan

1. Correct each stale fact after checking it against the tree.
2. Write a proposed task for each leftover, citing the archived task it came from.
3. Report the status and rating changes the agent would suggest, without making them.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
- The two tasks marked `blocked` on a maintainer decision become "proposed, waiting on
  answers".
- `tasks/adhoc/lean-proofs-fit-review/lean_usage.py` is promoted to `tools/`.
