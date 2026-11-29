# Reference notebooks, one per operation, in an appendix; they replace the three reference cards

**Status:** pilot done 2026-11-29 and staged; waiting on the maintainer's review of it (see "Pilot
findings"); phases 2–5 not started
**Priority:** 3
**Difficulty:** 7
**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>)

## BLUF

Replace the three hand-typed reference cards at the front of the book with an appendix of jupytext
notebooks, one operation each. Every notebook shows the coordinate-free form, one or more ePiX figures, and
the coordinate form computed by gacalc on symbolic values, per kind of argument, for the plane and for space.
A one-page index table takes the cards' place as the thing to scan. The Part IV explorations that cover the
same ground are folded in. Done = the appendix and index are in the book, the three card pages are gone,
every formula the cards held is in a notebook or deliberately dropped with a reason, and `make format`,
`make check-notebooks`, `make test` and `make docs` pass.

## Context (read first)

- **What exists.** `book/docs/cheat-sheet-gn.rst`, `book/docs/cheat-sheet-2d.rst` and
  `book/docs/cheat-sheet-3d.rst` (157, 297 and 320 lines of hand-written LaTeX) sit in an unnumbered
  "Reference cards" toctree before Part I in `book/docs/index.rst`. How they got there and what each holds:
  `tasks/archive/2026/11/20/book-formula-cheat-sheets-2d-3d.md` and
  `tasks/archive/2026/11/22/cheat-sheet-gn-section-and-explicit-names.md`. Their place in the reading order:
  `tasks/reference/book-outline.md` ("Current reading order", "Reference cards").
- **The cards' conventions carry over** (second archived task above): the named values by kind (scalars,
  vectors, the unit `I`, a bivector `B = a ∧ b`, a versor `R = a * b`, the trivector `V`, any multivector
  `A`), parts written as grade projections `⟨A⟩_r`, unit planes written as products `e₁ * e₂`, and the
  "Taught in" links to teaching pages and labelled equations.
- **How notebooks reach the book.** `notebooks/*.py` are jupytext percent-format; `entrypoint/docs.sh`
  converts them to `book/docs/notebooks/*.ipynb`, and the build **executes** them (`book/docs/conf.py`:
  `nb_execution_timeout = 600`, `nb_execution_raise_on_error = True`). So a slow symbolic cell costs build
  time and a failing one fails `make docs`. Pipeline: `tasks/reference/book-and-docs-pipeline.md`.
- **Notebook rules.** The two kinds of notebook today (a page's companion; a Part IV exploration), shared
  header and import rules, ePiX and the type checkers: `tasks/reference/demo-and-book-notebooks.md`. The
  cell-by-cell style and the symbolic-notebook model: `tasks/reference/book-notebook-teaching-style.md`.
  Every binding typed, license header in a `remove-cell` cell, prose width checked: `CLAUDE.md`.
- **Tools the notebooks will use.** Symbolic vectors and the graded classes of `gacalc.g2` / `gacalc.g3`
  (not `Gn`: its eager `sympy.simplify` is thousands of times slower symbolically, per `CLAUDE.md`);
  `at_values`, `show_mult` and `show_difference` in `src/gacalc/nbdisplay.py` (`at_values` substitutes plot
  numbers into a symbolic result, so one computation feeds the formula and the figure); live ePiX figures
  through `src/gacalc/epixscene/` as `notebooks/projection.py` (plane) and
  `notebooks/projection-rejection-3d.py`, `notebooks/frame-qr-3d.py` (space) already do.
- **Overlap.** Part IV — Explorations in `book/docs/index.rst` lists eleven notebooks: `displaymv`,
  `displayg2`, `displayg2areas`, `displayg2transforms`, `displaytransforms`, `displayrotations`,
  `displaygraded`, `displayg3`, `displayg3measures`, `displayvectorcalc`, `displayproofs`. Six of them
  plot with matplotlib (`displayg2transforms`, `displayg3`, `displaygraded`, `displaymv`,
  `displayrotations`, `displaytransforms`).

## The request (2026-11-29, paraphrased)

The maintainer asked whether the cheat sheets could be rewritten as Jupyter notebooks, one topic each. A
notebook shows the high-level operation, coordinate-free where possible, then a plot or several, then a
symbolic representation in coordinates for the student to look up, per type. The notebooks go in an appendix
and are linked to. The book itself drives the intuition and the proofs and links to a notebook on occasion;
the notebooks show how to use an operation and what its coordinate implementation is.

## Decisions

William Emerison Six <billsix@gmail.com>, 2026-11-29:

1. **One notebook per operation**, with a plane section and a space section, not separate 2D and 3D
   notebooks.
2. **The three cards are replaced** by a one-page index table (operation, coordinate-free form, link to its
   notebook). They are not kept alongside the notebooks.
3. **The overlapping Part IV explorations are folded into the new notebooks in this task**, not left for a
   later one.
4. **Figures are ePiX**, like the book's, not matplotlib.
5. **Start with a one-notebook pilot.**

The agent's proposals, open to change at the pilot review (not the maintainer's decisions):

