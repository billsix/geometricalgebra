# "Geometry 2" — book outline & writing guide

**What this is:** the content structure for gacalc's book — the chapter/section flow and
the pedagogical principles that govern the writing. A **living reference doc**, separate
from `book-and-docs-pipeline.md` (the build mechanics). The book is written

**outline-first**: this doc is the skeleton; prose, graphs, and notebooks fill in later,
and sections may be written **out of order** (section 3 before section 1 is fine), with
**blank placeholder documents** standing in until then.

**Companion:** `tasks/reference/openstax-math-pedagogy.md` is the evidence base for the
principles below — how four OpenStax math books handle explanation, worked examples,
exercise structure, repetition, the settled-result/black-box grammar, and
print-and-draw. Consult it when writing a section; its §10–11 translate the survey into
concrete recommendations for this book (including a rebuilt "dot product" section).

**Status:** first synthesized from the maintainer's semi-ordered ideas (2026-08-02);
restructured 2026-11-09 (William Emerison Six <billsix@gmail.com>, answering the
questions of `tasks/review/2026/11/08/repo-review.md`). The rotate → geometric-product →
projection → reflection spine and the 2D-then-3D split are the maintainer's **explicit**
ordering. The placement of everything else (sets, number lines, relative graph paper,
orthogonal, the dual, the formal-algebra definition) was inferred and is open for the
maintainer to reorder. The maintainer's raw ideas are preserved verbatim in the
appendix.

**Current reading order** (`book/docs/index.rst`: an unnumbered "Reference card"
toctree, the captioned, numbered parts, the API reference, then the appendix):

- **Reference card** (before Part I; not a lesson): `book/docs/reference-card.rst`, one
  page. A table with a row per operation: its name, its form in every dimension 𝒢ₙ, and
  the gacalc call. Each name links to that operation's reference notebook in the
  appendix. When an operation is added, add its row and its notebook together.
- **Appendix — From coordinates to the definition** (William Emerison Six
  <billsix@gmail.com>, 2026-12-31; draft): one page per Lean chain, today
  `wedge-from-the-definition`. A page starts at the calculation in coordinates the
  student knows and ends at Hestenes' one line, so it is the Lean chain read from its
  last step to its first, and its `aligned` block has one `&=` line per idea, with the
  words of the Lean step's comment at the right. The Lean stays as written, from the
  definition down. The notebook computes the same lines in the same order. Parts I to
  III do not use these pages.
- **Appendix — Reference notebooks** (last; not lessons): eighteen notebooks,
  `notebooks/reference-<operation>.py`, one operation each: geometric product, grade
  projection, reverse, magnitude, inverse, dot product, wedge product, cross product,
  angle/area/volume, projection and rejection, reflection, rotation, dual, scaling and
  translation, reciprocal frame, scalar product and contractions, even and odd parts,
  exponential. Each has a section for the plane and one for space and, per kind of
  argument (vectors, a bivector, a trivector, a versor): the formula, the gacalc call,
  the coordinates the call computes on symbolic values, and an ePiX figure. Each ends
  with "Taught in" links (`{doc}` / `{eq}`) to the pages that teach it, so it can show
  results before the book reaches them without breaking the teaching order. The three
  operations the book does not teach (scalar product and contractions, even and odd
  parts, the exponential) link to the API reference instead. When a page adds or
  relabels a formula an operation's notebook cites, update the notebook. Rules for this
  kind of notebook: `tasks/reference/demo-and-book-notebooks.md`. They replaced three
  hand-written reference cards
  (`tasks/archive/2026/11/20/book-formula-cheat-sheets-2d-3d.md`,
  `tasks/archive/2026/11/22/cheat-sheet-gn-section-and-explicit-names.md`), whose
  coordinate rows had to be checked against gacalc by a one-time script; a notebook's
  coordinates are gacalc's own output.
- **In the PDF** every page of a toctree is a chapter, and the reference notebooks are
  lettered appendices: the two headings on the root page are rubrics, not sections
  (under a section, every page became a section of that one chapter), and a raw
  `\appendix` precedes the two appendix toctrees.
- **Part I — The plane:** hook, the preview `notebooks/preview-moving-a-triangle` (a
  notebook that is a page by itself), canonical-form, notation, one-dimension,
  multiplication, trigonometry, sets, vectors-as-number-lines, vector-addition,
  geometry-from-vectors, rotate (proof pages `proof-rotate`,
  `proof-rotate-from-a-to-b`), plotting-a-table, geometric-product,
  rotation-graph-paper, relative-graph-paper, projection (`proof-projection`),
  product-from-projection (`rotation-from-vectors`), reflection, orthogonal, dual,
  defining-g2, levels-of-abstraction, interactive-calculator.
