# gacalc

A small, readable **Geometric (Clifford) Algebra** library in Python, built as a
companion to Hestenes & Sobczyk, *Clifford Algebra to Geometric Calculus*. It runs both
**numerically and fully symbolically** (coefficients may be plain numbers or `sympy`
expressions) — and numeric stays numeric: a `float` vector's `magnitude()` is a Python
`float`, not a sympy object, while `int` and symbolic inputs stay exact.

The algebra of *n*-dimensional Euclidean space is written 𝒢ₙ (Hestenes' notation). This
package gives you:

- **`Gn`** — the general, dimension-agnostic representation (any *n*), and
- **`G`** — specialized, much faster representations of 𝒢₁ / 𝒢₂ / 𝒢₃ whose geometric
  product is a closed form **generated from `Gn`** so it is provably consistent with the
  reference.

> Terminology: 𝒢ₙ denotes the *algebra*; an instance of a class is an *element of* that
> algebra (a multivector). The classes are named after their algebra.

## Layout

```
src/gacalc/
  base.py          MultiVectorBase (the abstract base) + type aliases + display symbols
  gn.py            Gn (general 𝒢ₙ) + e_1.. constants + transforms + `MultiVector` alias
  g1.py g2.py g3.py   one specialized class each (generated, not in git -- run `make generate`)
  frame.py         frames + Gram–Schmidt / Hestenes orthogonalization + the reciprocal frame + `Frame`
  measure.py       area / volume / content, signed and unsigned
  vectorcalc.py    the cross product (the dual of the wedge, 𝒢₃)
  naturalbasis.py  project_nb / reject_nb via elementary plane rotations (𝒢₃)
  transforms.py    translate / scale / rotation factories, the line-to-line and line-and-plane
                   projections / rejections (composable, invertible)
  cayley/          coordinate frames joined by invertible functions, as a graph (+ a timed scene)
  gl/              OpenGL toolkit + 2D/3D graphing calculators (needs the `gl` extra)
examples/          grapher2d.py / grapher3d.py: plot functions gacalc computes
notebooks/         every notebook: the book's companions and the explorations (README.md lists them)
```

**Plotting with OpenGL** (needs a display; `make shell` passes X11 and Wayland through):

```sh
pip install "gacalc[gl]"         # [HOST] glfw, PyOpenGL, imgui-bundle, Pillow; the image has them
python examples/grapher2d.py     # [CONTAINER] f(x) curves: pan, zoom, grid / axes / basis backdrop
python examples/grapher3d.py     # [CONTAINER] f(x, y) surfaces: orbit, wireframe / lit solid mesh
```

A runner is a list of functions and one `grapher2d.run(...)` / `grapher3d.run(...)`
call. The toolkit's import order, Wayland setup and headless use are in
`tasks/reference/gl-toolkit.md`.

All representations interoperate through one interchange format: the **blade coefficient
dictionary** (`{(1, 2): 4}` means `4 * e₁ * e₂`; `()` keys the scalar), read/written by
`to_blade_dict()` / `from_blade_dict()`. Its full contract is documented in the
`MultiVectorBase` docstring in `base.py`.

> Installing from a git checkout (not from PyPI)? Run `make generate` once first — the
> specialized `g*.py` modules aren't committed; they're generated from `Gn` (and baked
> into the published wheel, so `pip install gacalc` needs no generator).

Import just the algebra you need:

```python
from gacalc.g2 import G, e_1, e_2

a = 3 * e_1 + 4 * e_2
a.magnitude_squared()  # 25  (a vector squared is its magnitude squared)
a * a == G.from_real(25)  # True
e_1 * e_2  # the unit bivector e_12
a.dual()  # the dual; n defaults to this algebra's dimension (2)
a.coefficient(e_1)  # 3   (the stored coefficient on a unit blade — a thin
#      reader over to_blade_dict; any grade, e.g.
#      B.coefficient(e_1 ^ e_2))
```

Each `g*` module exports its own basis constants (`zero`, `one`, `e_1`, …, and the
pseudoscalar `e_12` / `e_123`) **at their graded type** — `g2.e_1` is a `Vector`,
`g2.e_12` a `Bivector`, `zero` / `one` a `Scalar` — so unqualified code keeps the
precise graded type (`3 * e_1 + 4 * e_2` is a `Vector`, and `g2.e_1 * g2.e_2` is a
`Versor` valued as the unit bivector `e_12`). To build the full `G` concisely, use the
class's own constant instead (`G.e_1`, so `3 * G.e_1 + 4 * G.e_2` is a `G`). 2D vs 3D
`e_1` are simply in different modules.

## Graded subtypes (Vector, Bivector, Versor, …)

Besides the full multivector classes, each algebra has **graded subtypes** that hold
only one grade's components — the way mathematicians usually work:

| dimension | graded types |
| -- | -- |
| 𝒢₁ | `Scalar`, `Vector` |
| 𝒢₂ | `Scalar`, `Vector`, `Bivector`, `Versor` (the even subalgebra, ≅ ℂ) |
| 𝒢₃ | `Scalar`, `Vector`, `Bivector`, `Trivector`, `Versor` (even part {0,2}, ≅ ℍ), `Odd` (odd part {1,3}) |
| 𝒢₄ | … `Trivector`, **`FourVector`** (the pseudoscalar), `Versor`, `Odd` (odd part {1,3}) |
| 𝒢₅ | … `FourVector`, **`FiveVector`** (the pseudoscalar), `Versor`, `Odd` (odd part {1,3,5}) |

There is **one grade-pure type per grade up to the pseudoscalar**, named by the
`grade_name(k)` scheme — `Scalar`/`Vector`/`Bivector`/`Trivector` for grades 0–3, then
the number-word `FourVector`, `FiveVector`, … (`𝒢₄`/`𝒢₅` are release-only; see
"Generating the algebras").

The grade-0 `ScalarN` is **per algebra** (not one shared type), so its dual is precise:
`Scalar.dual() → Vector`, `Scalar.dual() → Bivector`, `Scalar.dual() → Trivector` (grade
0 → the pseudoscalar).

**The product decides the return type** — resolved when the classes are generated, so it
never depends on (float-fuzzy) coefficient *values*. It is also **precise for a type
checker**, not just at runtime: the operators and products carry `@typing.overload`
signatures, so a static checker knows `a * b` is a `Versor` and `a ^ b` a `Bivector`
(and `2 + 3*(a^b)` a `Versor`; the package ships `py.typed`, so mypy and pyright in your
project read them) — the `type(...)` calls below print the same types the checker
infers:

```python
from gacalc.g2 import Vector

a, b = 3 * Vector.e_1 + 4 * Vector.e_2, 1 * Vector.e_1 + 2 * Vector.e_2

type(a * b)  # Versor     (a·b scalar  +  a∧b bivector)
type(a ^ b)  # Bivector  (the wedge — ask for a blade with ^)
type(a.inner_product(b))  # Scalar
type(
    a < (a ^ b)
)  # Vector   left contraction  a ⌋ B  (grade m−k; a.left_contraction(B))
type(
    (a ^ b) > a
)  # Vector   right contraction B ⌊ a  (grade k−m; B.right_contraction(a))
```

The contractions follow M.D. Taylor, *An Introduction to Geometric Algebra and Geometric
Calculus* (2021), p. 103; unlike the Hestenes `inner_product`/`dot` they **include grade
0** (a scalar has a contraction but no Hestenes dot).

Each class exposes its **basis blades as class constants of its own type** —
`Vector.e_1` / `Vector.e_2` (vectors), `Bivector.e_12`, `G.e_123`, etc. — equivalent to
`cls.basis_vector(n)` but named. They live on the class (`Vector.e_1`); because the
stored coefficient fields are named `coeff_e_1` … (not `e_1`), an *instance* `v.e_1`
resolves to the same basis constant, while `v.coeff_e_1` is that component's value. Read
a coefficient back out with `v.coefficient(Vector.e_1)` (a thin reader over
`to_blade_dict()`). (`Gn`, being dimension-agnostic, has no fixed class constants — use
the module-level `gn.e_1 …` or `Gn.basis_vector(n)`.)

**The value types are immutable** (`@dataclass(frozen=True, slots=True)`, and
`@typing.final` — not subclassable). Coefficient fields and the `x`/`y`/`z` coordinate
properties are **read-only**: to "change a coordinate," rebind a new value
(`v = Vector(-v.x, v.y)`) rather than mutating in place. This makes the basis constants
(`Vector.e_1`, …) safe to share, and a multivector held in a shared location can't be
mutated out from under you.

Iterating a value yields its **coefficient values** in blade order — so `list(v)` /
`tuple(v)` / `np.array([list(v), …])` give the components (a vector reads as its
coordinate tuple). To decompose into one single-blade multivector per term instead,
iterate `v.to_blade_dict()`.

Return-type table for the geometric product `*` (𝒢₂ shown):

| `*` | Scalar | Vector | Bivector | Versor |
| -- | -- | -- | -- | -- |
| **Scalar** | Scalar | Vector | Bivector | Versor |
| **Vector** | Vector | Versor | Vector | Vector |
| **Bivector** | Bivector | Vector | Scalar | Versor |
| **Versor** | Versor | Vector | Versor | Versor |

A result that spans grades no single type covers widens to the full `G_n` — this doesn't
arise in the 𝒢₂ table above (every product is covered), but in 𝒢₃ a `Vector * Bivector`
spans grades 1 and 3, so it widens to `G`. Build values by linear combination of the
basis (`3 * e_1 + 4 * e_2`; a bivector via `e_1 ^ e_2`; a versor via `scalar + bivector`
— `+`/`-` also narrow to the tightest type). Versors carry `plane_of_rotation()`, and
`versor_from_vectors(from, to)` builds the versor whose sandwich `R * v * R.inverse()`
equals `projection_rotation(from, to)(v)` (a free function in `gacalc.transforms`).
`rotor_from_vectors(from, to)` is that versor normalized — a unit *rotor*, applied with
the textbook reverse sandwich `R * v * R.reverse()`; the two rotations agree
(`proofs/GacalcProofs/Rotor.lean`). A versor's factors read back as `R.magnitude()`,
`R.plane_of_rotation()`, `R.angle()` (so `R == r * (cos(θ) + sin(θ) * I)`), with
`R.conjugate()` its complex conjugate; `a.symbolically_equal(b)` is exact symbolic value
equality for any two representations. To separate the plane from the angle,
`plane_rotation(a, b)` (new in 0.0.8) wedge-normalizes the two vectors into a unit
bivector once and returns a factory: each `θ` yields an `InvertibleFunction` doing the
half-angle rotor sandwich (numeric `θ` stays float — no sympy in the result). Versors
can also be built the exp-map way the textbooks write them: `exp` of a bivector *is* a
rotor — `B.exp()` returns a `Versor` (unit by construction), and `exp(-(θ/2) * i)` for a
unit bivector `i` equals `plane_rotation`'s half-angle rotor (`exp` is defined only when
`A² < 0` — a bivector or the 𝒢₃ pseudoscalar; a vector, whose square is positive, raises
`ValueError`). A full walkthrough is in `notebooks/displaygraded.py`; the exp-map
section lives in `notebooks/displayrotations.py`.