- **Appendix placement** reverses Decision 1 of the 2026-11-20 task (cards at the very front); the request
  implies it.
- **Pilot operation:** projection and rejection. It has a clear picture, a by-kind split (onto a vector,
  onto a plane) and a case where coordinates run long (a general plane in space).
- **File names:** `notebooks/reference-<operation>.py`, so the appendix sorts together and is distinct from
  a companion named after its page (`notebooks/projection.py`).
- **No new Lean theorems**, as with the cards: the notebooks add no new math.

## The shape of one notebook

1. Title, then one Markdown cell with the coordinate-free form, hand-written (gacalc cannot print
   `a · b = ⟨a * b⟩₀`), and the names by kind it uses.
2. **The plane.** One subsection per kind of argument. Each: the "by kind" form in Markdown, the gacalc call
   on symbolic values with its computed output, an ePiX figure of the same values at plot numbers
   (`at_values`).
3. **Space.** The same, with `gacalc.g3`.
4. "Taught in" links to the teaching pages and equations, carried over from the cards.

Where the computed coordinates are not what a person would write (rotation from `a` to `b`, the reciprocal
frame, the general versor inverse), put the hand-written form beside the computed one and check the two are
equal in a cell, or stop short of full coordinates and say so, as the space card does today for projection
onto a general plane.

## The operations (the agent's grouping, from the cards' section headings)

On both cards: the geometric product; grade projection; the reverse; magnitude; the inverse; the dot product;
the wedge product; angle, area (volume in space) and the unit bivector; projection and rejection; reflection;
rotation; the dual; scaling and translation; the reciprocal frame. Space only: the cross product. From the
𝒢ₙ card and "Also in gacalc": the scalar product and the contractions; even and odd parts; `exp`. That is
18 notebooks; the pilot may show that a group should split (angle / area and volume / unit bivector) or
merge.

## Plan

1. **Pilot.** Write `notebooks/reference-projection-rejection.py` to the shape above, add an appendix
   toctree to `book/docs/index.rst` holding it, build with `make docs`, and read it in the HTML and the PDF.
   Record: build time added, how the computed coordinates read, how the space figure looks in the PDF, and
   how the PDF marks an appendix (unchecked today; the LaTeX engine is lualatex). **Stop for the
   maintainer's review**; write the template changes into this doc.
2. **The remaining notebooks**, one operation at a time, each built before the next. Tick them off in a
   checklist here.
3. **Fold the explorations.** For each of the eleven Part IV notebooks, list which cells move into which
   reference notebook and what is left; a notebook with nothing left is removed, and Part IV is renumbered
   or dropped. Record the per-notebook outcome here before deleting anything. Matplotlib figures that move
   are redrawn in ePiX.
4. **The index page** replaces the three cards: one table, a row per operation. `git rm` the three card
   `.rst` files, repoint every `:doc:` that cites them, rewrite the opening paragraph of
   `book/docs/index.rst`, and add links from teaching pages to their reference notebook where it helps.
5. **Coverage check and docs.** Walk every formula on the three cards (from git) and confirm it is in a
   notebook or listed here as dropped with a reason. Update `tasks/reference/book-outline.md`,
   `tasks/reference/demo-and-book-notebooks.md` (a third kind of notebook), `notebooks/README.md` and
   `CLAUDE.md`'s `notebooks/` entry. Run `make format`, `make check-notebooks`, `make test`, `make docs`.

