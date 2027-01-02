# The notebooks: one directory, four kinds

Every gacalc notebook is a jupytext percent-format `.py` in `notebooks/`, the directory
`make jupyter` opens and `notebooks/README.md` indexes. The maintainer's aim (William
Emerison Six <billsix@gmail.com>, 2026-11-19): the book is for learning from, and a
student also runs its notebooks like a graphing calculator, so there is one place to
find them. The book's 32 companion notebooks and the 11 demo notebooks were two
directories (`book/docs/notebooks/` and `notebooks/`) until
`tasks/archive/2026/11/19/notebooks-one-directory.md` merged them.

## Four kinds, by role

Companions and explorations (the table), the preview and the reference notebooks (below
it), and one notebook that stands alone.

|  | Companion ("book notebook") | Exploration ("demo notebook", `display*.py`) |
| -- | -- | -- |
| Role | goes with one book page, named after it | tours one part of the library |
| In the book | a sub-page of its page's toctree | a page of Part IV — Explorations (`index.rst`) |
| Values | symbolic throughout; numbers only in one plot-values cell and the figures | numbers before symbols |
| Figures | live ePiX, through `gacalc.epixscene` | live ePiX, through `gacalc.epixscene` |
| Classes | the graded `g2`/`g3` types | the full `G` classes, with bare-name aliases (the `CLAUDE.md` carve-out) |

A **preview notebook** (`preview-<subject>.py`, today only
`preview-moving-a-triangle.py`) is a page of Part I by itself, with no `.rst`: it shows
results with numbers, pictures and tables before the pages that explain them, and
explains nothing (William Emerison Six <billsix@gmail.com>, 2026-12-15). Every code cell
is tagged `remove-input`, so the page reads as prose, figures and tables; the notebook
keeps the code for a reader who runs it. Its own rules are the opposite of a
companion's: numbers, not symbols, and no checks. It may use results taught later
(`teaching-order-and-dependencies.md`, rule 6).

The **standalone notebook** `everything-in-2d.py` is the maintainer's own reference, not
a page of the book (`conf.py` excludes it): everything taught in 2D, in order, for a
reader who already knows it, symbolic with one plot-values cell. Each claim is a bold
line with its figure, then **Why** (a derivation of one to four lines) and **Check** (a
`show_equal`); a claim true by definition gets neither. It reads a coefficient once, to
project onto `e_1`; every later number comes from a projection, and every derivation
uses only what came before. Perpendicular is defined by Pythagoras
(`show_perpendicular`) until the dot product exists. An operation is defined by its
geometric or precalculus meaning, and linearity is read off the derived formula
(`tasks/reference/book-notebook-teaching-style.md`, "A property comes out of the
derivation"). Its functions take the book's form (`project(onto=a)(x)`, a labeled
function object), and after an operation is rederived a sentence starting "In gacalc"
names the library's call and a chain (`show_equal`) equates the two. Its figures come
from its own module and, where the labels fit, from the book notebooks' modules; where
the book derives with a sequence of figures, it draws the same sequence. Its first code
cell carries a `twin:` tag for each check whose Lean theorem already has one; it adds
none to a Lean file without being asked (William Emerison Six <billsix@gmail.com>,
2026-12-25; records: `tasks/archive/2026/12/25/everything-in-2d-notebook.md`,
`everything-in-2d-half-angle-versor.md` and
`everything-in-2d-parallel-and-perpendicular-tests.md` beside it).

**A claim that takes more than one step is proved with `show_proof`**, a chain with a
reason on every line, each line checked equal to the first; the lines follow the Lean
chain of the same result where there is one. A claim of one step keeps its short
**Why**. (William Emerison Six <billsix@gmail.com>, 2027-01-02.)

The second standalone notebook, **`everything-in-3d.py`**, runs the other way. The plane
is taken as known, so it starts from the product's rules with a third basis vector and
proves the rest from them, and each picture shows what was proved. A line gets the
plane's proof again, word for word; a plane gets its own, with the plane written as a
product of two perpendicular vectors. A check whose sides are fractions in nine symbols
is stated without the denominator.

A third kind, the **reference notebook** (`reference-<operation>.py`), is a lookup page,
not a lesson (2026-11-29,
`tasks/archive/2026/11/29/reference-notebooks-per-operation-replace-cheat-sheets.md`):

- **Role and place:** one operation each; an appendix of the book (`index.rst`, last
  toctree), and the target of a row of the one-page reference card
  `book/docs/reference-card.rst`.
- **Shape:** the form in every dimension and the gacalc call, in Markdown; then a
  section for the plane and one for space; in each, a subsection per kind of argument
  with the formula, the call on symbolic values, its output, and a live ePiX figure at
  plot values; last, "Taught in" links to the teaching pages
  (`{doc}`../page`` , `{eq}`label ``; the paths are relative to `book/docs/notebooks/`).
