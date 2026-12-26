# Reference docs still teach retired rules and cite names that are gone

**Status:** approved 2026-12-26; not started

**Priority:** 4

**Difficulty:** 3

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §1.1, §2.1 F10

## BLUF

Several `tasks/reference/` docs tell an agent to do what the project has since
forbidden, or cite code that no longer exists; an agent that reads them before working
will follow them. Done means each listed doc states today's rule and names today's code,
checked by the greps below returning nothing.

## Context

- The findings were re-checked on 2026-12-26: no file under `src/`, `tools/`, `tests/`,
  `notebooks/`, `book/`, `proofs/` or the build layer differs from the review's snapshot
  (`7c61c5a6`). The record holds every `path:line`; read the sections named on the
  Source line first, and find each site by its text, since line numbers move.
- **The subtraction check.** `tasks/reference/book-notebook-teaching-style.md` (near
  lines 85, 177, 207, 287) says a check is both sides and a subtraction that shows 0;
  its own rule 14, `CLAUDE.md` and `tasks/reference/book-outline.md` say a chain of
  equalities, never a difference equal to 0.
- **Matplotlib in the explorations.** `tasks/reference/demo-and-book-notebooks.md:18`
  and `book-notebook-teaching-style.md` (near 15, 218, 316) say explorations draw with
  `gacalc.nbplotutils`; `git grep -l nbplotutils -- notebooks` is empty and every figure
  is ePiX.
- **`show_equal` in reference notebooks.** `demo-and-book-notebooks.md:107-109` asks for
  it; lines 96-98 and `CLAUDE.md` forbid it. The same doc says two, then three kinds of
  notebook; `CLAUDE.md` says four and one standalone.
- **`decrease_grade`.** Replaced by `BladeDictionaryEntry.reduce_grade`
  (`src/gacalc/gn.py`, commit `24b114e0`), five arms and a default. Still cited in eight
  reference docs and `notebooks/displaymv.py`:
  `git grep -n decrease_grade -- tasks/reference notebooks`.
- **Lean names.** `tasks/reference/reduction-to-natural-basis.md:321-328` cites nine
  theorems that are not declared (`proj_reduced`, `vecReject_reduced`, `rotYZ_smul`, …);
  `lean-for-gacalc.md:183` cites `dot_symm` (it is `dot_comm`).
  `python tools/check_lean_arch_doc_names.py` reports such names for the architecture
  doc.
- **Generator names and paths** from §2.1: `construct_type_self`, `odd3_extras`,
  `ScalarN` as a live type, and the eight cited paths that do not exist.
- Related: `tasks/refresh-stale-reference-docs.md` covers docs that are out of date as a
  whole; this task is the narrower set a reader would act on wrongly.

## Plan

1. Rewrite each passage to state the present rule; keep no history in the doc.
2. Replace each dead name with the live one after reading the code it refers to; where
   the Lean theorem never existed, find the theorem that proves the claim or remove the
   claim.
3. Fix `notebooks/displaymv.py`'s `decrease_grade` sentence and re-run it.
4. Re-run the greps; each returns nothing outside `tasks/archive/` and `tasks/review/`.

Gates: the format gate, `make test`, `make check-notebooks`, and `make docs` where a
book page or figure changed; `make ci-local` before the merge request.

## Decisions

- Go-ahead given, with "go with your recommendations" (William Emerison Six
  <billsix@gmail.com>, 2026-12-26).
