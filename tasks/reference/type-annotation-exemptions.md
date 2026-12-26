# Where gacalc deliberately does NOT annotate, and why

**What this is:** the standing list of every place in gacalc that skips a type
annotation on purpose, with the reason each one survives review. Written 2026-09-09 when
the repo-wide annotation sweep (`tasks/archive/2026/09/09/add-more-type-annotations.md`)
brought `src/`, `tools/`, `tests/` and `notebooks/` to the point where **every**
unannotated site is one of these.

**Why it exists:** without this list, each exemption looks like an oversight, and the
next sweep re-derives the same four dead ends. The governing rule is the type-annotation
section of the shared `python-coding-standard.md` of
github.com/billsix/runClaudeInContainer (`tasks/reference/`) and gacalc's additions in
`tasks/reference/python-coding-standard-gacalc.md`, including its escape hatch: *don't
fight the checker* — a locally-correct annotation that forces edits to unrelated logic,
or breaks flow-narrowing, is not worth it.

## How to see the current state

**`python tools/check_annotations.py`** — the auditor built for the sweep, promoted out
of `tasks/adhoc/` because it answers "has coverage regressed?" on any future change. It
walks `src/`, `tools/`, `tests/` and `notebooks/` (the demo and book notebooks alike)
with `ast` reporting: `def`s without a return annotation, params without one,
unannotated assignments (to a bare name, or each name of an unpacking such as
`a_1, a_2 = sympy.symbols(...)`), `for`-targets, bare generics, `Any`, and invariant
`dict`/`list`/`set` params. A name counts as annotated only within its own scope (the
module, a class body, or one `def`). It excludes the generated `src/gacalc/g*.py` (the
generator owns their annotations — fix `tools/gen_specialized.py`, never the output) and
anything gitignored, and classifies type aliases, `Enum` members and `_` discards out of
the count, since annotating one of those changes what it means.

`--full` prints every row, `--kind` and `--path` narrow it.

**Docstring examples are covered too (since 2026-11-22).** A `>>>` example is code under
the same rule, so every binding in one carries its type
(`>>> v: Vector = 2 * Vector.e_1 + 3 * Vector.e_2`), and an unpacked name is declared on
its own `>>>` line above the unpack (`>>> a: sympy.Symbol`, then
`>>> a, b = sympy.symbols("a b")`). The auditor reports a bare one as a `DOCTEST` row,
and the floor for that kind is **zero**: it has no exemptions. `ty` does not read inside
a docstring, so nothing else checks the types. To check them, write the examples to a
scratch module and run `ty` on it
(`tasks/archive/2026/11/22/annotate-doctest-bindings.md` records the method; the
extractor was a one-shot script and is in git history). A generated module's examples
come from `tools/gen_specialized.py`: fix the emitting string there, never `g*.py`.
Parameterize a generic in an example as everywhere else (`InvertibleFunction[float]`,
never the bare class); use the function's declared return type
(`InvertibleFunction[MultiVectorBase]`).

**It is a report, not a gate**: it always exits 0 and no `make` target runs it, because
deciding whether a row is an exemption needs a human (the maintainer's decision, William
Emerison Six <billsix@gmail.com>, 2026-11-09).

**Count (2026-12-26):** the auditor reports **104 rows in 25 files**.

- **51 are classified-out**: 16 type aliases and 35 enum members, which the auditor
  prints but does not treat as a gap (most are from the GL and Cayley modules moved in
  from modelviewprojection).
- **19 are in two tools vendored byte-identical** from
  github.com/billsix/runClaudeInContainer (`tools/ci_local.py`,
  `tools/check_sphinx_regions.py`); they are corrected there, not here.
- **18 are the listed exemptions below** (9 `Any` §1, 2 returns §2, 1 param §3, 3
  invariant params §4, 3 locals and loop targets §5), last reconciled 2026-11-18.
- **16 are gaps nobody has classified**: 14 loop targets and container parameters in
  `tools/find_hand_built_symbolic.py` (11) and `tools/check_proof_graph.py` (5), and one
  each in `src/gacalc/epixscene/figures/displaygraded.py` and
  `tests/test_draw_mesh_frustum.py`. Annotate each, or list it here with its reason
  (`tasks/low-code-cleanups-and-licence-headers.md`).

Anything not in one of the first three groups is a genuine gap. Records:
`tasks/archive/2026/10/09/re-baseline-annotation-auditor.md` (the earlier 32-row floor),
`tasks/archive/2026/11/09/annotation-auditor-floor-drift.md` (the per-scope and
unpacking detection, and the 66 gaps it found and fixed),
`tasks/archive/2026/11/18/re-baseline-annotation-auditor-after-gl-move.md` (the moved-in
GL and Cayley modules, 97 rows, annotated; one generator parameter widened to
`Mapping`), and `tasks/archive/2026/11/18/notebooks-like-displaymv.md` (the 6 notebook
symbol unpacks of §6, now declared).

## The exemptions

### 1. `InvertibleFunction[Any]` on the plotting entry points (9 sites)

