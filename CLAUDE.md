# gacalc

A from-scratch **Geometric (Clifford) Algebra** library in Python, written as a
faithful, pedagogical implementation of Hestenes & Sobczyk, *Clifford Algebra to
Geometric Calculus*. Many methods cite the page/equation number they implement. The same
code runs both **numerically and fully symbolically** (coefficients may be Python
numbers or `sympy` expressions).

The algebra of *n*-dimensional Euclidean space is written 𝒢ₙ (Hestenes' notation).
User-facing docs live in `README.md` (quick-start + how to generate a new algebra); this
file is the contributor/architecture overview. Design rationale, deep mechanics, and
history live in `tasks/reference/` (read on demand); this file stays lean and points
there.

**Latest repository review:** `tasks/review/2026/12/26/repo-review.md`. It is a frozen,
dated snapshot of every dimension (the docs, book, code, tests, proofs, build/CI,
backlog and archive). Re-check a finding against the tree before acting on it.

**External sources the book reads:** `tasks/sources/<key>.toml` holds the outline of
each (today `pearson-geo`, a printed high-school geometry textbook, and `im-geo`,
Illustrative Mathematics' online Geometry course, v.360, CC BY-NC 4.0, cited by link). A
book page or notebook that covers one of its entries carries a
`covers: <key>/<entry id>` comment above the passage, written with the page;
`/source-coverage` derives what is covered, planned and not addressed. Never record
coverage by hand, and never commit the source's own wording. Rules: the
external-source-outlines.md reference doc of github.com/billsix/runClaudeInContainer;
the objects' vector constructions: `tasks/reference/high-school-geometry-objects.md`.

## Module layout

The library is split one-concept-per-file so a newcomer can import just the algebra they
need:

- `src/gacalc/functions.py` — the **leaf** composable-function layer:
  `ComposableFunction` (compose + LaTeX label, no inverse) + its subtype
  `InvertibleFunction` (+ inverse), `Linearity`, `NotInvertibleError`,
  `compose`/`inverse`/`identity`. **Imports nothing internal** (unbounded `TypeVar`) —
  the one module `base` is allowed to import.
- `src/gacalc/base.py` — `MultiVectorBase` (the abstract base) + the type aliases
  `Blade`, `Real`, `MultiVectorFn`. Imports only the `functions` leaf.
- `src/gacalc/gn.py` — `Gn`, the general dimension-agnostic representation, plus the
  `e_1..e_10` / `zero` / `one` constants, the symbolic vectors (`sym_vec2_1`, …), and
  the `MultiVector = Gn` alias.
- `src/gacalc/transforms.py` — the representation-agnostic transform *factory* layer
  (`translate`/`uniform_scale`/`scale_non_uniform`/`to_matrix`/`to_matrix_template` +
  `MatrixTemplate`, plus the rotation factories `projection_rotation`/`versor_rotation`/
  `plane_rotation`/`bivector_rotation`, and `line_to_line_projection` /
  `line_to_line_rejection` (projection / rejection restricted to one line: an
  `InvertibleFunction` that checks its input is on its line with the `require_on_line`
  guard), their plane versions `line_to_plane_projection` / `line_from_plane_rejection`,
  \+ `coordinate_along`); derives any basis from the value's own type, so it preserves
  `Gn`/`G`. **Re-exports** the `functions` names.
- `src/gacalc/frame.py` — **frames** (H&S p. 27): `are_linearly_independent`/`is_frame`,
  the eq-3.1 prefix-blade primitive `prefix_blades` (`A_0 = 1`, `A_k = v_1 ∧ … ∧ v_k`; a
  reusable building block), + three orthogonalizations kept side by side for teaching:
  `make_orthogonal_frame` (rejection), `make_orthogonal_frame_hestenes` (closed form
  `reverse(A_{k-1}) * A_k`, equal to rejection up to the positive scalar `|A_{k-1}|²`),
  and `make_orthogonal_frame_hestenes_inverse` (same closed form with `inverse` for
  `reverse`, so the scalar cancels and it equals rejection **exactly**; proof in
  `tasks/reference/frames-qr-and-reciprocal-frames.md`). Also the **`Frame`** dataclass:
  built from a **tuple** of vectors, stored as `vectors` (what `iter()` yields);
  `orthogonal_vectors()` computes their orthogonal set `w_j` (orthogonal, not
  orthonormal, so symbolic 3D stays sqrt-free and decidable); `coefficients()` computes
  the triangular `(w_j · v_i) / |w_j|²` table (QR with the lengths factored out) as
  projections read with `transforms.coordinate_along`;
  `to_invertible_function(inverse_method=InverseMethod.RECIPROCAL | InverseMethod.PEEL)`
  is `y = f(x) = Σ x_i * v_i` and inverts it either through the reciprocal frame
  (`reciprocal_frame`, H&S eq 3.7; the default) or by a `match` recursion that peels the
  frame from its last vector. Both read each coordinate as
  `transforms.coordinate_along(P_m(y), along=P_m(v_i))`, for a normal `m` perpendicular
  to every frame vector but `v_i`. Math, the orthonormal-vs-orthogonal measurements and
  the symbolic-cost timings: `tasks/reference/frames-qr-and-reciprocal-frames.md`.
- `src/gacalc/measure.py` — the named **measures** (Williamson & Trotter 1979):
  `area`/`volume`/`content` (+ `content_by_rejection`) and the **signed** determinants
  `signed_area`/`signed_volume`/`signed_content` (full-space `k = n`); free functions
  over `MultiVectorBase` + thin pass-through methods (`v.area(w)`). See
  `tasks/reference/content-area-volume.md`.
- `src/gacalc/vectorcalc.py` — **vector calculus in 𝒢₃**: `cross(a, b) = (a ∧ b) I₃⁻¹`,
  the dual of the wedge, 𝒢₃ only. Free function + `MultiVectorBase.cross` method; 𝒢₃'s
  generated `Vector` carries a closed-form `cross` typed `Vector -> Vector`.
  Deliberately NO dot/triple aliases (the dot of two vectors is
  `a.dot(b).scalar_part()`, the triple product `measure.signed_volume`); grad/div/curl
  out of scope.
- `src/gacalc/naturalbasis.py` — **natural-basis (frame-reduction)
  `project_nb`/`reject_nb`**: project/reject a vector onto another by rotating `b` onto
  the `e_1` axis with elementary coordinate-plane rotations, projecting there, and
  rotating back — a deliberate *duplicate* of the canonical Hestenes `project`/`reject`,
  proven equal in `proofs/GacalcProofs/NaturalBasis.lean` (`projectNB_eq_proj` /
  `rejectNB_eq_reject`). Also `rotation_from_to(from_vector, to_vector)`, the book's 𝒢₂
  direction-to-direction rotation (no general projection, no geometric product) as an
  `InvertibleFunction`, which the projection proof builds on, and
  `in_plane(rotation, first, second, v)`, which applies a 2D rotation in the plane of
  two basis vectors (one turn of the 3D constructions). See
  `tasks/reference/reduction-to-natural-basis.md`.
- **The 𝒢₂ quarter turn** (generated into `g2.py` only): `Vector.rotate_90_degrees()` +
  the module-level `rotate_90_degrees()` factory — both `= v * e_12` (the unit
  pseudoscalar, `(x, y) -> (-y, x)`), exact, 𝒢₂-only. Rationale:
  `tasks/reference/design-decisions.md`, `transform-and-composable-function-layer.md`;
  `tasks/archive/2026/09/06/add-quarter-turn-to-g2.md`. Next to it, `Vector.rotate(θ)` =
  `cos(θ) * v + sin(θ) * v.rotate_90_degrees()`, 𝒢₂-only
  (`tasks/archive/2026/11/10/g2-rotate-by-angle-restore.md`).
- `src/gacalc/g1.py`, `g2.py`, `g3.py` (and, **release-only**, `g4.py`/`g5.py`) —
  **generated**, **gitignored**, self-contained modules holding the full specialized
  class `G` **and** that algebra's graded subtypes
  (`Scalar_n`/`Vector_n`/`Bivector_n`/`Trivector`/`Versor_n`, one grade-pure type per
  grade up to the pseudoscalar; 𝒢₃ and up additionally have `Odd`, the odd part
  (`{1,3}`; `{1,3,5}` in 𝒢₅)). Each `Vector` carries coordinate versions of the
  line-to-line maps, `a.line_to_line_projection(to_vector=n)` and (𝒢₂ up)
  `a.line_to_line_rejection(away_from=n)`, and 𝒢₃'s also
  `a.line_to_plane_projection(to_plane=B)` /
  `a.line_from_plane_rejection(away_from_plane=B)`. Do not edit by hand — regenerated by
  `make generate`/`make shell` and baked into the sdist+wheel. Which dims are generated
  is set by **`GACALC_DIMS`** (default `1,2,3`; `make dist`/`release` set `1,2,3,4,5`).
  See `tasks/reference/code-generator-architecture.md`,
  `graded-subspaces-vs-subalgebras.md`, `generated-algebra-generation-cost.md`.
- `src/gacalc/cayley/` — **coordinate frames joined by invertible functions** (moved
  from modelviewprojection; GL-free): `cayleygraph.py` (the immutable acyclic
  `CayleyGraph`, whose `path(a, b)` composes edges and inverts any walked against its
  arrow) and `cayleyscene.py` (a graph
  - declarative `Scene` → a timed `Animation`; `to_matrix` for GL's 4×4). The name, and
    the frame-graph vs blade-table trap:
    `tasks/reference/composable-function-algebraic-identity.md`.
- `src/gacalc/gl/` — **the OpenGL toolkit** (moved from modelviewprojection; needs the
  `gl` extra, and nothing outside `gacalc.gl` imports it —
  `tests/test_gl_import_boundary.py`): `matrix_stack`, `_pipeline` (GLFW + imgui,
  shaders, VAOs), `cayley_gl` (draws `gacalc.cayley` scenes), `labels` (TeX billboards,
  drawn when the image's `USE_TEX_LABELS` built `texExpToPng`), the shared shaders as
  package data (`gacalc.gl.SHADER_DIR`), and the graphing calculators `grapher2d` /
  `grapher3d` (`run(functions)` / `run(surfaces)`; numpy geometry builders at module
  level, the window and loop inside `run`; `grapher3d`'s solid is lit per fragment,
  Blinn-Phong, with normals from sympy's derivatives of the surface function). Runners
  live in `examples/` (outside pytest's `testpaths`, so a test run never opens a window;
  `format.sh` type-checks them). Import order, Wayland's `PYGLFW_LIBRARY`, headless runs
  and the GL conventions: `tasks/reference/gl-toolkit.md`.
- `src/gacalc/nbplotutils.py` — the matplotlib plotting helpers, **deprecated**
  (2026-12-01): no notebook uses them now (every figure is ePiX), and they stay only for
  outside code until a later version removes them.
- `src/gacalc/nbdisplay.py` — display-only notebook helpers (sympy + IPython, no
  matplotlib): `show_mult(a, b)`, the term-by-term product table and its sum;
  `show_equal(*steps)`, a chain `left = … = right` as a written proof has it (each step
  a LaTeX string or a value, the values checked equal, terms that cancel numbered alike
  under an `\underbrace`; `match_terms=True` numbers a law's two sides against each
  other; a long chain is one flat block, every `=` in one column and a row for each
  blade, and two ends that print alike need a name:
  `tasks/reference/equality-chain-layout.md`); and `at_values(value, values)`, which
  substitutes plot values into a symbolic result (`values_for(p, [2, 0.5, 0])` makes the
  pairs for a vector built by `G.symbolic_vector(prefix="p")`), and `show(*values)` /
  `kind(value)`, each value shown as `Type:  <LaTeX>`; every notebook imports them from
  here.
- **Reference notebooks state identities and never demonstrate them** (no `show_equal`
  or `show_mult` there); each stated form is asserted in
  `tests/test_reference_notebook_identities.py`. Rules:
  `tasks/reference/demo-and-book-notebooks.md`.
- `src/gacalc/epixscene/` — the **ePiX scene helpers** the book's figures and
  live-figure notebooks draw with (`scene2d`, `scene3d`, `frame_scene`,
  `bootstrap_live`, `line_scene`, `paper_scene`, `venn_scene`; CC0, each module says
  so). ePiX is built from source in the image and is not on PyPI, so they import only
  where it is installed; `import gacalc` never loads them
  (`tests/test_epixscene_import_boundary.py`), and the root `conftest.py` skips them
  when `epix` is missing. **A notebook's figures live in `epixscene/figures/`, one
  module per notebook** (`notebooks/reflection-3d.py` → `figures.reflection_3d`): a
  figure cell is one call, `figures.given(x=x, a=a, values=values)`, the math stays in
  the notebook (`tasks/reference/demo-and-book-notebooks.md`, "Figure modules"). A basis
  blade typed into a figure label goes through `base.with_basis_names`, so it follows
  `set_basis_names`. **Every right angle in a figure gets the right-angle square**
  (`frame_scene.right_angle`); **a figure about vectors draws both graph papers**, the
  standard sheet and, in brown, the relative sheet its vector implies
  (`tasks/reference/figure-graph-paper.md`); figure rules:
  `tasks/reference/book-and-docs-pipeline.md`, "Figure conventions".
- `notebooks/` — **every notebook** (jupytext percent-format `.py`;
  `notebooks/README.md` lists them), the one directory `make jupyter` opens. Four kinds
  and one standalone reference, `everything-in-2d.py`, which is not in the book. **A new
  notebook starts with the header JupyterLab saves** (copy a neighbour's;
  `tasks/reference/demo-and-book-notebooks.md`, "What every notebook shares"). The
  kinds, by role (`tasks/reference/demo-and-book-notebooks.md`,
  `book-notebook-teaching-style.md`): the book's **companions**, one per page and named
  after it; the **reference notebooks** (`reference-<operation>.py`, one operation each,
  the book's appendix, linked from the one-page `book/docs/reference-card.rst`); the
  **preview** `preview-moving-a-triangle.py`, a Part I page by itself that shows and
  explains nothing (code hidden, numbers only); and the **explorations** that make up
  the book's Part IV: `displaymv.py` (general `Gn`), `displayg2.py`/`displayg3.py` (the
  product with the specialized classes) and their follow-ons `displayg2areas.py`,
  `displayg2transforms.py`, `displayg3measures.py`, `displaygraded.py` (graded
  subtypes), `displayvectorcalc.py` (i/j/k display symbols + `cross`),
  `displaytransforms.py` (translate/scale/rotate and the graph-paper pictures),
  `displayrotations.py` (the versor sandwich against the projection formula),
  `displayproofs.py` (laws checked term by term, each tagged with its Lean twin).
  `entrypoint/docs.sh` converts them into `book/docs/notebooks/*.ipynb` (build output)
  for the book; `conf.py`'s `exclude_patterns` lists any the book leaves out. Each
  starts with the license header in a `remove-cell` cell.
- `tests/` — `test_multivector.py` (`Gn`), `test_conformance.py` (parametrized over
  `[Gn, G]`), `test_graded.py` (graded subtypes), `test_generator.py` (the generator's
  own logic), `test_vectorcalc.py` (cross product), `test_blade_symbols.py`
  (display-symbol map), and more. **~1,600 tests** (incl. doctests via
  `--doctest-modules`); `make test` skips the ones marked `slow`.
- `tools/gen_specialized.py` — the code generator (builds each module as Python `ast`
  nodes, rendered with `ast.unparse`); `tools/astbuild.py` — its domain-agnostic
  node-builder DSL; `tools/bench.py` — `Gn`-vs-specialized benchmark.
- `entrypoint/` — container build/run scripts and **a large vendored Emacs
  `.emacs.d/elpa/` tree**. **The vendored Emacs tree is intentional and off-limits.** It
  is committed on purpose so the author has a reproducible Emacs environment; do **not**
  read, edit, reformat, gitignore, or factor it into any analysis. Tooling that walks
  the repo (e.g. `format.sh`) is scoped away from it (see Dev workflow).
- **Search with `git grep`, never `grep -r` from the repo root.** A recursive grep walks
  `proofs/.lake` (the fetched Mathlib, 7.7 GB, gitignored) and the vendored Emacs tree,
  and runs for minutes; `git grep` reads tracked files only.

**Layering (acyclic invariant).** `base.py` may import a *leaf* — a module that imports
nothing internal, is representation-agnostic, and is cheap to import — but nothing at or
above its layer; the only such leaf is `functions.py` (whose `TypeVar` is **unbounded**
precisely to keep it importable by `base` without a cycle). The one deliberate reach
*up*: `ComposableFunction.to_matrix` / `.to_matrix_template` import `gacalc.transforms`
**inside the method body** — never promote those to module-level imports. Full
rationale: `tasks/reference/design-decisions.md`,
`transform-and-composable-function-layer.md`.

## Architecture

**Abstract base + interchange protocol.** `MultiVectorBase` (in `base.py`) holds every
representation-independent method, written against a tiny interchange protocol so a
concrete representation only implements the primitives. The boundary is *"touches the
raw representation,"* not *"transitively uses the product"* — e.g.
`inner_product`/`reverse`/`project` live in the ABC and call `self * other`, dispatched
to the concrete type.

- **Primitives** a concrete class must supply: `from_blade_dict` (classmethod),
  `to_blade_dict`, `_geometric_product`, and `__eq__`. Shared methods build results via
  `type(self).from_blade_dict()` / `type(self).zero()` so they stay polymorphic.
- A *blade* is a tuple of basis-vector indices, e.g. `(1, 2)` ≙ e₁ * e₂; **Euclidean
  signature is hardcoded** (eᵢeᵢ = 1). Full blade-dict contract — canonical keys and the
  `ValueError` on a non-canonical one, zero-omission, the eager/lazy hidden-zero split,
  and the graded silent-drop ("exp() trap") — is in
  `tasks/reference/blade-dict-interchange.md`.
- `Gn` (`gn.py`) is the slow-but-obviously-correct reference (eager `sympy.simplify`);
  `G` (`g*.py`) are the fast, lazy, code-generated specialized classes, provably
  consistent with `Gn`. Every generated value type is `@typing.final` +
  `@dataclass(frozen=True, slots=True)`, and `Gn` is frozen too (immutable — "changing a
  coordinate" means rebinding, `v = Vector(-v.x, v.y)`). Coefficient type is
  `Real = int | float | sympy.Expr` (a concrete union, deliberately not `numbers.Real`).
- **Iteration yields coefficient VALUES in blade order** — `list(v)` is a vector's
  coordinate tuple and feeds numpy/plotting directly; to decompose into single-blade
  terms iterate `to_blade_dict()`. Read one coefficient with `value.coefficient(blade)`
  (a thin `to_blade_dict()` lookup — `scalar_product` is the scalar product `⟨A B⟩`,
  sign-flipped vs the stored coefficient for grade ≥2, NOT a coefficient reader).

**Conventions the agent must obey while writing code (rationale in the reference
docs):**

- **Build vectors from the basis constants, and write every unit coefficient
  explicitly** — `2 * e_1 + 1 * e_2` (or `2 * g2.e_1 + 1 * g2.e_2`), **not**
  `Vector(coeff_e_1=2, coeff_e_2=1)` and **not** `2 * e_1 + e_2`. Make the implicit `1`
  explicit wherever a bare blade denotes a **coordinate vector** (every term of a sum,
  every element of a vector list, the coordinate args of `area`/`volume`/`signed_*`). A
  blade used as a **direction** stays bare — the plane/axis args of `cls.i(e_1, e_2)`,
  `plane_rotation(e_1, e_2)`, `versor_from_vectors(…)`, `project(onto=e_1)`,
  `coefficient(e_1)`. **Scope:** teaching-facing code (`src/` examples and docstrings,
  notebooks, the book). Tests may also call the public positional/keyword constructor,
  which is API under test, and product tests keep blade-dict literals as their expected
  values so the ground truth is not built with the operation under test
  (`tasks/reference/design-decisions.md`).
- **Write a symbolic coefficient through `from_real`** — `G.from_real(s_1) * e_1`
  (graded modules, where `G.from_real` returns the algebra's `Scalar`; never
  `Scalar(s_1)`), `Gn.from_real(a_1) * gn.e_1` (`Gn`), never bare `s_1 * e_1`: sympy's
  `Expr.__mul__` makes pyright (Emacs) type the bare form as `Expr`. Number literals
  stay bare (`2 * e_1`). Representation-agnostic library bodies put the multivector on
  the left instead (`cls.from_real` raises on a scalar-less graded type), and a library
  body that needs a `G` holding a number writes `cls.from_blade_dict({(): x})`, since
  `G.from_real` returns a `Scalar`.
  `tasks/reference/pyright-sympy-coefficient-typing.md`.
- **A symbolic vector comes from a constructor** — `G.symbolic_vector(prefix="p")`
  (`g2`, `g3`), `Gn.symbolic_multivector(n=4, prefix="a").r_vector_part(1)` (`Gn`) — in
  notebooks, tests and docstring examples alike, never a `sympy.symbols` line and a
  hand-assembled `p_1 * e_1 + …`, unless the code uses a coordinate by name.
  `make format` fails on a hand-built one with no reason to stay
  (`tools/find_hand_built_symbolic.py`; `--all` lists every one). Rule and exceptions:
  `tasks/reference/demo-and-book-notebooks.md`.
- **Use the predefined basis constant** (`e_1`, `g3.e_3`, `Vector.e_1`, `gn.e_2`) in
  tests/examples/notebooks/docs — never `cls.basis_vector(i)` when a constant exists
  (`basis_vector` is for representation-agnostic library code where `cls` is a
  parameter). Module-level constants are the *graded* type (`from gacalc.g2 import e_1`
  is a `Vector`); a class exposes its own basis blades at that class's type
  (`Vector.e_1`, `G.e_1`); `Gn` has none.
- **No local aliases** for a value that already has a canonical name (reference
  `Vector.e_1` / `Bivector.e_12` directly, never `E1 = Vector.basis_vector(1)`).
  Carve-outs: the full-`G` demo notebooks (`displayg2`, `displayg2transforms`,
  `displayg3`) may alias full-class constants to bare names, and `displayvectorcalc`
  binds `i, j, k = e_1, e_2, e_3` (the vector-calculus names it teaches; the maintainer,
  2026-08-31). Also allowed: a local named after what its basis vector stands for
  (`time = e_1`, `distance = e_2`; William Emerison Six <billsix@gmail.com>,
  2026-12-26).
- **Dot product for vectors, scalar product only where it is meant** — when the operands
  are vectors and a number is wanted, write `a.dot(b).scalar_part()` (the familiar
  `a · b`, read out as a `Real`), not `a.scalar_product(b)`, and make sure the operands
  are vectors (call `MultiVectorBase.require_vector(value)` / `require_vectors(values)`,
  unless they are already known to be vectors, e.g. a `Frame`'s own). For two vectors
  the two products agree, but a reader knows the dot product. Use `scalar_product`
  (`A ∗ B = ⟨A * B⟩`) only where that operation is the one meant, as where Hestenes
  defines a result with it (cite the page). The maintainer's rule, William Emerison Six
  <billsix@gmail.com>, 2026-11-04.
- **Write the named geometric operation where the code means it** — `project`, `reject`,
  `reflect`, a rotation factory, `coefficient` — not the dot-product formula it reduces
  to, even when the formula is faster. The code is read by students; the generated
  `g*.py` classes are where speed lives. The primitives' own definitions are the
  exception, and so is code whose subject is the dot product (a notebook teaching
  `a·b + a∧b = ab`, the reciprocal frame's `vⁱ · y`). (William Emerison Six
  <billsix@gmail.com>, 2026-11-07)
- **Check "must be a vector" with the shared guard** —
  `MultiVectorBase.require_vector(value)` / `require_vectors(values)` (`base.py`), which
  raise `ValueError` naming the caller and its call site, read from the Python stack
  (`describe_caller`; no context string). A new guard is marked `@validation_guard` so a
  guard calling a guard still names the real caller. Never a bare `assert` (gone under
  `python -O`), a hand-rolled `is_vector()` loop, or a `TypeError` (reserved for a
  genuine `isinstance` type check, like `g2.rotate_90_degrees`). "Must be a frame" has
  its own guard, `require_frame(vectors)` (`frame.py`): it requires vectors and then
  their independence. Never hand-roll an `if not is_frame(...): raise`.
- **Express rotations via the factories, never hand-built** — `plane_rotation(a, b)(θ)`
  (plane + angle), `projection_rotation`/`versor_rotation`/`versor_from_vectors`
  (from/to, keyword args), or the 𝒢₂ `rotate_90_degrees()` for quarter turns (and
  `g2.Vector.rotate(θ)` for a 𝒢₂ turn by an angle). A versor built by trigonometry as a
  data literal is treated as a regression.
- **`magnitude`/`inverse` preserve numeric input** — float-in → float-out; int routes
  through sympy for exactness; symbolic stays symbolic. Don't reintroduce an
  unconditional `sympy.sqrt`/`sympify` (guarded by `tests/test_numeric_magnitude.py`).
- **Terminology:** 𝒢ₙ denotes the *algebra*; an instance is an *element of* 𝒢ₙ; classes
  are named after their algebra; the dimension parameter is `n` (never `grade`).
- **"Reduction to the natural basis" is an accepted duplicate-definition theme** — an
  operation may additionally have a natural-basis (frame-reduction) variant that rotates
  the figure to a standard frame, does the easy version, and rotates back; the
  Hestenes-derived definition stays the canonical/primary one. Mark the variant with an
  `NB`/`_nb` suffix — Lean `projectNB`/`rejectNB`, Python `project_nb`/`reject_nb` — the
  stand-in for a prime. Same spirit as the duplicate 𝒢₂ `rotate_90_degrees`. It is also
  a **non-circular bootstrap**: 3 elementary plane rotations (`rotXY`/`rotXZ`/`rotYZ`,
  not versors) → project/reject + the geometric product/cross via reduce-to-2-D → a
  **general rotation defined from project/reject** (`transforms.projection_rotation`).
  Full theme + the arc: `tasks/reference/reduction-to-natural-basis.md`.

Deep mechanics + every "Caveat —" block (frozen+slots property-write quirk,
frozen≠hashable, coefficient-view re-simplify on `Gn`, custom blade display symbols,
`Real` vs `numbers.Real`, the composable-function hierarchy, rotations/versors + the
versor sandwich derivation, `plane_rotation`, `to_matrix`/`to_matrix_template`,
project/reject grade-narrowing) live in:

- `tasks/reference/design-decisions.md` — frozen/immutability, `Gn`/`G`, coefficient
  type, magnitude preservation, custom blade symbols, coefficient views, terminology,
  `exp`.
- `tasks/reference/transform-and-composable-function-layer.md` — the composable-function
  hierarchy, the rotation factories/versors, `to_matrix`/`to_matrix_template`, the
  quarter turn.
- `tasks/reference/unit-bivector-and-rotors.md` — the unit bivector `i`/plane and the
  rotor math.
- `tasks/reference/blade-dict-interchange.md` — iteration/coefficient readback + the
  interchange contract.
- `tasks/reference/generated-product-typing.md` — project/reject grade-narrowing +
  precise product typing.

## Operators

- `*` geometric product · `^` wedge (outer) product · `@` composition of
  `InvertibleFunction`s (use `@` when the chain fits one line, `compose([...])` when it
  would wrap — see the transform layer reference; numpy's matrix `@` is unaffected)
- `<` left contraction (`a.left_contraction(b)`) · `>` right contraction
  (`a.right_contraction(b)`) — Taylor 2021 p.103; grade `m−k` / `k−m`, and **include
  grade 0** unlike the Hestenes `inner_product` (see
  `tasks/reference/contraction-and-dot-definitions.md`)
- `abs(mv)` → magnitude · inverse via `.inverse()` · `A / B` quotient
  (`= A * B.inverse()`; a bare number's inverse is its reciprocal, so `v / s` divides
  every coefficient)
- rotations: `transforms.projection_rotation(from, to)` / `versor_rotation(from, to)` /
  `plane_rotation(a, b)` / `bivector_rotation(i)` (plane from a bivector; free-function
  factories); `MultiVectorBase.versor_from_vectors(from, to)` (the versor builder) and
  `rotor_from_vectors(from, to)` (= that versor normalized: a rotor, i.e. a unit versor,
  reverse sandwich) — any plane / representation; a versor's
  `magnitude()`/`plane_of_rotation()`/`angle()`/`conjugate()` read `r`, `I`, `θ`, `R̄`
  back out of `R = r * (cos(θ) + I * sin(θ))`
- cross product (𝒢₃ only): `vectorcalc.cross(a, b)` = `(a ∧ b) I₃⁻¹` (the dual of the
  wedge; right-handed, `e₁ × e₂ = e₃`) / `a.cross(b)` (on 𝒢₃'s generated `Vector` a
  closed form typed `Vector -> Vector`). Dot of two vectors = `a.dot(b).scalar_part()`;
  scalar triple product = `measure.signed_volume` — no aliases
- quarter turn (𝒢₂ only): `g2.Vector.rotate_90_degrees()` / the `g2.rotate_90_degrees()`
  `InvertibleFunction` factory — `= v * e_12` (+90° e₁→e₂, exact); the inverse is
  `v * -e_12`
- rotation by an angle (𝒢₂ only): `g2.Vector.rotate(θ)` =
  `cos(θ) * v + sin(θ) * v.rotate_90_degrees()` (the book's `eq-rotate-formula`); any
  plane / representation: `plane_rotation(a, b)(θ)`
- plane helpers: `cls.bivector_from_vectors(a, b)` builds the raw wedge `a ∧ b`;
  `cls.i(a, b)` normalizes it to the plane's **unit** bivector (`i² = −1`) — a
  classmethod on the full types; `.i()` (no args) gets a value's own unit plane
  (`Bivector.i()` = normalize, `Versor.i()` = plane of rotation) — an instance method on
  the graded types. **All return a BIVECTOR, never a versor**, and are type-precise on
  the specialized types. `i` **raises `ValueError` on parallel vectors**. Math + the
  classmethod/instance split: `tasks/reference/unit-bivector-and-rotors.md`
- `mv.exp()` — exponential map, defined for a scalar or a **negative-square** blade
  (`A² < 0`: a bivector / the 𝒢₃ pseudoscalar): `cos(|A|) + sin(|A|) * Â` — **exp of a
  bivector IS a rotor** (`Bivector_n.exp() -> Versor_n`). A **vector** (`A² > 0`) is
  **rejected** with `ValueError` (the hyperbolic Minkowski-boost branch was removed —
  meaningless in this Euclidean library). See `tasks/reference/design-decisions.md`,
  `unit-bivector-and-rotors.md`.

## Code generation

**Generate first, study the real files, then fix the generator — never reason from
memory or hand-edit the output.** Because `g1.py`/`g2.py`/`g3.py` are gitignored, they
may be absent or stale. For any question about the *generated* code: (1) `make generate`
to materialize the files; (2) read the actual generated source (and a REPL repro); (3)
only then change `tools/gen_specialized.py` (or `tools/astbuild.py`) and regenerate. The
generated `.py` are build artifacts — hand-editing them is always wrong and will be
overwritten.

**Consequence for review: a correct generator change shows up in `git diff` as a
`tools/` diff and *nothing* under `src/gacalc/`.** The regenerated modules are
gitignored, so they change on disk but never in `git status`/`git diff` — a thin
`tools/`-only diff is the *expected, healthy* shape, not a sign work was skipped. To see
the emitted code, open `src/gacalc/` on disk after `make generate`, not git.

The AST/`astbuild`/`cse` mechanics, the type registry + `resolve`/`product_result`, the
doc-region-marker machinery and its prefix-free naming, where generation happens (dev vs
`make dist`/`release`, the `GACALC_DIMS` env var, the wheel bake), and how to
change/extend it live in `tasks/reference/code-generator-architecture.md` (the
how-it's-wired map) and `generated-product-typing.md` (the precise-typing rationale).
Cost + why g4/g5 are release-only: `generated-algebra-generation-cost.md`. How every
generated method gets a docstring (the `inject_method_docstrings` pass + the
grade-specialized `CUSTOM_METHOD_DOCS` table for g1–g3): `generated-docstrings.md`. Run
**`make check-regions`** after touching markers or the generator.

## Coding standard (Python)

**The portable standard lives in the shared cross-project doc
`runClaudeInContainer/tasks/reference/python-coding-standard.md`** (canonical:
github.com/billsix/runClaudeInContainer) — the (a) ruff-enforces-mechanically / (b)
judgment-calls split, naming grammar, expressions/CQS, `sum`/`math.prod` folds, the
idioms checklist, type-annotation policy, generics parameterization, inline-once, the
extraction rules, comments, the conditional Rules A–E, and the modern-Python list.
**gacalc's own worked examples and type-layer specifics (the `base.reject` extraction,
the `nbplotutils` dedup, `ComposableFunction`/ `InvertibleFunction` invariance, the
annotation-sweep exemptions) are in `tasks/reference/python-coding-standard-gacalc.md`**
— read both. Read before reshaping Python. A green `make format` is authority for
everything ruff checks.

Repo-specific invariants the agent must obey (rationale in the shared doc + the docs
named):

- **Line length is the formatter's job, NOT a design input** — write the clearer form
  and let `ruff format` wrap it; never reject a ternary/`match` arm/call for exceeding
  88 cols.
- **`m` and `b` are protected terse names** — `translate(b=…)` / `uniform_scale(m=…)`
  are named for `f(x) = m·x + b`; do **not** "improve" them to `offset`/`factor`, and
  call them by keyword in teaching code.
- **An externally-defined name overrides the naming rules** — `_repr_latex_` (Jupyter
  looks it up), `__post_init__`/`__eq__`/`__iter__`/`__matmul__`, and the interchange
  primitives (`from_blade_dict`/`to_blade_dict`/`_geometric_product`, fixed by
  `MultiVectorBase`); match them exactly and suppress a linter narrowly with the reason
  at the site.
- **A local bound to a class/type object is named `cls`** (e.g. `cls = type(vector)`),
  never `representation`/`klass`. **The dimension is `n`, never `grade`.**
- **Variable names follow the Hestenes grade-class convention** — a **Greek** letter for
  a scalar (`θ`, `α`, `λ`; Latin fallback where Greek hurts), **lowercase Latin** for a
  vector (`a`, `v`, `x`), **CAPITAL Latin** for a bivector/trivector/pseudoscalar or any
  general multivector/versor (`A`, `B`, `R`, `I`). Applies to **locals + private helpers
  only** (public parameters stay — N803 on, N806 off). The rule table, the
  Greek-vs-Latin-fallback caveat (cos/sin values and descriptive scalar names stay
  Latin), the exempt-names list, and the tooling facts (Greek passes ruff/ty) are in
  `tasks/reference/hestenes-variable-notation.md`.
- **The notebooks are hand-written Python under the full standard — every binding
  typed** (the maintainer, 2026-10-09). `notebooks/*.py` annotate every assignment
  (`a: Vector = a_1 * e_1 + a_2 * e_2`, `R: Versor = …`,
  `magnitude: Real = b.magnitude()`), declare each name on the line above a
  `sympy.symbols` unpack (`a_1: sympy.Symbol`), and annotate every `def`'s parameters
  and return — exactly as `tests/` does; a `1 + 1` placeholder has nothing to type.
  `make format` runs `ty check notebooks`, which catches wrong types but not missing
  ones. For those, run `tools/check_annotations.py` by hand: it walks `notebooks/` too
  and lists each missing annotation as a row. It is a report, not a gate; it never fails
  a build. **A `>>>` docstring example is code under the same rule**
  (`>>> v: Vector = …`; each unpacked name declared on a `>>>` line above,
  `>>> a: sympy.Symbol`): `ty` does not read docstrings, so the same tool reports a bare
  one as a `DOCTEST` row, and the generated modules' examples are fixed in
  `tools/gen_specialized.py` (William Emerison Six <billsix@gmail.com>, 2026-11-22).
- **Prefer `match` / total dispatch for structural case analysis** — the cross-project
  "Prefer total dispatch over an open-ended conditional chain" convention, and it
  applies to the **Lean proofs** (`proofs/`) as much as the Python. Where a definition
  dispatches on structure (a grade/`n`, a constructor, a tag), write a `match` with a
  mandatory-feeling default rather than an `if`/`elif` chain; the Lean grade projection
  `rVectorPart` (`proofs/GacalcProofs/GradeProjection.lean`) is the model. Caveat:
  `match` earns its keep on *structural* patterns — don't convert a two-branch boolean
  guard into one.
- Conditional refactoring worked examples:
  `tasks/reference/conditional-refactoring-rules.md`. Type-annotation exemptions
  catalogue: `tasks/reference/type-annotation-exemptions.md` (re-run
  `python tools/check_annotations.py` after reshaping hand-written Python — a row it
  reports that is not in that doc is a genuine gap).

## Dev workflow

**Work happens in the container** (the image's pinned toolchain), interactively via
`make shell` or a dedicated `make` target wrapping `podman run`. The only step that runs
on the **host** is `git` (commits are the author's job, outside the container). Prefer a
containerized `make` target over a "run it on your host" instruction.

- **`make test`** — the everyday suite: regenerates the gitignored `g*.py`, then runs
  `pytest -m "not slow"` inside the container (exit 0/nonzero contract; `pytest.ini`
  sets `pythonpath = src`, `testpaths = src tests tools`, `addopts = --doctest-modules`
  so docstrings run as tests). **A `tools/` script must be import-safe** (its work in a
  `main()` under `if __name__ == "__main__":`): `--doctest-modules` imports every file
  in `testpaths`, so a script that opens a window or exits at import breaks collection.
  **`make test-full`** runs everything, the tests marked `@pytest.mark.slow` included
  (~1,600 tests, ~27 min, nearly all of it the 3D symbolic frame tests); CI runs it.
  **Mark a new test `slow` when it takes over 10 s in the container** (the marker is
  registered in `pytest.ini`; mark only the slow parametrized cases, with
  `pytest.param(..., marks=pytest.mark.slow)`), timed in `make test`'s own run, not the
  full one, where sympy's cache can make a test look fast after a slow one. Quick host
  run: `python -m pytest -q -m "not slow"` after `make generate`.

- **`entrypoint/format.sh`** (via `make format`, the real gate) — `ruff check --fix`,
  `ruff format`, `ty check` (`src` including the generated g1–g3,
  `tests`/`tools`/`notebooks`, all clean), `tools/check_changelog.py` (the
  version↔changelog guard), and `tools/find_hand_built_symbolic.py` (a symbolic vector
  comes from a constructor), then mdformat over the Markdown (88 columns, the root
  `.mdformat.toml`). `make check-changelog` runs that guard alone on the host. The
  vendored Emacs tree is excluded via `extend-exclude` in `pyproject.toml [tool.ruff]`,
  **not** a CLI flag (`ruff format` rejects `--extend-exclude`) — don't "fix"
  `format.sh` to pass it.

- **`make ci-local`** (local only) — runs the `make` lines in `.github/workflows/`
  (`checks.yml` and `lean.yml`) with images built without the layer cache, then a
  PASS/FAIL line per job (`CACHED=1` reuses the cache). Run it before asking to merge.
  Two jobs depend on what the branch (and the working tree) changes against
  `CI_LOCAL_BASE` (`master`); the path lists are in the `Makefile`:

  - **`make test` runs in place of the `test` job's `make test-full`** (about 2 min
    against about 32) unless a file in `CI_LOCAL_SLOW_PATHS` changed (the code the slow
    tests exercise, and those tests). GitHub runs the full suite on every push. A new
    `slow` test in another file must be added to that list.
  - **The Lean job is left out** (15 to 28 min; GitHub runs it on `v*` tags only) unless
    a file in `CI_LOCAL_LEAN_PATHS` changed (`proofs/` and what the image is built
    from).

  `make ci-local FULL=1` runs everything. An ordinary branch took 26 min against 97 for
  a full run (2026-12-19). The output says what ran and what was left out; a merge
  request repeats it. The tool is `tools/ci_local.py`, vendored from
  github.com/billsix/runClaudeInContainer `tasks/reference/ci_local.py`. Record:
  `tasks/archive/2026/12/19/ci-local-runs-the-fast-suite.md`.

- **`make check-generated`** — regenerates twice, asserts byte-identical (determinism
  guard; ~30s, make/CI target, not part of the default `pytest`).

- **`make check-notebooks`** — runs `basedpyright notebooks/` in the container
  (`make format`'s `ty` checks the notebooks too). Kept separate from `make test` so a
  version bump can't redden it; `pyrightconfig.json` scopes it to `notebooks/`, sets
  pyright's `"standard"` rule set (basedpyright's default is stricter) and turns
  `reportUnusedExpression` and `reportRedeclaration` off there only (a cell's last bare
  expression is its output; each cell re-annotates the names it binds, and basedpyright
  reports even a same-type re-annotation; no notebook carries a per-line
  `pyright: ignore`). It checks every notebook, the ePiX ones included: an image with
  ePiX installs it in compat editable mode so pyright and ty can follow it to its
  `py.typed` and `_epix.pyi`, and the lean image installs only those types
  (`entrypoint/install-epix-stubs.sh`). It must **not** hardcode `pythonVersion` (a
  mismatch with the image's Python makes pyright emit spurious "refers to itself" errors
  — let it auto-detect).

- **`make notebooks-ipynb`** — converts every `notebooks/*.py` (jupytext percent format,
  the committed source) to a gitignored `.ipynb`. **`make spyder`** opens the Spyder
  IDE; it needs an image built with `USE_SPYDER=1` (default 0) and says so if not.

- **Pinned image dependencies** — the image installs every Python package at the exact
  version in `constraints.txt` (a `pip freeze` of a clean venv holding
  `pyproject.toml`'s dependencies + extras and `entrypoint/image-requirements.in`,
  written by `make update-pins`), applied in the Dockerfile's late dependency layer with
  `pip install --force-reinstall` (`entrypoint/pyproject_requirements.py` turns the
  pyproject lists into a requirements file, since pip cannot install them without
  gacalc); `pyproject.toml` stays loose for the library's consumers. The format gate's
  `ruff` and `ty` come from the `dev` extra, so they are pinned there too, never
  installed from dnf (a dnf package cannot be pinned, and CI's fresh image would get a
  newer gate than a local one). basedpyright (the Emacs language server and the
  notebooks gate; its wheel brings Node.js, so no npm) is pinned the same way, from
  `entrypoint/image-requirements.in`. To bump: `make update-pins` (needs the network),
  then `make image` and the gates.

- **`make generate`** / **`make generate-all`** (g1–g5) / **`make test-all-dims`** (the
  full-dim gate: generates g1–g5, runs `ty check --no-respect-ignore-files src` over
  them in full context, then the suite).

- **`make lean`** — build + verify the Lean 4 / Mathlib proofs in `proofs/`
  (machine-checked math behind the GA derivations; an independent oracle, NOT a check of
  the Python). Runs `proofs/check.sh` (`lake build --wfail`, a `sorry`/`admit` source
  grep, and the axioms gate `proofs/scripts/CheckAxioms.lean`: only
  `propext`/`Classical.choice`/`Quot.sound` allowed) in the container; needs an image
  with `USE_LEAN=1` (the default full image). Mathlib is **baked into the image** under
  `USE_LEAN` so this runs offline (adds several GB — Lean images only). See
  `proofs/README.md`, `tasks/reference/lean-for-gacalc.md` (beginner orientation) and
  `tasks/reference/lean-ga-proof-architecture.md` (architecture, techniques, what's
  proven, and the program decisions; the original umbrella is archived at
  `tasks/archive/2026/10/04/investigate-lean-proofs-for-ga.md`). **The `G1`/`G2`/`G3`
  files are ordered to mirror how algebra is taught** — the vector-space ops
  (`add`/`sub`/`neg`/`smul`) before the product (`mul`/`wedge`/`dot`), and each
  algebra's laws stated with it (no shared `AlgebraLaws` file); keep new declarations in
  that order (`tasks/reference/algebra-teaching-order.md`).

- **`make image`** then **`make shell`** — containerized dev; Jupyter on port 8888.
  **`make update-emacs-packages`** — refresh the vendored Emacs packages
  (maintainer-only, rarely).

- **`make image MINIMAL_IMAGE=1`** — a **lean image** (~3.4 GB vs the full ~17.1 GB,
  measured 2026-11-20) that still runs the full `make test` gate. `MINIMAL_IMAGE=1`
  flips the six optional-feature flags off
  (`USE_EMACS`/`BUILD_DOCS`/`USE_JUPYTER`/`USE_LEAN`/`USE_EPIX`/`USE_TEX_LABELS` → 0),
  dropping Emacs, the TeX distribution (both the nbconvert-PDF `03` and the Sphinx-book
  `04` LaTeX), the Lean 4 theorem-prover toolchain, the Sphinx doc stack, ePiX, and the
  graphers' `texExpToPng` labels — none of which pytest/doctests need. Use it for: the
  test/lint gate, fast CI, and building nested inside a
  runClaudeInContainer/runCrushInContainer sandbox where a 7 GB image is wasteful.
  **`MINIMAL_IMAGE` is a build-content signal, deliberately separate from
  `NESTED_PODMAN`** (which is run-capability only, used by `PODMAN_RUN_FLAGS`); the
  sandbox does **not** auto-set it, so a plain nested `make image` builds the full image
  unless you ask for lean. What the lean image *cannot* do: `make docs` (needs
  `BUILD_DOCS=1`), notebook "Export to PDF" (`USE_JUPYTER=1`), Lean proofs
  (`USE_LEAN=1`), ePiX figures (`USE_EPIX=1`), TeX labels in the graphers
  (`USE_TEX_LABELS=1`), or an in-container Emacs (`USE_EMACS=1`) — pass the specific
  flag to add one back (e.g. `make image MINIMAL_IMAGE=1 BUILD_DOCS=1`). Convention:
  runClaudeInContainer `tasks/reference/minimal-nested-images.md`.

- **ePiX in the image (`USE_EPIX=1`, the default):** the maintainer's mirror
  github.com/billsix/epix-mirror, built from source at the commit pinned by the
  Dockerfile's `EPIX_COMMIT` ARG (bump that one ARG to move it) and installed in
  `/usr/local` — `epix` (`.xp` → eepic), `elaps` (→ eps/pdf), `flix` (animations),
  `laps`, plus `libepix.a` + headers; the source stays at `/opt/epix-src` (its
  `samples/README` and `notebooks/` are the figure-writing reference; it is fetched to
  `/epix` only while epix-mirror's `build_py.sh` builds the extension, then moved — a
  bare `epix` directory in `/` would shadow the package as a namespace package when the
  cwd is `/`). Scripts: `entrypoint/06-install-epix.sh` (packages: git, meson/g++ — g++
  is a *runtime* need, the drivers compile each figure — ghostscript, ImageMagick, the
  TeX set) and `entrypoint/install-epix.sh` (shallow git fetch of the pin,
  `meson install`). ePiX draws **every figure**, the book's and the notebooks' (the
  explorations moved off matplotlib on 2026-12-01, replacing the 2026-10-06 decision
  that the two coexist): the book's LaTeX-native figure source is written in **Python**
  with the `epix` package (installed editable in `/venv`, nanobind extension built at
  image build): `book/figures/epix/*.py`, rendered by `make docs` via
  `tools/render_epix_figures.py` to `_static/epix/<name>.{pdf,png}` and referenced as
  `_static/epix/<name>.*`. **Every argument in a figure file is passed by keyword** —
  `polar(radius=1, angle=BETA)`, `epix.pen(color=..., width=...)`,
  `epix.black(intensity=0.45)` — so a figure reads as a scene description; the only
  exceptions are positional-only builtins (`math.cos(x)`). Checked and fixed by
  `python tools/check_epix_keywords.py [--fix]` (which also checks the known epix calls
  in the book notebooks that mention `epix`), a `make format` gate step (the
  maintainer's rule, 2026-10-07). The prose width of the notebooks (the book's and
  `notebooks/`) and figure scripts is checked by
  `python tools/check_notebook_prose_width.py [--fix]`, also a `make format` step, since
  E501 skips them. Every binding in a figure file is typed, as everywhere else
  (`fig: PendingFigure` declared above the `with`; `PendingFigure` is
  `gacalc.epixscene.scene2d`'s alias for what `epix.figure()` yields). **A label's
  colour matches the line/vector it labels** (the maintainer's rule, 2026-10-09) so a
  reader sees at a glance which label is which; `leg()`/`vector()` do it automatically,
  an explicit `epix.label()` on a coloured element sets `epix.label_color(color=…)`
  first. A book notebook may also draw ePiX figures **live** in its cells
  (`notebooks/frame-qr-*.py`, via `src/gacalc/epixscene/frame_scene.py`), which relies
  on `epix.figure()` resetting ePiX's global state per figure (`EPIX_COMMIT` `275adef…`
  or later). **Every ePiX figure, prebuilt or live, has the opaque `#f2f2f2`
  background** (`scene2d.BACKGROUND`): the render tool flattens the prebuilt PNGs onto
  it, and the live scene helpers pass it as `epix.figure(background=…)` (`EPIX_COMMIT`
  `797b944…` or later). Details: `tasks/reference/book-and-docs-pipeline.md` ("ePiX
  figures").

- **`make docs`** — builds the Sphinx book ("Geometry 2", `book/docs/`) to HTML + PDF
  into `output/gacalc/` (needs an image built with `BUILD_DOCS=1`, the default). It ends
  by running `tools/check_math_overflow.py`, and **fails** if an equation or table runs
  past the PDF's margin, or a box (a table) is taller than a page (after copying the PDF
  and the LaTeX log, `output/gacalc/geometry2.log`). Long computed math breaks itself
  into rows (`base.LATEX_LINE_WIDTH`); a hand-written `.. math::` block needs `\\` at
  each line break (`tasks/reference/book-and-docs-pipeline.md`).

- **`make dist`** (build sdist+wheel, `GACALC_DIMS=1,2,3,4,5`) → **`make upload`** /
  **`make upload-test`** (interactive `twine`) → **`make release`** (build + upload +
  host `git tag`). Bump `version` in `pyproject.toml` first — PyPI/TestPyPI permanently
  reject a re-used version, and `release` refuses if a `v<version>` tag exists. The
  upload targets mount `~/.pypirc` and pass `TWINE_PASSWORD` into the container: a
  recorded exception to the rule that no publish credential enters a container (William
  Emerison Six <billsix@gmail.com>, 2026-12-26). A `git push` credential still never
  does.

- Packaging: `pyproject.toml` (setuptools, `src/` layout); runtime deps are **only**
  `numpy` + `sympy`; extras `notebooks`/`jupyter`/`dev`/`gl` (`gl` = glfw, PyOpenGL,
  imgui-bundle, Pillow for `gacalc.gl`; the image always installs it, plus its system
  libraries from `entrypoint/07-install-gl.sh`, so that `make test` can import
  `gacalc.gl`); there is **no `requirements.txt`**. The package ships the PEP 561
  `py.typed` marker (package data), so a consumer's mypy/pyright reads gacalc's
  annotations. License LGPL-2.1-only.

- \*\*License headers: every `.py` file (source, tests, tools, notebooks) starts with
  the project's LGPL-2.1-only header — copy it verbatim from
  `tests/test_rotate_90_degrees.py` — with
  `Copyright (c) 2025-2026 William Emerison Six` (this project began in 2025). Never the
  MIT / `2018-…` header: that belongs to modelviewprojection, a different project under
  the same author. Lean files carry no header. (Corrected 2026-10-05 after three new
  test files shipped with the wrong header.)

Rationale (why the dev gate skips the generated code + how to actually type-check it in
full context, the PyPI-403 catalogue + credential resolution order, the JupyterLab
bakes, the savefig-inside-`with` verification lesson):
`tasks/reference/design-decisions.md` › "Packaging & dev workflow" and
`generated-product-typing.md` › "High-dimension ty findings". The book build's
lualatex/no-EPUB/`texlive-luahbtex` details and content guide:
`tasks/reference/book-and-docs-pipeline.md`, `book-outline.md`.

## Continuous integration

CI (`.github/workflows/`) is a **thin wrapper over the make/Dockerfile system**: each
job is `checkout` → `make <target>`, all logic in make targets, so the same command runs
locally (`CONTAINER_CMD` auto-detects podman→docker; runners are `ubuntu-latest`). Every
job builds the lean image (`MINIMAL_IMAGE=1`). `checks.yml` runs on every push + PR as
four check-only jobs — **`format`** (`make check-format` = `make format` then
`git diff --exit-code`; runs the formatter in the disposable runner and fails on a diff,
never commits), **`test`** (`make test-full`, the whole suite), **`generated`**
(`make check-generated` then `make check-regions` — the codegen-determinism + doc-region
gates), and **`notebooks`** (`make check-notebooks`, basedpyright over `notebooks/`). A
separate **`lean.yml`** runs **`make lean MINIMAL_IMAGE=1 USE_LEAN=1`** (the
Lean/Mathlib proofs) **on `v*` tags only** — not per-push, since a Mathlib build is
heavy. If CI needs a step, add it as a `make` target first (runnable locally), never
inline YAML. Pin actions at Node 24 (`actions/checkout@v5`; `@v4` is the deprecated Node
20). Releases are **manual** by decision (`make dist`/`upload`/`release` → PyPI); a
tag-triggered PyPI publish was **declined** 2026-10-22
(`tasks/archive/2026/10/22/github-actions-pypi-publish-on-tag.md`).

**Every containerized target a CI job runs needs `: image` as a prerequisite** — a fresh
runner has no image, so a target that only does `podman run … gacalc` tries to *pull*
`gacalc:latest` and dies (`Error 125`; the bug that broke the first `test` run). It's
invisible locally, where an image already exists from a prior `make image`. **A
CI-facing check target hand-rolls a MINIMAL `podman run`
(`-v $(CURDIR):/gacalc:Z --entrypoint /bin/bash`, like `test`), NOT `make shell-exec`**
— `shell-exec` runs through `SHELL_RUN_FLAGS`, which carries `shell`'s GUI/dev
passthrough (`X_FLAGS_FOR_CONTAINER` with the `/tmp/.X11-unix` bind, Wayland,
`EXPOSE_PORT`, `ELPA_MOUNT`) plus `shell.sh`'s editable reinstall — all irrelevant and
fragile on a headless runner. `shell-exec` is for interactive/dev batch use; headless CI
gates use the minimal invocation.

**Every CLI tool a containerized gate shells out to must be installed by an
`entrypoint/0N-install-*.sh` group** — a tool missing from the image fails only on the
clean CI runner, never on a dev box whose image happens to carry it (same
invisible-locally class as the `: image` bug above). The break that proved it:
`make check-generated` died on `cmp: command not found` because `cmp` (from
**`diffutils`**) was not installed; fixed by adding `diffutils` to the base group
(`d478c9d`). The full gate → tool → install-group audit (and why `git` is deliberately
**absent** from the base image — a host concern for `check-format`'s `git diff`, while
`lean` installs its own for `lake`) is
`tasks/archive/2026/10/09/dockerfile-missing-ci-packages.md`.

**`make check-format` ends with `git diff --exit-code`, which compares the working tree
to the index.** Run nested on unstaged edits it passes every format step and still fails
at that last line; stage the edits first (CI checks out committed files and is not
affected). `format.sh` runs every step and then exits nonzero, so the log shows all the
red at once, but the final diff never runs while any step is red. The prose-width
checker (`tools/check_notebook_prose_width.py`) is one of those steps, since `ruff`
skips the notebooks for `E501`. GitHub's job logs need a login;
`https://api.github.com/repos/billsix/geometricalgebra/actions/runs` and its `/jobs`
answer anonymously. Record:
`tasks/archive/2026/11/25/fix-check-lean-arch-doc-names-format.md`.

## Performance

Specialized classes are ~15–35× faster than `Gn` numerically and **thousands×**
symbolically (`reverse` ~100–170×, `inner_product` ~40–60×) — `Gn`'s eager
`sympy.simplify` is ~100% of its cost and is kept slow-but-correct on purpose (it's the
oracle). Run `python tools/bench.py`; detail in `tasks/reference/design-decisions.md`.

## Presenting to students: prefer sine/cosine over dot/wedge

When a result is **presented to a student** (book, notebook, docstring, or a proof's
*stated* form), prefer the **sine/cosine-of-the-angle** phrasing over the raw
**dot/wedge** one wherever a faithful option exists — "the cosine of the angle between
them is 0" (perpendicular) / "the sine is 0" (parallel) / "area = |a| * |b| * sin(θ)"
are things a geometry-trig student can picture and draw; dot/wedge is the algebra
underneath. **Keep dot/wedge as the primitive and layer the trig phrasing on top** (e.g.
a `cos_between … = 0` corollary resting on a `dot … = 0` lemma), never trading the
robust, √/division-free primitive for a trig form whose only effect is to add `√`/`0÷0`
noise. Within reason; use discretion. Record:
`tasks/archive/2026/10/03/prefer-sine-cosine-presentation.md`; the follow-up corollaries
(both deferred items built 2026-10-09):
`tasks/archive/2026/10/09/prefer-sine-cosine-presentation-followups.md`.

## Math notation for readers: parentheses apply, `*` multiplies, every angle is named

Three rules for every place a reader sees math — book prose and figure labels, book and
demo notebooks, Python docstrings (hand-written and the generator's
`CUSTOM_METHOD_DOCS`), Lean doc comments, reference docs, README (William Emerison Six
<billsix@gmail.com>, 2026-10-08/09; the sweep that applied them is
`tasks/archive/2026/10/09/math-notation-parens-star-named-angles.md`):

<!-- notation-rule: begin -->  (the sweep codemod skips this span: it quotes the rejected forms)

- **Parentheses show function application, never multiplication** — `cos(θ)`,
  `\cos(\theta)`, not `cos θ` / `\cos\theta`. A reader from precalculus reads `cos θ` as
  a product.
- **Every multiplication has an explicit `*`, scalar or geometric** —
  `r * (cos(θ), sin(θ))`, `|a| * |b| * sin(θ)`, `\cos(\theta) * \vec{\mathbf{a}}`,
  `\vec{\mathbf{a}} * \mathbf{e}_{12}`, `e_1 * e_2 * e_1`. Juxtaposition never means a
  product where a reader sees math, so the typeset math reads exactly like the code,
  where `*` *is* the geometric product (Operators above). In LaTeX the symbol is a
  **literal `*`** in math mode — not `\ast`, not `\cdot` (the dot product), not `\times`
  (the cross product).
- **Every angle is named** — `sin(θ) = y/r`, `(cos(θ) = c, sin(θ) = s)`, `cos(θ) = 0`;
  never `sin = y/r`, `(cos = c, sin = s)`, `cos = 0`.
- **Typeset LaTeX writes vectors the way gacalc's output does** (`blade_latex` in
  `src/gacalc/base.py`): a vector `\vec{\mathbf{a}}`, a unit vector `\hat{\mathbf{a}}`,
  a basis vector `\vec{\mathbf{e}}_1`. A blade of grade 2 or more that is a **value** is
  written as the product of its basis vectors,
  `y * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2` (`1 * …` when it stands alone, as in
  `I = 1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2`), parenthesized after a vector,
  `\vec{\mathbf{a}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)`, so the reader sees
  what it is (William Emerison Six <billsix@gmail.com>, 2026-11-22). The one bold
  `\mathbf{e}_{12}` stays where it **names** the blade: where a page introduces it
  (`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 = \mathbf{e}_{12}`, "call it"), as a plane's
  name ("the `\mathbf{e}_{12}` plane") or a subscript (`proj_{\mathbf{e}_{12}}`), in a
  figure label, and where the text points at gacalc's printed output. The plane
  `\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_1` is written as that product, since gacalc's
  `e_13` is its negative. Scalars, coordinates (`a_1`), angles, and capital multivectors
  and rotors (`R`, `B`) stay plain. This covers book pages, the Markdown of every
  notebook (the book's and the demo notebooks under `notebooks/` alike) and figure
  labels (William Emerison Six <billsix@gmail.com>, 2026-11-17). Put the accent outside
  the bold, `\vec{\mathbf{a}}`: lualatex draws `\mathbf{\vec{a}}`'s arrow from the bold
  text font, as a garbled glyph. Spell it out: Jupyter does not see Sphinx's MathJax
  macros. Python docstrings and Lean comments are plain text and keep `e_1`.
- **In Lean doc comments the star carries no surrounding spaces** — `|a|*|b|`, `R*v*R̃`,
  `a₁*b₂ − a₂*b₁` — so multiplication visually binds tighter than `+`/`−` (with spaces,
  `a₁ * b₂-a₂ * b₁` reads as if the minus bound tighter; those comments are pure
  monospace prose-math). **Everywhere else keeps the spaced `a * b`**, on purpose: LaTeX
  math (book pages, MathJax notebooks) is *rendered*, so source spacing is ignored and
  `*`/`−` get equal operator spacing however you type it; and Python docstring math
  doubles as copyable code, where `2 * e_1` / `translate(b=3 * e_1)` is correct PEP 8
  and `2*e_1` would read as bad Python. Lean *code* keeps the language's own spacing.

**The middle dot is the dot product, never a multiplication to mark.** `a·b`, `u·v`,
`(v·d / d·d)`, and the Hestenes plane projection `(c·B)B⁻¹` keep the dot. A versor
identity such as `R = b * a + |a| * |b|` or `R * a = |a| * h` takes the star because its
Lean statement is `mul` (the geometric product); written `b·a` it reads as a dot product
one line away from a real one. The `∗` scalar-product symbol in `base.py` docstrings
(`Ã ∗ B`) is a third thing and stays.

**Exempt**, because the form is dictated from outside: Lean *code* (`Real.cos θ` is the
language's application syntax; doc comments are not exempt), Python code
(`sympy.cos(theta)` already applies with parentheses; a Python local named `cos` is a
name, not notation), and doctest lines. Juxtaposition also survives, on purpose, where
it is not a product being written: a **quotation of the reader's prior notation**
(`a i + b j`, `(x + 2)(x + 3)`).

**A doc that quotes a rejected spelling on purpose** — these rule paragraphs do — fences
the span with `<!-- notation-rule: begin -->` / `<!-- notation-rule: end -->` so a
re-sweep skips it.

<!-- notation-rule: end -->

## Functions: constants as subscripts, `T_b(x)`, input `x`

Wherever a reader sees math (pages, notebook prose, figure labels, reference docs, and
the labels gacalc's functions print through `functions.function_label`; not other
library code, docstrings or Lean), what a function holds constant is a subscript on its
name: `S_m(x)`, `T_b(x)`, `R_θ(x)`, `R_a^b(x)` (from, to), `proj_a(x)`. Compose the bare
names with `∘`, right to left: `f = T_b ∘ S_m`. The input is `x` and the output `y`
(bold with an arrow for a vector). An argument is one name, never a sum of basis vectors
(`f(1 * e_1)` is wrong); to evaluate, write "Let `x = 1 * e_1`. Then …". Axes are the
`e_1` axis and the `e_2` axis. Full rules and the table of functions:
`tasks/reference/function-notation.md`; the reader's explanation:
`book/docs/notation.rst`.

## Book: one name per operation, every version an equation, simple versions first

In the book, an operation keeps one name across all its versions (`proj_a(x)`,
`rej_a(x)`, never a new letter per method). Each version is a labelled equation, and
every use cites the version it relies on with `` :eq:`label`  ``. Versions for vectors
are simple cases that later chapters replace with the general (multivector, onto a
blade) ones; they are not the definition. Results built on an operation, such as
`a · b = a * proj_a(b)`, are stated as results, not definitions. A base case the general
operation is built from keeps the operation's name, with the special argument
(`R_{π/2}(x)` before `R_θ(x)`; `proj_{e₁}(x)` before `proj_a(x)`). It is stated directly
as its own equation, never derived from the general case
(`tasks/reference/reduction-to-natural-basis.md`, "Base case, then general case"). A
page's companion notebook computes every step with symbolic coordinates, uses numbers
only to draw each step with live ePiX, and shows that two sides are equal as a written
proof does: **a chain of equalities, `left = … = right`, never `left − right = 0`**
(William Emerison Six <billsix@gmail.com>, 2026-12-26). In a notebook that is
`show_equal(left_name, left, right, right_name)`; on a page it is an `aligned` block of
`&=` lines. Name a side whenever its value alone would not say what it is. Numbered
braces stay, as an aid inside a step: terms that cancel within an expression, or
partners matched between a law's two sides, carry the same number under an
`\underbrace`. Not every equality gets that display: one true by definition, an
inverse's round trip, a repeat of an earlier check, and a property restated for each new
way of writing the same rotation are stated in a sentence instead
(`tasks/reference/book-notebook-teaching-style.md`, item 14). Every construction uses
only results taught before it, and rotations come from the ones the book built
(`Vector.rotate`, `naturalbasis.rotation_from_to`): the rule, the teaching order and the
dependency graph (`book/docs/proof-dependencies.dot`, checked by
`python tools/check_proof_graph.py`) are in
`tasks/reference/teaching-order-and-dependencies.md`. Detail:
`tasks/reference/book-outline.md` ("Pedagogical principles"). **A property comes out of
the derivation:** derive an operation's formula from what the reader already has, and
state linearity, kept lengths and right angles as results read off it, never as part of
the definition (William Emerison Six <billsix@gmail.com>, 2026-12-25;
`tasks/reference/book-notebook-teaching-style.md`, the section of that name). How a
notebook's cells teach (the guided-lab style modelled on `notebooks/displaymv.py`'s
opening sections): `tasks/reference/book-notebook-teaching-style.md`.

## Coordinates only when needed

Prefer the **object/coordinate-free** form — a vector/multivector over its real
coefficients — in a **statement**, not just a proof: a Lean theorem takes `(a b : G3)` +
`IsVector` rather than `(a1 a2 a3 : ℝ)`, and Python works on multivectors, **unless
coordinates are genuinely needed**. Coordinates are fine where they are what's needed (a
leaf/bridge lemma, a fact inherently about components) — they are not a default. The
test is simply: *do we need the coordinates here?* If not, don't expose them.

**Geometric objects in, scalars in the body, geometric objects out** (in = the
function's parameters, out = its conclusion/return, in-the-body = the implementation). A
Lean theorem takes the **object** and a grade predicate as inputs
(`{a : G3} (ha : IsVector a)`, `{R} (hR : IsEvenVersor R)`, `{B} IsBivector`,
`{T} IsTrivector`), and its **conclusion is about objects** too; only **in the body**,
where the proof needs coordinates, does it drop to scalars —
`obtain ⟨hs, h12, …⟩ := ha; simp only [defs, those-zeros]; field_simp; ring`, computing
on the getters `a.c1`/`a.c12`. It does **NOT** take free scalars `(a1 a2 a3 : ℝ)` as
inputs and *construct* `vec a1 a2 a3` inside — that inverted "scalars in, build the
object" shape is what we are removing. So **avoid a separate scalar-taking `_coord`
leaf** (`foo_coord (reals) : P (vec reals)` bridged by
`foo {obj} := by have h := foo_coord …; rwa [← eq_vec] at h`): fold the computation into
the object theorem. **Shared computation is shared through OBJECT theorems** — a
composite (`cos_between` preservation) composes the object `dot`/ `magnitude`
isometries, not a scalar leaf. A named `_coord` leaf is justified ONLY when a genuinely
fragile coordinate proof (`set`/`calc`/big `field_simp`) must be kept verbatim and is
shared by ≥2 object theorems. **Genuine scalars stay scalar** — angles (`θ`/`α`/`β`), a
rotation's `cos`/`sin`, a scalar multiple `k`, and pure-real identities
(`lagrange_2d/3d`); and the definitional `vec`-literal unfold leaves (`normSq_vec`,
`dot_vec`, `cross_vec`, …) stay coordinate (their RHS *is* coordinate arithmetic).
**Carry only what the proof uses** — drop a grade hypothesis or `simp` component the
body never needs (some theorems are more general than first stated — the
reverse-sandwich isometries hold for ANY multivector in both grades); **but a name being
absent from the body does NOT prove it unused** (`field_simp`/`simp` use `_ ≠ 0` hyps
from context unnamed), and Lean flags only the signature kind (`unusedVariables`
warning), so decide by **delete-and-rebuild** — and read a failure: a `ring` timeout
means *this proof* needs the hypothesis (restructure it), only a residual-goal failure
means the *theorem* does. The corpus sweep is **done for the polynomial tier**
(2026-10-04); the method, final tier split, and reusable recipes live in
`tasks/reference/lean-ga-proof-architecture.md` (record: `tasks/archive/2026/10/04/`).

The **per-theorem A/B/C judgment** (coordinate-free object / object-then-pull-coords /
keep genuine scalars), the nonzero-guard convention for angle/trig theorems, and the
Lean detail are in `tasks/reference/lean-ga-proof-architecture.md` ("Coordinates only
when needed").

## Every piece of math comes in three forms: Lean, symbolic Python, prose + LaTeX

**Standing default (William Emerison Six <billsix@gmail.com>, 2026-10-09):** whenever
the maintainer asks for a mathematical result — a definition, derivation, identity,
proof, or an equivalence between two formulations — deliver it in **all three** forms
unless the maintainer overrides it for that request:

1. **Lean** — a machine-checked theorem in `proofs/GacalcProofs/` (`make lean`), in the
   house style of "Coordinates only when needed" above (objects in, scalars only in the
   body).
2. **Symbolic Python** — the same result computed with gacalc + sympy, as a book
   notebook cell (`notebooks/*.py`) and/or a test, with symbolic coordinates simplified
   to equality — the student-runnable check.
3. **Prose + LaTeX** — the book page (`book/docs/*.rst`) stating it, deriving it, and
   citing the Lean theorem by name (per `tasks/reference/book-outline.md`'s proof-page
   conventions).

The projection proof is the model trio: `book/docs/proof-projection.rst` +
`notebooks/proof-projection.py` + `proofs/GacalcProofs/NaturalBasis.lean`. A Lean
theorem and its Python twins (a test, a notebook) carry the same
`twin: <qualified Lean name>` comment, so `git grep` finds them all when one changes;
the convention and the "verify, don't derive" notebook method are in
`tasks/reference/lean-python-notebook-workflow.md`. **This is a rule for new work when
asked, not a backfill order** — do not go through existing results producing missing
forms unprompted; when a request plainly wants only one form, say which of the other two
you are skipping and why, rather than silently dropping them. The agent's own tendency
this guards against: writing the prose and stopping, or proving in Lean and never
showing the student the coordinates. **One exception is standing: every book proof page
(`book/docs/proof-*.rst`) has a companion notebook, `notebooks/<same name>.py`**, so a
new or changed proof page brings its notebook with it (William Emerison Six
<billsix@gmail.com>, 2026-12-08; record:
`tasks/archive/2026/12/08/proof-notebooks-student-math-notation-style.md`).

## Assessment / known issues

Open issues (genuinely open; resolution history lives in git + archived task docs):

1. **Fixed Euclidean signature**: eᵢeᵢ always reduces to +1. No spacetime/null/conformal
   signatures — a hard limit (the classes are explicitly 𝒢ₙ over ℝⁿ).
2. **`inverse` is scoped to blades/versors**: `Ã/|A|²` is correct for a blade or versor
   — machine-checked in `proofs/GacalcProofs/` for the vector/versor/bivector/trivector
   cases — and is NOT the general multivector inverse (it raises on a mixed-grade `A`).
   The general 𝒢₂/𝒢₃ closed form (Hitzer & Sangwine, through the grade involution and
   the Clifford conjugate) is proved in `proofs/GacalcProofs/GeneralInverse.lean`;
   whether Python adopts it is undecided. (The former `is_parallel_to`
   self-flagged-uncertainty is resolved — it now uses the wedge-zero test `A ∧ B = 0`.
   For vectors with `A ≠ 0`, `A ∧ B = 0 ⟺ B = k * A` is machine-checked as
   `wedge_eq_zero_iff_parallel` in `proofs/GacalcProofs/Predicates3D.lean` and
   `Predicates2D.lean`.)

## Future directions (not yet decided)

- **Graded / blade subtypes** — **built**
  (`Scalar_n`/`Vector_n`/`Bivector_n`/`Trivector`/ `Versor_n`, plus `Odd` (the odd part)
  in 𝒢₃ and up, 𝒢₃'s generated `Vector.cross`, and 𝒢₂'s generated `rotate_90_degrees`).
  Products/sums carry `@typing.overload` signatures so the types are precise for a type
  checker, not just at runtime. Design + history:
  `tasks/reference/generated-product-typing.md`, `graded-subspaces-vs-subalgebras.md`,
  `design-decisions.md`, and the README "Graded subtypes" section.
- **Paravectors** (scalar + vector; the Algebra-of-Physical-Space object that yields a
  Lorentzian norm from Euclidean 𝒢₃): the author does **not yet know this area well
  enough** to commit to a design. Noted because future work may use them; do not
  implement paravector-specific machinery until then.
