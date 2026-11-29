# Reference notebooks, one per operation, in an appendix; they replace the three reference cards

**Status:** proposed — needs go-ahead to start the pilot (phase 1); phases 2–5 then wait on the
maintainer's review of the pilot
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

## Open questions

None block the pilot. The pilot review is where the template, the grouping, the file names and the appendix
placement are confirmed.
