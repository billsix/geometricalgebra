# Apply the naming and scope rules, per language (bash)

**Status:** done 2026-12-01 — no changes needed (overnight batch, branch
`overnight-2026-12-01`)

**Created:** 2026-11-25 (William Emerison Six <billsix@gmail.com>)

## What was done

The five naming and scope rules (github.com/billsix/runClaudeInContainer
`tasks/reference/shell-and-gate-scripts.md`, "Names and scope in bash") were to be
applied to the code the maintainer wrote here. The only language in scope is bash: 21
tracked scripts, of which the 19 under `entrypoint/` were done in the fleet-wide pass of
2026-11-26 (runClaudeInContainer
`tasks/archive/2026/11/26/survey-entrypoint-template-scripts-naming-and-scope.md`). That
left `proofs/check.sh` and `tasks/adhoc/typing-base-return-types-redesign/run.sh`.

`python3 ~/.claude/reference/survey_names_and_scope.py --language bash --exclude '^entrypoint/|elpa/'`
(2026-12-01) reported no function with one caller and no local used once, and reading
both scripts found nothing the rules ask to change: `proofs/check.sh`'s `BAKED_LAKE` is
read twice and names an environment override, and `status` is the report-everything
accumulator the gate-script rule requires. The vendored Emacs tree was left out, as
always. No file changed, so no gate was needed.