- **Headings are plain names** ("A vector onto a vector"), not the questions or claims a
  lesson's headings are.
- **Both dimensions in one notebook:** `from gacalc import g2, g3`, and every name
  qualified (`g2.Vector`, `g3.e_1`), since the two modules export the same names. The
  plane's vectors are `a`, `b`, `v`; space's are `p`, `q`, `w`, because a Python name
  cannot be rebound to a different type.
- **Symbolic vectors come from the constructors, in every notebook, test and docstring
  example** (William Emerison Six <billsix@gmail.com>, 2026-11-29; widened from the
  reference notebooks to all code 2026-12-19):
  `p: g3.Vector = g3.G.symbolic_vector(prefix="p")`, not a declaration per symbol and a
  hand-assembled sum. `Gn` has no dimension of its own, so there it is
  `a: Gn = Gn.symbolic_multivector(n=4, prefix="a").r_vector_part(1)`. Both make the
  symbols `p_1`, `p_2`, … and declare them real. Plot values come from
  `values_for(p, [2, 0.5, 0])`. A vector must exist before a plot-value list names it,
  so one introduced late gets its own list
  (`values_with_q = [*values_space, *values_for(q, …)]`).
  - **The long form stays only for a reason the code shows:** a coordinate is used by
    name outside the sum (`a_1` in an expected value or a hand-written form), the
    symbols are not named `<prefix>_<i>` on a page that displays them (`p`, `q` in
    `frame-qr-2d`), or the page teaches how the sum is assembled (`defining-g2`). "Most
    of this notebook names coordinates" is not a reason for a vector in it whose
    coordinates are never named.
  - **`make format` fails on a hand-built sum with no reason to stay.** Its step
    `python3 tools/find_hand_built_symbolic.py` reads code and doctest examples, prints
    the sums to convert and exits 1 if there are any; `--all` lists every hand-built sum
    with its reason. A clear case kept on purpose goes in the tool's `KEPT` table with
    its reason. Records:
    `tasks/archive/2026/11/30/symbolic-constructors-sweep-the-teaching-notebooks.md`,
    `tasks/archive/2026/12/19/symbolic-constructors-everywhere.md`.
- **A reference page states; it does not demonstrate** (William Emerison Six
  <billsix@gmail.com>, 2026-11-30). An equivalent form of the operation is given as one
  formula line followed by where it is proved: a Lean theorem
  (`` Proof: `mul_project_eq_dot` in `proofs/GacalcProofs/Bootstrap2D.lean`. ``) or a
  teaching page. Where no proof exists yet the line ends `(proof: to be written)`. No
  cell shows a difference canceling (`show_equal`) and none expands a product term by
  term (`show_mult`): those belong to the teaching pages. A page may show an equivalent
  gacalc call and its output beside the operation's own (`R.reverse()`, then `b * a`).
  Every hand-written form on a reference page is asserted in
  `tests/test_reference_notebook_identities.py`; add the assertion when adding the
  formula. A form written with a cosine and a sine (a rotor) stays in the Markdown: the
  code builds the rotation with a factory and the test asserts the two agree. The same
  file's last test fails on a `show_equal`, a `show_mult` or a cell introduced by "Their
  sum:" or "The difference between" in a reference notebook. Record:
  `tasks/archive/2026/11/30/reference-notebooks-lookup-only-drop-the-equality-checks.md`.
- **Figure cells are tagged `remove-input`**, so the page shows the figure without the
  25 lines that draw it; the code stays in the notebook for a reader who runs it.
  `hide-input` collapses the code in the HTML but the PDF still prints it.
- **Where a hand-written form says more than the computed one** (one number times a
  vector, twice the projection minus the vector), state it in Markdown; its equality
  with the computed value is asserted in the page's test, not shown. Where the computed
  coordinates run past a few lines (projection onto a general plane, a rotation from one
  vector to another in space), do not print them: say so, and give the shorter form the
  test asserts.
- **An operation that only sorts terms** (grade projection, the reverse, even and odd
  parts, the contractions) has no figure, and its opening says so.

The differences are the notebook's role, not its location: the teaching rules for each
kind are in `tasks/reference/book-notebook-teaching-style.md`. The two sets began apart
because of history, not design. The demo notebooks came with the first Jupyter image
(2025-12-01). The book, set up the way modelviewprojection has it, came on 2026-08-02
and put its notebooks beside its `.rst` pages.

## What every notebook shares

- **No widgets.** Running a cell again with other plot values is the interactivity
  (William Emerison Six <billsix@gmail.com>, 2026-12-01;
  `tasks/archive/2026/12/01/port-explorations-to-epix.md`).

