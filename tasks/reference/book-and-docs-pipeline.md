# The gacalc Sphinx book — build pipeline & decisions

**What this is:** how gacalc's Sphinx book ("Geometry 2") is built, and the
decisions/gotchas behind it. Stood up 2026-08-02 as an empty-but- building skeleton
(work record: `tasks/archive/2026/08/02/sphinx-book-pipeline.md`). Modeled on
`github.com/billsix/modelviewprojection`'s book, minus the parts gacalc doesn't need.

## What exists

- **`book/docs/`** — the Sphinx source: `conf.py`, `index.rst`, `api.rst`,
  `_static/custom.css`, and the stock quickstart `Makefile`. The **outline skeleton is
  scaffolded** (2026-08-03): one `.rst` prose page per section + `api.rst` (autodoc over
  `gacalc.base`/`gn`/`functions`/`transforms`/`measure`/`vectorcalc`/`frame`/
  `naturalbasis`/`nbdisplay`, not the generated `g1`–`g5`), and **percent-format
  notebooks** under `notebooks/*.py` (listed by kind in `notebooks/README.md`).
  Structure and the prose-vs-notebook split live in `book-outline.md`.
- Builds to **HTML and PDF** (no EPUB).
- **Licensing:** the book *prose* is **GFDL-1.3** (GNU Free Documentation License,
  Version 1.3 — matching mvp's book), declared in a header on each ported `.rst`
  (`rotate.rst`, `proof-rotate.rst`, `geometric-product.rst`, …). This is distinct from
  gacalc's **LGPL-2.1-only** *code*. Source:
  `tasks/archive/2026/08/03/port-rotation-explanation-from-mvp.md`.

## How it builds

- **`make docs`** (Makefile) → runs the container → **`entrypoint/docs.sh`**, which:
  generates the gitignored `g*.py` and editable-installs gacalc (so autodoc can
  `import gacalc`); **converts every percent notebook `notebooks/*.py` →
  `book/docs/notebooks/<name>.ipynb` via jupytext** (so myst_nb executes them); then
  `make html` + `make latexpdf` in `book/docs/`, then copies the result to the
  bind-mounted **`output/gacalc/`** (+ `.nojekyll`).
- **Notebooks:** the percent-format `.py` in `notebooks/` are the tracked source, the
  one directory for the book's companions and the explorations; `book/docs/notebooks/`
  holds only their `.ipynb`, build artifacts (gitignored, regenerated each build). A
  companion is a sub-page of its prose page (`.. toctree:: notebooks/<name>`), and the
  explorations are listed by `index.rst`'s Part IV toctree; a notebook the book leaves
  out goes in `conf.py`'s `exclude_patterns`. Each notebook's license header is a code
  cell tagged `remove-cell`, which myst-nb leaves off the page; label a heading with
  MyST `(label)=` to `:ref:` a subsection from elsewhere (auto heading-anchors are off
  by design). They are hand-written Python under the full coding standard — **every
  binding typed** (`CLAUDE.md` › "Coding standard (Python)", 2026-10-09); `make format`
  type-checks them (`ty check notebooks`) and `tools/check_annotations.py` audits them.
- **Checking a notebook without a build:** `tools/run_notebook_cells.py <notebook>.py`,
  run from the notebook's directory with `src` on `PYTHONPATH`, executes it cell by cell
  and prints each code cell's last value, so the check cells can be read directly. A
  report, not a gate.
- **Markdown outputs render as MyST.** `conf.py` sets
  `nb_render_markdown_format = "myst"`, so a cell's `IPython.display.Markdown(...)`
  output gets tables and `$…$` math; myst-nb's default, CommonMark, prints a table as
  raw `| … |` text. `gacalc.nbdisplay.show_mult`'s product table depends on it. Its
  `Math(...)` outputs must carry no `$` delimiters of their own: Sphinx puts them in a
  LaTeX `equation`, and a nested `$$` stops lualatex ("Missing } inserted").
- **Code listings carry line numbers.** `conf.py` sets `nb_number_source_lines = True`,
  so every notebook code cell is numbered in HTML and PDF (matching *Model View
  Projection*). **Quoting library source** (none in the book yet) uses `literalinclude`
  with `:linenos:` **and** `:lineno-match:` so the printed numbers equal the real `src/`
  line numbers, e.g. `.. literalinclude:: ../../src/gacalc/transforms.py` with
  `:pyobject: translate` / `:linenos:` / `:lineno-match:`. In the PDF a long numbered
  line wraps under the number gutter; shorten the cell rather than fighting `fancyvrb`.
- **`BUILD_DOCS`** gates the toolchain: Dockerfile `ARG BUILD_DOCS=0` (bare build stays
  lean), Makefile `BUILD_DOCS ?= 1` (so `make image` builds it in). The gated Dockerfile
  block installs the Sphinx + LaTeX packages (list below).
- **`make clean`** removes `output/*` and `book/docs/_build`.

## ePiX figures: Python sources, rendered at build (2026-10-07)

The book's drawn figures are authored with the **`epix` Python package** (source baked
at `/opt/epix-src`) (the maintainer's ePiX mirror, github.com/billsix/epix-mirror, baked
into the image at the commit pinned by the Dockerfile's `EPIX_COMMIT` ARG —
`USE_EPIX=1`, the default), in the style of epix-mirror's own `notebooks/`: a jupytext
percent-format `.py` under **`book/figures/epix/`** that builds the scene inside
`with epix.figure(...) as fig:` and leaves `fig` at module level.

