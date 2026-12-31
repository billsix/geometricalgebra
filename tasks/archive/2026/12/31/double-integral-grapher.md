# Double-integral grapher: prisms, sums in ImGui windows, SymPy's exact value

**Done:** 2026-12-31, on branch `double-integral-grapher`

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-30 and 2026-12-31.

## What was asked for

A program that shows a double integral over a rectangle the way the one-variable
integral grapher shows a Riemann sum
(`tasks/archive/2026/12/31/integral-approximation-grapher.md`): the real 2D grapher and
the real 3D grapher side by side, with things added to each, and the numbers in ImGui
windows. Not a new program that copies them. At his review of the first seven milestones
he asked for two more things: every window should highlight what is selected, not one,
and the left pane should show the continuous case's formulas, typeset, with the limits
as formulas so that a region bounded by curves can follow.

## What was built

`python examples/double_integral.py` opens one window.

- **Right pane:** `gacalc.gl.grapher3d` plotting `f(x, y)`, with one prism per cell of
  the partition of `[a, b] × [c, d]` (`double_integral.prism_layer`).
- **Left pane:** `gacalc.gl.grapher2d` plotting the inner integral as a function of the
  outer variable, exact (`g`, from SymPy) and as a sum (`G`), with the outer sum's
  rectangles (`integral_approximation.layer`) and four typeset lines saying what is
  approximated (`formula_layer`).
- **Four ImGui windows:** "Double integral" (controls, `dx`, `dy`, `dx * dy`, the sum,
  the exact value, what is selected), "Outer sum", "Inner sum" and "Prisms".
- **One selection:** a click on a row of any table selects an outer part, or one prism,
  in every window and both panes; in the 3D scene the prism is orange and the section
  the inner sum runs along is drawn.

How it is put together, and the rules a later change must keep, are in
`tasks/reference/gl-toolkit.md` ("A window is a list of panes", "Double integral", "A
math demo draws a right-handed math coordinate system").

## History

The first attempt (another model's, `23808c85` to `655225b7`) was a 1,574-line module
that imported neither grapher, because `grapher2d.run` gave a caller no way to add
drawing or a window. The one-variable task added that way (`layers`), and this task
rebuilt the double integral on it. Each commit's message says what worked at that point,
how to see it and what was not checked.

01. `34e7ea37` the first-pass module removed; the numbers of the prism sum, no window.
02. `ae38848f` prisms under the surface, as a layer on the 3D grapher.
03. `a42256f6` the 2D grapher is a pane; a window's loop is `cayley_gl.run_panes`.
04. `779b746e` the 3D grapher is a pane too.
05. `65af2716` both graphers in one window.
06. `12508114` the parts and their sums, in ImGui windows; the three sums agree.
07. `f217fa26` documents.
08. `355d004b` one selection, shown and taken by all four windows.
09. `92e14f4f` the selected prism and the inner sum's section, in the 3D scene.
10. `37ac4d53` the continuous case's formulas, typeset on the 2D grid.
11. This commit: documents, this record, the format gate and the test suite.

Between 9 and 10 the maintainer reported that the 3D plots were left-handed; that fix is
`tasks/archive/2026/12/31/grapher3d-axes-are-left-handed.md` (`1152f785`, `06d4f579`,
`3a5efcf4`).

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-30 and 2026-12-31)

- The graphers are reused through panes and layers; nothing of theirs is copied.
- Values are shown in ImGui windows, not as billboards in the scene.
- Regions bounded by curves are a follow-on task,
  `tasks/double-integral-over-a-region-bounded-by-curves.md`; this task shaped the
  formula code for it (`iterated_integral_latex` takes limits as expressions).
- The formula block is pinned to the left pane's top left corner in screen space, not
  put in an ImGui window.

Chosen by the agent, for him to overrule:

- `g`'s whole formula is in the pinned block and its curve's caption is `g(x)`; as a
  caption the formula ran off the pane.
- The section curve `f(x_i, y)` is drawn in the 3D scene when an outer part is selected.
- The formulas are typeset again only when no ImGui item is active.
- The "Double integral" window opens at the top right, since the formulas are at the top
  left.

## Checked

Headless, under Xvfb with software GL, in the project's container:

- 87 GL tests: the three sums agree (12 cases); what each window draws selected and what
  a click selects; six rows with one first cell get six widget IDs; the LaTeX and the
  plain text of the formulas in both orders.
- The 2D grapher's pictures by itself are byte-identical to those taken before milestone
  1\. The 3D grapher's changed once, on purpose, with the right-handed axes.
- Each layer changes pixels only in its own pane; a selection changes both.
- Pictures looked at: `x * y` and the cone, with the TeX labels on and a prism selected.
- The format gate (`entrypoint/format.sh`) exits 0, and `pytest -m "not slow"` passes:
  2,787 passed, 2 skipped, 15 deselected.

## Not checked, owed to a person at a display

- Which pane a drag, the wheel and the arrow keys move; a drag that crosses the split.
- Typing a limit and pressing Enter; the sliders; `dx, then dy`.
- A real click on a row of each table, and the scroll of the other tables.
- That the formulas are not typeset again while a limit is being typed.
- Fullscreen and a resized window.

## Known flaws

- A long closed form (the cone's `g`) runs past the left pane's right edge and is cut.
- The captions `g(x)` and `G(x)` overlap where the two curves are close, as any two
  captions of the 2D grapher do.
- `tools/grapher3d_render_probe.py OUT.png lit 1` draws no solid for the plane, before
  this branch as well.