Phases 2–5 are large; if the pilot shows they need their own commit boundaries, split this into an umbrella
with step tasks then.

## Pilot findings (2026-11-29)

The pilot is `notebooks/reference-projection-rejection.py`, in a new last toctree of
`book/docs/index.rst`, "Appendix — Reference notebooks". Built with `entrypoint/docs.sh` in the container
(the `make docs` run line, without the `: image` rebuild): exit 0, 0 equations or tables too wide, 0 boxes too
tall.

- **Cost.** The notebook runs in 7 s (`jupytext --execute`). No symbolic step takes over half a second with
  `g2` / `g3`. The whole book build took 9 min 23 s; the notebook's share is not measurable against that.
- **How the computed coordinates read.** Vector onto vector, plane and space: readable as printed, close to
  the cards' hand-written rows. Each plane result is followed by the card's "one number times a vector" form
  and a `show_difference` against it. Onto a coordinate plane: two terms. Onto a general plane: the rejection
  is three readable lines; the projection is fourteen lines of expanded polynomial, so the notebook does not
  print it and instead checks `v.projected_onto(B)` against `v` minus the rejection.
- **Figures.** Live ePiX works for both: `scene_around` (`gacalc.epixscene.bootstrap_live`) for the plane,
  `scene_3d` and `patch` (`gacalc.epixscene.frame_scene`) for space. `arrow`, `note`, `point` and
  `right_angle` are the same functions in both, so one notebook imports them once. The space figures render
  correctly in the PDF. Labels needed hand placement to keep clear of the basis-vector labels.
- **Links.** `{doc}` and `{eq}` roles in a Markdown cell resolve (`nb_render_markdown_format = "myst"`); the
  PDF prints them with page and equation numbers. Paths are relative to `book/docs/notebooks/`
  (`{doc}`../projection``).
- **Two dimensions in one notebook.** `g2` and `g3` export the same names (`Vector`, `Scalar`, `e_1`), so the
  notebook imports the modules and writes `g2.Vector`, `g3.e_1`. A Python name cannot be rebound to a
  different type (`ty`, pyright), so the space sections use other letters than the plane's: the plane has
  `a`, `b` (the cards' names), space has `p`, `q`, `v`. The space card's `B = a ∧ b` is `B = p ∧ q` here.
- **Headings are plain names** ("A vector onto a vector"), not the questions or claims the teaching style
  asks of a lesson, since the page is for lookup.
- **Length in the PDF: 10 pages for one operation**, most of it the figure-drawing cells (about 25 lines of
  code each). Eighteen notebooks at that rate add 150 to 200 pages to a 650-page PDF.
- **The PDF has no appendix.** The whole book is sections of one LaTeX chapter ("Chapter 2. How the results
  build on each other"), so a raw `\appendix` before the toctree numbered the page ".1" under that chapter's
  running head. It was removed; the page is numbered like the other sections. A lettered appendix needs the
  book's LaTeX sectioning changed first, which is its own piece of work. In the HTML the caption alone marks
  it.
- **Predates this task:** the build logs `Undefined substitution referenced: "A"` for the docstring of
  `MultiVectorBase.exp` (`src/gacalc/base.py`). Not touched.

Not done in the pilot, left for phase 5: the `notebooks/README.md` row and the third notebook kind in
`tasks/reference/demo-and-book-notebooks.md` and `CLAUDE.md`.

## Open questions

For the pilot review (William Emerison Six <billsix@gmail.com> to answer):

1. Should the figure-drawing code cells be hidden in the book (myst-nb's `hide-input` tag: collapsed in the
   HTML; what it does in the PDF is unchecked), so a reference page shows formulas, calls, coordinates and figures? The agent
   recommends yes; the code stays in the notebook for anyone who runs it.
2. Is the template right as it stands (formula by kind, call, computed coordinates, the card's form checked
   against it, figure, "Taught in"), or what should change before the other 17 are written?
3. Are different vector letters for the plane (`a`, `b`) and for space (`p`, `q`, `v`) acceptable, the cost
   of one notebook covering both?
4. Should a real PDF appendix (changing the book's LaTeX sectioning) be part of this task, or is the last
   toctree with the "Appendix" caption enough for now? The agent recommends the caption for now.
