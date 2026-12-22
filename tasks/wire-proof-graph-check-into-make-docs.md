# Run the proof graph check in `make docs` (and CI)

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 2

**Created:** 2026-12-22 (William Emerison Six <billsix@gmail.com>)

## BLUF

`tools/check_proof_graph.py` checks `book/docs/proof-dependencies.dot` against the
book's toctrees and the Lean sources, and exits 1 on a problem, but nothing runs it: a
page moved in a toctree, a renamed page or a renamed Lean theorem breaks the graph
silently. Done means the check runs where a broken graph would be caught, and fails that
step.

## Context

- The tool, what it checks, and how the book uses its `--write-views` mode:
  `tasks/reference/teaching-order-and-dependencies.md` ("Keeping the graph true").
- It was written advisory on purpose (decision 4 of
  `tasks/archive/2026/12/22/proof-dependency-graph-review.md`): a promoted tool is
  proposed for a gate, not wired in silently.
- `entrypoint/docs.sh` already runs the tool to write the views, and ends with
  `tools/check_math_overflow.py`, whose failure fails `make docs` after the output is
  copied. The `make format` script is `entrypoint/format.sh`; CI's jobs are in
  `.github/workflows/checks.yml`.
- The check reads only text files (no Sphinx, no Lean build), takes under a second and
  needs nothing the lean image lacks, so it could also run in `make format` or
  `make test` (its doctests already run there).

## Plan

1. Pick the place (open question 1).
2. Add the step with the same `status` pattern the script uses, so every step still runs
   and the script fails if any did.
3. Break the graph on purpose (move an arrow backwards) and see the step fail; restore.
4. Update `tasks/reference/teaching-order-and-dependencies.md` and `CLAUDE.md`'s
   `make docs` or `make format` bullet.

## Open questions

1. Where should the check run: (a) at the end of `make docs`, failing it like the
   overflow check (only where the book is built, not in CI), (b) in `make format`
   (`entrypoint/format.sh`, so CI's format job runs it on every push), or (c) both?
   Recommendation: (b), since it is cheap, needs only the lean image, and CI would catch
   a broken graph on every push.
