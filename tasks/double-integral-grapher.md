# Double-integral grapher: discrete prisms, ImGui approximations, SymPy exact

**Status:** open — decisions recorded, implementation not started

**Priority:** 4

**Difficulty:** 6

**Started:** 2026-12-30

## BLUF

A new GL program shows a double integral over a rectangle in the `e_1, e_2` plane two
ways: discretely, as a grid of prisms whose volumes sum to the rectangle approximation,
and symbolically, with SymPy integrating in one direction then the other. A 2D view on
the left always shows the reduced one-dimensional integral. Done means a runnable first
pass on constant intervals only. The decisions are recorded below; no implementation has
started.

## Context

Read first: `tasks/reference/gl-toolkit.md` (import boundaries, GLFW setup,
`PYGLFW_LIBRARY`), `src/gacalc/gl/grapher3d.py` (the `Surface` pattern,
`build_wireframe`/`build_solid`, `surface_gradient`'s SymPy handling,
`run()`/menubar/`frame()`), `src/gacalc/gl/grapher2d.py` (ortho 2D plotting, menubar),
`src/gacalc/gl/cayley_gl.py` (frame steps, `setup_orbit_view`, `setup_ortho_2d_view`),
`src/gacalc/gl/_pipeline.py` (window, shaders, `make_vbo`/`make_vao`), and
`tools/grapher3d_render_probe.py` (headless Xvfb probe pattern).

- Both existing graphers assume one full viewport, one camera, and one depth/label pass.
  A left ortho 2D pane plus a right perspective 3D pane is the genuinely new part:
  per-pane `glViewport`, matrix-stack resets, per-pane depth clearing, label matrices,
  and orbit input routed only over the right pane.
- `build_solid` draws a surface, not constant-height boxes. Prisms need a new geometry
  builder, though `make_vbo`/`make_vao` and the shaders carry it.
- `grapher3d.Surface.fn` takes gacalc `Real`, so SymPy can differentiate it; `float()`
  casts break that. Follow the same pattern.
- ImGui text has no precedent in `src/gacalc/gl/`: `imgui_md` is initialized in
  `_pipeline.py` but unused. Decision: symbolic and numeric readouts use TeX billboards
  via `LabelRenderer`.
- No double-integral, Riemann-sum, or midpoint precedent exists in the repo. The math is
  new but elementary; the split-screen frame is the hard part.
- World mapping matches `grapher3d`: domain `x` to world `x`, domain `y` to world `z`,
  height `f` to world `y`.

## Goal

- A module under `src/gacalc/gl/` (name undecided) plus a thin runner in `examples/`
  (the `grapher2d.py`/`grapher3d.py` pattern), importing no GL code from `import gacalc`
  itself.
- Pure numeric and SymPy core, doctest-tested headlessly: partition, rectangle sum,
  inner-then-outer SymPy integration with caching.
- Right pane: surface plus prisms for a `nx` by `ny` partition.
- Left pane, always split: the reduced integral (`g(x) = integral of f(x, y) dy` when
  the inner pass is in `y`, `g(y)` when it is in `x`) with its own rectangles.
- ImGui controls for `nx`/`ny`, limits, and function choice, and a readout contrasting
  the discrete approximation with the SymPy exact value.

## First-pass scope (decisions recorded)

Rectangle `[a, b] x [c, d]` with constant intervals for each variable; functions
authored in source as gacalc-`Real` callables, not typed in at runtime. Always split:
left 2D reduced view, right 3D surface and prisms. The inner variable is configurable in
the GUI (`dy` then `dx`, or `dx` then `dy`). Sampling is configurable in the GUI as a
fraction along each cell; the default is the left/beginning endpoint in both directions,
the calc 1 left Riemann sum analogue (sample at `(x_i, y_j)`, the smaller edge of each
cell), with `1/2` giving the midpoint. Readouts use TeX billboards. Negative `f` draws
prisms downward from the ground. No variable limits, Jacobian, or region clipping in the
first pass.

## Plan

1. Pure core first: partition, rectangle sum, SymPy inner/outer with caching, doctests.
   No GL context needed.
2. Prism geometry builder (doctest-tested, NumPy only) on top of `make_vbo`/`make_vao`.
3. Split-viewport `run()` reusing `cayley_gl` frame steps and the graphers'
   menubar/`frame()` pattern; per-pane viewport, depth, and input routing.
4. Example runner plus a render-probe analogue of `tools/grapher3d_render_probe.py`.
5. Update `tasks/reference/gl-toolkit.md` and `CHANGELOG.md` `[Unreleased]`; run the
   format gate.

## Notes

- SymPy `integrate` can be slow or return unevaluated forms: cache per
  function/region/order and show the unevaluated expression as fallback.
- Host has no display or `imgui_bundle`; verify inside `make shell` or with the Xvfb
  probe.
- Depth and label artifacts across two viewports are the expected first bugs; fix
  per-pane clearing before blaming geometry.

## Decisions (2026-12-30)

1. Inner variable first: configurable in the GUI (`dy` then `dx`, or `dx` then `dy`).
2. Left pane: always split, not staged.
3. Sampling: configurable in the GUI as a fraction along each cell. Default is the
   left/beginning endpoint in both directions (calc 1 style, sample at `(x_i, y_j)`);
   `1/2` is the midpoint.
4. Symbolic readout: TeX billboards via `LabelRenderer`.
5. Negative `f`: draw prisms downward from the ground.
