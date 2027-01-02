# Three separate windows for the double integral, and a guide to immediate-mode GUIs

**Status:** approved 2027-01-02 (William Emerison Six <billsix@gmail.com>), to start
after the ten tasks approved that day

**Priority:** 5

**Difficulty:** 6

**Source:** asked for by William Emerison Six <billsix@gmail.com>, 2027-01-02.

## BLUF

Dear ImGui can open several windows of the operating system ("multi-viewports"), and the
Python binding this project pins exposes it. Build an experiment in which the double
integral program shows its three views as three separate windows and not as three parts
of one. Then, whether or not the experiment is kept, write a reference document in
github.com/billsix/runClaudeInContainer and github.com/billsix/runCrushInContainer on
immediate-mode against retained-mode GUIs. Done means the maintainer has tried the
experiment on a real display and decided, and the document exists in both repositories.

## Context (read first)

- The program: `examples/double_integral.py` calls `src/gacalc/gl/double_integral.py`
  `run(surfaces, regions=[...])`. With regions it has three panes,
  `[left, above, right]`, laid out by `three_pane_layout`; without, two.
- `src/gacalc/gl/cayley_gl.py` `run_panes` owns the frame loop: one GLFW window, each
  pane drawn into a rectangle of it by viewport and scissor, and the mouse and keys sent
  to the pane under the cursor.
- `src/gacalc/gl/_pipeline.py` `setup_window` makes the window, the OpenGL context and
  the ImGui context, and hands them to
  `imgui_bundle.python_backends.glfw_backend.GlfwRenderer`.
- `tasks/reference/gl-toolkit.md` has the headless run and the render probes
  (`tools/double_integral_render_probe.py` covers this program).

## What is known (2027-01-02)

Read from the installed `imgui-bundle` 1.93.101 (Dear ImGui 1.93.1). Nothing was run
with several windows yet.

- **The switch and the calls exist in Python:** `imgui.ConfigFlags_.viewports_enable`,
  `imgui.update_platform_windows()` and `imgui.render_platform_windows_default()`. The
  package's own demo `demos_python/demos_immapp/imgui_example_glfw_opengl3.obsolete.py`
  shows the loop, with the flag commented out.
- **The backend used here cannot do it.** The Python `GlfwRenderer` has no code for
  platform windows. Dear ImGui's own C++ backends can, and the binding exposes them:
  `imgui.backends.glfw_init_for_opengl(window_address, True)` and
  `imgui.backends.opengl3_init(...)`. The experiment needs those, or the second way
  below.
- **Wayland is the main risk.** Dear ImGui's GLFW backend turned multi-viewports off
  under Wayland on 2025-04-26 (its pull request 8587, from the
  [backend's changelog](https://flutter.googlesource.com/third_party/imgui/+/refs/heads/docking/backends/imgui_impl_glfw.cpp),
  a mirror). Whether the bundled version still does is not checked. This project's
  containers pick Wayland when the host has it, so the experiment may have to ask GLFW
  for X11, which runs there through XWayland.
- **Multi-viewports move ImGui windows, not the program's OpenGL scenes.** A scene drawn
  straight into the framebuffer stays in the main window. Each view would be drawn into
  a texture and shown in an ImGui window with `imgui.image`.

## Two ways to get three windows

|  | Multi-viewports | Three GLFW windows |
| -- | -- | -- |
| Who makes the windows | Dear ImGui, when an ImGui window leaves the main one | the program |
| The scenes | drawn into textures | drawn as now, one per window |
| ImGui | one context; windows drag in and out | one context per window, or ImGui in one window only |
| OpenGL objects | the backend handles its own | buffers and programs shared; each context needs its own vertex array objects |
| Under Wayland | may be off | GLFW supports it; the program cannot place its windows |

Try multi-viewports first, because that is the question asked. Three GLFW windows is the
fallback if Wayland or the backend rules it out.

## Milestones

1. **One ImGui window leaves the main window.** A small program in `tasks/adhoc/` with
   the C++ backends and the flag on. Check: under Xvfb it prints more than one platform
   window and exits 0; the same under a Wayland session, or a note that only the
   maintainer's display can say.
2. **The double integral runs on the C++ backends, looking as it does now.** Check:
   `tools/double_integral_render_probe.py` gives the same picture as before.
3. **Each view is an ImGui window showing a texture.** Check: the probe's numbers for
   each of the three, and the mouse reaching the view under it.
4. **Three separate windows, behind an option** (`--separate-windows`), with the
   one-window layout still the default. Check: three windows open under Xvfb, and a
   picture of each.
5. **The maintainer tries it on a real display** and decides: keep, keep as an option,
   or drop. What was learned goes in `tasks/reference/gl-toolkit.md` either way.
6. **The reference document**, below. It does not wait for the decision in 5.
7. The voice rewrite of this task and of every document it changed.

## The reference document

`tasks/reference/immediate-mode-and-retained-mode-guis.md` in
github.com/billsix/runClaudeInContainer, mirrored in
github.com/billsix/runCrushInContainer, each on its own branch and with a line in the
list of documents in its `CLAUDE.md`. No such document exists today. It comes from
research online as well as from the experiment, with its sources linked. It covers:

- **What differs:** who keeps the widgets and their state, when drawing happens, how an
  event reaches the program, and what identifies a widget from one frame to the next.
- **How to program each:** the frame loop, state kept in the program, IDs, layout that
  needs a size before it is known, long work, and redrawing only when something changed.
  The same small form written both ways is the worked example.
- **The libraries:** Dear ImGui, Nuklear and egui on the immediate side; wxWidgets, GTK,
  Qt and the browser's DOM on the retained side. Language, what each needs from the host
  program, several windows, accessibility, text input, the browser.
- **Benefits and costs of each,** and when to choose which. Accessibility, power use,
  native look and large tables are where they differ most; check each claim per library.
- **Several host windows,** from this experiment.

Documents to update with it, in both repositories:

- `tasks/reference/imgui-native-and-webassembly.md`: link to the new one, say which
  backend supports several windows, and that a browser page has one canvas.
- `tasks/reference/opengl-screenshots-with-readpixels.md`: its list of things not
  checked names multi-viewports; replace that with what the experiment shows.
- `tasks/reference/opengl-program-structure.md`: vertex array objects belong to one
  context, if the second way is used.
- `tasks/reference/rust-gui-tui-and-ecosystem.md`: link to the new one where it
  discusses immediate mode.

## Related

- `tasks/screenshot-option-in-the-graphers.md`: changes the same frame loop. Do it first
  if both are approved; the pictures in milestone 4 then come from it.
- `tasks/gl-pipeline-objects-in-cayley-gl.md`: changes the same files.
