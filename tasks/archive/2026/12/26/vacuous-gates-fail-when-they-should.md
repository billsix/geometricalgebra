# Five checks now fail on the fault they exist to catch

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §5.2, §5.3 F17

Five project checks could report success without having examined what they exist to
examine. Each now fails on a planted fault; `tests/test_gate_tools.py` plants them.

## What changed

- **`tools/check_math_overflow.py`.** Its pattern read two of the four forms TeX writes
  for an overfull line. It now also reads "in alignment at lines A--B" (a row of a table
  or of an aligned display, a `longtable` included; never counted as text) and "has
  occurred while \\output is active" (a header, footer or table heading, reported as
  kind `page`). The counting moved into `wide_boxes`, which has a doctest. The last PDF
  log holds neither new form, so the book still passes.
- **`tools/find_hand_built_symbolic.py`.** It reads the repository from its own path, so
  it checks the same files from any directory (from another directory it used to scan
  nothing and exit 0). A file that does not parse is printed as `NOT CHECKED` and fails
  the run, and so does finding no file at all.
- **`tools/check_doc_regions.py`** reads every `.py` under `src/gacalc`, subpackages
  included.
- **`tools/check_sphinx_regions.py`** is vendored, byte-identical, from
  github.com/billsix/runClaudeInContainer `tasks/reference/check_sphinx_regions.py`.
  `make check-regions` runs it over `book/docs` after the marker check, and reports both
  results. The book has no `literalinclude` today, so it checks 0 includes; it is there
  for the first one.
- **`proofs/check.sh`** has an options gate: a `set_option` line other than
  `maxHeartbeats` or `maxRecDepth` fails the run. The two existing uses
  (`proofs/GacalcProofs/ReciprocalFrame3D.lean`) pass.
- **`tools/render_epix_figures.py`.** A figure name that matches no file is an error
  (exit 2, naming it). A figure's old PDF and PNG are removed before it is rendered, so
  a failure cannot leave an earlier run's picture in the book.

## Checked

In the container: the six planted-fault tests and the tools' doctests pass (11); each
tool run once on the real tree gives the same answer as before; `ty` and `ruff` are
clean on `tools/`; the format gate passed. `make lean` was not run: the options gate is
two `grep` commands, and the test runs those two commands, taken from the script, on a
planted line and an allowed one. `make ci-local` at the end of the batch runs the Lean
job, since `proofs/` changed.

## Not done

- `find_hand_built_symbolic.py` still does not see a symbol imported from `gacalc.gn` or
  a sum written through aliases.
- The proof-graph check, the figure keyword gate and the generator's ruff step have
  their own tasks: `tasks/wire-proof-graph-check-into-make-docs.md`,
  `tasks/archive/2026/12/27/epix-keyword-check-scans-figure-modules.md`,
  `tasks/archive/2026/12/26/generator-medium-fixes-and-tests.md`.
