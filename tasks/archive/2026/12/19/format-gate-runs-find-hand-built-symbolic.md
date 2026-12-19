# `make format` fails on a hand-built symbolic vector that has no reason to stay

**Done:** 2026-12-19 (William Emerison Six <billsix@gmail.com>). Created the same day;
the maintainer asked for it after
`tasks/archive/2026/12/19/symbolic-constructors-everywhere.md` left the tool unwired.

## What was done

- `entrypoint/format.sh` runs `python tools/find_hand_built_symbolic.py` as a check
  step, after the prose-width check. `make format` and CI's `make check-format` now fail
  when a symbolic vector is assembled by hand from declared sympy symbols, could come
  from a constructor, and is not in the tool's `KEPT` table.
- The tool finds its files by walking `src`, `tests`, `tools`, `notebooks`, `examples`
  and `book` (skipping caches, build output and the generated `src/gacalc/g<n>.py`); it
  no longer calls `git`.
- By default the tool prints only the vectors to convert, so a passing gate adds no
  lines to the log. `--all` prints every hand-built sum with the reason it stays.
- `CLAUDE.md` (the convention and the `format.sh` entry) and
  `tasks/reference/demo-and-book-notebooks.md` say the gate runs it.

## Decisions

- **Walk directories, not `git ls-files`** (the agent's choice): the gate must not
  depend on `git` being in the image, and the sibling checkers read the tree the same
  way. An untracked `.py` file under those directories is checked too.
- **The step sits in `format.sh`, not in pytest:** the other house-rule checkers
  (`tools/check_epix_keywords.py`, `tools/check_notebook_prose_width.py`) are there, and
  CI's `format` job runs it.

## Gates

In the full image, through `make shell-exec`: `entrypoint/format.sh` exit 0 with the new
step; with a clear hand-built vector appended to `notebooks/relative-graph-paper.py` the
tool printed that vector and exited 1, and the notebook was restored. `make ci-local`
was run on the branch before the merge request; its result is in that request.
