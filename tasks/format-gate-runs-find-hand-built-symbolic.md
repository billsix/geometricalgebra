# `make format` fails on a hand-built symbolic vector that has no reason to stay

**Status:** in progress

**Priority:** 2

**Difficulty:** 1

**Created:** 2026-12-19 (William Emerison Six <billsix@gmail.com>)

## BLUF

`tools/find_hand_built_symbolic.py` lists the symbolic vectors assembled by hand from
declared sympy symbols and exits 1 when one of them could come from a constructor and is
not in the tool's `KEPT` table. Nothing runs it. Done means `entrypoint/format.sh` runs
it as one of its check steps, so `make format` and CI's `make check-format` fail on such
a vector, and the docs say so.

## Context

- The rule and the tool: `tasks/reference/demo-and-book-notebooks.md` ("Symbolic vectors
  come from the constructors"); the record of the sweep that made the tool:
  `tasks/archive/2026/12/19/symbolic-constructors-everywhere.md`.
- `entrypoint/format.sh` runs every step and exits nonzero if any failed
  (`cmd || status=1`); the neighbouring steps are `tools/check_epix_keywords.py` and
  `tools/check_notebook_prose_width.py`.
- The tool lists files with `git ls-files`; the image has no `git` (`CLAUDE.md`,
  "Continuous integration"), so the tool must find its files another way before the gate
  can run it in the container.
- The maintainer asked for this on 2026-12-19 ("sure, make a task for that").

## Plan

1. Make the tool walk `src`, `tests`, `tools`, `notebooks`, `examples` and `book`
   itself, without `git`.
2. In the gate the tool prints only what fails; the full list stays available with a
   flag.
3. Add the step to `entrypoint/format.sh`; update the reference doc and `CLAUDE.md`.
4. Prove both directions in the container: the gate passes on the tree, and fails when a
   clear hand-built vector is added to a notebook.