**The cross product** (𝒢₃, new in 0.0.18) is the dual of the wedge —
`a × b = (a ∧ b) I₃⁻¹`, standard right-handed sign:

```python
from gacalc.g3 import e_1, e_2, e_3
from gacalc.vectorcalc import cross

cross(1 * e_1, 1 * e_2) == 1 * e_3  # True; method form: (1 * e_1).cross(1 * e_2)
```

On `g3.Vector` the method is a generated closed form typed `Vector -> Vector`. Dot and
the scalar triple product need no new names: dot is `a.dot(b).scalar_part()`, and
`a · (b × c)` is `measure.signed_volume(a, b, c)`.

**The quarter turn** (𝒢₂, 0.0.20) is multiplication by the unit pseudoscalar — in 2-D,
`v * e_12` rotates `v` by +90° (e₁ toward e₂), `(x, y) -> (-y, x)`, exactly:

```python
from gacalc.g2 import e_1, e_2, e_12, rotate_90_degrees

turn = rotate_90_degrees()  # an InvertibleFunction[Vector]
turn(
    3 * e_1 + 4 * e_2
) == -4 * e_1 + 3 * e_2  # True — and == (3 * e_1 + 4 * e_2) * e_12
(turn @ turn @ turn @ turn)(1 * e_1) == 1 * e_1  # True; turn.inverse is the -90° turn
```

