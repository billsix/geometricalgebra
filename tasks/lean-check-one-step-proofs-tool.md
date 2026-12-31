# A report that checks the one-step rule on Lean chain proofs

**Status:** approved (William Emerison Six <billsix@gmail.com>, 2026-12-31), not started

**Priority:** 7

**Difficulty:** 4

**Created:** 2026-12-31

**Source:** `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
"Findings (2026-12-31)", recommendation 7 and open question 7

**Depends on:** the maintainer's answers to questions 1 and 2 there (what a step may
hold); at least one chain in the tree
(`tasks/archive/2026/12/31/lean-chains-grade-part-outer-wedge-dot.md`)

## BLUF

`tools/check_one_step_proofs.py`, a Python report: for every Lean theorem marked as a
chain, list each proof step that is not one of the forms the rule allows. A report
first; it becomes a `make format` step only on the maintainer's word. Done when it
prints nothing for the chains in the tree and prints a row for each planted violation in
its tests.

## Context

Read first: `tasks/reference/lean-one-step-proof-chains.md`, "The rule (proposed)";
`tools/lean_usage.py` and `tools/check_lean_arch_doc_names.py` (the two existing reports
over `proofs/GacalcProofs/`, and the house shape for one: work in `main()`, import-safe,
exits 0); the Python coding standard named in `CLAUDE.md`.

Without a check the next proof written will be `ext <;> ring` again: 330 of 888 proofs
are, and 6 use `calc`.

## Plan

1. **The marker.** A theorem is a chain when the line above it (above its doc comment)
   is `-- chain`, next to any `-- twin:` line. The tool reads only marked theorems.
2. **What it checks**, per marked theorem:
   - the proof is `by`, zero or more `have name : … := term` lines, then one `calc`;
   - each step's justification is `rfl`, a term with no `by`, `by rw […]`,
     `by simp only […]`, or `by ring`/`by module`;
   - the names in one `rw`/`simp only` list all belong to one group, from a table of
     groups in the tool (the reference document's list is the first version); a name in
     no group is reported so the table grows by decision;
   - `ring`/`module` only on the last step of a `calc`, and the comment above that step
     holds the words `commutative`, `associative` and `distributive` (for `ring`) or
     `vector-space laws` (for `module`): the maintainer's answer 2;
   - a `_table` chain may end with the structure's `ext` lemma applied as a term;
   - a `--` comment on the line above each step;
   - none of `simp` without `only`, `ext`, `norm_num`, `decide`, `omega`, `linarith`,
     `field_simp`, `<;>`.
3. **Output.** One row per violation: file, theorem, step number, what was found.
4. **Tests** in `tests/`, on small Lean snippets held as strings: one clean chain, one
   row per kind of violation.
5. Add the tool to `CLAUDE.md`'s list of reports and to the reference document.

## Not in this task

Wiring it into `make format`; checking that a step is true (Lean does that).