- **Rendering:** `docs.sh` runs `tools/render_epix_figures.py`, which executes each
  figure file in a fresh interpreter (one process per figure, as epix-mirror's harness
  does, so one failing figure cannot affect the next) and writes
  `book/docs/_static/epix/<name>.pdf` (`elaps --pdf` over the figure's eepic text, for
  the LuaLaTeX build) and `<name>.png` (the `Figure`'s lazily rasterized PNG, for HTML).
  Both are gitignored build artifacts. `<name>` is the file stem with `_` → `-`.
- **Ghostscript's files stay under `/tmp`, and a missing PDF is an error.** Ubuntu 26.04
  has an AppArmor rule for `/usr/bin/gs` that allows files under `/home`, `/mnt`,
  `/media` and `/tmp` only. The host's kernel applies it inside a container too,
  GitHub's runners included. So `elaps` writes each PDF in a temporary directory and
  `render_epix_figures.py` moves it to `_static/epix/`. `elaps` exits with 0 even when
  it wrote nothing, so the script checks that the file is there; without that, Sphinx
  quietly puts the PNG in the PDF book.
- **Live-rendered notebooks (the second path):** a book notebook can also draw its own
  figures in its cells, inline, with no prebuilt image. Each cell builds a scene in
  `epix.figure()` and ends with the figure, which Jupyter displays through `_repr_png_`;
  the PDF build takes the same PNG cell output. This works because `epix.figure()`
  resets libepix's global drawing state (pen, styles, palette, output format, camera)
  before each picture. That reset is upstream, github.com/billsix/epix-mirror
  `tasks/archive/2026/11/04/reset-global-state-between-figures.md`, and needs
  `EPIX_COMMIT` at `275adef…` or later (pinned 2026-11-04). Before it, a second figure
  in the same process inherited the first one's state. The Part III notebooks'
  `src/gacalc/epixscene/bootstrap_live.py` `scene_around` also calls `epix.fit_bounds`
  (the box and size that fit a set of points), which needs `EPIX_COMMIT` at `8cb788a…`
  or later (pinned 2026-11-16; epix-mirror
  `tasks/archive/2026/11/16/figure-fit-to-points.md`). Arrowheads end exactly on their
  points (the stroked tip was overshooting by about 2.7 pen widths) from `EPIX_COMMIT`
  `8fe7ff3…` on (pinned 2026-11-17; epix-mirror
  `tasks/archive/2026/11/17/arrowheads-end-on-their-points.md`). **Live figures are
  opaque, like the prebuilt ones.** `scene_2d` / `scene_3d`
  (`gacalc.epixscene.frame_scene`) and `scene_around`
  (`gacalc.epixscene.bootstrap_live`) pass `background=BACKGROUND`
  (`scene2d.BACKGROUND`, `#f2f2f2`, the same color as the render tool's
  `DEFAULT_BACKGROUND`) to `epix.figure`, which flattens the PNG onto it with
  ImageMagick. A transparent figure reads badly on a dark-mode page. This needs
  `EPIX_COMMIT` `797b944…` or later (pinned 2026-11-18; epix-mirror
  `tasks/archive/2026/11/18/figure-background.md`). The live notebooks import their
  helpers from the installed `gacalc.epixscene` package (below), so they run from any
  working directory. Pick per page: the prebuilt path for a figure referenced from
  `.rst` prose, the live path for figures that sit beside the computation that produced
  them.
- **The pin is `fd02850`** (epix-mirror `master`, 2026-11-30; moved 2026-12-01 from
  `5f7a8c2`): 20 libepix bug fixes, `unique_ptr` ownership and a sanitizer gate,
  `RenderError` (a failed render now says why) and new bindings. The book's 50 prebuilt
  figures rendered pixel-identical across the bump
  (`tasks/archive/2026/12/01/bump-epix-mirror-to-newest.md`).
  Programming3DComputerGraphics pins the same commit.
- **Referencing:** `.. figure:: _static/epix/<name>.*` — the wildcard lets Sphinx pick
  the PDF for the `latex` builder and the PNG for `html`.
- **Dark mode:** ghostscript's `pngalpha` PNGs are transparent, which read badly on the
  HTML theme's dark default (only the disc stayed light). A figure file may define a
  module-level `BACKGROUND = "#rrggbb"`; the renderer then flattens its PNG onto that
  color with ImageMagick. The rotation figures use the disc's own fill (`#f2f2f2`,
  `epix.white(0.95)`), so the PNG is a uniform light panel. PDFs are untouched (the page
  is white).
