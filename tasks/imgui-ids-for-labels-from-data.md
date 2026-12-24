# Dear ImGui widgets whose labels come from data get an ID of their own

**Status:** proposed — needs go-ahead

**Priority:** 5

**Difficulty:** 2

**Created:** 2026-12-24 (William Emerison Six <billsix@gmail.com>)

## BLUF

Two places in the OpenGL viewers use a title or label that comes from data as a widget's
ID. Two groups or surfaces with the same name would clash, and the second would not
react to a click. No clash was seen; this is from reading the code on 2026-12-24. Done
means the two places push an ID, and a run with a checker finds no other clash.

## Context (read first)

- How IDs work and when to push one: github.com/billsix/runClaudeInContainer
  `tasks/reference/imgui-native-and-webassembly.md`, "Widget IDs: when to push one". In
  short, a widget's ID is made from its label and the scope it is in, and of two with the
  same ID only the first takes clicks.
- A check that finds every clash, not only one under the pointer, is in
  github.com/billsix/spimulator: `port/gui/check_ids.py` (Python, imgui_bundle) and the
  class `IdCheck` in `gui/imgui-wrapper.cpp` (C++). `port/gui/check.sh` runs both.
- `src/gacalc/gl/cayley_gl.py`, `render_tree`: `imgui.tree_node(group.title)`. Two
  sibling groups with one title share an ID and open and close together. The
  buttons in the same function are safe: they push the label and its start.
- `src/gacalc/gl/grapher3d.py`, the Surface menu: `menu_action(surface.label)`. The
  caller of the grapher chooses the labels, so two may be equal.
- github.com/billsix/Programming3DComputerGraphics draws its groups with `render_tree`
  too, so the first fix covers it once it uses the new version.

## Plan

1. Push an ID that tells the siblings apart in both places: the group's or the surface's
   place in its list, since neither list changes while the window is open.
2. Run the viewers with a checker like the one above, once with two equal titles, which
   has to fail before step 1 and pass after it.
3. `CHANGELOG.md`, if users of the library can meet the clash.