Method form: `(3 * e_1 + 4 * e_2).rotate_90_degrees()`, a generated closed form typed
`Vector -> Vector`. 𝒢₂ only — in 3-D the same product would turn an e₃ component into a
trivector, so there is deliberately no general-dimension version; `plane_rotation` is
the any-angle, any-plane tool.

**Rotation by an angle in 𝒢₂** (0.1.0) is the book's blend of a vector and its quarter
turn, `v.rotate(θ) == cos(θ) * v + sin(θ) * v.rotate_90_degrees()`:
`(1 * e_1).rotate(sympy.pi / 2) == 1 * e_2`. A float angle gives floats; an int or sympy
angle stays exact. 𝒢₂ only, for the same reason.

**Compile-once matrix templates** (0.0.20): build a transform over sympy symbols once,
then get its homogeneous `np.float32` matrix per call by filling in numbers — a copy
plus a few assignments, no basis probing. A game's per-sprite model matrix is the
motivating case:

```python
import sympy
from gacalc.g3 import Vector
from gacalc.transforms import compose, scale_non_uniform, translate

TX, TY, W, H = sympy.symbols("tx ty w h")
MODEL = compose(
    [
        translate(b=TX * Vector.e_1 + TY * Vector.e_2),
        scale_non_uniform(W, H, 1),
    ]
).to_matrix_template(Vector, (TX, TY, W, H))
m = MODEL.fill(
    100.0, 50.0, 32.0, 16.0
)  # per draw: a 4x4, translation in the last column
```

