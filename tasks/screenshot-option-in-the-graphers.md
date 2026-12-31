# A screenshot option in the graphers

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 3

**Created:** 2026-12-31, by the agent, as the follow-on that
github.com/billsix/runClaudeInContainer's archived task
`tasks/archive/2026/12/31/opengl-screenshots-with-readpixels.md` proposes.

## BLUF

Give `gacalc.gl`'s windows the screenshot option the sandboxes' reference document
describes: F12 and Shift+F12 for a person, and `SCREENSHOT_PATH`, `SCREENSHOT_FRAME` and
`SCREENSHOT_IMGUI` for an agent or a test, after which the program writes one picture
and exits 0. Done means every runner in `examples/` has it through the shared frame
code, and the probes in `tools/` no longer replace the end-of-frame function.

## Context

- The method and a working example: github.com/billsix/runClaudeInContainer
  `tasks/reference/opengl-screenshots-with-readpixels.md` and
  `tasks/reference/opengl-screenshots/screenshot.py` beside it (a session reads them at
  `~/.claude/reference/`).
- Where a frame ends here: `src/gacalc/gl/cayley_gl.py`, the function that calls
  `imgui.render()` and `impl.render(imgui.get_draw_data())` and then swaps. The read for
  the scene alone goes before those two calls and the read with the Dear ImGui windows
  after them.
- What patches that function today: `tools/render_probe_common.py` and the probes that
  import it (`grapher3d_render_probe.py`, `integral_approximation_render_probe.py`,
  `double_integral_render_probe.py`).
- The probes also set state that a click would set (`select=2,1`, `labels`). That part
  stays in the probes, or becomes further variables; decide which when starting.
- `tasks/reference/gl-toolkit.md` records what the probes found and the headless run.

## Plan

1. `gacalc.gl` gets the read and the request (its own copy of `screenshot.py`'s
   functions; Pillow is already in the `gl` extra), with doctests.
2. The shared end-of-frame code honors the request and the two keys. Check with the two
   pictures of one frame: they differ only where Dear ImGui drew.
3. The probes use the option for their pictures and keep only their state setting and
   their `diff`.
4. `tasks/reference/gl-toolkit.md`, `CHANGELOG.md` (`[Unreleased]`, Added), and a line
   in `CLAUDE.md`'s `gacalc.gl` entry.

## Open questions

1. Should `imgui.ini` be turned off for every run of a grapher, or only when a
   screenshot is asked for? Recommended: only then; a person may want their window
   layout kept.
