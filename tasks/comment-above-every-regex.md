# A comment above every regular expression

**Completed:** 2026-12-22, on branch `regex-comments-2026-12-22` (William Emerison Six
<billsix@gmail.com>, 2026-12-22: approved the fan-out,
`tasks/archive/2026/12/22/comment-above-every-regex-fan-out.md` in
github.com/billsix/runClaudeInContainer).

## What was done

Every regular expression in this repository's own code got a plain-words comment above
it, per "A regular expression gets a comment above it" in
github.com/billsix/runClaudeInContainer `tasks/reference/code-style-conventions.md`.
`tasks/adhoc/comment-above-every-regex/discover.sh` (the fan-out's discovery script,
plus `--extended-regexp` and the C, JavaScript and Emacs Lisp idioms) listed 27 sites in
`data/regex-sites.txt`; 18 comments were added. The script and its list were removed
when this task was archived; they are in the work commit.

- `Makefile`: the `help` target's `grep --extended-regexp` (which lists each target with
  a `## description` comment) got its comment above `.PHONY: help`, outside the recipe.
- `src/gacalc/base.py` (the two nested `re.sub` calls in `latex_visible_length`, one
  comment for both), nine `tools/` scripts and
  `tasks/adhoc/lean-proofs-fit-review/lean_usage.py` got comments; where one statement
  defines two patterns (`TICKED`/`IDENT`, `ITEM`/`UNBREAKABLE`) one comment names both.
- Already commented: `proofs/check.sh`'s `sorry`/`admit` grep, `_MARKER_RE` and
  `_HEADER_COMMENT_RE` in `tools/astbuild.py`, `GENERATED` in
  `tools/check_annotations.py` and `tools/find_hand_built_symbolic.py`, and `_BEGIN` in
  `tools/check_doc_regions.py`.
- `tools/ci_local.py` was not commented in place. This copy differed from the
  canonical's previous version (github.com/billsix/runClaudeInContainer
  `tasks/reference/ci_local.py`): it has three local trailing-comma rewraps (this
  repository's ruff format). The canonical's new comments were merged in by hand on top
  of them, and one comment line, 89 columns in the canonical, was rewrapped to pass this
  repository's E501; the same rewrap went into the canonical (see the fan-out task).
- Nothing else was excluded beyond the fan-out's standing exclusions.

## Verification

`make help` still prints the target list. `python3 -m py_compile` and
`ruff format --check` pass on all ten changed Python files; `ruff check` on them reports
the same eight findings as on `master` (all in `tasks/adhoc/`, which the gate excludes).