Works in 𝒢₂ (3×3) and 𝒢₃ (4×4), linear or affine; a symbolic rotation angle is fine too
(its `cos`/`sin` entries are evaluated per fill through one lambdified call).
Free-function form: `to_matrix_template(fn, cls, params)`; `fn.to_matrix(cls)` is the
method form of `to_matrix`.

**Custom blade display symbols** (0.0.18): in a notebook setup cell,
`set_blade_symbols({(1,): r"\mathbf{i}", (2,): r"\mathbf{j}", (3,): r"\mathbf{k}"})`
renders every later LaTeX display with i/j/k instead of e₁/e₂/e₃ (display only — values
and `repr` unchanged; pass `{}` to reset). Demo: `notebooks/displayvectorcalc.py`.

**Named basis vectors:** `set_basis_names("time", "distance")` prints `e_1` and `e_2`
under those names, their products as `time * distance`, and labels figure and grapher
axes with them; call it with no names to reset.

Because the specialized/graded classes don't eagerly simplify, a symbolic result can
carry un-reduced coefficients (e.g. terms that should cancel). `v.simplified()` /
`v.expanded()` return the same value with each coefficient `sympy.simplify`'d /
`sympy.expand`'d for a clean view.

## Generating the algebras (and which ones ship)

The specialized classes are generated from `Gn` — no new math by hand. `𝒢₁`–`𝒢₅` are
already declared in `ALL_ALGEBRAS` in `tools/gen_specialized.py`; **which are generated
on a given run is chosen by the `GACALC_DIMS` env var** (default `1,2,3`), because
generation cost grows fast (below).

```bash
make generate          # dev default: g1/g2/g3 only (~23 s)
make generate-all      # ALL dims incl. g4/g5  (SLOW — g5 ~87 min)
GACALC_DIMS=1,2,3,4 python tools/gen_specialized.py   # a custom subset
```

**𝒢₄ and 𝒢₅ are release-only.** `make shell` / `make generate` build only g1–g3, so dev
never pays their cost; `make dist` / `make release` set `GACALC_DIMS=1,2,3,4,5` so g4/g5
are generated **once at publish** and baked into the sdist/wheel — a
`pip install gacalc` then gives you `from gacalc.g4 import G, e_1, e_2` with no
generation needed. To exercise the full set locally, use `make test-all-dims` (the
full-dim gate, about 1.5 hours) — it generates g1–g5 and runs the suite.

A release cannot be built without the g4/g5 tests having run:

- `make dist` (and so `make upload` / `make upload-test`) runs the three test files that
  build g4/g5 cases, right after generating them, and stops before the build on a
  failure.
- `make release` refuses to upload unless `make test-all-dims` has passed on the same
  tree (the same commit and the same uncommitted changes).
- In the everyday suite, each of those files reports the dimensions it could not test as
  a skip; `pytest -rs` lists them.

To add a **brand-new** dimension (say `𝒢₆`), append one entry to `ALL_ALGEBRAS`:

```python
ALL_ALGEBRAS = [
    (1, "G", "g1.py"),
    ...(6, "G", "g6.py"),  # <-- (dimension, class name (always "G"), output module)
]
```

then generate it with `GACALC_DIMS=…,6`. The docstring, `DIMENSION`, basis constants,
and all dimension-fixed methods (`dual()`, `unit_pseudoscalar()`, …) are generated
automatically; you do **not** touch `base.py` or `gn.py`. The conformance suite
(`tests/test_conformance.py`) picks up any of `g4`/`g5` that are present automatically.

> **Heads-up — generation cost grows superlinearly, and the factor accelerates.** The
> generator runs the *general* symbolic geometric/inner/outer products in `Gn` (2ⁿ basis
> blades, 4ⁿ term pairs, eager `simplify`). Measured: 𝒢₁/𝒢₂ < 1 s, 𝒢₃ ≈ 23 s, 𝒢₄ ≈ 5
> min, **𝒢₅ ≈ 87 min** (𝒢₆ would be many hours). This cost is paid once, at generation
> time — the generated code itself is fast. Details:
> `tasks/reference/generated-algebra-generation-cost.md`.

## Benchmarks

