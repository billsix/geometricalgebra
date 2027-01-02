# Teaching order and dependencies: build only on what the reader has seen

**Reference document.** States what is true of the book's teaching order and the rule
that every construction uses only results taught before it. Updated in place. The graph
of which result builds on which is `book/docs/proof-dependencies.dot`. The book draws it
twice: one box per page on its first page (`book/docs/index.rst`, "How the results build
on each other"), and every result, with a list of what each needs, on its own page
(`book/docs/proof-dependencies.rst`). The rule was set by William Emerison Six
<billsix@gmail.com>, 2026-11-17, after `notebooks/proof-projection.py` defined its own
rotation from a cosine and a sine instead of using the rotation the book had just built.

## The rule

1. **A construction uses only results taught before it.** In a book page, a notebook, a
   docstring example or a Lean proof that mirrors a chapter, every operation called must
   come from an earlier chapter (or the same chapter, earlier). Check against the graph
   before choosing a library call.
2. **A library function is judged by how it is built, not by its name.** Several gacalc
   functions compute the same rotation by different routes; only some are available at a
   given point:
   - `g2.Vector.rotate(θ)`: the rotation by an angle, `proof-rotate` (first).
   - `naturalbasis.rotation_from_to(from_vector, to_vector)`: the rotation from one
     direction to another, built from the rotation by an angle with cosine and sine read
     off coordinates (`proof-rotate-from-a-to-b`). No general projection, no geometric
     product. Returns an `InvertibleFunction`, so `inverse(R)` is the rotation back.
   - `naturalbasis.in_plane(rotation, first, second, v)`: one of those 2D rotations
     applied in a coordinate plane of 𝒢₃ (the 3D natural-basis constructions).
   - `transforms.projection_rotation(from_vector, to_vector)`: built from general
     projection onto the plane `a ∧ b` **and** the geometric product. Available only
     after both (`product-from-projection`, `rotation-from-vectors`).
   - `transforms.versor_rotation`, `MultiVectorBase.rotor_from_vectors`,
     `plane_rotation`: built on the geometric product and the versor sandwich. Available
     only from `rotation-from-vectors` on.
3. **Never define a new rotation that takes a cosine and a sine** unless the chapter's
   subject is building a rotation from a cosine and sine without computing an angle.
   Then say why in the notebook and tell the maintainer. The two places this holds
   today: `notebooks/proof-rotate-from-a-to-b.py`'s `rotate_cs` (it builds
   `rotation_from_to`) and the second triangle of
   `notebooks/bootstrap-rotation-from-projection.py` (Step 3 builds the rotation from
   the cosine and sine projection measured).
4. **Part III starts from scratch.** The bootstrap (Steps 1–6) rebuilds the plane: Step
   2's projection may use only Step 1's rotation by an angle, so its notebooks rotate
   onto the `e_1` axis with `Vector.rotate(-θ)`, `θ = atan2(a_2, a_1)` the angle of `a`
   (sympy turns `cos(atan2(a_2, a_1))` into `a_1 / |a|` itself), not with Part I's
   `rotation_from_to`.
5. **A comparison may use anything** ("gacalc's projection agrees") as long as the
   construction being checked does not. In the graph that is a dashed arrow.
6. **A preview may show anything, because it explains nothing.** The preview pages at
   the start of Part I (`hook`, `notebooks/preview-moving-a-triangle.py`) show results
   that later pages derive (a turn from one direction to another, area, the volume
   change) so a student sees where the book is going. They prove and construct nothing,
   so they add no node to the graph, and no later page may cite them as the source of a
   result (William Emerison Six <billsix@gmail.com>, 2026-12-15; record:
   `tasks/archive/2026/12/15/right-triangle-transformations-notebook.md`).

## The teaching order

From the toctrees in `book/docs/index.rst` and each page's own toctree:

- **Part I, the plane:** `notation` (how a function is written; numbers only) → …
  `vector-addition` → `geometry-from-vectors` (a textbook's points, segments, rays,
  lines and polygons from adding and stretching vectors; its angle, perpendicular,
  parallel and area wait for the dot and wedge, in `product-from-projection`'s last
  section) → `rotate` (its proofs: `proof-rotate`, the quarter turn and the rotation by
  an angle; then `proof-rotate-from-a-to-b`, the rotation from one direction to another)
  → `geometric-product` (rotation as multiplication by a rotor) → `plotting-a-table` (a
  table's output turned by `e₁ * e₂` and plotted; uses only the quarter turn as a
  product) → `rotation-graph-paper` → `relative-graph-paper` (a rotation then a
  translate, read two ways) → `projection` (its proof `proof-projection`, built on
  `rotation_from_to` and the base cases onto `e₁`) → `product-from-projection` (the
  product from projection and rejection; its child page `rotation-from-vectors`, the
  rotor from the product) → `reflection` → `orthogonal` → `dual` → `defining-g2` →
  `levels-of-abstraction` → `interactive-calculator`. `orthogonal` uses only what comes
  before it: the angle measure of `product-from-projection` (`eq-angle-measure`), the
  quarter turn of `plotting-a-table`, and projection and rejection from `projection`;
  its last section only *points forward* to `frames-qr` (the same step in space), which
  it does not use.
