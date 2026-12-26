# Reference notebooks, one per operation, in an appendix; they replaced the three reference cards

**Superseded in part** on 2026-11-30: the reference notebooks state their identities and
no longer check them on the page
(`tasks/archive/2026/11/30/reference-notebooks-lookup-only-drop-the-equality-checks.md`).

**Created:** 2026-11-29 (William Emerison Six <billsix@gmail.com>) · **Done:**
2026-11-29

**Follow-up done alongside:**
`tasks/archive/2026/11/29/improve-3d-projection-rejection-figures.md`

The three hand-typed reference cards at the front of the book
(`book/docs/cheat-sheet-gn.rst`, `cheat-sheet-2d.rst`, `cheat-sheet-3d.rst`; about 770
lines of LaTeX) were replaced by:

- **eighteen reference notebooks**, `notebooks/reference-<operation>.py`, the book's
  appendix (the last toctree of `book/docs/index.rst`; lettered appendices A–R in the
  PDF);
- **one reference card**, `book/docs/reference-card.rst`, before Part I: a table with a
  row per operation (its name linking to its notebook, its form in every dimension, the
  gacalc call).

What this kind of notebook is, and its rules:
`tasks/reference/demo-and-book-notebooks.md` ("Three kinds, by role"). Where the card
and the appendix sit in the book: `tasks/reference/book-outline.md` ("Current reading
order").

## The request (2026-11-29, paraphrased)

The maintainer asked whether the cheat sheets could be rewritten as Jupyter notebooks,
one topic each. A notebook shows the high-level operation, coordinate-free where
possible, then a plot or several, then a symbolic representation in coordinates for the
student to look up, per type. The notebooks go in an appendix and are linked to. The
book itself drives the intuition and the proofs and links to a notebook on occasion; the
notebooks show how to use an operation and what its coordinate implementation is.

## Decisions

William Emerison Six <billsix@gmail.com>, 2026-11-29, in the order they were made:

1. One notebook per operation, with a plane section and a space section, not separate 2D
   and 3D notebooks.
2. The three cards are replaced by a one-page index table; they are not kept alongside
   the notebooks.
3. Figures are ePiX, like the book's, not matplotlib.
4. Start with a one-notebook pilot (projection and rejection), then review it.
5. At the pilot review: the template is right as it stands; different vector letters for
   the plane and for space are acceptable; a real PDF appendix is part of this task; the
   figure-drawing code is hidden from the page, by a cell tag (the agent's
   recommendation over a helper module: the code stays in the notebook for a reader who
   runs it, and a picture is extracted into `gacalc.epixscene` only when it repeats).
6. Better space figures became a follow-up task, done on the same branch.
7. Committing was authorized for this work, on the branch
   `reference-notebooks-per-operation`.
8. **The Part IV explorations stay as they are.** The first answer was to fold the
   overlapping ones into the reference notebooks. On reading them, the agent did not
   remove or cut any: the eleven are a linked sequence of lessons (each points to the
   next; `proofs/GacalcProofs/Lagrange.lean` and a comment in `src/gacalc/base.py` cite
   `displayg2areas.py` and `displayg3measures.py`; `displaymv.py` is the model of
   `tasks/reference/book-notebook-teaching-style.md`), and they argue their results
   where a reference notebook only states them. The maintainer confirmed: "leave the
   explorations as they are".

The agent's choices, not the maintainer's:

- **File names** `reference-<operation>.py`; **no new Lean theorems**, as with the
  cards, since the notebooks add no new math.
- **The card stays at the front**, where the old cards were, since it is the page to
  scan; only the notebooks are the appendix.
- **Space vectors are `p`, `q`, `w`** in every notebook (the pilot first used `v`; the
  plane needs `v` as its own third vector).
- **Three identities the explorations hold were added to the reference notebooks**,
  which lacked them: the squares of the cosine and the sine add to 1
  (`reference-angle-area-volume.py`), and the basis cross products and the scalar triple
  product (`reference-cross-product.py`).

## What was done

- **The notebooks.** Geometric product, grade projection, reverse, magnitude, inverse,
  dot product, wedge product, cross product, angle/area/volume and the unit bivector,
  projection and rejection, reflection, rotation, dual, scaling and translation,
  reciprocal frame, scalar product and contractions, even and odd parts, exponential.
  Each opens with the form in every dimension and the gacalc call, has a section for the
  plane and one for space with a subsection per kind of argument (formula, call on
  symbolic values, computed coordinates, figure), and ends with "Taught in" links
  carried over from the cards.
- **Hand-written forms are checked, not trusted.** Where a card's row said more than
  gacalc's output (one number times a vector; twice the projection minus the vector;
  `(w · p) * q − (w · q) * p`), the notebook states it and shows its difference from the
  computed value with `show_difference`.
