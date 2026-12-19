# Symbolic vectors come from a constructor, in notebooks, tests and examples alike

**Done:** 2026-12-19 (William Emerison Six <billsix@gmail.com>). Created the same day.

## What was asked (2026-12-19, the maintainer's words)

"I thought we talked about, and have a reference document about, how to call a procedure
to get sympy coeffients without having to manually make them. find the reference
document, update it to make sure this doesn't happen again, and fix all instance
throughout the codebase where we are manually making coefficients in cases where we
clearly don't need to". The example was `notebooks/angle-in-any-dimension.py`, written
earlier that day: four `a_i: sympy.Symbol` declarations, a `sympy.symbols` unpack and a
hand-assembled sum per vector.

## Why it happened

The rule existed, in `tasks/reference/demo-and-book-notebooks.md` ("Symbolic vectors
come from the constructors", 2026-11-29), but it sat in the section on the reference
notebooks and named only `G.symbolic_vector`, which `Gn` does not have. The agent wrote
the new page for `Gn` without opening that doc. Nothing in `CLAUDE.md` stated the rule,
and no tool reported a hand-built vector.

## What was done

- **A scan became a tool:** `tools/find_hand_built_symbolic.py` lists every assignment
  whose value is a sum of `symbol * e_i` terms (the symbols bound from `sympy.symbols`
  or `sympy.Symbol` in the same file), in code and in doctest examples. A hit is `CLEAR`
  when each symbol is named `<prefix>_<i>` for its basis vector and is used nowhere but
  in such sums. The tool exits 1 on a clear hit that its `KEPT` table does not name. No
  gate runs it.
- **Converted, 21 vectors in 11 files.** To
  `Gn.symbolic_multivector(n=…, prefix=…).r_vector_part(1)`: `a`, `b`, `a_in_5`,
  `b_in_5` in `notebooks/angle-in-any-dimension.py`; `v_2d`, `v_3d` in
  `notebooks/displayrotations.py`; the helper in `tests/test_angle_any_dimension.py`;
  `sym_vec3_3`, `sym_y2`, `sym_y3` in `tests/test_frame.py`; `gn_a`, `gn_b` in
  `tests/test_vectorcalc.py`. To `G.symbolic_vector(prefix=…)`: `w` in
  `notebooks/bootstrap-rotation.py`, `general` in `notebooks/frame-qr-2d.py` and
  `notebooks/frame-qr-3d.py`, `z` in `notebooks/proof-reciprocal-frame.py`, `x` in
  `notebooks/relative-graph-paper.py`, `v_exp` in `notebooks/displayrotations.py`, `b`
  in `tests/test_plane_rotation.py`, `a`, `b` in `tests/test_vectorcalc.py`.
- **The rule was widened** in `tasks/reference/demo-and-book-notebooks.md` to every
  notebook, test and docstring example, with the `Gn` spelling, the three reasons the
  long form may stay, and the tool. `CLAUDE.md` states it among the conventions the
  agent must obey.

## Decisions

- **What "clearly don't need to" was taken to mean** (the agent's reading): the symbols
  are never used by name outside the sums, and the constructor makes the same symbol
  names. 65 other hand-built sums stay because a coordinate is used by name (an expected
  value, a hand-written form, a plot-value list) or the symbol names differ (`p`, `q`,
  `r`, `t` in the frame pages; `a1`, `_a1` in tests that also use them by name).
- **`displayrotations` was converted although its symbols were `v1`, `v2`:** sympy
  prints `v1` and `v_1` alike, as $v\_{1}$, so the page shows the same thing.
- **Kept, in the tool's `KEPT` table:** `b` in `notebooks/defining-g2.py` (the page
  teaches how the sum is assembled) and the four `sym_vec*` in `src/gacalc/gn.py` (the
  module exports `a_1` … `b_3`, which `src/gacalc/base.py`'s docstring examples import,
  and they are not declared real; changing them is an API change).
- **Symbols in three test files became real.** `tests/test_frame.py`,
  `tests/test_vectorcalc.py` and `tests/test_angle_any_dimension.py` declared their
  symbols without `real=True`; the constructors declare them real. Every test still
  passes.
- **No `Gn.symbolic_vector` was added.** It would be a public method, and the generated
  `G.symbolic_vector(prefix)` takes no dimension, so the two signatures would differ.
  The grade-1 part of `symbolic_multivector` is one call longer.
- **The tool is not wired into `make format`.** Left for the maintainer to decide.

## Gates

In the full image, through `make shell-exec`: `entrypoint/format.sh` exit 0 (ruff, ty,
the notebook checks, mdformat); `pytest -m "not slow"` over the four changed test files
and the tool, 77 passed; their slow cases, 7 passed; the seven changed notebooks run
cell by cell with `tools/run_notebook_cells.py`, exit 0 each;
`python3 tools/find_hand_built_symbolic.py` exit 0, "0 to convert".
