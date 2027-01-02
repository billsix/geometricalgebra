# Run the proof graph check in `make docs` (and CI)

**Status:** in progress on the branch `wire-proof-graph-check-into-make-docs` (go-ahead:
William Emerison Six <billsix@gmail.com>, 2027-01-02)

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

## Decisions

- The check runs in `make format` (`entrypoint/format.sh`), (b), so CI's format job runs
  it on every push (William Emerison Six <billsix@gmail.com>, 2027-01-02).
