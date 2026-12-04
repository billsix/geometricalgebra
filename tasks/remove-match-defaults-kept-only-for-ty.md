# Remove the `case _:` defaults that exist only because ty could not prove a match exhaustive

**Status:** ready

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
  (`[]` / `[*earlier, last]`), `src/gacalc/gn.py:139` (the guarded trichotomy in
  `BladeDictionaryEntry.reduce_grade`; see also
  `tasks/archive/2026/12/04/blade-dictionary-entry-methods-from-geometric-product.md`).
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

## Decisions

1. The first part of this task switches the type gate entirely from ty to basedpyright
   (`make format`'s `ty check`, `make test-all-dims`, CI); the defaults come out after
   that, wherever basedpyright proves the match exhaustive. Moving back to ty later is
   runClaudeInContainer `tasks/evaluate-ty-1-as-python-language-server.md` (William
   Emerison Six <billsix@gmail.com>, 2026-12-04).
2. A default that stays keeps a comment naming the checker that needs it (William
   Emerison Six <billsix@gmail.com>, 2026-12-04).
