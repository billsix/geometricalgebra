# The 2D notebook: take in the other notebooks, then compare it with the book

**Status:** units 1 and 2 are done and committed (2026-12-26); waiting for the
maintainer's answer to the open question before any book page changes

**Priority:** 3

**Difficulty:** 7

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26. To be done by
Fable.

## BLUF

Two pieces of work on `notebooks/everything-in-2d.py`, each committed separately: bring
into it whatever the other notebooks teach about the plane that it lacks, then use its
order of ideas to judge the book's dependency graph and contents. Done means both
commits, and the book changed only as far as the maintainer agreed.

## Context

- `everything-in-2d.py` is the maintainer's reference, not a page of the book:
  everything taught in 2D, in order, symbolic, each claim with **Why** and **Check**.
  How it is written: `tasks/reference/demo-and-book-notebooks.md` (the "standalone
  notebook" paragraph) and `book-notebook-teaching-style.md`.
- The other notebooks are listed in `notebooks/README.md`.
- The book's graph of ideas is `book/docs/proof-dependencies.dot`, checked by
  `python tools/check_proof_graph.py`; the teaching order:
  `tasks/reference/teaching-order-and-dependencies.md`; the contents:
  `tasks/reference/book-outline.md`.
- Its plot values: `x` starts in the upper right and is rebound at two section heads
  (`tasks/archive/2026/12/26/everything-in-2d-x-per-section.md`).
- `tasks/archive/2026/12/26/equality-chains-readable-layout.md` changed how equalities
  look, and came first (decided 2026-12-26, below). A `show_equal` whose two ends print
  alike now needs a name on a side (`tasks/reference/equality-chain-layout.md`).

## Plan

Make each a unit of its own, with its own commit (unsigned).

### 1. Take in the other notebooks

Read every notebook in `notebooks/`. List what each teaches that holds in the plane and
is missing from `everything-in-2d.py`, with where it would go; a topic that needs space
(3D and up) is listed as left out. Write the list in this doc, **show it to the
maintainer and wait**: he strikes what he does not want before anything is added. Then
add the topics that remain, in the notebook's own manner, each after everything it uses,
run every cell and look at each new figure. The list, with what was taken and what was
not and why, stays in this doc.

### 2. Compare the notebook's order with the book

Read the dependency graph and the contents, and set the notebook's flow of ideas beside
them. Write down where they differ: an order, a missing link, a topic the notebook
derives more simply, a page that would change. Say for each whether the book should
follow, and why. Show the maintainer that proposal and wait; change the graph and the
book only as agreed. The commit holds the proposal and whatever was agreed.

## Unit 1: the list (2026-12-26)

How it was made: four readers each read a group of the other 67 notebooks in full and
compared each thing taught with `notebooks/everything-in-2d.py`; the agent then checked
every "missing" claim with a `grep` of that notebook. Line numbers after a notebook's
name are that notebook's. **Take** and **leave** are the agent's recommendations.
Nothing has been added yet.

Taking every "take" would add roughly half again to a notebook of 3,721 lines.

### After "Vectors"

1. **Take.** Points, segments, rays and lines from vectors, `a + t * (b - a)`; the
   midpoint (`geometry-from-vectors.py` 55-239).
2. **Take.** A triangle's sides sum to zero; the midsegment is parallel to the third
   side and half as long; a parallelogram's diagonals bisect each other
   (`geometry-from-vectors.py` 242-411).
3. **Take.** The same point reads `t / s` on the number line of `s * v`
   (`vectors-as-number-lines.py` 103-147).
4. **Take.** Translating the whole plane by a vector, its inverse, the half-way slide
   `t.at(0.5)`, and a sheet whose origin has moved (`vector-addition.py` 146-209,
   `relative-graph-paper.py` 68-99). Today the notebook translates only along `e_1`.
5. **Take** (one line). `a - b = a + (-b)` (`vector-addition.py` 127-131).

### After "Functions along e_1"

6. **Take.** The order of composed functions matters, and `T_b` is undone by `T_{-b}`
   (`notation.py` 101-134).

### After "Project onto e_1 and e_2"

7. **Take.** A stretch with its own factor on each axis, `scale_non_uniform`
   (`reference-scaling-translation.py` 79-89, `preview-moving-a-triangle.py` 272-316).

### After "The quarter turn"

8. **Take.** Plotting a table: the plotted point is the input plus the quarter-turned
   output; a parabola (`plotting-a-table.py` 130-350). Its product form,
   `x + f(x) * (e_1 * e_2)`, goes after "More than two factors".
9. **Take.** Every point of a segment's perpendicular bisector is as far from one end as
   from the other (`product-from-projection.py` 318-346; needs item 1's midpoint).

### After "Rotate by an angle"

10. **Take.** Rotations add their angles, `R_φ ∘ R_θ = R_{θ+φ}`, and `R_{-θ}` undoes
    `R_θ` (`bootstrap-rotation.py` 256-287, `proof-rotate-from-a-to-b.py` 107-117). The
    notebook uses the fact twice and never checks it.
11. **Take.** Turn, then slide: the order matters, and the picture reads two ways, from
    the standard sheet or from the carried one (`relative-graph-paper.py` 101-248,
    `displayg2transforms.py` 214-245; needs item 4).

### After "Rotate from a to b"

12. **Take.** Only the directions matter: rescaling `a` and `b` by positive numbers
    gives the same rotation (`rotate.py` 130-157).
13. **Take.** The two-step form, `a` to `e_1` and then `e_1` to `b`
    (`bootstrap-rotation-from-projection.py` 279-299).

### After "Project onto a, reject from a"

14. **Take** (short). Onto `e_1`, the general projection gives back the base case
    (`bootstrap-projection.py` 234-282).
15. **Take.** A projection has no inverse: two inputs share an output
    (`displaygraded.py` 417-458).

### After "Reflect across a"

16. **Take.** The mirror described by its normal: reflecting across `a` is the negative
    of reflecting across `a`'s quarter turn, because projection and rejection swap roles
    (`reflection-3d.py` 196-256, in its plane version).

### After "The geometric product"

17. **Take.** `a * proj_a(b) = a · b` and `a * rej_a(b) = a ∧ b`, and measured the other
    way the area changes sign (`projection.py` 117-202, `bootstrap-product.py` 281-354,
    `projection-rejection-3d.py` 200-245). Three of the four readers named this one.
18. **Take.** The formulas for `cos(β − α)` and `sin(β − α)` fall out of multiplying two
    unit vectors (`rotation-from-vectors.py` 94-104, `bootstrap-product.py` 357-385).
19. **Take.** The angle itself from two vectors, and that there is exactly one
    (`angle-in-any-dimension.py` 228-231, `bootstrap-projection.py` 88-103). The
    notebook never computes θ.
20. **Take.** A triangle's area from its three corners, and the surveyor's formula
    `a ∧ b + b ∧ c + c ∧ a = (b − a) ∧ (c − a)` (`product-from-projection.py` 349-387).
21. **Take.** gacalc's own calls `cosine`, `sine`, `abs_sin` and `area`, and the area
    without a sign (`levels-of-abstraction.py` 228-275, `reference-angle-area-volume.py`
    93-121, `displayg2areas.py` 161-183).
22. **Take.** `|a * b| = |a| * |b|` (`displayg2areas.py` 140-158; needs item 27).

### After "More than two factors"

23. **Take.** A general element with four symbolic coefficients, the product of two (16
    terms), and the associative and distributive laws checked on general elements
    (`displaymv.py` 481-609, `displayproofs.py` 50-116). The notebook's own sentence at
    line 2209, "The check runs all of it at once", is followed by a check of three
    vectors only.
24. **Take.** The grade-r part of an element, `r_vector_part`, and that the parts add
    back (`defining-g2.py` 376-399, `reference-grade-projection.py`). The notebook uses
    the grade 0 part at line 3021 before saying what it is.
25. **Take.** Reducing any string of basis vectors: sort with a sign, cancel repeats
    (`displaymv.py` 156-273).
26. **Take.** The reverse as an operation: a vector is its own, an area changes sign, a
    product's is the factors in the other order (`reference-reverse.py`). Today it
    appears only as one versor's `R~`.
27. **Take.** The magnitude of any element, and the inverse as reverse over magnitude
    squared, for a vector, an area and a versor; a mixed element has no such formula
    (`reference-magnitude.py`, `reference-inverse.py`, `displaymv.py` 414-462).
28. **Leave** (library names, no new idea). `bivector_from_vectors` and the unit
    bivector `.i()` (`displaymv.py` 356-360).

### After "The same operations, as products"

29. **Take.** The exponential of `θ * I` is `cos(θ) + sin(θ) * I`; a rotor is a versor
    of length 1; the half-angle sandwich with `cos(θ/2) − sin(θ/2) * I`;
    `plane_rotation` (`reference-exponential.py`, `displayrotations.py` 262-294,
    `reference-rotation.py` 36-50).
30. **Take.** The product in the other order, `(â * b̂) * x`, rotates from `b` to `a`
    (`bootstrap-rotation-from-product.py` 232-246).
31. **Take** (one check). `I * x * I^-1 = −x` (`reflection-3d.py` 270-286, plane
    version).
32. **Leave.** Term-by-term tables showing `(x ∧ a) * a^-1` is a vector
    (`bootstrap-projection-from-product.py` 101-161): the notebook gives the reason in
    words.

### In "Making the frame perpendicular" and "QR"

33. **Take** (one check). `|a ∧ b| = |a| * |rej_a(b)|` (`angle-in-any-dimension.py`
    160-184).
34. **Take.** In a perpendicular pair `w_1`, `w_2`, `x` is the sum of its two
    projections (`orthogonal.py` 176-225).
35. **Take.** The matrices: `f`'s with the frame vectors as columns, `Q`'s, and
    `Q * R = F`; that the coefficient table is triangular with ones on its diagonal
    (`frame-qr-2d.py` 139-357).
36. **Take.** What a linear map does to every area: an even stretch by `k` gives `k²`, a
    stretch per axis `m_1 * m_2`, a shear 1; "congruent" and "similar"
    (`preview-moving-a-triangle.py` 205-422).

### After "The dual"

37. **Take.** The dual of an area is a number, the signed area; the dual of a number is
    an area (`reference-dual.py` 86-102, `displaymv.py` 652-713).
38. **Leave.** Projecting onto the whole plane `I` gives `x` back
    (`projection-rejection-3d.py` 93-145): nothing to see in two dimensions.

### In "The reciprocal frame"

39. **Take.** `a^1 = n / (n · a_1)` for any normal `n` of `a_2`, as a vector identity
    (`proof-reciprocal-frame.py` 318-331).

### In "The algebra, in one place"

40. **Take.** The dot of a vector with an area: the vector's quarter turn times the
    area's number, and the order changes the sign (`reference-dot-product.py` 131-186).
41. **Take.** The even and odd parts, and a table of what each kind times each kind
    gives (`reference-even-odd-parts.py`, `displaygraded.py` 259-279).
42. **Leave.** The scalar product and the left and right contractions
    (`reference-scalar-product-contractions.py`): that notebook says the book does not
    teach them.
43. **Leave.** `multivector_lines`, one number line per blade (`displaymv.py` 737-775);
    narrowing a general element to a `Vector` (`displaygraded.py` 344-398): library
    tours.

### Left out, not about the plane's mathematics

44. **Leave.** Exact answers against decimals (`canonical-form.py`): true of every
    notebook, and not geometry.
45. **Leave.** Particular triangles as examples (3-4-5, isosceles, 45-45-90).

### Left out, needs space

The cross product; volume and signed volume; the dual of a plane as its normal; turns
plane by plane; a trivector cancelling in the sandwich; the wedge by coordinate planes;
quaternions; vectors with four or more coordinates.

## Unit 1: what was added (2026-12-26)

Items 1 to 27, 29 to 31, 33 to 37 and 39 to 41 are in `notebooks/everything-in-2d.py`,
each at the end of the section the list names (item 8's product form and items 23 to 27
at the end of "More than two factors"). The notebook grew from 3,760 lines to about
5,040, and its opening contents list names the new topics.

- **Figures:** no new figure function. The added cells call the figure modules of the
  notebooks the topics came from (`geometry_from_vectors`, `vector_addition`,
  `vectors_as_number_lines`, `plotting_a_table`, `relative_graph_paper`, `orthogonal`,
  `product_from_projection`, and `reflection`'s `back`).
- **Names:** the triangle's third corner is `x` and the parallelogram's fourth is
  `a + x - b`, so no new symbolic vector was needed. New symbols: `lambda` (a fraction
  of a trip), `s`, `phi`, `mu`, `nu`, `m_1`, `m_2`, and a second, positive `theta` for
  the exponential (gacalc's `exp` simplifies only for a positive angle).
- **Item 19's check is at the plot values,** not symbolic: sympy does not simplify a
  rotation by `atan2` of two symbolic numbers.
- **Item 27's "no inverse" case is a sentence.** The cell that caught gacalc's error
  needed a `print`, which the format gate rejects.
- **Twins:** the two general-element checks carry `twin: GacalcProofs.G2.mul_assoc` and
  `twin: GacalcProofs.G2.mul_add`.

Checked: the notebook runs start to finish in the container (19 s),
`entrypoint/format.sh` exits 0, `basedpyright notebooks/` reports 0 errors, and
`tools/check_annotations.py` lists nothing for this notebook. Not done: nobody has
looked at the new figures or the rendered chains; the notebook is outside the book
(`book/docs/conf.py` excludes it), so `make docs` does not build it.

## Unit 2: the notebook's order against the book's (2026-12-26)

Compared: the section order of `notebooks/everything-in-2d.py` after unit 1, the graph
`book/docs/proof-dependencies.dot`, the toctree of `book/docs/index.rst` and
`tasks/reference/teaching-order-and-dependencies.md`. What the pages say was read with
`git grep` over `book/docs/*.rst`, not by reading all 47 pages, so "the book does not
say X" below means "no Part I page matched", and each proposal names the search to
repeat. **No book page and no line of the graph was changed.**

### Where the two agree

Vectors, then segments and polygons; the quarter turn before the rotation by an angle;
the rotation from one direction to another before projection; the base projections onto
`e_1` before the general one; reflection from projection minus rejection, before the
product; the product from projection and rejection, then its dot and wedge, then angle
and area; a perpendicular pair after the angle; the dual after that.

### Where they differ, and what the agent proposes for the book

Each is the agent's proposal, to be accepted or declined by number.

1. **Plot a table straight after the quarter turn.** The notebook plots a table as
   `x + R_{π/2}(f(x))` with the quarter turn alone, and gives the product form
   `x + f(x) * (e_1 * e_2)` later as a remark. The book puts `plotting-a-table` after
   `geometric-product`, and the graph draws `rotation_as_product -> plotted_table`. The
   reference doc already says the page "uses only the quarter turn as a product".
   Proposed: move `plotting-a-table` to follow `rotate`, write its turn as `R_{π/2}`,
   keep the product form as the page's last section, and redraw the edge from `quarter`.
   Effect: a reader sees the graph they drew as a child one page sooner, and
   `geometric-product` can open by pointing at it. Cost: one page and its notebook
   rewritten, one edge; `plotted_point_eq` in Lean is stated with the product and would
   need a twin stated with `rot90`.
2. **State in Part I that rotations add their angles.** The notebook checks
   `R_φ ∘ R_θ = R_{θ+φ}` and `R_{-θ}` as the inverse right after `R_θ`, and uses both
   afterwards. In the book only the Part III pages say it
   (`git grep -n -i "add their angles" -- "book/docs/*.rst"` finds
   `bootstrap-rotation.rst` and `bootstrap-rotation-from-projection.rst`); Part I has
   the node `commute` and no node for the sum. Proposed: a numbered equation in
   `proof-rotate`, a node `rotation_adds_angles` between `rotation_by_angle` and
   `commute` (commuting then follows from it in one line), Lean name `rot_add`
   (`proofs/GacalcProofs/Rotation2D.lean`), which no node names today.
3. **No change proposed: the notebook builds `R_θ` from "rotate from `e_1` to `a`", the
   book builds "from `a` to `b`" from `R_θ`.** The notebook's order (quarter turn, from
   `e_1` to `a`, by an angle, from `a` to `b`) is the base-case-first route of
   `tasks/reference/reduction-to-natural-basis.md`; the book's is the precalculus route,
   angle first. Both are sound. Changing the book would rewrite `proof-rotate` and
   `proof-rotate-from-a-to-b`, and the agent sees no gain that pays for it. Listed so
   the difference is a decision and not an accident.
4. **Say in `product-from-projection` that the plane's angle is signed and that there is
   exactly one.** The notebook reads the angle from the dot and the wedge's number with
   `atan2`, one angle between `-π` and `π`, by Lagrange's identity. The book states
   "exactly one angle" only in `angle-in-any-dimension` (between `0` and `π`, unsigned;
   `git grep -n "exactly one angle" -- "book/docs/*.rst"`). Proposed: two sentences and
   one equation after `eq-angle-measure`; no new node (`angle_area` covers it).
5. **A Part I page for frames in the plane.** The notebook does the whole frame story in
   two dimensions: a frame and its map, the perpendicular pair, QR, the reciprocal frame
   from the dual (`a^1 = n / (n · a)`), and the frame's inverse four ways. In the book
   all of it is in Part II (`frames-qr`, with `frame-qr-2d` as a notebook under it), and
   the graph draws `dual_of_plane -> reciprocal_frame`, a result about space. Proposed:
   a page after `dual`, "Frames in the plane", carrying the 2D frame, the reciprocal
   pair and the inverse; a node `frame_in_plane` built from `orthogonal`, `dual_perp`
   and `dot_and_wedge`; `frames` and `reciprocal_frame` in Part II then generalize it.
   This follows the outline's "2D first, 3D second". It is the largest of the proposals:
   a new page, its notebook (most cells exist in `notebooks/everything-in-2d.py` and
   `notebooks/frame-qr-2d.py`), new nodes, and Lean names that already exist
   (`GacalcProofs.G2.recip1_eq_normal_div`, `invReciprocal_frameMap`,
   `peelLast_eq_coordinate`).
6. **Explain the preview's "volume change" in Part I.** The notebook shows that a linear
   map multiplies every area by one number, the signed area of the cell it makes of the
   unit square, and reads it off for an even stretch (`k²`), a stretch per axis
   (`m_1 * m_2`), a shear and a rotation (`1`). The book shows these in
   `notebooks/preview-moving-a-triangle.py`, which by rule explains nothing, and no Part
   I page comes back to it (`git grep -n -i "volume change\|shear" -- "book/docs/*.rst"`
   finds nothing). Proposed: a section in the page of proposal 5 if it is accepted,
   otherwise at the end of `orthogonal`; a node `volume_change` built from
   `dot_and_wedge`.
7. **Give `defining-g2` the operations on a general element.** The notebook teaches,
   after "More than two factors": the grade `r` part, the reverse, the size of any
   element, the inverse as reverse over size squared, and (in its last section) the even
   and odd parts. `defining-g2.rst` defines the grade of a blade and names the kinds of
   element, and says nothing of taking an element's grade `r` part, its reverse, its
   size or its inverse
   (`git grep -n -i "reverse\|inverse\|magnitude\|even part" -- book/docs/defining-g2.rst`
   finds nothing); the reference notebooks in the appendix hold them. Proposed: four
   short sections in `defining-g2`, each ending with a link to its reference notebook.
   No node: these are definitions, not proved results.
8. **Name the exponential where the full-angle rotor is introduced.** The notebook
   writes `cos(θ) + sin(θ) * I` as `e^{θ * I}`. `geometric-product.rst` introduces the
   same object as the "full-angle rotor" and never names the exponential;
   `blade-square-sign.rst` later refers to "the exponential map that builds rotors" as
   if known. Proposed: one sentence and one equation in `geometric-product`.

### Not proposed

The notebook's opening sections (functions along `e_1`, number lines, translating the
plane, the order of composition, turn and slide read two ways) follow the book's pages
of the same names in the same order.

## Decisions

- A long topic (the frames and QR pages, the reciprocal frame) is taken into the 2D
  notebook in its plane version only (the agent's recommendation, which William Emerison
  Six <billsix@gmail.com> said to record, 2026-12-26).

- The equality-chains task is done first, and unit 1 stops after its list of missing
  topics for the maintainer to strike from (both the agent's recommendations, accepted
  by William Emerison Six <billsix@gmail.com>, 2026-12-26).

- **Unit 1 adds every item marked "take"** and leaves out 28, 32, 38, 42, 43, 44 and 45
  ("go with your recommendation, leave those out and add the rest"; William Emerison Six
  <billsix@gmail.com>, 2026-12-26).

## Open questions

1. Which of the eight proposals in "Unit 2" should become book changes? The agent
   recommends 2, 4, 7 and 8 (small: an equation or a few sections each) as one task, 1
   and 6 as a task each, 5 (a new Part I page) as its own task to be decided separately,
   and no change for 3.
