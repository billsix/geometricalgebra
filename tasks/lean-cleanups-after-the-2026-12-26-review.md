# Lean: twin tags, dead declarations, statement shape and doc-comment notation

**Status:** approved 2026-12-26; not started

**Priority:** 7

**Difficulty:** 5

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §7.1, §7.2 F22 F24

## BLUF

The proofs have no error; these are upkeep items. Done means every Lean `twin:` tag has
a Python twin or is removed, comments cite names that exist, the listed dead
declarations and unused hypotheses are gone, and `make lean` passes with the axioms
gate.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- Twelve Lean `twin:` tags with no Python twin, three comments citing names that do not
  exist, and four doc comments that say more than the statement: the lists in §7.1.
- Theorems that take scalars and build the object inside, against the house rule
  (`Sandwich.lean`, `Exp.lean`, `Rotation2D.lean`, `PlaneRotation3D.lean`); the two
  `_coord` leaves belong to `tasks/push-delicate-coordinate-core-tier.md`.
- Dead declarations (four carried from the 2026-11-22 record, four new, about thirty
  more as a script's LEAD) and unused hypotheses (`Bootstrap2D.lean`,
  `NaturalBasis.lean`, six in `StudentTrigForms.lean`).
- Doc-comment notation: 75 spaced stars, juxtaposed products and the middle dot as
  multiplication (§7.2), with history narration and stale pointers.
- Read first: `tasks/reference/lean-for-gacalc.md`, `lean-ga-proof-architecture.md`, and
  the four-part test for keeping a theorem in
  `tasks/archive/2026/12/17/lean-proofs-that-teach-the-book.md`. A declaration a book
  page, the graph or a `twin:` names is not dead.
- `tasks/adhoc/lean-proofs-fit-review/lean_usage.py` finds unused declarations.

## Plan

1. Twin tags: add the Python test where the identity is worth testing, otherwise remove
   the tag.
2. Remove dead declarations after checking each against the book, the graph and the
   tests; remove the unused hypotheses and fix callers.
3. Restate the scalar-argument theorems, or record in the architecture doc why each
   stays.
4. Sweep the doc comments.
5. `make lean`; `python tools/check_proof_graph.py`.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
