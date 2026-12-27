# Widget IDs for labels that come from data

**Completed:** 2026-12-27, on branch `ten-task-batch-2026-12-27`.

**Asked for by:** William Emerison Six <billsix@gmail.com> (go-ahead 2026-12-27; found
by reading the code on 2026-12-24).

## What was wrong

Two places in the OpenGL viewers used a title or label that comes from data as a
widget's ID. Dear ImGui makes an ID from the label and the scope, and of two widgets
with one ID only the first reacts.

- `src/gacalc/gl/cayley_gl.py`, `render_tree`: `imgui.tree_node(group.title)`. Two
  sibling groups with one title shared an ID.
- `src/gacalc/gl/grapher3d.py`, the Surface menu: one menu item per surface, labeled
  with `surface.label`, which the caller of `run` chooses.

## What was done

- `render_tree` draws each child group between `imgui.push_id(index)` and
  `imgui.pop_id()`, the index being the child's place among its siblings. Its docstring
  tells a caller that draws several top-level groups to do the same around each call.
- The Surface menu pushes each surface's place in the list around its item.
- `tests/test_gl_widget_ids.py` draws a frame with no window and no GL context, wraps
  `imgui.tree_node` to read each node's ID, and asserts that two sibling groups with one
  title get different IDs and that a tree's IDs are the same on a second drawing.
- `CHANGELOG.md` `[Unreleased]`, Fixed; `tasks/reference/gl-toolkit.md`, a convention.

## Checks

- The sibling test fails against the committed `render_tree` (two of three IDs equal)
  and passes with the change.
- The Surface menu was changed by reading only: its items are drawn only while the menu
  is open, inside `run`, so no windowless test reaches them.
- The format gate: clean. `pytest -m "not slow"` ran with the rest of the branch.

## Left for another project

github.com/billsix/Programming3DComputerGraphics calls `render_tree` for several
top-level groups in a loop (`mvpvisualization/model.py`, `modelview.py`,
`modelview2d.py`, `modelvieworthoprojection.py`). Two top-level groups with one title
would still clash there until each call is wrapped in a pushed ID; its
`tasks/imgui-widget-ids-check.md` is the place for that.