- **Header:** a new notebook starts with exactly the header JupyterLab writes when it
  saves one, so that running and saving it leaves no diff. The license cell follows
  after one blank line:

  ```
  # ---
  # jupyter:
  #   jupytext:
  #     text_representation:
  #       extension: .py
  #       format_name: percent
  #       format_version: '1.3'
  #       jupytext_version: 1.19.6
  #   kernelspec:
  #     display_name: Python 3 (ipykernel)
  #     language: python
  #     name: python3
  # ---
  ```

  `jupytext_version` is the image's `jupytext` (`constraints.txt`). After that pin
  moves, saving rewrites the line in each notebook; commit that with the pin.

- **Kernel:** each header asks for `python3`, the image's `/venv` Python
  (`/venv/share/jupyter/kernels/python3`), which imports the editable gacalc.
  `make jupyter` defaults to it.

- **License:** the LGPL-2.1-only header, in a code cell tagged `remove-cell` so myst-nb
  leaves it off the page.

- **Gates:** `ty check notebooks` in `make format`;
  `tools/check_notebook_prose_width.py` (E501 is exempt for `notebooks/*.py`);
  `tools/check_annotations.py`; `tools/check_epix_keywords.py` for the ePiX calls; and
  pyright (`make check-notebooks`), over every notebook (the ePiX types, below).

- **In the book:** `entrypoint/docs.sh` converts every `notebooks/*.py` into
  `book/docs/notebooks/<name>.ipynb`, which is build output (gitignored), and myst-nb
  executes each one, failing the build on an error. A notebook the book should leave out
  goes in `conf.py`'s `exclude_patterns`. All 11 explorations run headless in about 95 s
  (measured 2026-11-19; `displaytransforms.py` is the slowest at 31 s). None opens a
  window or reads a file.

## Imports: installed packages only

A notebook imports nothing by path, so it runs from any working directory: the kernel
JupyterLab starts in `notebooks/` and the one myst-nb starts in `book/docs/notebooks/`
both work.

- **The ePiX scene helpers are the `gacalc.epixscene` package**, not files found through
  `sys.path`. The book notebooks used to push `../../figures/epix` onto `sys.path`. That
  path resolved against the kernel's working directory, not the file, so it worked only
  where both tools happened to start the kernel. **Package data would not have been the
  fix:** `[tool.setuptools.package-data]` (the `gacalc.gl` shaders) ships non-Python
  files read with `importlib.resources`. Importable code belongs in a package.
- **The split.** The seven generic helpers are in the package: `scene2d`, `scene3d`,
  `frame_scene`, `bootstrap_live`, `line_scene`, `paper_scene` and `venn_scene`. The six
  that hold one prebuilt figure set's constants stay beside their figures in
  `book/figures/epix/`, `_`-prefixed: `_addition_scene`, `_bootstrap_scene`,
  `_graphpaper_scene`, `_projection_scene`, `_rotate_ab_scene` and `_rotation_scene`.
  `tools/render_epix_figures.py` runs each figure from that directory, so they import as
  siblings.
- **ePiX is not a PyPI dependency.** The image builds it from
  github.com/billsix/epix-mirror and installs its Python package editable from
  `/opt/epix-src/python`. So `gacalc.epixscene` imports only where ePiX is installed.
  `import gacalc` never loads it (`tests/test_epixscene_import_boundary.py`), and the
  root `conftest.py` skips its doctest collection where `epix` is missing (an image
  built with `USE_EPIX=0`).

## Figure modules: a figure cell is one call

A notebook's live figures are drawn by its own module in
`src/gacalc/epixscene/figures/`, named after it (`notebooks/reflection-3d.py` →
`gacalc.epixscene.figures.reflection_3d`, imported as `figures`), so a figure cell reads
`figures.given(x=x, a=a, values=values)` (William Emerison Six <billsix@gmail.com>,
2026-12-08: "the user of the notebook just wants to plot stuff in pre-canned ways";
record: `tasks/archive/2026/12/08/notebook-figure-helpers.md`).

- **The math stays in the notebook; only drawing moves.** A figure function takes the
  notebook's gacalc values and its plot `values`, all by keyword, and returns the
  `PendingFigure`. A value the figure shows that is part of the lesson (`R(a)`,
  `b.projected_onto(a)`, `a.dual()`) is computed in the notebook and passed in; a number
  computed only for a label is computed in the module.
- **What the notebook keeps:** the Markdown saying what the figure shows, the plot
  `values` cell (so "change them and rerun" still works), and the frame bounds where
  that cell defines them; bounds that were fixed drawing choices are module constants.