- **Part II — Space:** three-dimensions, blade-square-sign, projection-rejection-3d
  (`proof-projection-3d`, `proof-cross`), dual-3d, reflection-3d, frames-qr
  (`proof-reciprocal-frame`), angle-in-any-dimension.
- **Part III — The 2D Bootstrap:** the six `bootstrap-*` pages (see "Part III" below).
- **Part IV — Explorations:** the eleven `notebooks/display*.py`.
- **Reference:** api.

**Decisions of 2026-11-09** (the maintainer):

1. **The geometric product is met twice, and the two routes agree.** `geometric-product`
   finds it from rotation (the 90° turn is multiplication by `e₁₂`).
   `product-from-projection`, right after `projection`, builds it from the projection
   and rejection of `proof-projection`: `a * b = |a| * (b'_1 + b'_2 * e₁₂)`, with `b'`
   where `b` lands once `a` is rotated onto the `e_1` axis. Lean:
   `G2.mul_eq_magnitude_smul_alignNB` (`NaturalBasis2D.lean`). This fulfils
   `proof-projection`'s promise to build the product from projection, and
   `rotation-from-vectors`, which relies on `a * b = a·b + a∧b`, hangs off it.
2. **`blade-square-sign` and `levels-of-abstraction` sit after `defining-g2`**, where
   blades, grades and the reverse are defined. `blade-square-sign` is a general-n sign
   argument (grades 1–5), so it moved whole to Part II, right after `three-dimensions`,
   rather than being split.
3. **Part I has no 3D material.** `proof-projection`'s 3D section is its own Part II
   proof page, `proof-projection-3d` (with its notebook), and `levels-of-abstraction`'s
   𝒢₃ cells moved to the `three-dimensions` notebook.
4. **No page has had the maintainer's voice pass**, so every agent-written page carries
   the "agent-drafted" note until it does.
5. **Vectors are written the way gacalc's output typesets them** (William Emerison Six
   <billsix@gmail.com>, 2026-11-17, replacing plain `e_1` and `\vec{a}`): a vector
   `\vec{\mathbf{a}}`, a basis vector `\vec{\mathbf{e}}_1`, a bivector
   `\mathbf{e}_{12}`; the rule is in `CLAUDE.md` › "Math notation for readers".

## Pedagogical principles (the through-line — these govern every section)

