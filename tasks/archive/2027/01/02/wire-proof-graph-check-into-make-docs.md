# `make format` checks the book's proof graph

**Status:** done 2027-01-02 (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-02)

**Created:** 2026-12-22

**Commit:** `50757221`

`entrypoint/format.sh` runs `tools/check_proof_graph.py`, so `make format`, and with it
CI's format job on every push, fails when a page or a Lean theorem that
`book/docs/proof-dependencies.dot` names is renamed or removed, or when a result is used
before the page that proves it. Nothing ran the check before. It reads text files only
and takes under a second.

**Checked:** with a theorem's name changed in the graph, `make format` names the theorem
and exits 1. What the tool checks: `tasks/reference/teaching-order-and-dependencies.md`
("Keeping the graph true").

## Decision

The check runs in `make format` and not in `make docs`, because CI runs the format job
on every push (William Emerison Six <billsix@gmail.com>, 2027-01-02).