- **Part II, space:** `three-dimensions` → `blade-square-sign` →
  `projection-rejection-3d` (its proofs `proof-projection-3d`, `proof-cross`) →
  `dual-3d` (the dual of a plane, after `dual`) → `reflection-3d` (across a vector and
  in a plane, after `reflection` and `dual-3d`) → `frames-qr` (its proof
  `proof-reciprocal-frame`) → `angle-in-any-dimension` (after `projection` and
  `product-from-projection`, whose dot and wedge it reads as cosine and sine in any
  dimension; its last section points back at `frames-qr`).
- **Part III, the 2D bootstrap:** Step 1 rotation → Step 2 projection from rotation →
  Step 3 rotation from one vector to another, from projection → Step 4 product from
  projection → Step 5 projection through the product → Step 6 rotation through the
  product.
- **Appendix, from coordinates to the definition:** `wedge-from-the-definition`, which
  uses `defining-g2`'s product by grades. Nothing in Parts I to III uses it.

## Keeping the graph true

- `book/docs/proof-dependencies.dot` has one node per named result (projection and
  rejection separately). The last label line names the page that proves the result; the
  `lean` attribute names the Lean theorems that state it (Graphviz ignores it). A solid
  arrow `X -> Y` means `Y`'s construction uses `X`, read from the page and its notebook;
  a dashed arrow means `Y` is only checked against `X`. Every direct use is drawn, even
  one a longer path implies: the full graph is the record, the first page's view is the
  summary.
- A named result gets a node when a page teaches it. A result proved only in Lean gets
  none; `book/docs/proof-dependencies.rst` lists those by file. A preview adds none
  (rule 6), and neither does a page that teaches a notation and no result (`notation`).
- Where a Lean proof takes a different route than the page, the graph follows the page
  (see "Where the Lean route differs" below).
- When a page or notebook adds, removes or changes what a construction calls, update the
  graph in the same change, then run `python tools/check_proof_graph.py` (`make format`
  runs it too, so CI's format job does on every push). It checks that every node's page
  exists and is in a toctree, that every solid arrow runs forward in the teaching order
  (the toctrees of `book/docs/index.rst`, each page followed by its own toctree's pages,
  then the results of one page in file order), and that every `lean` name is declared in
  `proofs/GacalcProofs/`. It exits 1 on a problem. It is not a gate yet:
  `tasks/wire-proof-graph-check-into-make-docs.md` proposes one.
- The graph file is the only hand-kept source. `make docs` runs
  `tools/check_proof_graph.py --write-views book/docs/_generated` (in
  `entrypoint/docs.sh`), which writes the first page's view (one box per page, titled as
  the page is, solid arrows between pages only, after a transitive reduction) and the
  list on the `proof-dependencies` page (one item per result in teaching order: built
  from, checked against, Lean theorems). Both are gitignored. A list, not a table: a
  Lean name cannot break inside a PDF table column, and the first build ran names up to
  30 pt into the next column, which `tools/check_math_overflow.py` did not report.
- Render the graph locally with
  `dot -Tpng book/docs/proof-dependencies.dot -o graph.png` and the first page's view by
  writing the views to a scratch directory first; the book build draws both with
  `sphinx.ext.graphviz` (`book/docs/conf.py`), which needs the `graphviz` package from
  `entrypoint/04-install-docs.sh`.

## Where the Lean route differs

The Lean proofs start from the algebra (`G2.lean`, `G3.lean` define the product by its
table) and prove the book's constructions equal to it, so their `import` graph is not
the book's order. As of the 2026-12-22 review:

- Projection: `Projection2D.lean` defines it algebraically; `NaturalBasis2D.lean` proves
  the book's rotate, keep, rotate back route equal to it (`projectNB_eq_project`).
- Rotation as a product: `Rotation2D.lean` builds on `NaturalBasis2D.lean` and
  `Sandwich.lean`; the book derives `x * R` from the rotation formula alone.
- Reflection: `Reflect.lean` proves the plane and space cases together on top of
  `Projection3D.lean`; the book does the plane first.
- The angle, area and perpendicular results the book teaches in
  `product-from-projection` live in `RightTriangle.lean`, which imports the bootstrap,
  the 3D projection rotation and both reciprocal frames.
- The angle in any dimension (`GnAngle.lean`) imports only `Gn.lean`; the existence of
  the height that the page takes from `frames-qr` is `GnWedgeList.lean`.

## Known gaps in the teaching order

- The cosine of the angle between two vectors in space is used before the page that
  defines it: `dual-3d` ("both cosines are zero") and `proof-cross` (the length
  `|a| * |b| * sin(θ)`) come before `angle-in-any-dimension`, the last page of Part II.
  The graph does not show it, since no node stands for "the angle in space" before that
  page. Proposed fix: `tasks/angle-in-space-used-before-its-page.md`.
- `three-dimensions` and `frames-qr` are placeholder pages; their nodes stand on what
  their notebooks compute.