`src/gacalc/nbplotutils.py` — `create_basis`, `create_unit_circle`, `create_x_and_y`,
`_draw_labelled_triangle`, `draw_isoceles_triangle`, `draw_second_right_triangle`,
`draw_right_triangle`, `draw_ndc`, `draw_screen` all take `fn: InvertibleFunction[Any]`.

The shared standard blesses `[Any]` for **a polymorphic parameter that accepts any
transform and applies it internally**. These functions plot whatever representation the
caller hands them; the transform generic is *invariant*, so any concrete parameter would
reject a caller passing a different representation. Note this is a *parameterized*
`Any`, not a bare generic — a bare `InvertibleFunction` would degrade the parameter to
implicit `Any` silently, which is the thing the rule is against.

The same reasoning covers `notebooks/displaymv.py`'s `S` alias for `scale_non_uniform`,
which is additionally **variadic** (`*factors: float`), hence `Callable[..., ...]`.

### 2. Returns left inferred (2 sites)

- **`MultiVectorBase.__iter__`** (`src/gacalc/base.py`) — annotating it
  `Generator[Real]` makes ty treat a multivector as a destructurable iterable, so the
  `case [*sequence]:` patterns in project/reject/reflect match a lone multivector and
  widen the bound element type. A false positive: at runtime a multivector is not a
  `Sequence`. The docstring already states that iteration yields the coefficient values.
- **`to(cls, g)`** (`tests/test_conformance.py`) — callers invoke dimension-defaulting
  methods (`dual()`, `unit_pseudoscalar()`) on the result, which only the concrete
  specialized classes provide; `-> MultiVectorBase` would report missing-argument on
  those.

### 3. The dimension-defaulting test (1 param, and it is the only one)

`test_implicit_dimension_methods(n, cls)` in `tests/test_conformance.py` is the **only**
parametrized `cls` in the repo left inferred. Its subject is precisely the classmethods
that default `n` — and on the abstract `MultiVectorBase` that `n` is *required*, so
`cls: type[MultiVectorBase]` produces four missing-argument errors on the very calls
under test.

**Correcting an older, broader claim:** `to()`'s docstring used to say the parametrized
`cls` params were all deliberately unannotated. That was never measured. Annotating all
22 of them produced errors in exactly one test; the other 21 are now typed.

### 4. Three container params that must stay invariant

- **`astbuild._method_label(seen: set[str])`** — an *out*-parameter (`seen.add(label)`),
  not a read-only container, so the covariant `AbstractSet` would be wrong.
- **`astbuild.module_source(body: list[ast.stmt])`** — read-only here, so house style
  wants `Sequence`, but it is handed straight to `ast.Module(body=...)`, whose stdlib
  signature demands an invariant `list[stmt]`. Widening moves the error one line down.
- **`check_annotations.check_function(out: list[Finding])`** — the auditor's own
  accumulator, appended to. Same out-parameter case as `_method_label`.

### 5. Locals whose declared type would lose information

- **`tests/test_graded.py`** — `cases`, the loop's `val`/`expected` drawn from it, and
  the `d` derived from `val` (2 LOCAL rows and 1 LOOP row). The inferred concrete union
  keeps `val.dual()` (dimension-defaulting) and `val.DIMENSION` resolvable;
  `MultiVectorBase` does not. Same root cause as §2 and §3.

The `test_graded` rows share their shape with §2 and §3: **the abstract base is less
capable than every concrete subclass**, because dimension-defaulting overrides drop a
required parameter. Any exemption of this family traces back to that.

### 6. (gone 2026-11-18) `sympy.symbols` unpacks in the pyright-checked notebooks

The demo notebooks used to leave their `a_1, a_2 = sympy.symbols(...)` names undeclared:
pyright resolved `a_1 * e_1` through sympy's `Expr.__mul__` once `a_1` was declared
`sympy.Symbol`. The 2026-11-18 notebook rewrite
(`tasks/archive/2026/11/18/notebooks-like-displaymv.md`) writes the coefficient through
the scalar constructor instead (`G.from_real(a_1) * e_1`, `Gn.from_real(v1) * e_1`, as
`CLAUDE.md` asks), so the names are declared and the rows are gone.

## What is NOT an exemption

Type aliases (`Real`, `Blade`, `MultiVectorFn`, `MultiVector = Gn`), `TypeVar`
definitions, `Enum` members, and `_` discards are not annotation candidates at all —
annotating one changes what it means. They are excluded from the audit rather than
exempted from it.

## Cross-links

- The shared `python-coding-standard.md` of github.com/billsix/runClaudeInContainer
  (`tasks/reference/`), and `tasks/reference/python-coding-standard-gacalc.md`: the
  governing rule.
- `tasks/reference/conditional-refactoring-rules.md` — the sibling discretionary-sweep
  discipline (never churn what is already clear; protect what matters).
- `tasks/reference/generated-product-typing.md` — why the generated types are shaped as
  they are, which is what makes §5's abstract-vs-concrete gap exist.