`python tools/bench.py` compares `Gn` against the specialized classes. The specialized
geometric product is ~15–34× faster numerically and thousands of times faster
symbolically (the general `Gn` eagerly `sympy.simplify`s every intermediate; the closed
form does a single simplify-free pass).

## Notebooks

Every notebook is in `notebooks/`: the companion of each page of the book, *Geometry 2*,
and the explorations that make up its Part IV. Open one, change its values and run it
again, like a graphing calculator. `notebooks/README.md` lists each notebook with its
book page.

```sh
make image      # [HOST] build the container image, once
make jupyter    # [HOST] JupyterLab at http://127.0.0.1:8888, opened in notebooks/
```

> The notebooks that draw figures use ePiX, which the image builds from source; it is
> not on PyPI. `make notebooks-ipynb` writes `.ipynb` copies beside the `.py` sources,
> to hand to someone.

## Building the container image

Development, tests and the book build all run inside a Fedora container image driven by
the `Makefile` (`podman`, falling back to `docker`):

```sh
make image                  # full image: every optional feature on (see the table)
make image MINIMAL_IMAGE=1  # lean image (~4.4 GB vs ~17.3 GB): only what `make test` needs
make shell                  # dev shell in the image; make test / make docs / make lean
```

Two test targets, both `[HOST]`, each running pytest (with doctests) in the image:

```sh
make test        # everyday suite: skips tests marked slow (~1 minute)
make test-full   # everything, slow tests included (~27 minutes); what CI runs
```

> A test is marked `@pytest.mark.slow` when it takes over 10 s, today the 3D symbolic
> frame tests; mark a new one the same way (CLAUDE.md, "Dev workflow").

The optional features are build flags. The **Makefile defaults every one to on**, and
`MINIMAL_IMAGE=1` flips them all off but ePiX; any single flag can be overridden on the
command line (`make image USE_LEAN=0`, or `make image MINIMAL_IMAGE=1 BUILD_DOCS=1`).

| Flag | Default | What it adds | Needed by |
| -- | -- | -- | -- |
| `USE_EMACS` | 1 | Emacs + the vendored packages | an in-container editor |
| `BUILD_DOCS` | 1 | Sphinx + the LuaLaTeX stack | `make docs` |
| `USE_JUPYTER` | 1 | pandoc + XeLaTeX for notebook "Export to PDF" | notebook PDF export |
| `USE_LEAN` | 1 | Lean 4 + a baked Mathlib (several GB, the slow layer) | `make lean` |
| `USE_EPIX` | 1 | ePiX (github.com/billsix/epix-mirror) + its Python package, for every figure; on in the lean image too | `make docs`, the notebooks, the tests that draw |
| `USE_TEX_LABELS` | 1 | `texExpToPng`, for TeX labels | the OpenGL graphers' labels |
| `USE_SPYDER` | 0 | the Spyder IDE | `make spyder` |

The `Dockerfile`'s own `ARG`s default to **0**, except `USE_EPIX`, so a bare
`podman build` that bypasses the Makefile produces the lean image; the Makefile passes
the real values with `--build-arg`.

> `USE_EPIX=1` fetches one pinned commit of epix-mirror from GitHub during the build
> (the `EPIX_COMMIT` ARG in the `Dockerfile` is the single place that pin lives) and
> compiles it with Meson, so that layer needs network access at build time only.
> `USE_LEAN=1` likewise downloads Mathlib at build time. Everything runs offline
> afterwards.

## Contributing

Coding standards (naming, idioms, the mutate-vs-return rule, type-annotation policy,
function shape) live in the shared `python-coding-standard.md` of
[runClaudeInContainer](https://github.com/billsix/runClaudeInContainer)
(`tasks/reference/`), with gacalc's additions in
`tasks/reference/python-coding-standard-gacalc.md`; `CLAUDE.md` › "Coding standard
(Python)" lists the rules specific to this repository. Most of PEP 8 is enforced
mechanically by `ruff` (see `pyproject.toml`); the standard covers the judgment calls
ruff can't. Run `make format` (ruff + ty) and `make test` before sending a change (CI
runs `make test-full`).

GitHub Actions runs the same gates on every push and PR (`.github/workflows/checks.yml`,
four check-only jobs on the lean image: `make check-format`, `make test-full`,
`generated` — `make check-generated` + `make check-regions` — and
`make check-notebooks`). CI is a thin wrapper — each job is `checkout` → `make <target>`
— so what CI runs is exactly what you run locally. Releases are manual (`make dist` →
`make upload`/`make release` to PyPI). Breaking and notable changes are listed in
`CHANGELOG.md`.

## License

LGPL v2.1 (SPDX: `LGPL-2.1-only`). See `LICENSE`.