- **Keyword arguments everywhere (maintainer's rule, 2026-10-07):** every call in a
  figure file names its arguments —
  `epix.label(at=head, offset=Point(x=7, y=0), text="$x$", align=epix.LabelPos.r)`,
  `polar(radius=1, angle=BETA)`, `epix.white(intensity=0.95)` — including the
  single-value calls that epix-mirror's own notebooks leave positional (there,
  `black(0.2)` and the `label(at, …)` anchor stay bare; here they don't). The binding's
  names are its `nb::arg`s (`color`/`width`, `intensity`, `t` for `label_angle`, `size`
  for `font_size`, `at`/`offset`/`text`/`align`, `tail`/`head`/`scale`,
  `center`/`radius`/`normal`, `data`/`closed`/`filled`). Positional-only builtins
  (`math.*`) are the one exemption. `tools/check_epix_keywords.py` reports violations
  (exit 1) and `--fix` inserts the names from its per-function table (it also checks the
  book notebooks that mention `epix`, reporting only the calls its table knows) — extend
  the table when a new epix call is used, never guess a name. It runs in
  `entrypoint/format.sh` (wired 2026-10-07 on the maintainer's go-ahead).
- **Prose width in the notebooks and figure scripts.** They are exempt from E501
  (`pyproject.toml`), because a `\vec{\mathbf{a}}` math span or a heading cannot be
  broken. `tools/check_notebook_prose_width.py` checks their Markdown paragraphs
  instead: it reports a paragraph with a line over 88 columns that rewrapping would
  change, and `--fix` rewraps it whole, never inside a `$...$` or backticked span. It
  runs in `entrypoint/format.sh` (William Emerison Six <billsix@gmail.com>, 2026-11-17).
- **Types everywhere, as in the rest of the repo:** module-level points are
  `name: Point = polar(...)`; the `with … as fig` target is declared on the line above
  as `fig: PendingFigure` — `gacalc.epixscene.scene2d`'s alias for
  `epix.figure._Pending`, the proxy `epix.figure()` yields that becomes the `Figure`
  after the block (epix keeps the class private, hence the alias).
- **Shared helpers.** The generic ones, which the live notebooks use, are the
  `gacalc.epixscene` package (`src/gacalc/epixscene/`: `scene2d`, `scene3d`,
  `frame_scene`, `bootstrap_live`, `line_scene`, `paper_scene`, `venn_scene`), imported
  as `from gacalc.epixscene.scene2d import …`. ePiX is not on PyPI, so the package
  imports only where ePiX is installed: `import gacalc` never loads it
  (`tests/test_epixscene_import_boundary.py`), and the root `conftest.py` skips its
  doctest collection when `epix` is missing (an image built with `USE_EPIX=0`). The type
  checkers see ePiX's types either way: a `USE_EPIX=1` image installs it in compat
  editable mode, and a `USE_EPIX=0` image installs only its stubs
  (`entrypoint/install-epix-stubs.sh`). Each module keeps its CC0 dedication. The
  helpers that hold one prebuilt figure set's constants (`_rotation_scene`,
  `_addition_scene`, `_projection_scene`, `_graphpaper_scene`, `_bootstrap_scene`,
  `_rotate_ab_scene`, `_geometry_scene`) stay beside their figures in
  `book/figures/epix/`, `_`-prefixed so the renderer skips them. The renderer runs each
  figure from that directory, so they import as siblings.
  - `src/gacalc/epixscene/scene2d.py` is the **generic** 2D stage and primitives every
    figure builds from: colours, `polar`, `unit_circle_scene` (the disc-and-axes stage,
    with a `disc: bool = True` toggle so a figure that doesn't need the circle still
    gets axes, a `basis: bool = True` toggle, and a `ruled: bool = True` toggle for the
    coordinate grid; the axes are light, unlabelled lines and `basis_vectors()` draws
    the labelled unit `e₁`, `e₂` after the figure's body, never `x`/`y`: only
    `line_scene.graph_paper_scene`, the high-school graph of `y = m * x + b` in
    `one-dimension`, labels its axes `x` and `y`;
    `tasks/archive/2026/11/20/plots-label-basis-vectors-not-xy.md`), `vector`,
    `dashed_vector` (a translated copy, drawn via `epix.dashed()` then reset with
    `epix.line_style(style="-")`), `parallelogram`, `grid` (a light unit graph-paper
    grid across the box, every line shifted by an `offset` — `offset=b` draws the paper
    slid by `b`; `faint` dashes it for the pre-slide copy; the line on an axis is
    skipped so the scene's black axes show through), `wedge`, `right_angle_marker`,
    `leg`. The `grid` helper drives the vector-addition `trans1`/`trans2` figures (the
    `translate` / "whole graph paper slides" section).
  - `_rotation_scene.py` adds the rotation-sequence constants (β, θ, r = 1.7) and
    re-exports the `scene2d` helpers, so the `rotate1`–`rotate9` figures import
    everything from one place. `r` is 1.7 (not unit) so the similar-triangle step
    `rotate9` separates the unit and scaled triangles' labels; `rotate_goal.py` keeps
    its own `A_LENGTH` in sync with it.
  - `_addition_scene.py` holds the fixed vectors a, b (and a+b, −b, a−b, the two framing
    boxes) the vector-addition/subtraction figures (`add1`–`add3`, `sub1`–`sub2`) share.
  - `_geometry_scene.py` holds the points of the geometry-from-vectors figures
    (`geom_segment`, `geom_line`, `geom_triangle`, `geom_parallelogram`) and of
    `product-from-projection`'s `geom_angle`, plus `on_segment(start, finish, t)`. A
    figure file `geom_segment.py` renders to `_static/epix/geom-segment.*` (the render
    tool turns `_` into `-`).
  - `_projection_scene.py` holds a (1.25 at 66°), b (1 at 20°), the projection point,
    and the rotated-to-natural-basis vectors the projection figures (`proj1`–`proj3`,
    the result; `nb1`–`nb5`, the rotate-to-natural-basis derivation) share.
    `scene2d.right_angle_at(corner, angle)` draws a right-angle square at an arbitrary
    corner (the origin-only `right_angle_marker` kept for the rotation figures' oracle).
  - `gacalc.epixscene.scene3d` is the **3D** stage for `proj3d_*` (projection onto the
    coordinate planes): one `CAMERA` (`Point(x=9, y=-6, z=5)`), one vector `A`,
    `frame_scene` (figure + `epix.camera.at`), and helpers `axes3` (3 arrow axes + x/y/z
    labels), `plane3(plane, faint=)` (a light-filled `e_12`/`e_23`/ `e_31` patch via
    `epix.Path` of four 3D points), `vector3`, `project_onto(plane)`, and
    `right_angle_3d(corner, toward_a, toward_b)`. 3D `epix.line`/`epix.arrow`/`epix.dot`
    project through the camera; `Point` supports `+`, scalar `*` and `.norm()`;
    `fig.png`/`fig.eepic` only materialize **after** the `with` block. Plane patch is
    drawn first (behind), then `axes3()`, then the vectors.
  - `_graphpaper_scene.py` is the stage for the `graphpaper1`–`graphpaper5` sequence
    (the "rotation is turning the graph paper" page, `rotation-graph-paper.rst`):
    `ANGLE = radians(30)`, `COORDS = [0, 1, 2, 3]` (the grid `{0,1,2,3}²`),
    `FAINT = black(intensity=0.35)` for the unrotated paper under the rotated one, and
    `rotate(point, angle)`, `grid_points(angle)`,
    `draw_grid(angle, color, width, dots)`,
    `parabola_points(angle, x_min, x_max, steps)` (places `y = x²` in the rotated
    frame). Re-exports the `scene2d` helpers. Per the keyword rule above its own helper
    calls are all keyword, and it builds point lists with comprehensions, not
    `list.append` — an unknown callee with a positional arg (`.append` included) trips
    `check_epix_keywords`.
  - `_bootstrap_scene.py` holds the fixed points of the Part III (2D bootstrap) figures
    `boot_*`, one group per step (`ROTATE_*`, `FROM_PROJ_*`, `PRODUCT_*`, `INVERSE_*`,
    `ONESIDED_*`, `SANDWICH_*`), plus `foot_on_line` (the projection of a point onto a
    line through the origin) and two coloured primitives whose label takes the element's
    colour: `colored_vector` (an arrow) and `colored_segment` (a line labelled at its
    midpoint). Draw the black vectors before the coloured segments that lie along them,
    or the black hides the colour. `FROM_PROJ_*` draws Step 3's one triangle twice (on
    `a`, then on `v` outside the angle from `a` to `b`). Step 2 uses Part I's
    `nb2`–`nb5`.
  - `gacalc.epixscene.frame_scene` is the stage for the live-rendered frame / QR
    notebooks: `scene_2d` / `scene_3d` (light, **unlabelled** axes, because there `x`
    and `y` name vectors; `scene_2d` rules the coordinate grid unless `ruled=False` and
    draws the unit circle with `unit_circle=True`; one fixed `CAMERA = (5, -10, 7)`,
    chosen so the x and y axes project about 60° apart and the plane of `v_1, v_2` reads
    as a plane), `point(coordinates=list(v))` (a gacalc vector's coefficients to an ePiX
    `Point`; the module takes coordinates, never gacalc objects), `arrow` /
    `dashed_arrow` / `note` (labels in their element's colour), `patch`, `box_edges` (a
    parallelepiped's 12 edges) and `right_angle` (2D or 3D). `turn_mark(start, angle)`
    marks a turn by a signed angle, and `equal_turns(pairs, text)` draws one such mark
    per pair of directions under one label: a figure of a rotation marks the angle
    between its two given directions and the angle from the input to its image, so the
    reader sees they are equal. `epix.label_mask(color=…)` sets one mask colour for the
    whole figure, read when the figure is written: a figure that masks one label
    (`epix.masklabel`) puts that box behind every masked label, and resetting it at the
    end of a helper makes them all white. Colours by role: frame `v_i` blue, orthogonal
    `w_i` green, unit `u_i` purple, target `y` and remainders red. It re-exports
    `LabelPos`, so the notebooks never `import epix` themselves.
  - Three live helpers serve single notebooks (added 2026-11-19,
    `tasks/archive/2026/11/19/fill-placeholder-book-notebooks.md`).
    `gacalc.epixscene.venn_scene` `g2_subsets_scene()` draws the 𝒢₂ subsets diagram
    (also prebuilt as `g2subsets.py`, for `defining-g2`). `gacalc.epixscene.line_scene`
    draws `one-dimension`'s graph paper (`graph_paper_scene`, `graph_line`) its rows of
    paired number lines (`number_lines_scene`, `number_line`, `tip`), and its relative
    number lines, one per step of a composition (`relative_lines_scene`,
    `relative_number_line`, `count_across`), and `vectors-as-number-lines`' number line
    along any vector (`slanted_number_line`). `gacalc.epixscene.paper_scene` draws graph
    paper carried by a function (`paper_scene`, `carried_paper`) for
    `relative-graph-paper`. The function comes in as a `Mapping` Protocol whose
    parameters are named, so that each call passes keywords; a plain `Callable` forces
    positional calls, which `check_epix_keywords` fails as an "unknown callee".
  - **Gotcha: `black(intensity=…)` is darkness.** As a pen, `epix.black(intensity=0.2)`
    is a light gray and `0.9` nearly black (checked by rendering, 2026-11-19).
  - **Gotcha: `epix.dot` takes the current label colour**, not the pen's, so set
    `epix.label_color` before a dot. Checked by rendering, 2026-12-26: with a red pen
    and a blue label color, the dot's eepic line is
    `\put(…){\color{rgb_0000ff}$…\circle{…}$}`. For the same reason **a helper that sets
    the label color sets it back to black before it returns**, so that the next dot or
    label does not take a color left over from an earlier call
    (`tests/test_epixscene_degenerate_values.py`).
  - **A helper on degenerate plot values** (a reader may change them): a mark with
    nothing to show is skipped (`right_angle` with a direction of no length,
    `angle_mark` with two directions on one line), and a figure that cannot be drawn
    raises `ValueError` ending "change the plot values" (`product_triangle_corners`,
    `slanted_number_line`). The threshold is `scene2d.NO_LENGTH`.
  - **Gotcha: a tint of black fills dark.** `epix.black(intensity=…)` gives a gray
    *pen*, but as a `fill` it came out near-black in the eepic output; fill with an
    explicit `epix.rgb(…)` gray (`frame_scene.GRAY_FILL`).
  - `epix.label_angle` takes **radians**.
- **A label's color matches the line/vector it labels** (the maintainer's standard,
  2026-10-09), so a reader instantly sees which label goes with which element. `leg()`
  and `vector()` already do this (`leg` sets `label_color` to the leg's color;
  `vector`'s black line takes a black label); for an explicit `epix.label(...)` on a
  colored element, call `epix.label_color(color=<that colour>)` first and reset with
  `epix.label_color(color=epix.black())` after. When two similar shapes overlap — e.g.
  the unit and scaled triangles in `rotate9` — give corresponding parts the **same hue
  at different shades** (dark for the big/real one, light for the small/reference one)
  and draw the small one on top, so the correspondence *and* the distinction both read;
  collinear legs (the two `cos` legs) get their labels placed explicitly at
  well-separated radii.
- **Why Python, not `.xp`:** the maintainer's choice (2026-10-07) — one language across
  the book's notebooks and figures, and the figure source is itself a runnable notebook.
- **ePiX draws every figure** (William Emerison Six <billsix@gmail.com>, 2026-12-01). It
  replaced the decision of 2026-10-06 that matplotlib stay beside ePiX for the
  interactive notebooks: the five explorations that still used it were ported
  (`tasks/archive/2026/12/01/port-explorations-to-epix.md`), and the matplotlib helpers
  (`gacalc.nbplotutils`) are removed. The first ported figure (2026-10-06) was
  `rotate-goal` (`rotate.rst`, `proof-rotate.rst`), replacing a hand-drawn CC0 SVG.
- **A `scene_2d` box larger than about 3 units each side does not render:** `scene_2d`
  draws at `UNIT_SCALE_IN` (1.2 in per unit), and Ghostscript fails
  (`figure not rendered: elaps`) on a page that large. A bigger picture uses
  `bootstrap_live.scene_around`, which fits its points into a fixed width (found porting
  the explorations, 2026-12-01).
- **Gotcha:** an image built with `USE_EPIX=0` has no `elaps`; the renderer exits 2 with
  a message naming the flag, and `make docs` stops there — the book needs the full image
  anyway (`BUILD_DOCS=1`).

## ePiX in the image

With `USE_EPIX=1` (the default) the image holds the maintainer's mirror
github.com/billsix/epix-mirror, built from source at the commit pinned by the
Dockerfile's `EPIX_COMMIT` ARG (bump that one ARG to move it) and installed in
`/usr/local` — `epix` (`.xp` → eepic), `elaps` (→ eps/pdf), `flix` (animations), `laps`,
plus `libepix.a` + headers; the source stays at `/opt/epix-src` (its `samples/README`
and `notebooks/` are the figure-writing reference; it is fetched to `/epix` only while
epix-mirror's `build_py.sh` builds the extension, then moved — a bare `epix` directory
in `/` would shadow the package as a namespace package when the cwd is `/`). Scripts:
`entrypoint/06-install-epix.sh` (packages: git, meson/g++ — g++ is a *runtime* need, the
drivers compile each figure — ghostscript, ImageMagick, the TeX set) and
`entrypoint/install-epix.sh` (shallow git fetch of the pin, `meson install`). ePiX draws
**every figure**, the book's and the notebooks' (the explorations moved off matplotlib
on 2026-12-01, replacing the 2026-10-06 decision that the two coexist): the book's
LaTeX-native figure source is written in **Python** with the `epix` package (installed
editable in `/venv`, nanobind extension built at image build): `book/figures/epix/*.py`,
rendered by `make docs` via `tools/render_epix_figures.py` to
`_static/epix/<name>.{pdf,png}` and referenced as `_static/epix/<name>.*`. **Every
argument in a figure file is passed by keyword** — `polar(radius=1, angle=BETA)`,
`epix.pen(color=..., width=...)`, `epix.black(intensity=0.45)` — so a figure reads as a
scene description; the only exceptions are positional-only builtins (`math.cos(x)`).
Checked and fixed by `python tools/check_epix_keywords.py [--fix]` (which also checks
the known epix calls in the book notebooks that mention `epix`), a `make format` gate
step (the maintainer's rule, 2026-10-07). The prose width of the notebooks (the book's
and `notebooks/`) and figure scripts is checked by
`python tools/check_notebook_prose_width.py [--fix]`, also a `make format` step, since
E501 skips them. Every binding in a figure file is typed, as everywhere else
(`fig: PendingFigure` declared above the `with`; `PendingFigure` is
`gacalc.epixscene.scene2d`'s alias for what `epix.figure()` yields). **A label's color
matches the line/vector it labels** (the maintainer's rule, 2026-10-09) so a reader sees
at a glance which label is which; `leg()`/`vector()` do it automatically, an explicit
`epix.label()` on a colored element sets `epix.label_color(color=…)` first. A book
notebook may also draw ePiX figures **live** in its cells (`notebooks/frame-qr-*.py`,
via `src/gacalc/epixscene/frame_scene.py`), which relies on `epix.figure()` resetting
ePiX's global state per figure (`EPIX_COMMIT` `275adef…` or later). **Every ePiX figure,
prebuilt or live, has the opaque `#f2f2f2` background** (`scene2d.BACKGROUND`): the
render tool flattens the prebuilt PNGs onto it, and the live scene helpers pass it as
`epix.figure(background=…)` (`EPIX_COMMIT` `797b944…` or later). Details:
`tasks/reference/book-and-docs-pipeline.md` ("ePiX figures").

## Figure conventions

Rules for every figure, prebuilt or drawn live in a notebook.

- **Draw both graph papers where the second says something** (William Emerison Six
  <billsix@gmail.com>, 2026-12-10): the standard `e_1`/`e_2` sheet every scene rules,
  and, in brown, the relative sheet of the figure's vector (`relative_along=` on the
  scene; `scene2d.relative_grid`). Which vector, and where it is left out:
  `tasks/reference/figure-graph-paper.md`.

- **Mark every right angle** (William Emerison Six <billsix@gmail.com>, 2026-11-29).
  Where two drawn segments meet at 90 degrees and the reader is meant to know it (a
  rejection against its projection, a normal against its plane, a cross product against
  its factors, the vectors of an orthogonal frame), draw the right-angle square:
  `gacalc.epixscene.frame_scene.right_angle(corner=, toward_a=, toward_b=)`, which works
  in the plane and in space. A figure that leaves one out says why in a comment. The
  basis vectors carry their own square at the origin (`scene2d.basis_vectors`,
  `scene3d.basis_vectors3`); a figure that draws its own basis vectors marks them
  itself. Graph-paper grid lines are not marked cell by cell. The sweep that applied
  this: `tasks/archive/2026/11/29/figures-mark-every-right-angle.md`.

- **Show the angle of a dot product, and the turn of a wedge** (William Emerison Six
  <billsix@gmail.com>, 2026-11-29). A figure that illustrates the dot product of two
  vectors draws the angle between them:
  `frame_scene.angle_mark(first=, second=, text=r"$\theta$")`, a purple sector, in the
  plane or in space. A figure that illustrates their wedge, or their geometric product,
  passes `turn=True`: the arc then ends in an arrowhead at the second vector, the sense
  of the turn from the first factor to the second, which is the sign of the wedge. Drop
  the label, with a comment, where another label already sits there. The sweep that
  applied this:
  `tasks/archive/2026/11/29/figures-show-angle-on-dot-and-turn-direction-on-wedge.md`.

- **Arc radius `min(1, 0.8 *` the shorter side`)`; an arrowhead only where order
  matters** (William Emerison Six <billsix@gmail.com>, 2026-12-09). An angle's arc sits
  1 unit from its corner, or `0.8 *` the shorter of its two sides when that is closer,
  so it crosses both (`scene2d.arc_radius`, the default of `frame_scene.angle_mark` and
  of `scene2d.wedge(shorter_side=)`). The arc ends in an arrowhead (`turn=True`) only
  where the order of the two sides matters (a rotation, a wedge, a turn from one vector
  to another), never on a symmetric angle such as the dot product's θ. The sweep that
  applied this: `tasks/archive/2026/12/09/angle-arcs-radius-one-and-direction-arrow.md`.

- **Show the coordinate plane in a space figure** (William Emerison Six
  <billsix@gmail.com>, 2026-11-29). A 3D figure whose own drawing does not already rule
  a plane calls `frame_scene.coordinate_grid()` first: the graph paper of the `e_1`,
  `e_2` plane, lines only, so it hides nothing. A figure that rules its own tilted plane
  (`plane_grid`) gets no floor grid: two grids at once are hard to read. The prebuilt
  coordinate-plane patches (`scene3d.plane3`) are ruled the same way. The sweep that
  applied this:
  `tasks/archive/2026/11/29/figures-show-the-coordinate-plane-grid-in-space.md`.

- **Rule the plane, and draw the unit circle where length is compared with 1** (William
  Emerison Six <billsix@gmail.com>, 2026-11-29). Every plane figure is ruled with the
  whole-step coordinate grid: the scenes draw it themselves
  (`bootstrap_live.scene_around`, `frame_scene.scene_2d`, `scene2d.unit_circle_scene`).
  A figure whose subject is a grid or number line of its own passes `ruled=False`. A
  live figure that compares a length with 1 (an inverse, a reciprocal vector, a
  magnitude), draws unit vectors, or turns or reflects a vector passes
  `unit_circle=True`; a projection, area or sum figure does not, since the circle would
  be a curve with no meaning there. The sweep that applied this, with the
  figure-by-figure lists:
  `tasks/archive/2026/11/30/figures-coordinate-grid-and-unit-circle-in-the-plane.md`.

- **The product triangle is one picture on three pages** (William Emerison Six
  <billsix@gmail.com>, 2026-11-30). `frame_scene.product_triangle(first=, second=)`
  draws the right triangle whose legs are the dot product and the magnitude of the wedge
  and whose hypotenuse is `|a| |b|`. The reference pages for the geometric product, the
  dot product and the wedge product each draw it at the same plot values (`a = (2, 1)`,
  `b = (0.5, 1.5)`); the dot page passes `wedge_leg=False` and the wedge page
  `dot_leg=False`, which grays the other leg. A plane figure added to one of the three
  pages gets its counterpart on the other two.

## Executable notebooks: the Sphinx-in-venv requirement (hard-won, 2026-08-03)

The book's notebooks `import gacalc`, and myst_nb runs them in a Jupyter kernel. For
that kernel to import gacalc, **three things must line up** — each was a real failure
while standing this up. (`book/docs/conf.py` sets `nb_execution_raise_on_error = True`,
so a notebook cell that raises now fails `make docs`; before that gate, decided in
`tasks/archive/2026/08/29/gate-book-notebook-execution-errors.md`, the symptom was
silent: empty notebook pages, with the `ModuleNotFoundError` only in
`_build/html/reports/notebooks/*.err.log`):

1. **Sphinx lives in the VENV, not system — this is the load-bearing one.** myst_nb
   launches its kernel from **Sphinx's own `sys.prefix`**. So `sphinx-build` must run as
   `/venv/bin/python` (`sys.prefix=/venv`) → myst_nb picks the venv `python3` kernel,
   which has the editable-installed gacalc. If Sphinx is a **system (dnf)** package,
   `sphinx-build` runs as `/usr/bin/python3` → the *system* `python3` kernel → gacalc
   not importable → every notebook fails. The Dockerfile therefore installs
   **sphinx/furo/nbsphinx/myst-nb into the venv** (`pip install --force-reinstall` with
   the venv active), NOT via dnf. (This is exactly how modelviewprojection does it;
   gacalc originally used dnf sphinx and every notebook silently failed.)
2. **The notebook sources declare the kernel.** Each `notebooks/*.py` carries a jupytext
   header (`kernelspec: name: python3`) so the converted `.ipynb` requests `python3`,
   matching mvp. Belt-and-suspenders with (1).
3. **`docs.sh` generates `g*.py` and editable-installs gacalc into the venv** before the
   build, so the kernel resolves gacalc to `/gacalc/src` with the generated modules
   present.

**Debugging aids** (these cost hours): add `import sys; print(sys.executable)` as a
notebook cell and build — `/venv/bin/python` = correct, `/usr/bin/python3` = the
system-sphinx bug. **`jupyter execute` resolves kernels DIFFERENTLY from myst_nb** —
always test with a real minimal `sphinx-build`, never `jupyter execute`. Check
`which sphinx-build` in the image: `/venv/bin/...` = good, `/usr/bin/...` = the bug.

## SVG figures in the PDF need ImageMagick

`sphinx.ext.imgconverter` shells out to **`convert` (ImageMagick)** to turn the rotation
`.svg` figures into PDF for the LaTeX build. **ImageMagick must be dnf-installed** in
the BUILD_DOCS block — it used to arrive transitively with the system `python3-sphinx`,
so when Sphinx moved to the venv (above), ImageMagick had to be requested explicitly, or
the PDF build dies with `LaTeX Error: Unknown graphics extension: .svg`. Note: a
`imgconverter_converters` setting in `conf.py` is **not** respected — the default
`convert` is what runs, so the fix is the package, not config.

## Notebook output in the PDF: MIME types and line width (2026-11-20)

- **myst-nb's LaTeX output takes only** `application/pdf`, `image/png`, `image/jpeg`,
  `text/latex`, `text/markdown`, `text/plain`
  (`myst_nb.core.render.base_render_priority()["latex"]`). An output with nothing better
  than SVG prints its `text/plain`: that is how 47 `<Figure size … with 1 Axes>` lines
  got into the PDF, when the notebooks drew with matplotlib
  (`tasks/archive/2026/11/20/pdf-matplotlib-figure-repr-text.md`). A figure's output
  therefore has to carry a PDF or PNG form for LaTeX.
- **Display math does not wrap in LaTeX.** A computed value is one `text/latex` line, so
  a long one ran past the margin. `base.blade_dict_latex` (hence `_repr_latex_`), the
  `nbdisplay` cancellation lines and product-table cells break themselves into `aligned`
  rows past `base.LATEX_LINE_WIDTH` / `nbdisplay.TABLE_CELL_WIDTH` visible characters
  (`base.latex_visible_length`). A hand-written `.. math::` block needs `\\` (and `&`)
  at each line break: source newlines alone set it on one line.
- **Line breaks cannot split a single term.** A term wider than its space (a fraction
  over a long denominator in a table cell) needs a shorter form: name the long part. The
  3D bivector inverse in `notebooks/displaymv.py` writes `|B|²` as a symbol,
  `B̃ * (1/|B|²)`, checks it against `inverse()` with a short `show_equal`
  (`|B|² * B⁻¹ = B̃`), and puts the value back with `nbdisplay.at_values` at the end. A
  long radical may simplify (`sympy.simplify` turns the 3D `volume` into `√(det²)`). A
  `show_equal` of the long forms themselves would overflow again
  (`tasks/archive/2026/11/20/pdf-overflow-remaining-3d-terms.md`).
- **A bare `|` ends a Markdown table cell, even inside `$...$`.** `show_mult`'s table is
  Markdown, so `nbdisplay._table_cell` writes each bar as `\vert` (`\|` as `\Vert`). A
  broken cell prints raw LaTeX in the PDF, and the overflow check then sees nothing too
  wide, so a 0 from it is not proof the table is right: look at the page.
- **A table cannot break across pages.** A Markdown table of fewer than 30 rows becomes
  a `tabulary`, one box; taller than the page, its last rows are not printed
  (`Overfull \vbox (Npt too high) has occurred while \output is active`, with no `.tex`
  line). The 3D `show_mult` tables hit this when every canceling term took its own row,
  because `latex_visible_length` counted a fraction's numerator plus its denominator; it
  now counts the wider of the two, so two or three such terms share a row.
- **`tools/check_math_overflow.py`** reads `_build/latex/geometry2.log` and lists every
  equation and table more than 10pt too wide, and every box more than 10pt taller than
  the page. `entrypoint/docs.sh` runs it after `make latexpdf`, copies the PDF and log
  to `output/gacalc/` either way, and then **fails the build** (exit 1) if the check
  found one, so a new long value is caught when it is added. Run it on the host after a
  build with `python tools/check_math_overflow.py`. The row can name the wrong thing: a
  too-wide *paragraph* just below an equation is listed as that equation (a long Lean
  theorem name in code font cannot be broken across lines; put such names in a list).
  `Overfull \hbox` in the log is followed by the text that did not fit. Gap: a cell of a
  `list-table` with `:class: longtable` is set in a `varwidth` box whose `.tex` lines do
  not name the table, so a too-wide cell counts as text and does not fail the build (an
  inline literal such as a long Lean name ran 30 pt into the next column unreported,
  2026-12-22). Check a new table's rows in the log's `Overfull \hbox` lines by hand.

## Notebook PDF export (nbconvert — separate from the Sphinx PDF)

Jupyter's "Save and Export As → PDF" (nbconvert) is a **different** pipeline from the
Sphinx book above. Its toolchain is installed by
`entrypoint/03-install-notebook-tex.sh`, which the Dockerfile runs when `USE_JUPYTER=1`
or `BUILD_DOCS=1` (the Sphinx PDF relies on its collections):

- **XeLaTeX**, chosen over the WebPDF route — WebPDF needs Chromium, which the image
  doesn't ship.
- **`texlive-soul`** (`soul.sty`) — nbconvert's default LaTeX template needs it, and it
  is **not** pulled in by the recommended TeX Live collections, so it must be requested
  explicitly (a non-obvious gotcha found empirically). Source:
  `tasks/archive/2026/06/28/notebook-pdf-export.md`.

## conf.py essentials

- Theme **furo**; `html_css_files = ["custom.css"]`.
- Extensions: `autodoc`, `napoleon`, `viewcode`, `mathjax`, `imgconverter`, `nbsphinx`,
  `myst_nb`.
- **`latex_engine = "lualatex"`** + `latex_use_xindy = False`;
  `latex_elements["preamble"]` for figure placement/width **and a luaotfload fallback to
  DejaVu Sans (referenced by file) for glyphs FreeSerif lacks — notably `ₙ` (U+2099)**.
- `autodoc_default_options` (members, bysource, the `__init__`/`__call__`/operator
  special-members), **`autodoc_typehints = "none"`** (annotations are NOT rendered as
  cross-refs — the types live in the Google `Args:`/`Returns:` prose — which keeps
  unresolved-reference warnings out of the PDF), `mathjax3_config` (`$…$`/`$$…$$`
  delimiters).
- **Numbering & print-readability (added 2026-10-08/09):** `math_number_all = True`,
  `math_numfig = True`, `numfig = True`, `numfig_secnum_depth = 1` number every
  displayed equation per-chapter (`(2.3)`) in HTML and PDF; `index.rst`'s toctree is
  `:numbered:`, so chapters/sections carry numbers in headings, the TOC, and `:numref:`,
  and that same switch is what makes the equation numbers per-chapter rather than
  running. For print, `latex_show_pagerefs = True` appends `(page N)` (via
  `\autopageref`) to every `:ref:`/`:doc:` cross-reference in the PDF, and
  `latex_show_urls = "footnote"` prints external URLs as footnotes; both are PDF-only.
  Label an equation only when prose cites it (`eq-<page>-<what>`, cited with `:eq:`).
  Records: `tasks/archive/2026/10/09/number-equations-with-labels.md`,
  `tasks/archive/2026/10/09/pdf-section-and-page-numbers-for-print.md`.

## Decisions & rationale

- **No EPUB, no `inlinetex`/`texExpToPng`.** Standard Sphinx math is enough:
  `sphinx.ext.mathjax` renders math in HTML, native LaTeX renders it in the PDF. mvp
  only added `inlinetex` to fix *EPUB* math (its commit `e682de30`, "inline latex in
  sphinx, for embedding in epub"); with no EPUB there is no reason for it.
- **lualatex is REQUIRED for the PDF, and this is why:** autodoc pulls gacalc's
  docstrings into the LaTeX build, and those docstrings are full of Unicode math
  (`√ ∧ · e₁ ² ⁻¹ Ã ≙`). **pdflatex aborts on those characters; lualatex typesets
  them.** Verified: the PDF built under lualatex with every such character rendered.
  This is about literal Unicode in docstrings, *not* math rendering.
- **`nbsphinx` + `myst_nb` both enabled**, mirroring mvp. Known footgun (from mvp's
  notes): both register `.ipynb` and `myst_nb` wins the handler; no issue hit here, kept
  as-is.
- **Stock quickstart `book/docs/Makefile`, NOT mvp's.** mvp's book Makefile has an
  `aspell` catch-all (`%: Makefile spellcheck`) that runs interactively and **hangs any
  TTY-less build** — deliberately not copied. Add spellcheck later if wanted.
- **Autodoc from the start** (an `api.rst`) so the empty book carries real context.

## Gotchas (verified while standing it up)

- **`lualatex` is provided by `texlive-luahbtex`, NOT `texlive-luatex`.** Wrong name =
  broken image build. (mvp uses the same package.)
- **Sphinx's generated LaTeX needs a support set** beyond base texlive: `fncychap`,
  `wrapfig`, `capt-of`, `needspace`, `tabulary`, `framed`, `titlesec`, `varwidth`,
  `fancyhdr`, `multirow`, `threeparttable`, `eqparbox` — install them explicitly (the
  recommended collections alone don't cover `wrapfig`/`capt-of`/…).
- **Don't edit `src/` or `notebooks/` while a `make docs` (or a notebook execution run)
  is going.** The build bind-mounts the live tree, and each notebook kernel imports
  gacalc when it starts, so an edit made mid-build lands in the notebooks run after it.
  A half-written edit to `nbdisplay.py` failed a 2026-11-20 build that way;
  `book/docs/*.rst` and `tasks/` are safe once Sphinx has read them.
- **`tools/render_epix_figures.py` takes figure stems** (`proj3d_e12`), not paths: given
  `book/figures/epix/proj3d_e12.py` it rendered nothing and printed nothing, leaving the
  old PNG (2026-11-20).
- **`docs.sh` does not delete stale converted notebooks.** A notebook removed from
  `notebooks/` keeps its gitignored `book/docs/notebooks/<name>.ipynb`, which Sphinx
  then warns is in no toctree; delete it by hand.

## Package set (Dockerfile `BUILD_DOCS` block)

dnf (`entrypoint/04-install-docs.sh`): `ImageMagick`, `latexmk`, `texlive-luahbtex`,
`texlive-luatex85`, `texlive-lualatex-math`, `texlive-fontspec`, `texlive-gnu-freefont`,
plus the support set above. The venv (`pip`, in the Dockerfile): `sphinx`, `furo`,
`nbsphinx`, `myst-nb` (see "Executable notebooks" for why Sphinx must be in the venv).
The `collection-latexrecommended`/`-fontsrecommended` collections come from
`03-install-notebook-tex.sh`, which runs whenever `BUILD_DOCS=1`. The same set was added
to `runClaudeInContainer` so the sandbox can build the book directly.

## Autodoc rendering warnings — RESOLVED 2026-09-26

The follow-ups that were open here are fixed (work record: the archived
`docstrings-for-sphinx` task; the cross-project recipe in the shared
`sphinx-book-conventions.md`):

1. **A bare vertical bar in a docstring is an RST substitution.** A docstring that
   writes a magnitude with bars outside a code span or a literal block draws a
   "substitution" warning. The docstrings of `magnitude`, `magnitude_squared`,
   `inverse`, `cosine`, `exp`, `normalize` and `measure.py` put such text in
   double-backtick code spans; `make docs` reports **0** substitution warnings.
2. **`ₙ` (U+2099) missing from FreeSerif** — a luaotfload fallback to DejaVu Sans (by
   file) supplies it, FreeSerif kept as main (it has 𝒢). **0** `Missing character`.
3. **Undefined hyperrefs 169 → 0** — `autodoc_typehints = "none"` + `api.rst`
   `automodule`s the hand-written modules the book cites (see "What exists" for the
   list). (Earlier notes said "~7 residual"; a converged build measures **0**.)
4. **Full Google/napoleon docstrings across the hand-written AND generated API** (done
   2026-09-26): every `MultiVectorBase` method, the `gn.py` methods, the public
   module-level functions, AND the ~185 grade-specialized generated docstrings
   (`CUSTOM_METHOD_DOCS` + the 7 `_*_doc` callables in `tools/gen_specialized.py`) now
   carry `Args:`/`Returns:`/`Raises:`/`Yields:` with any doctest under `Example:`. With
   `autodoc_typehints = "none"`, the `Returns:` prose IS the rendered type info. Only
   base/gn/functions/transforms/measure/vectorcalc/frame are autodoc-rendered (api.rst);
   g1/g2/g3 are read as source + run as `--doctest-modules`, not rendered.

**Gotcha — re-exported names need a qualified type in `Returns:`.** `ComposableFunction`
and `InvertibleFunction` are defined in `gacalc.functions` and **re-exported** by
`gacalc.transforms`; `api.rst` automodules both, so a *bare*
`ComposableFunction`/`InvertibleFunction` type token in a napoleon `Returns:` field
resolves to two targets → `WARNING: more than one target found for cross-reference`
(Sphinx `[ref.python]`). Fix: write the **canonical** `gacalc.functions.<Name>` in those
`Returns:` tokens (in `base.py`'s `project`/`reject`/`reflect`/`identity`). Bare is fine
inside the generated `g*` docstrings (not autodoc-rendered).

**Warning-measurement recipes** (the log accumulates EVERY latexmk pass, so naive greps
over- or under-count): substitution
`grep -ic 'start-string without end-string\|undefined substitution'`; missing glyph
`grep -c 'no ₙ\|Missing character'`; ambiguous xref
`grep -c 'more than one target found for cross-reference'`; undefined hyperrefs
`grep -oE "Hyper reference .api:[^' ]+" | sort -u | wc -l` (a plain
`grep -c 'undefined'` UNDERCOUNTS — LaTeX wraps the word to the next line).

Still cosmetic (left as-is): ~28–42 `Font shape ... scit undefined` warnings (FreeSerif
lacks the small-caps-italic shape; LaTeX auto-substitutes — no content lost), plus
benign Jupyter-kernel TCP notices and `picte`/`ellipse` rounded-box package notices.
Verified 2026-09-26: `make docs` in the `BUILD_DOCS` image → exit 0, 102-page
`geometry2.pdf`, 0 substitution / 0 missing-glyph / 0 undefined-hyperref / 0
ambiguous-xref; the ~14 remaining warnings are all in this benign set.

## Linking API names from docstrings (clickable cross-references)

To make a docstring name another API symbol as a **clickable hyperlink** in the HTML
book, use a Sphinx domain cross-reference role, not bare text:
`` :func:`~gacalc.base.pseudoscalar_squared_sign` `` (functions),
`` :class:`~gacalc.functions.ComposableFunction` `` (classes), `:meth:`/`:attr:` for
members. The leading **`~`** shows only the last component as the link text. It resolves
**iff the target is autodoc'd** — i.e. its module is `automodule`d in `api.rst`
(base/gn/functions/transforms/ measure/vectorcalc/frame are; g1/g2/g3 are NOT). Prefer
these over restating a formula/type when the goal is to send the reader to the canonical
definition (e.g. `reverse`/`exp`/`unit_pseudoscalar_squared` link
`pseudoscalar_squared_sign` rather than spelling out `(−1)^(r(r−1)/2)`). Two gotchas
already recorded: qualify a **re-exported** name (below) to avoid ambiguity, and
remember these roles show as literal text (not links) in the **generated `g*` copies**,
which aren't autodoc-rendered.

## conf.py E501 exemption

`book/docs/conf.py`'s only over-88 line is inside the `r"""..."""`
`latex_elements["preamble"]` string (the `\directlua{luaotfload.add_fallback(...)}`
line, 89 cols). An inline `# noqa: E501` is impossible there — it would inject text into
the LaTeX preamble and break lualatex — so it is exempted via `pyproject.toml`
`[tool.ruff.lint.per-file-ignores]` `"book/docs/conf.py" = ["E501"]` (same class as the
`tools/gen_specialized.py` exemption: un-reflowable string-literal content).
`ruff check .` passes repo-wide.

## JupyterLab settings baked into the image (harvested from CLAUDE.md, 2026-09-13)

`make image` then `make shell`; Jupyter on port 8888. The image bakes two JupyterLab
settings:

- `jupytext-config set-default-viewer python` — a single click opens `py:percent` files
  as notebooks (the trade-off is `.py` no longer opens as plain text).
- `jupyter labextension disable @jupyterlab/apputils-extension:announcements` — kills
  the "Jupyter news" prompt; locked at sys-prefix so it can't be re-enabled.

Refresh the vendored Emacs packages (maintainer-only, rarely) with
`make update-emacs-packages` — full rationale in
`tasks/archive/2026/06/07/emacs-package-install-strategy.md`. (The vendored tree itself
is off-limits.)
