# Remove the `case _:` defaults that exist only because ty could not prove a match exhaustive

**Status:** proposed — needs go-ahead (open questions; read question 1 first)

**Priority:** 6

**Difficulty:** 4

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

Some `match` statements end in an unreachable `case _:` that raises, written only
because ty does not prove list or guarded patterns exhaustive. The maintainer asked to
remove those defaults now that basedpyright is in use. Done means each such default is
gone where a type checker that the gate runs proves the match exhaustive, and the rest
stay with their reason.

## Context

- **The gate still runs ty.** `make format` (`entrypoint/format.sh`) runs `ty check`
  over `src` (with the generated `g1`–`g3`), `tests`, `tools` and `notebooks`;
  `make test-all-dims` runs ty over g1–g5. basedpyright runs only as the Emacs language
  server and as `make check-notebooks` (`notebooks/` only, `pyrightconfig.json`). So a
  default ty needs cannot simply go: `gn.py:368`'s comment says removing it "makes ty
  flag an implicit `None` return (verified)".
- The defaults whose comment names ty (`git grep -n -i "ty does not prove"`):
  `src/gacalc/frame.py:345` (`[]` / `[v]` / `[v, *rest]`), `src/gacalc/frame.py:1007`
  (`[]` / `[*earlier, last]`), `src/gacalc/gn.py:368` (the guarded trichotomy in
  `decrease_grade`; see also
  `tasks/blade-dictionary-entry-methods-from-geometric-product.md`).
- 41 `case _:` in tracked Python in all; most are real defaults (an unknown tag, a
  fallback). Audit each against the total-dispatch rule
  (github.com/billsix/runClaudeInContainer `entrypoint/dotfiles/.claude/CLAUDE.md`,
  "Prefer total dispatch"): always write the default, unless the language checks
  exhaustiveness for you, as basedpyright's `reportMatchNotExhaustive` does for enums,
  literals and unions. Whether pyright proves a sequence-length match or a guarded one
  exhaustive has to be tested, not assumed.
- The generator emits matches too (`tools/gen_specialized.py`, seven `case _:`); a
  change there shows only as a `tools/` diff (`CLAUDE.md`, "Code generation").
- Related, blocked: runClaudeInContainer
  `tasks/evaluate-ty-1-as-python-language-server.md`.

## Open questions

1. The type gate is ty, not basedpyright. Should this task (a) wait until the gate moves
   to basedpyright (a separate decision), (b) move the gate to basedpyright as its first
   step, or (c) remove only the defaults both checkers accept? Recommendation: (c) now,
   with the ty-only ones listed for when the gate changes.
2. Where a default stays, keep the comment saying which checker needs it?
   Recommendation: yes.