- **Coordinates too long to look up are not printed:** projection onto a general plane
  (fourteen lines), reflection in a general plane, and a rotation from one vector to
  another in space. Each says so and checks the call against a shorter form.
- **No figure** for the operations that only sort terms: grade projection, the reverse,
  the scalar product and contractions, even and odd parts, and the exponential (which
  points to the rotation notebook's figures).
- **Figure cells are tagged `remove-input`.** `hide-input` collapsed the code in the
  HTML, but the PDF still printed it, so the agreed fallback was used.
- **The PDF has chapters and a lettered appendix.** The root page's two headings became
  rubrics, so every toctree page is a chapter (before, the whole book was sections of
  one chapter, "How the results build on each other"), and a raw `\appendix` precedes
  the last toctree. The PDF went from 652 to about 800 pages: the 18 appendices are
  about 110 of them, and the rest is each chapter now starting on a new page.
  `displayrotations.py` has three top-level headings, so it is three chapters; that
  predates this task and was not changed.
- **Coverage.** Every formula on the three cards is in a notebook, read section by
  section against the cards as they were at `49bf0ee`. The one thing not carried over as
  its own row is the grades of a single vector (`⟨a⟩₀ = 0`, `⟨a⟩₁ = a`), which the "any
  multivector" cells of the grade-projection notebook show.
- **Docs.** `tasks/reference/book-outline.md`,
  `tasks/reference/demo-and-book-notebooks.md`, `notebooks/README.md`, `CLAUDE.md` (the
  `notebooks/` entry), `CHANGELOG.md` (the two new `frame_scene` helpers) and
  `tasks/archive/2026/12/01/one-dimension-teach-plotting-from-scratch.md` (which cited
  the cards for `eq-mx-plus-b`).

## Findings worth keeping

- **Cost.** Every symbolic step with the graded `g2` / `g3` classes takes under half a
  second; a notebook executes in 5 to 10 s. The whole book builds in about 10 minutes.
- **The kernel imports the installed gacalc, not `src/`.** A notebook run in the image
  without `uv pip install -e .` first (which `entrypoint/docs.sh` does) uses the copy
  baked into the image, so a helper just added to `src/gacalc/epixscene/` is missing.
- **Labels need hand placement** to stay clear of the basis-vector labels;
  `scene_around(basis=False)` drops those when a figure has three labels of its own.
- **From the shared `CAMERA`, a vector near `(0.5, −1, 2)` projects onto the `e_3`
  axis** and reads as vertical; choose plot values that tilt a normal away from it.
- **A bare `git commit` after `git commit -- <paths>` takes everything still staged.**
  The archive commit of the follow-up task first swept in three staged notebooks; it was
  redone with paths.
- **Predates this task, not touched:** the docs build logs
  `Undefined substitution referenced: "A"` for the docstring of `MultiVectorBase.exp`,
  and "more than one target found for cross-reference 'InvertibleFunction'" for
  `Frame.to_invertible_function`.

## Verification

`entrypoint/format.sh`, `pyright notebooks/` and `pytest -m "not slow"` passed in the
container, and `entrypoint/docs.sh` built the HTML and the PDF with 0 equations or
tables too wide and 0 boxes too tall (2026-11-29, on the finished tree). Every figure
was looked at as rendered; the reference card and an appendix chapter were read in the
PDF.
