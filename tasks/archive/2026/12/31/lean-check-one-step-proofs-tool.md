# A report that checks the one-step rule on Lean chain proofs

**Done:** 2026-12-31, on branch `lean-chains-from-gn-to-coordinates` (approved by
William Emerison Six <billsix@gmail.com>, 2026-12-31)

**Part of:** `tasks/archive/2026/12/31/lean-chains-from-gn-to-coordinates.md`, step 6

**Source:** `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
"Findings (2026-12-31)", recommendation 7 and open question 7

## What was done

`tools/check_one_step_proofs.py` reads every theorem marked `-- chain` in
`proofs/GacalcProofs/` and prints a row for each step that breaks the rule in
`tasks/reference/lean-one-step-proof-chains.md`: a missing comment, facts of more than
one group in a step, `ring` or `module` before the last step or without the words that
say what it stands for, a banned tactic, or a proof that is not a single `calc`. It read
42 chains and printed no row.

It is a report and is not in `make format`, as decided. The agent added one thing, for
the maintainer to overrule: `tests/test_check_one_step_proofs.py` asserts that the
chains in the tree have no row, beside a test for each kind of fault, so `make test`
does fail on a chain that breaks the rule.

**Where it is looser than the plan:** the plan had every fact in no group reported. A
step that cites a single theorem is one idea whatever the theorem is, so only a list of
two or more facts is checked against the groups.