- **Open with a preview that shows and does not explain** (William Emerison Six
  <billsix@gmail.com>, 2026-12-15: "set as an intro so that the students can get
  motivation for what they will learn, with no explanations of how").
  `notebooks/preview-moving-a-triangle.py`, right after `hook`, slides, turns and
  stretches a right triangle drawn on the graph paper its legs rule, and measures what
  each step keeps. Its code cells are hidden on the page.

- **The parallelogram is the cell of relative graph paper** (William Emerison Six
  <billsix@gmail.com>, 2026-12-15: "the parallelogram is the relative graph paper! By
  showing graph paper embedded in graph paper, it should be very clear why the
  parallelogram is so important!"). Figures that move a shape draw the shape's own sheet
  over the standard one, with one cell shaded.

- **"Volume change", not "determinant"** (William Emerison Six <billsix@gmail.com>,
  2026-12-15). The number a linear step multiplies every area (in space, every volume)
  by is called the **volume change**. When the book later gives it the name
  "determinant", it presents it as a function that measures volume change, read as a
  verb ("how much does this step change volume?"), not as a test ("if the determinant is
  0, the vectors are dependent"), which the maintainer finds the less useful first
  reading.

- **Grab attention first, then keep them engaged.** Open with something exciting; order
  topics to *sustain* excitement, not to be logically tidy. Engagement drives the
  sequence — this is the top priority for the whole book.

- **Relate everything to what they already know** — geometry, Algebra 2, precalculus.
  Reference OpenStax proofs/definitions. New objects are introduced as *names for things
  they have already seen implicitly*.

- **Coordinate-free is the destination; coordinates are scaffolding.** The goal is
  students *using* coordinate-free representations. But **for teaching and proofs we
  reduce to coordinates.** Structurally: main documents highlight the coordinate-free
  *uses*; *proofs* live in separate `.rst` documents; *coordinate calculations* live in
  notebooks.

  - **Early on, a coordinate-free statement alone is not enough — put the coordinate
    form next to it** (William Emerison Six <billsix@gmail.com>, 2026-10-08, verbatim):
    *"Especially early on in the book, proofs via coordinates are desirable, rather than
    let's say, stating just that composition of 2D rotations is commutative. You can
    absolutely state that and prove that, but also, show the equivalence by way of
    coordinates. Obviously, as the book moves towards coordinate free, that should
    stop."* So in Part I a result appears twice: the statement (and its proof, where the
    book proves it) **and** a coordinate verification the reader can check by hand or
    run in the page's notebook — in the prose when it is a few lines, in the companion
    notebook (sympy, symbolic coordinates, both sides simplified to equal) when it is
    longer, and the Lean theorem cited by name beside it.
  - **Where the coordinate half stops (the taper, decided 2026-10-09):** it runs through
    vector addition (§D) and the rotate → geometric-product → projection/reflection
    spine (§E–F). It is dropped from `blade-square-sign` (a general-`n` sign argument,
    inherently coordinate-free), `dual` and `defining-g2` (§G–H), and all of Part II. A
    page past the taper states and proves; it does not re-verify in coordinates.
  - **The pattern** is `notebooks/levels-of-abstraction.py` (coordinate → fixed-grade →
    coordinate-free, all proved equal); the proof-page instances are
    `proof-rotate-from-a-to-b.rst` + `notebooks/proof-rotate-from-a-to-b.py` (rotations
    commute, by hand and by sympy, citing `rotPlane_comm`/`rot_comm`) and
    `proof-projection.rst` + `notebooks/proof-projection.py`.

- **An operation keeps one name; the book gives simple versions first and replaces them
  with general ones later** (William Emerison Six <billsix@gmail.com>, 2026-11-16).

  - **One name per operation.** Every formula that gives a projection is written
    `\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})` (projection of `x` onto
    `a`), and every one that gives a rejection
    `\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})`, whatever method produced
    it. Don't introduce a new letter for a new method of computing the same thing.
  - **Several versions, each a labeled equation.** The book will have several versions
    of one operation: reduction to the natural basis, coordinates, `(b · a) * a⁻¹`, and
    later the blade form `(A · B) * B⁻¹`. Each is a labelled `.. math::` equation.
    **Wherever the operation is used, cite the version used with `` :eq:`label`  ``**,
    so the reader can see which formula the step depends on.
  - **Vector versions are simple versions, not definitions.** gacalc and Hestenes define
    projection and rejection for any multivector onto a blade (`MultiVectorBase.project`
    / `reject` in `src/gacalc/base.py`, `P_B(A) = (A · B) * B⁻¹`). An early page states
    the version for vectors as the case a reader can draw, and does not call it *the*
    definition. A later chapter that gives a more general version (onto a plane, for a
    bivector) says which equation it replaces and cites it.
  - **A base case keeps the operation's name.** A general operation is often built from
    a special case of itself, as recursion builds on a base case. Rotation by `π/2`
    comes before rotation by `θ`: `R_θ(x) = cos(θ) * x + sin(θ) * R_{π/2}(x)`.
    Projection onto `e₁` ("keep the first coordinate") comes before projection onto `a`:
    `proj_a = (R_a^{e₁})⁻¹ ∘ proj_{e₁} ∘ R_a^{e₁}`. The base case is the same operation
    with a particular argument, so it takes the same name (`R_{π/2}(x)`, `proj_{e₁}(x)`,
    `rej_{e₁}(x)`), never a new letter. Its formula is stated directly
    (`proj_{e₁}(x) = x₁ * e₁`), as a labelled equation the general case cites. The
    pattern and its instances across the book are in
    `tasks/reference/reduction-to-natural-basis.md` ("Base case, then general case").
  - **Results built on a named operation are named as results, not definitions.** For
    example, `a · b = a * proj_a(b)`, `a ∧ b = a * rej_a(b)`, and the mirror forms
    `b * proj_b(a) = a · b` and `b * rej_b(a) = −(a ∧ b)` are identities stated about
    the product. They are not new definitions of dot and wedge.

- **Canonical form over decimals.** `1 + √2` is the answer. Decimal approximation is
  outside scope — a waste of attention that focuses on the wrong thing; if one is ever
  needed, let the computer/calculator produce it. Say this early (a candidate for an
  early linked `.rst`).

- **θ is a property, not an unknown to solve for.** We *show* θ but rarely compute it;
  there's little iteration here, unlike plotting. Emphasize we're describing structure,
  not crunching numbers.

## Structural conventions

- **Two halves: 2D first, 3D second.** The entire first half stays in 2D; 3D is the
  second half (fleshed out much later).
- **Three media, interwoven:** prose (narrative), graphs/pictures (intuition), and
  notebooks (the coordinate calculations, defined later and referenced from the prose).
- **Proofs → separate `.rst`; uses → main docs; calculations → notebooks.**
- **A companion notebook works its page's derivation with set values, drawn, and checks
  it one result per cell** (William Emerison Six <billsix@gmail.com>, 2026-11-16; the
  model is the Part III notebooks `notebooks/bootstrap-*.py`).
  - **Symbolic the whole time** (William Emerison Six <billsix@gmail.com>, 2026-11-17).
    Every step is computed with symbolic coordinates, so each displayed result is a
    formula for every input, and one set of checks covers all vectors (no separate
    worked-example and "for all vectors" sections). Numbers appear in one plot-values
    cell, a list of `(symbol, number)` pairs, and are used only to draw the figures,
    through `gacalc.nbdisplay.at_values`. A step a figure draws gets an "At the plot
    values:" cell after its formula; nothing else does.
  - **Each derivation step** is shown as the cell's output and drawn with a **live
    ePiX** figure in its own cell. Use `src/gacalc/epixscene/bootstrap_live.py`
    `scene_around`, which fits whatever points it is given, so changed values still
    frame. Labels follow the usual figure rules: every argument by keyword, each label
    in the colour of what it labels, and a number in a label is computed at the plot
    values, never typed. The helper gives every live figure the same opaque `#f2f2f2`
    background as the prebuilt ones. matplotlib isn't used in the book's notebooks.
  - **Checks sit beside what they check, and are equalities.** A check reads left = … =
    right, as a written proof does (`show_equal(left_name, left, right, right_name)`),
    never a difference equal to `0`. Show each side's own cell first when the reader has
    not seen it. Several facts mean several checks. Don't print a list of differences,
    don't use an `assert` or `==` (they show nothing), and don't put a closing section
    of checks after unrelated material. This is the symbolic-Python form the three-forms
    rule in `CLAUDE.md` asks for.
  - **Build only on what came before:** every construction uses results taught earlier,
    and rotations come from the ones the book built (`Vector.rotate`,
    `rotation_from_to`). `tasks/reference/teaching-order-and-dependencies.md` has the
    rule, the teaching order and the graph (`book/docs/proof-dependencies.dot`: one box
    per page on the first page, every result on the `proof-dependencies` page).
  - The page keeps its own LaTeX derivation, so the PDF reads on its own. The notebook
    repeats the steps with numbers and pictures.
  - **The teaching voice inside that structure** (one idea per cell, start from known
    algebra, justified chains, `show_mult` tables, prose math as LaTeX, what to avoid)
    is in `tasks/reference/book-notebook-teaching-style.md`.
- **Important-early content can be hoisted:** if something matters early but breaks the
  flow, give it its own `.rst` and link it early.
- **Write out of order; use placeholders.** This outline is the fixed structure; blank
  placeholder `.rst`/notebooks stand in for unwritten sections so any section can be
  drafted first.

## Notation & prose conventions for proof pages (William Emerison Six <billsix@gmail.com>, 2026-10-08)

These came out of reworking `proof-projection.rst`; apply them to every proof page.

- **Default to :math:`\theta` for an angle.** Use `\theta` as the standing symbol for a
  rotation angle (the amount you turn by), in prose, figures, and notebooks alike — not
  `\varphi`/`\phi`/etc. When a *second*, distinct angle must coexist, follow
  `proof-rotate.rst`: `\beta` is a vector's own pre-existing standing angle, `\theta`
  the rotation applied to it. (The `.xp`/ePiX figure labels must match the prose — e.g.
  `nb2` draws `r"$\theta$"`.)

- **Build each step on a tool already defined — never drop unexplained machinery.** When
  a derivation needs an earlier result (the rotation from `proof-rotate.rst`, say),
  *re-state that function and substitute into it* so the reader sees where the formula
  comes from. Do **not** introduce a bare matrix / closed form "out of nowhere" and
  assert it is the rotation. Worked instance: `proof-projection.rst` writes the
  natural-basis rotation as `R_{−θ}(x)` using the chapter-ending formula of
  `proof-rotate.rst`, then plugs in `cos(−θ)=b_1/|b|`, `sin(−θ)=−b_2/|b|` — reusing even
  the "we never need the angle itself, only its cosine and sine" trick that chapter
  established.

- **Name a transform by what it does, from → to, as subscript and superscript:**
  `R_a^b(x)` is the rotation from `a`'s direction to `b`'s, the from/to labeling of
  *Model View Projection* (`ch02.rst`). All function notation is in
  `tasks/reference/function-notation.md`.

- **Chain transforms with function composition (`∘`, read right-to-left), not nested
  parentheses — "compose, don't nest."** Write
  `proj_a = (R_a^{e_1})⁻¹ ∘ proj_{e_1} ∘ R_a^{e_1}`. **Write the undo-step as the
  explicit inverse of the step it undoes** (`(R_a^{e_1})⁻¹`, not `R_{e_1}^a`, even
  though they are equal): the reader must see at a glance that the last map applied is
  the first map inverted. This mirrors the library's own `compose([...])` / `@`
  (`compose([f, g])` is `f ∘ g`, last applied first — `src/gacalc/functions.py`).

- **Match the algebra's symbols to the diagram beside it.** When prose or algebra sits
  next to a figure and explains it, use **the figure's own variable names** — not names
  carried in from a source proof (e.g. *Model View Projection*) or an earlier section's
  proof. The reader is looking at the picture; the symbols must line up with it. The
  book's standing names for vectors are `\vec{\mathbf{a}}`, `\vec{\mathbf{b}}`,
  `\vec{\mathbf{v}}` (not `\vec{v_1}`/`\vec{v_2}`). If a diagram and its algebra
  genuinely need different symbols, change the **diagram** to match, not the reverse.
  (Origin: `rotate.rst` had imported *MVP*'s `\vec{v_1}`/`\vec{v_2}` for the from→to
  definition while its diagram `rotate-goal` and the whole book use `\vec{a}`/`\vec{b}`;
  fixed 2026-10-08.)

<!-- notation-rule: begin -->

- **Parentheses apply, `*` multiplies, every angle is named** (the maintainer,
  2026-10-08/09; the standing rule and its exemptions are `CLAUDE.md` › "Math notation
  for readers"). In every page, figure label and notebook: `\cos(\theta)` never
  `\cos\theta`; an explicit `*` on every product, scalar or geometric —
  `r * (\cos(\theta), \sin(\theta))`, `\cos(\theta) * \vec{\mathbf{a}}`,
  `\vec{\mathbf{a}} * \mathbf{e}_{12}`, `e_1 * e_2` — as a literal `*` in math mode, so
  the typeset math reads like the code; and never an unnamed angle
  (`\sin(\theta) = a_2/|a|`, not `\sin = a_2/|a|`).

<!-- notation-rule: end -->

- **Coordinates are `a_1`, `a_2` (and `a_3`), never `a_{x}`, `a_{y}`, `a_{z}`** (the
  maintainer, 2026-10-08; swept 2026-10-09). The subscript names the basis vector the
  number multiplies (`a = a_1 * e_1 + a_2 * e_2`) and survives 3D and 𝒢ₙ; a coordinate
  is a scalar, so it carries no arrow or bold (`\vec{\mathbf{a}}` is the vector, `a_1`
  its number; primes carry over, `b'_2`). Introduced in `vectors-as-number-lines.rst` ›
  "How we write coordinates", which bridges from the reader's `(x, y)` ordered pairs
  (OpenStax *Algebra 1*, Unit 1 "Find Coordinates") and `⟨a, b⟩` / `a i + b j` (OpenStax
  *Precalculus 2e* §8.8 "Vectors"). Code cells still read `.x`/`.y` (the public API,
  kept on purpose); the page says so once. The axis *names* stay ("the `e_1` axis",
  "keep the first coordinate") — `tasks/reference/function-notation.md`. The sweep's
  discovery grep and codemod are recorded in
  `tasks/archive/2026/10/09/coordinate-subscripts-indices-not-xyz.md` (the scripts
  themselves were one-shot and removed at archive; `git log` recovers them).
- **Displayed equations are numbered, TeX-style, and cited by number** (the maintainer,
  2026-10-08; wired 2026-10-09). `conf.py` sets `math_number_all = True` (every
  `.. math::` block and notebook `$$ … $$` gets a number in HTML and PDF) with
  `numfig`/`math_numfig` so the number is per-chapter `(2.3)` once sections are numbered
  (the `:numbered:` toctree from the page/section-number work). Give an equation a
  `:label:` **only when prose refers back to it**, named `eq-<page>-<what>` (e.g.
  `eq-rotate-formula`, the rotation formula of `proof-rotate.rst`), and cite it with the
  `:eq:` role, which renders the number as a cross-document link in both builders
  (verified: `geometric-product.rst` and `proof-rotate-from-a-to-b.rst` cite
  `proof-rotate`'s formula). A multi-line derivation written as one `aligned` block
  takes a single number, not one per line. Record:
  `tasks/archive/2026/10/09/number-equations-with-labels.md`.
- **A Part I proof page states the result, proves it, then verifies it in coordinates**
  (2026-10-09; the rule and its taper are under "Coordinate-free is the destination"
  above). In the prose when the check is a few lines (vector addition commutes because
  `(a_1 + b_1, a_2 + b_2) = (b_1 + a_1, b_2 + a_2)`), otherwise in the page's companion
  notebook (`notebooks/proof-<name>.py`, sympy with symbolic coordinates), and cite the
  Lean theorem by name next to it so the three forms sit together.

## File layout (scaffolded 2026-08-02)

The skeleton exists: one `book/docs/<name>.rst` prose page per section, reading order in
`book/docs/index.rst` (rearrange there — no renames needed). Sections whose payoff is
*running gacalc* also get a companion **percent-format notebook** at
`notebooks/<name>.py`, executed into the book by myst_nb (`docs.sh` converts it to
`book/docs/notebooks/<name>.ipynb`, a gitignored build artifact). The **proof pages** —
`proof-rotate.rst`, `proof-rotate-from-a-to-b.rst` (rotate a's direction onto b's by
reduction to the natural basis; added 2026-10-08), `proof-projection.rst`, and in Part
II `proof-projection-3d.rst` and `proof-cross.rst` (both under
`projection-rejection-3d`) — are separate pages linked from their chapter's toctree, not
the main one. Each has a companion notebook, `notebooks/proof-<name>.py`, holding the
page's coordinate checks. `rotation-from-vectors.rst` (child of
`product-from-projection` since 2026-11-09; added 2026-10-19) is the **angle-free**
companion to the angle-based `proof-rotate-from-a-to-b`: the product of two vectors *is*
the rotation from one to the other, with no angle named (the geometric-product route
`â * b̂`, the project/reject route, and
`versor_from_vectors`/`versor_rotation`/`projection_rotation`), citing the existing Lean
(`fullAngleRotorFromTo_carry`, `projRotation_*`); it has a companion notebook
`notebooks/rotation-from-vectors.py`.

- **Prose + companion notebook** (gacalc + sympy/plot): canonical-form, notation,
  one-dimension, vectors-as-number-lines, relative-graph-paper, vector-addition,
  geometry-from-vectors, rotate, plotting-a-table, geometric-product, projection,
  product-from-projection, reflection, orthogonal, dual, defining-g2,
  levels-of-abstraction, three-dimensions, projection-rejection-3d, frames-qr
  (`frame-qr-2d`, `frame-qr-3d`), angle-in-any-dimension, and the proof pages
  `proof-rotate`, `proof-rotate-from-a-to-b`, `proof-projection`, `proof-projection-3d`,
  `proof-cross`, `rotation-from-vectors`.
- **Prose only** (for now): hook, multiplication, trigonometry, sets,
  interactive-calculator, blade-square-sign.
- **Prose + ePiX figures, no companion notebook** (a conceptual page, not a notebook
  stub): `rotation-graph-paper` (in the toctree after `geometric-product`), the
  "rotation is turning the graph paper" picture built from the
  `graphpaper1`–`graphpaper5` sequence (added 2026-10-11). `relative-graph-paper`
  follows it, after `rotate`, because its composition is a rotation then a translate
  (modelviewprojection's rotate-and-translate sequence), and it carries the
  turn-then-slide readings, so `rotation-graph-paper` has no companion notebook of its
  own (William Emerison Six <billsix@gmail.com>, 2026-11-20).

Every companion notebook is filled in; none is a `1 + 1` stub any longer. The list of
all notebooks, by kind, is `notebooks/README.md`. Every notebook is fully typed Python
(`CLAUDE.md` › "Coding standard (Python)").

## Part I — Two dimensions (first half)

*The E→F spine (rotate → geometric product → projection → reflection) is the
maintainer's explicit order. Sections A–D and G–I placement is inferred — reorder
freely.*

> **Non-circularity note (the bootstrap arc).** "Define rotate like MVP, then from
> rotate define the geometric product" (§E) would be circular if "rotate" meant the
> versor sandwich or the vector→vector MVP rotate — both presuppose the product. The
> **non-circular foundation under this spine is the three elementary coordinate-plane
> rotations** `rotXY`/`rotXZ`/`rotYZ` (high-school 2-D rotations on a vector's
> components — not versors, not the MVP rotate). From them, **reduction to the natural
> basis** derives project/reject, and then the geometric product, cross, dot, wedge; the
> MVP "general rotate" is then **(re)defined from project/reject**. So the rigorous
> order is **plane rotations → project/reject → product → general rotate**, even though
> the book *presents* it rotate-first for motivation. Full arc
>
> - the machine-checked proofs: `tasks/reference/reduction-to-natural-basis.md`.

**A. Hook & framing (grab attention)**

- Open with exciting pictures: **rotation, projection, reflection** — what the book will
  let them do.
- State the **canonical-form-over-decimals** stance up front (candidate for an early
  linked `.rst`).

**B. 1D warm-up — `m * x + b`**

- One dimension first: `m * x + b`, **input value on the left, output value on the
  right**, on **overlaid graph paper**, with vectors **showing implicitly what's
  happening**. As built (2026-12-01,
  `tasks/archive/2026/12/01/one-dimension-teach-plotting-from-scratch.md`): a table,
  each row as dots on two number lines, the stacked rows and the head-tilt ("up" as a
  choice), then the scale and translate as relative number lines, one per step; the
  quarter turn that plots the table is on `plotting-a-table`.

**C. Review of familiar math (relate to what they know)**

- Multiplication across the number types they grew up with — integers, signed integers,
  fractions, exponents — as a warm-up to "multiplication can mean different things."
- Geometry / precalc / Algebra 2 examples with several constants. **Define sine and
  cosine from geometry**, then how precalc extends them. Projection can be previewed
  here. Reference OpenStax.
- **Sets and their notation** — integers, fractions, etc.; what the notation means.

**D. Vectors as relative number lines, and relative graph paper**

- A **vector is a relative number line** — draw it graphically as a number line.
- **Two vectors make relative graph paper** (kept at 90° for most of the book). Plot on
  it; give coordinates for both. Discuss the **natural basis**. Its real-world purpose,
  concisely: a **ruler only has meaning relative to something else** — maybe a picture
  of a ruler at an angle.
- **Vector addition** — pictures, in 2D only to start.
- **Geometry from vectors** (`geometry-from-vectors`, right after vector-addition;
  William Emerison Six <billsix@gmail.com>, 2026-11-21): a high-school textbook's
  points, segments, rays, lines, midpoints and polygons, each **built** from vectors
  (the textbook names stay, as names for sets of vectors). Angle, perpendicular,
  parallel and area follow in `product-from-projection`'s last section, once the dot and
  wedge exist. This makes appendix item 22's "look in geometry textbooks" concrete; the
  survey of the textbook's objects is `tasks/reference/high-school-geometry-objects.md`.

**E. Rotate → the geometric product → its action** *(the maintainer's explicit spine)*

- **Define rotate like MVP:** not by an angle, but **from the direction of vec 1 to vec
  2**, and **magnitudes don't matter**.
- **From rotate, define the geometric product.** Show that a product of **three
  factors** stays ordinary — you never have to form a fraction, because you *order* the
  operations so the division resolves cleanly. **Cracker example (the maintainer):** a
  6-pack costs 5¢, so one cracker is `5/6` of a cent — but pennies aren't divisible, and
  none of that matters if you're buying 12. Keep `6` and `5` whole and compute
  `12 * 6⁻¹ * 5`: `12 * 6⁻¹` resolves to `2`, then `* 5 = 10¢` — no `5/6` ever appears.
  The same discipline (keep things exact; order the multiplications so they resolve)
  carries into the geometric product. Ties back to **canonical-form-over-decimals**
  above.
- Show the **geometric product produces a description of a rotation — an action**, not
  just a number.
- After the **precalculus-level proof of rotate** (which is what defined the geometric
  product), **redefine rotate in terms of the geometric product** where reasonable — OK
  to reduce to coordinates for this.

**F. Projection and reflection (built on rotate)** *(explicit: after E)*

- **Projection:** rotate, then take the components. Show **in coordinates** that the
  geometric-product implementation is equivalent.
- **Reflection:** same treatment.

**G. More 2D structure** *(placement inferred)*

- **Orthogonal** — define it, related to angles; relate to what they know.
- **The dual.**

**H. The formal algebra — "the boring work" (after attention is grabbed)** *(the
maintainer: explicitly after the hook)*

- Define the algebra properly. Look at how **geometry textbooks** define things.
  **Explain G.** Explain that the basis blades are **constants**. Rules for **addition,
  subtraction, multiplication**. Explain **resolving** — how `e₁ e₂` resolve when we
  plot. Show a picture of **how geometry denoted the same idea implicitly in notation**,
  whereas now we have **a mathematical object that names direction explicitly** (no
  longer implicit in the notation we interpret to plot).

**I. An interactive, calculator-like tool**

- Build something they can see that **works like their graphing calculator**, showing
  each of **vector addition, rotate, translate**.
- Reinforce: **θ is shown but not solved for**; we don't iterate much, unlike plotting.

## Part II — Three dimensions (second half)

*Under-developed by the maintainer's own account; what exists is listed in "Current
reading order".*

- **Restart from the geometric product** (`three-dimensions`, whose notebook checks the
  dot/wedge split in 𝒢₃), then the general-n sign of a blade's square
  (`blade-square-sign`), then **projection and rejection** in 3D
  (`projection-rejection-3d`, with `proof-projection-3d` and the cross product by
  reduction, `proof-cross`), then frames and QR (`frames-qr`), then the angle between
  two vectors of any dimension, defined by a right triangle, with the dot and wedge
  formulas proved from it (`angle-in-any-dimension`).

## Part III — The 2D Bootstrap (end of the book)

A short, proof-forward run of the whole 2D arc, added 2026-11-15: six `bootstrap-*.rst`
pages, each with a companion notebook `notebooks/bootstrap-*.py` and ePiX figures
(`boot_*`, plus the projection chapter's `sp*`). The steps are rotation → projection →
rotation from projection → the product → projection through the product → rotation
through the product. Minimal prose, every proof shown, every Lean theorem cited,
deliberate duplication of Part I. The six pages, their Lean, and the decisions:
`tasks/reference/reduction-to-natural-basis.md` ("The 2D bootstrap in the book").
Equation labels are `eq-bootstrap-*`; later steps cite earlier steps' equations by
number.

## Appendix — the maintainer's ideas, as given (verbatim, not re-ordered)

Preserved so nothing is lost in the synthesis above. Lightly numbered for reference
only.

01. Start with one dimension, MX + B, input value on the left, output value on the
    right. Overlaid graph paper, with vectors showing implicitly what's happening.
02. Start with something that gets them excited. Pictures of rotation, projection, and
    reflection.
03. Show how multiplication when we were kids was for integers, signed integers,
    fractions, exponents or whatever they are called.
04. Start with review of geometry, precalc, algebra 2 examples of multiple constants.
    Define sine and cosine from geometry, how it's extended in precalc. Can talk about
    projection here. Reference openstax proofs or definitions.
05. Make sure the reference doc emphasizes that I want to get their attention, and that
    the flow of topics should keep them engaged and excited. If something's important to
    say early, you can always put it in a different Sphinx rst document, and just link
    it early on.
06. Mention about how they may be used to reducing to decimal. Approximations, but we
    are going to be doing that here. 1 + sqrt of 2 Is the canonical form, if we ever
    need a decimal approximation, we can do it, but we'll let the computer or calculator
    do it for us. That is outside the scope, and a waste of our time, but more important
    like, would have us focusing on the wrong thing.
07. Introduce and explained the notion of sets, and do it free. Integers, fractions,
    etc, And put the notation means.
08. Define rotate like MVP.
09. From that, define the geometric product. Show that 3 multiplications are normal,
    like do it with integers without ever making fractions.
10. Show that the geometric product produces a description of a rotation, producing an
    action.
11. Draw pictures of vector addition, but start with them just in 2D.
12. Make a that they can see, that works like their graphing calculator would, and show
    each one as vector addition, rotate, translate.
13. After the precalculus level proof of rotate, which we define the geometric product,
    redefine If reasonable, rotate in terms of the geometric product. It's okay to
    reduce the coordinates. Put in the task document that our goal is to get them to be
    using coordinate free representations, but for our proofs, and for teaching, we
    reduced to coordinates. Perhaps, the proofs should be in separate restructured text
    documents, and the main documents highlight the uses, and the coordinate
    calculations are notebooks.
14. 2 d define rotate not of angle, but from direction of vec 1 to vec 2, and that the
    magnitude don't matter.
15. After this stuff is done, to define projection, do the rotate, and then take the
    components. Show using coordinates that the geometric product implementation is
    equivalent.
16. Same thing for reflect.
17. At some point, talk about the dual.
18. An important structure for this book, is that we start off doing everything in 2D.
    That will be the first half of the book. The second half will be 3d.
19. Define the word orthogonal. Related to angles. Remember, most of what I'm trying in
    this book is to relate it to things they are know.
20. Mention that vectors are relative number lines. Show them graphically as a number
    line.
21. Mention 2 vectors make relative graph paper (keep them 90 for most of the book).
    Show plotting on relative graph paper. Have coordinates for both. Discuss natural
    basis. Concisely describe its purpose in the real world, but mention about a ruler
    only has use relative to something else. Maybe draw picture of a ruler at an angle.
22. At some point, after the student's attention is grabbed, we're going to do the
    boring work of defining the algebra. Look in geometry textbooks to see how they
    define things. Explain G. Explain how they are constants. Explain the rules for
    addition, explain the rules for subtraction, explain the rules from multiplication.
    Explain about resolving, and how e1 e2 resolve when we plot. Show picture of how the
    same idea was denoted in geometry, but we now have a mathematical object to define
    direction, instead of it being implicit in the notation, which we would interpret to
    plot.
23. I'm going to have to flush out 3D much better, but not for a while. But ideally I
    would like to start with the geometric project [product] again, and show the
    projection and rejection work.
24. The document will provide the structure, and I'm happy to work on section 3 before
    section 1, for example, but to put in blank documents as placeholders. Also this
    book will be a combination of prose, graphs, and referencing notebooks that are
    defined later.
25. At some point, mention about how we're not iterating over much, unlike plotting.
    Mention about how we show theta, but we don't really need to calculate it, it's a
    property, not something to solve for. Library note (2026-10-05): the API now *does*
    compute it — `R.angle()`, with `R.magnitude()` and `R.plane_of_rotation()` as `r`
    and `I` (the maintainer's decision for
    `tasks/archive/2026/10/05/rotor-extract-r-i-theta-a-b.md`). The book's presentation
    stance above is unchanged.