- **Shared steps**, in the package itself: `point_at(value=, values=)` (a symbolic
  vector at its plot values), `point_of(value=)` (a numeric vector),
  `tex(value=, values=)` (a value at its plot values, as label LaTeX) and the
  `SPACE_LOWER_LEFT`/`SPACE_UPPER_RIGHT` frame of the reference notebooks' 3D figures.
  Drawing that several notebooks of one theme share is in a private module beside them:
  `_projection` (`p_and_q_plane`), `_rotation` (`measured_legs`), `_frames`
  (`parallelogram`, `box`) and `_basics` (the graph-paper pictures that
  `displaytransforms` and `displayg2transforms` both draw, generic over the algebra).
- **The modules are under `src/`, so `E501` applies:** a long LaTeX label is split into
  implicitly concatenated strings in parentheses.
- **Changing a figure:** edit the module, then check that no other figure moved. The
  conversion was proved byte-identical by hashing every figure's eepic before and after
  (175 figures in 65 notebooks, all run in one process). Compare runs made the same way:
  `relative-graph-paper` run alone hashed differently from the same notebook in the
  all-notebooks run, before and after alike (cause not traced).

## Checks and proofs as named calls

In the two "everything" notebooks a cell holds no LaTeX. Each proof, and each check that
displays a name, is a function of `gacalc.everything`, and the cell calls it:
`proofs.dot_keeps_the_part_along(x=x, a=a)` (William Emerison Six <billsix@gmail.com>,
2027-01-02: a novice wants "to learn what's output", not to meet parameter lists full of
LaTeX and Python).

- **The function takes the notebook's own values, by keyword.** A call with no arguments
  would not say what it is about, and a reader could not try other vectors.
- **A value computed only for the proof is computed inside it**, as `x_along` is. A
  value that the prose names or a cell displays stays in the notebook.
- **The name says the claim** (`height_is_perpendicular_to_p`), and the docstring states
  it in one sentence. The `# twin:` comment goes with the proof.
- **The modules, for each notebook:** `operations_<n>d` has the functions the notebook
  builds, `checks_<n>d` its equalities, and `proofs_<n>d` its chains with reasons. They
  import no ePiX. `N803` is off there, because a parameter has its formula's letter.
- **A cell that is short and has no LaTeX stays as it is:** `a + b`,
  `show_equal(a + b, b + a)`.
- **The imports cell opens collapsed** (`# %% jupyter={"source_hidden": true}`). That is
  JupyterLab's setting; an HTML or LaTeX export still prints the cell.
- **Test:** `tests/test_everything_notebooks.py` takes each call from the notebook and
  makes it with the notebook's symbols and again with numbers. A function that no cell
  calls fails it. It also draws every figure of the two notebooks.

The other notebooks keep their checks in the cell until the maintainer has reviewed
these two (`tasks/book-notebooks-readable-code-review.md`).

**Before rewriting a notebook's code, record what it displays, and compare afterward.**
Record it twice first: if the two records differ, the record is at fault. Compare a
figure by its eepic commands, because two runs give different PNG bytes, and leave out
an output's plain text when it has LaTeX, because that text can hold a memory address.

## ePiX and the type checkers

Since epix-mirror `33d0194` (its
`tasks/archive/2026/11/19/ship-python-type-information.md`), epix ships `py.typed` and a
generated `_epix.pyi`. Both checkers see those types either way:

- **With ePiX (`USE_EPIX=1`, the default, lean image included):**
  `entrypoint/install-epix.sh` installs epix editable in
  `--config-settings editable_mode=compat`, a plain path `.pth` the checkers follow. The
  default editable mode is a setuptools import hook (`__editable___epix_*_finder.py`),
  which static checkers cannot read.
- **Without it (`USE_EPIX=0`):** `entrypoint/install-epix-stubs.sh` fetches epix's typed
  sources at the pinned `EPIX_COMMIT` into a PEP 561 stub-only package, `epix-stubs`, in
  the venv. Python never imports it, so `import epix` still fails there (the conftest
  relies on that).

Before that, pyright excluded the 31 live-figure notebooks, and ty allowed `epix` to be
unresolved (`tasks/archive/2026/11/19/epix-type-stubs-for-pyright.md`). Without the
types, pyright reports every name imported from a module it cannot resolve, re-exports
included ("is unknown import symbol").

## Renaming variables in the notebooks by script

Rename Python names by token (`tokenize`), and LaTeX only inside comments and strings: a
regular expression over the whole file also matches Python (`P_A` read as a LaTeX
subscript broke every figure cell, 2026-12-01). A keyword argument (`Point(x=…)`) and an
attribute (`.x`) are not variables. Rename the plot-point constants (`P_A`) in the same
pass, then run every notebook with `tools/run_notebook_cells.py` (about 10 minutes)
before building the book (about 15).
