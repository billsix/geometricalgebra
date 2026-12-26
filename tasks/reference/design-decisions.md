# gacalc design decisions (digest)

**Reference document** — a distilled index of the durable design decisions and their
rationale, pulled from the archived task docs so they're not lost in the don't-trawl
archive. Not a task; update in place.

Each entry: **what** was decided · *why* (the surprising/re-litigable part) · the
archived task where it was decided. CLAUDE.md is the "what is true now"; this is the
"why, and where it was settled." Paths are repo-relative under `tasks/archive/`.

______________________________________________________________________

## Representation & performance

- **`Gn` is the slow correct reference; `G` are the fast path — deliberately, and `Gn`
  is NOT to be optimized.** Profiling showed eager `sympy.simplify` in
  `Gn.__post_init__` is ~100% of `Gn`'s cost (28.098 of 28.116s; one 𝒢₃ product builds
  128 simplifying MultiVectors). The fix is *not* to speed up `Gn` — it's the oracle —
  but to add closed-form specialized classes derived from `Gn`'s own symbolic products
  (so "provably consistent"). Rejected: a float fast-path (needs tolerance equality,
  breaks exact symbolic tests) and a single Cayley-table `DenseEuclidean(n)` (DRYer but
  no named-component API). Also fixed the ABC boundary as *"touches the raw
  representation"* not *"transitively uses the product."* —
  `2026/06/03/specialized-multivectors.md`

- **Specialized classes are lazy (simplify only on equality/display); `Gn` is eager.**
  The whole speed win is (a) closed form + (b) *no* eager simplify. Consequence: a lazy
  class stores un-reduced coefficients (e.g. `B·B.dual()` stores `(cos²t+sin²t)·e₁₂₃`),
  which is why `.simplified()`/display-simplify exist. —
  `2026/06/03/specialized-multivectors.md`,
  `2026/06/12/graded-bivector-dual-simplify.md`

- **Generated value types are `frozen=True, slots=True` — immutable (decided 2026-07-23,
  reversing the earlier "deliberately NOT frozen").** `slots=True` removes per-instance
  `__dict__` (the base declares `__slots__=()` so slotted subclasses inherit none); it
  was a *historical oversight* that graded subtypes + `Scalar` lacked it (added when
  only the full classes existed). `frozen=True` was held off for a year-long stretch
  because *modelviewprojection* mutates vectors in place (`self.dir.x = -self.dir.x`)
  throughout its Code-the-Classics ports, so freezing is a **breaking change, not a
  hardening**; it was taken anyway because immutability removes the aliasing footguns
  wholesale (a multivector in a module constant, class attribute, or mutable default arg
  is no longer a hazard, and the basis constants `Vector.e_1` … can't be mutated by
  accident) — the consumer converts to *rebinding* (`v = Vector(-v.x, v.y)`), gated on a
  gacalc release. **Freezing did NOT make them hashable** (the original task pitch
  assumed it would, then retracted): the hand-written `__eq__` (emitted with `eq=False`)
  leaves `__hash__ = None`, and a value-hash is impossible regardless since coefficients
  may be `sympy.Expr`/`float` — a multivector is not a valid dict key or set member.
  Known wart kept on purpose: a **field** write raises a clean `FrozenInstanceError`,
  but a **property** write (`v.x = …`) surfaces a confusing
  `TypeError: super(type, obj)…` (a Python 3.14 frozen+slots+property quirk) — dropping
  `slots` gives clean errors but loses the `__dict__`-free win, so `slots` stays. —
  `2026/07/23/investigate-frozen-generated-classes.md` (the freeze); earlier, for the
  `slots` history and the mutability rationale it overturned:
  `2026/06/27/graded-subtypes-slots-true.md`,
  `2026/07/08/subclass-preserving-generated-ops.md`

## Generated code (the codegen)

- **Generated modules moved OUT of git — reversing the original decision to commit
  them.** First committed (so a `pip install`ed student can *read* the closed-form
  source in `site-packages` — the pedagogy constraint), then 4 days later gitignored and
  generated at build time (`build_py` hook bakes readable `.py` into the wheel). The
  readability constraint still holds — build-time generation is the *rejected on-import
  Option 2*'s opposite: the wheel carries real source, no generator runs at install. Two
  gotchas: build-requires needs **numpy AND sympy** (the generator imports
  `base`→numpy), and numpy/sympy are genuine *runtime* deps regardless. —
  `2026/06/06/codegen-checkin-strategy.md` (original),
  `2026/06/07/build-time-codegen-dist.md` (reversal)

- **Generator builds Python `ast` nodes + `ast.unparse`, not string concatenation.**
  Correct-by-construction (no fragile regex rename — a `SymbolToAttr` NodeTransformer
  instead; `unparse` can't emit invalid code). Forced constraint: **AST has no comment
  nodes**, so byte-identity to the old hand-tuned output is impossible and the
  copyright/import header stays raw prepended text. Three approaches (minimal /
  template-splice / hand-built nodes) were each built and committed for comparison;
  hand-built nodes won, and the "less readable" verdict was *retracted* for a
  metaprogramming mindset. — `2026/06/07/codegen-via-python-ast.md`

- **The domain-agnostic node-builder DSL lives in `tools/astbuild.py`, separate from GA
  codegen.** Builders "know nothing about geometric algebra"; the split sharpens the
  boundary and makes the DSL independently inspectable. The naming convention carries
  the contract: a builder's suffix predicts its return type (`*_method`→FunctionDef,
  `*_stmt(s)`→statement(s), `*_value`→expr). The `summed/result/unary_value` split is
  *kept un-merged on purpose* — it mirrors three different cast/term-order policies. —
  `2026/06/07/gen-specialized-structure-refactor.md`

- **Graded/blade subtypes' return types are resolved symbolically at generation time,
  never from runtime floats.** A product's result type = smallest registered type whose
  blade-set ⊇ the *symbolic* support of the result, else widen to full `G_n`. This
  "kills the FP problem": `Vector×Vector→Versor` (scalar+bivector) holds even when the
  scalar part is exactly `0.0` — "we never narrowed on a float." Primary motive is
  **pedagogy** (the dispatch table *is* the product table); speed is minor (~2.7× over
  full `G`). Widen fallback targets the *same-dimension* full class; a shared
  dimension-agnostic `Scalar {()}` type keeps pure-scalar results from widening to
  `Versor`. — `2026/06/06/graded-blade-subtypes.md`

- **A closed-form `sandwich(x)` (`R·v·R⁻¹`) is generated as its own derived op — no
  runtime grade projection.** Running the *whole* `R * x * R.inverse()` symbolically
  proves the `e₁₂₃` part cancels identically (the intermediate `R·v` has support `{1,3}`
  — the named `Odd` type since 2026-09-05, which previously widened to `G`), so
  `resolve()` types it exactly as the operand with zero runtime projection. **`Odd` also
  makes the grade-preservation a one-coefficient proof:** the plain-product form
  `R * v * R⁻¹` types as `Odd`, so "it is a vector" is just
  `simplify((R * v * R.inverse()).coeff_e_123) == 0` (holds for a general symbolic
  versor; `tests/test_odd.py::test_sandwich_grade_preservation_is_one_coefficient`).
  Uses the inverse form `R * v * R⁻¹` (true for any versor, accepting rational `/|R|²`
  coefficients) over `R * v * R̃` (unit-rotor only). —
  `2026/06/08/derived-sandwich-operation.md`

- **Why vector→vector rotation normalizes `from`/`to`, and the versor-sandwich scaling
  distinctions.** An un-normalized rotate "works" only in 2D; in 3D it scales the
  *in-plane* component by `|from| * |to|` while leaving the *perpendicular* component
  unscaled — a non-uniform distortion no single uniform versor sandwich can reproduce,
  which is why `projection_rotation`/`versor_rotation` divide each of `from`/`to` by its
  own magnitude. And to recover the *pure* rotation from an un-normalized versor `R`,
  divide the sandwich by the **scalar** `R R̃` (= `magnitude_squared`); dividing by the
  *sandwich's own* `magnitude_squared` instead gives the geometric inverse
  `(R * v * R̃)⁻¹`, and normalizing `R` itself needs `sqrt(R R̃)` — a nested radical
  sympy chokes on, which is why `R⁻¹ = R̃/|R|²` is the form used. —
  `2026/06/06/graded-blade-subtypes.md`

- **Same-type generated ops emit the concrete class name — every value type is
  `@typing.final`, so no `type(self)`.** *Originally* all same-grade results used
  `type(self)(...)` for subclass preservation (`type(ShimVector2 + ShimVector2)` was
  losing the subclass), with widening/grade-changing results keeping the concrete
  registered class (`Vector*Vector→Versor` — "a subclass has no say over a different
  grade's class"). **Reversed for the graded types 2026-07-21** once it was confirmed
  that *nothing subclasses them* — the mvp pygame-`Vector` use case was superseded by
  "use `gacalc.g2.Vector` **directly**"; the graded value types + `Scalar` were made
  `@typing.final` (`ty` enforces via `subclass-of-final-class`), emitting the concrete
  class (`return Vector(...)`). **Extended to the full classes `G` 2026-07-23** — a
  search confirmed nothing subclasses `G_n` either (the only subclass anywhere was the
  test asserting it was *possible*; mvp never references `G`; the dimension-agnostic
  `Gn` in `gn.py` is the general representation). So `G_n` is now final too, the
  `result_spec.kind != "full"` construction branch collapsed, and the generated full
  class carries **no `type(self)`**. (`MultiVectorBase`'s own
  `type(self).zero()`/`from_blade_dict()` in `base.py` is **untouched** — that is
  cross-*representation* polymorphism, not subclass preservation.) —
  `2026/07/08/subclass-preserving-generated-ops.md` (original),
  `tasks/archive/2026/07/22/finalize-graded-types.md` (2026-07-21 graded reversal),
  `tasks/archive/2026/07/23/investigate-final-full-classes.md` (2026-07-23 full
  classes).

- **`@final` generated types also annotate their RETURNS with the concrete class name,
  not `typing.Self` (2026-08-22).** The finality work above made them *construct*
  concretely but left `-> typing.Self` on the return, on the reasoning "Self ≡ the class
  for a `@final` class." That held at g1–g3 but **broke at g4**: ty does not reliably
  collapse `Self` to the class even under `@final` on a large module, so `return G(...)`
  against `-> typing.Self` is flagged (`invalid-return-type`). Fix: `self_ann` in all
  three generators (scalar/full/graded) emits the concrete name (`-> G` / `-> Vector` /
  …) — `return G(...)` matches exactly, a `cast(Self,…)` branch still matches
  (`Self <: G`), and it's a valid override of base's `-> Self`. This closes the loop the
  construction change opened. Part of the g4/g5 ty-cleanup (179 latent ty imprecisions
  ty only surfaces at scale, all fixed by real changes, none suppressed) — see
  `generated-product-typing.md` › "High-dimension ty findings" and
  `tasks/archive/2026/08/23/generator-ty-clean-high-dim.md`.

- **g4/g5 are release-only, generated via a `GACALC_DIMS` env var; naming scales as
  `FourVector`/`FiveVector`/… (2026-08-22).** Generation is superlinear (𝒢₃ 23 s, 𝒢₄ 4.9
  min, 𝒢₅ 87 min, factor *accelerating*), so the default build
  (`make shell`/`make generate`) does g1–g3 only and `make dist`/`release` set
  `GACALC_DIMS=1,2,3,4,5` to bake g4/g5 into the wheel; grade-pure types are named by a
  `grade_name(k)` helper (number-word scheme). Only the project's own source rebuilds at
  runtime; deps are baked. — `generated-algebra-generation-cost.md`,
  `tasks/archive/2026/08/23/precise-blade-typing-and-g4-g5-default.md`.

- **The `match`-on-rhs dispatch matches on TYPE only, not by destructuring the rhs's
  components — investigated and declined 2026-07-23.** Rewriting `case Vector():` (then
  reading `rhs.coeff_e_1` in the body) to `case Vector(coeff_e_1=b_e_1, …):` (binding
  each field as a local) is *feasible* (keyword patterns need no `__match_args__`, so
  they work on the frozen+slots dataclasses) but is a net-neutral-to-negative lateral
  change: (1) it breaks the symmetric `self.coeff_e_1 * rhs.coeff_e_1` reading (→
  asymmetric `self.coeff_e_1 * b_e_1`); (2) the `#1` same-type early-out is an `if`, not
  a `match` case, so it **can't** destructure — the identical same-type formula would
  then appear in two spellings in every product method; (3) it doesn't simplify the
  generator (`a_*`/self symbols can't be pattern-bound, so `SymbolToAttr`/`rename_map`
  stay, while `_match_class` gets *more* complex — complexity moves sideways); (4)
  verbose pattern headers for byte-identical runtime. Type dispatch is legitimate
  `match` use per CLAUDE.md, so `case Vector():` stays. `Gn._geometric_product`'s
  `reduce_grade` already destructures **blade tuples** (structural list-patterns) — a
  different, in-idiom use. — `tasks/archive/2026/07/23/match-destructure-components.md`.

- **Generated fast-path dispatch was tuned against the real Code-the-Classics op-mix,
  not a synthetic guess.** Added an exact-type early-out (`if type(rhs) is <Self>`)
  before the `match` ladder, direct-field number arithmetic, and a closed-form
  `magnitude_squared`. Metrics were *required* to come from profiling 4 real workloads
  (same-type binary ops dominate; soccer's magnitude chain ≈1.7M of 3.9M calls). Hard
  constraint (the maintainer): the fix lives in the generator so *every* consumer
  inherits it — "never a hand-written shim revival." Reordering match arms by frequency
  was declined (marginal once the early-out hoists the dominant case). —
  `2026/07/18/generated-dispatch-fast-paths.md`

- **Generated `__eq__` gained a same-type fast path with a structural-`==`-first
  shortcut — measurement REVERSED the "plain simplify-per-field" plan (2026-08-25).**
  `eq_method` now emits a `type(self) is type(other)` branch comparing coefficient
  fields directly (skipping the blade-dict interchange + key-union). The *plain* version
  (simplify every field) was benchmarked **2.3× slower** for a low-grade value held in
  the full `G` (sparse) — dense per-field `simplify(0 - 0)` runs on the zero fields the
  *sparse* blade-dict path skips, and sympy dominates. Root insight (the maintainer):
  sympy dominates \*only because the old `__eq__` forced every field — even plain
  int/float — through `sympify`+`simplify`; the numeric case (the specialized classes'
  whole point) should use a native `==`. So each field is `self.coeff == other.coeff`
  **or** `simplify(sympify(l) - sympify(r)) == 0` — native `==` first (exact + instant
  for numeric and same-form symbolic), simplify only on a structural mismatch. Numeric
  `==` ~0.34 µs vs ~18.5 µs (~54×); symbolic different-form still correct. **Floats stay
  EXACT** (`0.1 + 0.2 != 0.3`) — tolerance is `isclose`'s job (already generated on
  every type + `MultiVectorBase.isclose`), and a tolerant `==` wouldn't be transitive.
  Blade-dict path stays the cross-type / cross-representation fallback. —
  `2026/08/25/generated-eq-same-type-fast-path.md`

- **Additive terms in each generated component are ordered by grade (scalar→vector→…)
  via `term_grade_key`.** Pure readability (sympy's default sorts `e_12` before `e_2`);
  must not change computed values. LaTeX output left alone — `base.py` re-sorts blades
  itself. This work also established that the generator must self-format (raw output got
  committed once), so `main()` runs ruff on its own output. —
  `2026/06/05/modify-generated-code.md`

- **The generator's own pure logic is unit-tested (`tests/test_generator.py`),
  separately from its output.** Test the deterministic input→output pieces only
  transitively covered elsewhere — above all `resolve`/`product_result` ("the type
  follows the operation"). Deliberately *not* unit-tested: generated-class behaviour
  (conformance/graded suites own it), determinism (`check-generated` owns it), and the
  exact emitted *text* of whole methods ("brittle golden-file testing"). —
  `2026/06/27/unit-test-the-generator.md`

- **`make check-generated` is a make target (not a pytest test) and now checks
  determinism.** Regen mutates the working tree and is ~30s (𝒢₃ dominates) — wrong for
  the default fast `pytest`. Originally a git-diff drift guard on committed files;
  repurposed to "regen twice, assert byte-identical" once the files became gitignored. —
  `2026/06/06/regen-diff-ci-guard.md`, `2026/06/07/build-time-codegen-dist.md`

## Type system & typing

- **Module-level basis constants are the *graded* type (reversed 2026-08-04, shipped
  0.0.15): `from gacalc.g2 import e_1` is a `Vector`, not the full `G`.** A historical
  default — the constant generator (`generate_constants`) predated the graded subtypes,
  so `G` was the only type it could emit; never revisited. Reversed so concise
  unqualified code (`3*e_1 + 4*e_2`) keeps the precise graded type and matches the
  printed math (`3e₁ + 4e₂`); `e_12 → Bivector`, `one`/`zero → Scalar_n`. `gn.py`
  untouched (its constants stay `Gn`). **Safe: nothing in `src`/`tests` imported the
  bare module constants** — only the two full-class notebooks (`displayg2`/`displayg3`,
  ungated), migrated to `G.e_1`/`G.e_1` (later re-aliased to bare names 2026-08-25 — see
  next entry). Runtime values byte-identical; only static types tighten
  (`e_1*e_2 → Versor`). Gotcha the import-only scan missed:
  `test_conformance::test_basis_constants` encoded the old `G` contract via `getattr`
  (not an import) — the *sole* in-tree dependency, flipped. Build a general `G_n` via
  `G.e_1` / `G(...)` / `Gn`. Option B (an additive `gacalc.g2.basis` submodule) was
  rejected — longer import path, two names for one value, no gated consumer needed it. —
  `2026/08/04/graded-typed-module-basis-constants.md`

- **The full-`G` demo notebooks (`displayg2`/`displayg3`, and since the 2026-11-18 split
  also `displayg2transforms`) alias the full-class basis constants to bare names — a
  sanctioned exception to the "no local aliases" convention (2026-08-25).** They
  demonstrate the full `G` (every value is a `G`), but there is **no** bare module-level
  name for the full-`G` constants (the entry above: `from gacalc.g2 import e_1` gives
  the *graded* `Vector`). So instead of `G.e_1` at every site, the setup cell defines
  `e_1: G = G.e_1`, … up to the pseudoscalar, and the body reads `2*e_1 + 3*e_2` (still
  a `G`); class *methods* stay `G.`-qualified. A narrow carve-out to CLAUDE.md's "no
  local aliases" convention sanctions this for these two notebooks only, so it isn't
  reverted. **Same task also de-mangled `displaygraded.py`**, which a prior blind
  `e_1 → g2.e_1` sed had committed-broken into invalid `g3.Vector.g2.e_1` attribute
  access (raised `AttributeError`, so the notebook did not execute). Durable lesson:
  **the `notebooks/` demos have no execution gate** (nothing in the suite runs them),
  which is how a committed-broken notebook survived — since fixed by
  `make check-notebooks` (a container `pyright` gate over `notebooks/`, in CI since
  2026-11-09; `tasks/archive/2026/11/04/add-notebook-pyright-gate.md`). Related: the
  notebooks were brought **pyright-clean (0 errors, 2026-08-27)** and their execution
  verified, in `tasks/archive/2026/08/27/fix-notebook-pyright-type-errors.md`; that fix
  also switched `displayg2`'s `rotate` to the full-`G` basis
  (`plane_rotation(e_1, e_2)`, consistent with this bare-name carve-out) so it
  type-checks as `InvertibleFunction[G]`. —
  `2026/08/25/notebook-import-basis-constants.md`

- **`Real = int | float | sympy.Expr` is a concrete union, deliberately NOT the
  `numbers.Real` ABC.** `numbers.Real` arithmetic types as `_ComplexLike`, and ty then
  *rejects* `+`/`/`/`**` on it — which is what forced the old scoped `ty.toml` override
  on the generated versor `sandwich`. Re-litigation guard: `numbers.Real | sympy.Expr`
  does **not** work either — it keeps the poisonous `numbers.Real` arm
  (probe-confirmed). Retyping to `Real` deleted the override and let `sandwich` be a
  Liskov-compatible override returning the operand type. —
  `2026/06/11/restore-ty-on-generated-sandwich.md`

- **The generated versor `sandwich` returns the operand type `_OperandT`, not `Self`.**
  "A versor's sandwich of a vector is a vector, not the versor — the old `cast(Self, …)`
  was a lie." ty accepts a subclass overload returning a non-`Self` type over a
  `-> Self` base (contra a natural but wrong assumption). —
  `2026/06/11/restore-ty-on-generated-sandwich.md`

- **Generated products/sums are typed precisely with `@typing.overload` on the operators
  themselves.** An earlier per-pair-free-function + generic-`match`-delegation approach
  was built (388 tests green) and *reverted* — it left the operators untouched, so
  `v2 * v2` still mistyped as `Vector`. Overloading the operators directly fixes the
  operator. Impl returns broadened to `MultiVectorBase` (the one common supertype; `G`
  was tried and rejected — the graded types are *siblings* of `G`, not subclasses). Full
  rationale is in the sibling reference `tasks/reference/generated-product-typing.md`. —
  `2026/07/21/typed-product-helper-functions.md`

- **`base.project` narrows to the operand's grade/type instead of widening to `Gn`.**
  `P_B(A)=(A·B)B⁻¹` is grade-preserving in *value*, but the generic product widens the
  *type* (`Vector * Bivector⁻¹` types as `{1,3}`→`G` because a vector·bivector *could*
  carry grade 3). For a projection that grade-3 part is identically zero — "a vector
  wearing a `G` tag." The `is_r_vector` branch rebuilds in the operand's own type. —
  `2026/06/12/project-grade-preserving-narrowing.md`

- **`magnitude()`/`inverse()` preserve numeric input (float→float), reversing an earlier
  "always sympify" fix.** First `inverse()` was routed through sympy to fix an exactness
  bug (`int ** -1` returns a `float`: `25**-1 == 0.04`). Then that was *reversed* for
  the numeric path because unconditional sympy poisoned pipelines — a rotated numeric
  vector got sympy coefficients, making mvp's GL matrices numpy `dtype=object` and
  `np.linalg.inv` throw. Final split is deliberate: **float→`math.sqrt` (float);
  int→`sympy.sqrt` (exact, so `sqrt(25)==5` and unit blades give `Rational`s); symbolic
  stays symbolic.** Do not reintroduce an unconditional `sympy.sqrt`/`sympify` (guarded
  by `tests/test_numeric_magnitude.py`). — `2026/06/06/inverse-exact-reciprocal-fix.md`
  (first), `2026/06/13/magnitude-numeric-for-numeric-input.md` (reversal)

- **The composable-function layer's math identity is documented, and the names are kept
  on purpose (2026-08-28).** `ComposableFunction[V]` is an *endomorphism* (the End(V)
  monoid), `InvertibleFunction[V]` an *automorphism* (the Aut(V) group — the subclass
  relation is that inclusion); `project`/`reject` are the idempotents (literal
  projections), and mvp's Cayley graph is strictly a Schreier-graph/groupoid
  presentation whose "Cayley" name is earned because coordinate frames form a torsor
  (simply transitive action). The class names stay
  `ComposableFunction`/`InvertibleFunction` — pedagogy over vocabulary; the math lives
  in docstrings as "also known as". Single type parameter and nominal inheritance were
  re-affirmed against two-param `Morphism[A,B]`, Protocols, and the
  PyTorch-flag/TFP-Bijector/galgebra-`Lt` alternatives. Full write-up + web references:
  `tasks/reference/composable-function-algebraic-identity.md`.

- **The acyclic-layering invariant, and why `functions.py`'s TypeVar is unbounded.**
  `base.py` may import a *leaf* (imports nothing internal, representation-agnostic,
  cheap) but nothing at/above its layer. The only leaf is `functions.py`; its type
  parameter is **unbounded** rather than bound to `MultiVectorBase` precisely because
  binding it would force `functions.py` to import `base` and reintroduce the cycle —
  "that's the whole cost." — `2026/07/17/reassess-composable-function-interface.md`

- **`from __future__ import annotations` is emitted everywhere, with two carve-outs.**
  PEP 563 lets forward-ref quotes drop (the floor is now 3.15). But
  `MultiVectorFn = Callable[...]` **keeps its quotes** — it's a runtime assignment
  evaluated before the class exists, which PEP 563 doesn't affect. And a
  `@dataclass(slots=True)` with string field annotations is fine for field detection,
  but anything introspecting `__annotations__` for real types must be vetted. —
  `2026/06/06/future-annotations-drop-forward-ref-quotes.md`

- **Type annotations: annotate non-obvious locals; skip the obvious; don't fight the
  checker.** Codified cases worth knowing: `from_blade_dict` param is
  `Mapping[..., Real]` not `dict` (**dict is invariant**, rejecting `dict[..., Symbol]`
  callers); `__iter__` is left *unannotated on purpose* (typing it `Generator[Real]`
  makes `case [*sequence]:` in project/reject/reflect falsely match a lone multivector);
  reused-name locals (`sa`/`sb` bound to two types) stay inferred;
  polymorphic-over-`cls` locals are typed `MultiVectorBase`. The generator annotates
  what it emits: method parameters, and each `cse` temporary as `Real`
  (`tools/gen_specialized.py`, where it builds the temporaries with `annotated_assign`).
  — `2026/07/18/annotate-local-variable-types.md`, `2026/06/06/add-python-types.md`,
  `2026/06/27/add-types-signatures-and-tools.md`

## API & conventions

- **The 𝒢₂ quarter turn is a named, generated, 𝒢₂-only feature —
  `Vector.rotate_90_degrees()` + the `rotate_90_degrees()` `InvertibleFunction` factory
  — both the closed form of `v * e_12`.** *Why named:* the maintainer — "named functions
  for a concept that they should know already are good"; the docstrings teach the
  identity (a quarter turn IS multiplication by the unit pseudoscalar) rather than hide
  it. *Why 𝒢₂-only:* the old general-dimension `rotate_90_degrees` was removed for
  silently mis-transforming e₃+ vectors (`× e_12` sends `e_3` to a trivector); in 2-D
  the e₁ * e₂ plane is the whole space. *Why not `plane_rotation(π/2)`:* that is the
  trig rotor — round-off; the pseudoscalar product is exact on ints and symbols. Name
  carries no direction suffix ("if it were negative, that would be in the name; assume
  90 is positive"). Guard is `TypeError`, because it is a type check (the argument must
  be a `g2.Vector` instance); the grade checks elsewhere
  (`MultiVectorBase.require_vector`, used by `plane_rotation` and the other vector-only
  operations) raise `ValueError`. Both closed forms are *derived* by the generator
  (`unary_result`), never hand-written. — `2026/09/06/add-quarter-turn-to-g2.md`

- **The 𝒢₂ rotation by an angle, `Vector.rotate(angle_in_radians)`, is generated next to
  the quarter turn and written as the book's `eq-rotate-formula`,
  `cos(θ) * v + sin(θ) * v.rotate_90_degrees()`.** It restores, 𝒢₂-only, the planar
  `transforms.rotate(angle)` removed in `2081e18` (which turned e₃ into a trivector
  outside 𝒢₂). A method, not a factory, because `plane_rotation(e_1, e_2)(θ)` is already
  the composable form. Two helpers removed with the old `rotate` are deliberately not
  restored: `rotate_around` (it is `compose([translate(b=c), rotate, translate(b=-c)])`,
  and no caller wants it) and `is_clockwise` / `is_counter_clockwise` (unused when
  removed; `g2.Vector.sine` gives the signed turn direction). Record:
  `tasks/archive/2026/11/10/g2-rotate-by-angle-restore.md` (William Emerison Six
  <billsix@gmail.com>, 2026-11-10).

- **Compile-once matrix templates live in the library:
  `to_matrix_template(fn, cls, params)` → `MatrixTemplate` (constants + slots +
  lambdified expression entries; `fill(*numbers)`), with method forms `fn.to_matrix` /
  `fn.to_matrix_template` on `ComposableFunction`.** Lifted from modelviewprojection's
  ten hand copies (0.47 µs per fill vs 514 µs per `to_matrix`). *Decisions:* expression
  entries (a symbolic rotation angle's `cos`/`sin`) are supported via ONE
  `sympy.lambdify` per template, not rejected — the maintainer required
  rotation+translation templates; no `simplify` at compile (unpredictable latency, no
  per-fill gain); output is a fresh `np.float32 (n+1)×(n+1)`, always homogeneous like
  `to_matrix`; names kept from the consumer so its `fill` call sites don't change.
  `to_matrix`'s parameter widened to `ComposableFunction[Any]` (a matrix needs only the
  forward map + `linearity`). *The layering exception:* the method forms import
  `gacalc.transforms` **inside the method body** (`TYPE_CHECKING` imports for
  annotations) so `functions.py` stays an import-free leaf at load — the cheapest shape
  that honours both "a method on the function type" and the leaf rule. —
  `2026/09/06/matrix-template-compile-once.md`

- **In tests, examples and docs, reach for a predefined basis constant (`e_1`, `g3.e_3`,
  `Vector.e_1`, `gn.e_2`) — never `cls.basis_vector(i)` when a constant exists.**
  `basis_vector(i)` is for representation-agnostic *library* code (`to_matrix` probes
  `cls.basis_vector(i + 1)` because `cls` is a parameter and there is no constant to
  name). The maintainer asked for this mid-review of the template tests (2026-09-06:
  "only use `Gn.basis_vector` if there's not a constant predefined for it"). — recorded
  here; no task.

- **The composable-function hierarchy splits by capability: `ComposableFunction` (no
  inverse) + `InvertibleFunction`.** One type was doing two conflicting jobs. mvp's
  Cayley-graph engine *requires* invertibility (walks edges backward) — a group axiom;
  display/compose don't. A `labeled(project)` with a raising-stub inverse was a runtime
  landmine (type-checks, then raises `NotInvertibleError` only when the graph walks
  backward). The split makes "projection used as a group generator" a **compile-time**
  type error. Returns are typed at `MultiVectorBase` (not `Self`) so `base` stays
  cast-free — caller casts at the use site (measured ~0 casts in real callers). —
  `2026/07/17/reassess-composable-function-interface.md`, and the interim `labeled`
  wrapper that surfaced the need:
  `2026/07/16/latex-labels-for-project-reject-in-pipeline.md`

- **`InvertibleFunction.__matmul__` preserves invertibility *in the type* via
  `@typing.overload` — the generic-`TypeVar`-bound alternative was tried and rejected.**
  `invertible @ invertible → InvertibleFunction`,
  `invertible @ composable → ComposableFunction` (the operator form of what `compose`'s
  overloads already promise). Bounding a `TypeVar` by the superclass instead does
  **not** work: `ty` rejects a *generic* bound
  (`invalid-type-variable-bound: TypeVar upper bound cannot be generic`), and bounding
  by the bare base is **unsound for subclasses** — it binds `T` to the most-derived
  common type, so `Rotation @ Rotation` would falsely type as `Rotation` while `compose`
  only ever returns a plain `InvertibleFunction`. —
  `2026/07/18/release-0-0-10-and-bump-mvp.md`

- **The animation layer (`at`/`steps`) and the invariant it must satisfy.** `at(t)`
  resolves in three tiers: a primitive uses its own `interpolate` law; a composite (from
  `compose`, which stores `components`) recurses into its components and re-composes;
  otherwise it's a step (identity until `t≥1`). The load-bearing rule: **`inverse` must
  commute with `at` at every `t`, not just the endpoints** —
  `inverse(f).at(t) == inverse(f.at(t))` — which is why `inverse` rebuilds a primitive's
  law inverted and a composite's components reversed-and-each-inverted; that is what
  lets an against-the-arrow Cayley edge animate smoothly instead of snapping.
  Per-factory laws: `translate(b) → translate(b·t)`, `uniform_scale(m) → 1+(m−1)·t`
  (linear 1→m). — `2026/06/08/port-animation-layer-from-mvp.md`

- **Deliberately-declined vector-API additions (with rationale).** No
  `__getitem__`/`__len__` — nothing indexes a vector, and `__iter__` already yields
  blade-order coefficients. No zero-safe `normalize` — the numeric contract is to
  *raise* on a zero vector (real pygame does too; the old shim's defensive `(0,0)`
  return was over-defensive). **Exact current behavior (verified 2026-08-13):** a
  **float**-zero vector `.normalize()` raises `ZeroDivisionError` (the contract-correct
  numeric case consumers hit); an **int/symbolic**-zero vector routes through sympy
  (`0**-1 → zoo`) and yields silent `nan` coefficients — a minor wart, *not* a raise. —
  `2026/07/09/upgrade-rotation-and-ctc-vector-mapping.md`

- **Rotation factories are named by two axes: spec vs formulation.**
  `projection_rotation`/`versor_rotation` share the from/to spec, differ by formulation;
  `plane_rotation` has a unique plane+angle spec. `rotate` (a bare verb that returns a
  function and misreads vs `versor`) was removed and moved off the ABC to a free
  function in `transforms.py`; `versor_from_vectors` **stays on the base** because it
  builds a *value*, not a transform. —
  `2026/07/16/relocate-rotate-and-rename-rotations.md`

- **`plane_rotation(a, b)` separates plane from angle — the API that fixed mvp's
  animation fight.** `rotate(from, to)` locks the angle to the two vectors ("no way to
  say same plane, varying angle"); `plane_rotation` returns `θ → InvertibleFunction` so
  interpolation falls out as `f(t·θ)`. The wedge-is-zero test *is* the linear-dependence
  test. It caches two copies of the unit bivector (exact + float-coerced) and picks
  per-θ to avoid a measured ~6× per-frame slowdown from sympy `Float` contamination;
  symbolic θ stays symbolic. Cost model deliberately splits factory-time / per-θ /
  per-application work so no θ-cache is needed. —
  `2026/07/09/plane-rotation-pretag-and-mvp-adoption.md`,
  `2026/07/09/upgrade-rotation-and-ctc-vector-mapping.md`

- **`plane_rotation` keeps callable label hooks (`latex_repr`); `versor_rotation` had
  its dropped.** Not a contradiction: mvp actually overrides `plane_rotation`'s labels
  to brand per-axis rotations `RX_`/`RY_`/`RZ_` (with a test), so they're live API;
  `versor_rotation`'s were dead parameters no caller ever set. —
  `2026/07/16/drop-unused-latex-args-from-rotor-rotation.md`

- **`InvertibleFunction` carries a `Linearity` tag (LINEAR\<AFFINE\<NONLINEAR);
  `to_matrix` uses it as a guard.** Int-backed enum so `compose = max(...)` *is* the
  lattice join; the tag is the tightest class that fits. LINEAR/AFFINE are exact under
  composition; NONLINEAR is a *conservative over-approximation* (a structural tagger
  can't see `f∘f⁻¹` collapse to identity). `to_matrix` **always emits homogeneous
  `(n+1)×(n+1)`** even for linear maps (graphics stores 4×4 throughout), via one unified
  `column i = f(e_i) − f(0)`; NONLINEAR (perspective) **raises** because the affine
  probe can't recover the projective last row. **Two backends:**
  `backend=MatrixBackend.NUMPY` (default) returns an `np.float32` 4×4 for GL;
  `backend=MatrixBackend.SYMPY` returns an exact `sympy.Matrix` (stays symbolic for a
  symbolic `fn`). The **translation lands in the last column** (column-vector /
  premultiply convention, matching mvp's `matrix_stack` — a cross-repo contract). `Gn`
  has no fixed `DIMENSION`, so `to_matrix(fn, Gn)` **raises unless you pass `n`
  explicitly** (`to_matrix(fn, Gn, n=3)`); the specialized classes read `DIMENSION`. —
  `2026/06/08/classify-functions-linear-affine-nonlinear.md`,
  `2026/06/08/invertiblefunction-to-matrix.md`,
  `2026/06/12/to-matrix-build-by-columns.md`

- **`component(x)` was retired in favour of `coefficient(blade)`.** `component`
  *computed* `⟨A x̃⟩₀` (a product + grade projection) to recover a number the object
  already stores — and was sign-wrong for grade ≥2, a bug that hid because it was
  untested. `coefficient(blade)` is a thin direct `to_blade_dict()` lookup, correct for
  any grade. Guard: `to_blade_dict()[(1,2)]` is the coefficient itself, whereas
  `scalar_product(e_12)` is its *negative* — `scalar_product` is kept as the genuine
  scalar product `⟨A B⟩`, not a coefficient reader. — `2026/06/12/retire-component.md`

- **Transforms are representation-preserving (`G`) by late-binding the basis from
  `type(vector)`.** The representation-binding was far narrower than it looked — only ~3
  basis-bound factories baked in module-level `Gn` constants; most transforms already
  preserved type. Chose late-binding (Option A) over per-class generator copies (heavy
  duplication) and ABC classmethods (would pull the book-shared `InvertibleFunction`
  into `base.py`). Scales to any future algebra for free via the interchange protocol. —
  `2026/06/05/investigate-how-to-extract-translate-etc.md`

- **The 2D-only planar transforms were *removed*, not guarded.** Applying planar
  `rotate(θ)` to a `G`/`Gn` vector with an e₃ component silently makes a mixed-grade
  result — and types can't catch it (`Gn` is one type spanning all dimensions). The
  resolution: these were modelviewprojection artifacts with no GA-pedagogy weight, and
  GA rotation is already covered by the rotor — so removing them moots the whole hazard.
  — `2026/06/06/clarify-2d-only-transforms.md`

- **Build multivectors from basis vectors (`3*Vector.e_1 + 4*Vector.e_2`), not
  blade-dict literals or positional constructors — in teaching-facing code.** Reads like
  the mathematics and scales uniformly to bivectors/versors. The positional constructor
  is **not** deprecated (natural output of `from_blade_dict`); this is a style
  preference for demos/notebooks. Key exceptions left alone: product tests (rebuilding
  via the operation under test = circular ground truth), dense benchmark dicts (read
  worse as basis combos), and the chapter that *teaches* the constructor itself. —
  `2026/06/06/basis-vector-construction.md`,
  `2026/07/18/prefer-basis-vector-construction.md`

- **`Vector.e_1` was accidentally `0`; the fix frees `e_n` for class constants by
  renaming fields to `coeff_e_1`.** The `0` was a dataclass field-default leak with no
  use. One name (`e_1`) needed two meanings — class access → basis vector, instance
  access → coefficient — which descriptors/metaclasses could do, but renaming the field
  to `coeff_*` lets a plain class constant serve *both* with no magic. Blast radius
  contained because all cross-representation interaction goes through the tuple-keyed
  blade-dict interchange, not field names. —
  `2026/06/07/graded-class-e_n-zero-vs-basis-vector.md`

- **`m` and `b` are a protected exception to "descriptive over terse."**
  `translate(b=...)`/`uniform_scale(m=...)` are named for `f(x)=m·x+b` (`b` shift, `m`
  stretch) so a student meets the transforms through an equation they know. Recorded in
  *both* CLAUDE.mds precisely so a future naming pass doesn't "fix" them to
  `offset`/`factor`. Keyword form is used at teaching-facing call sites only; library
  internals stay positional. — `2026/07/21/mx-plus-b-named-parameters.md`

- **`exp()` dispatches by grade structure, not by the sign of A² — that's the payoff of
  hardcoded-Euclidean.** galgebra's `exp(hint='-'/'+')` exists because arbitrary
  signatures leave a symbolic A²'s sign undecidable; in Euclidean 𝒢ₙ a grade-r blade has
  `A² = (−1)^(r(r−1)/2)|A|²`, so the sign of A² is decided structurally by grade and no
  hint parameter exists. **Slim-down (2026-08-15): `exp` is now defined ONLY for the
  scalar and negative-square (`A² < 0`) cases → `cos(|A|) + sin(|A|) * Â` (the rotor
  case).** The positive-square (`A² > 0`, **vector**) branch — which returned the
  galgebra-style hyperbolic `cosh|A| + sinh|A| * Â` — was **removed**: that is the
  Minkowski *boost* form, meaningless in this Euclidean library, so a vector's `exp` now
  raises `ValueError` rather than silently applying a spacetime formula
  (`2026/08/15/redo-exp-book-referenced.md`, subtask 3; primary citation Dorst, Fontijne
  & Mann §7.4). Two details everything hinges on: the result is built with *dispatching
  arithmetic* (`Â·sin(|A|) + cos(|A|)`), never `from_blade_dict`, because a graded
  operand's own type can't hold the scalar part (a `Bivector` cannot represent its own
  exponential — the dispatching `+` widens it to `Versor`, which is also what makes the
  generated narrowing override `Bivector_n.exp() -> Versor_n` sound); and the
  `(A²).is_scalar()` guard is required even for *homogeneous* input, because a
  non-simple bivector of 𝒢ₙ (n ≥ 4, e.g. `e12 + e34`) is grade-2 yet has a non-scalar
  square. Merging `exp` also fixed a latent contract bug it exposed: the generated full
  classes' `__add__`/`__sub__` crashed on a bare number/`sympy.Expr`, violating
  `MultiVectorBase.__add__`'s documented contract. — `2026/07/29/exp-for-rotors.md`

- **`plane_rotation` builds its rotor by hand-written trig ON PURPOSE — do not "unify"
  it onto `exp()`.** The swap was implemented and measured (2026-07-29): `exp` must
  compute `|A| = sqrt((θ/2)²)` blindly, which (a) differs from `θ/2` by 1 ulp for ~11%
  of float angles (1,096/10,000 sweep), and (b) renders a merely-`real` symbolic θ as
  `cos(Abs(theta)/2)` instead of `cos(theta/2)`. `plane_rotation` knows two things `exp`
  cannot: its bivector is *unit*, and the half-angle's sign cancels by trig parity — so
  the hand-built closed form is the better implementation, not a violation of the "never
  hand-build a versor" rule (which targets user code). Equivalence is permanently
  guarded by
  `tests/test_exp.py::test_exp_agrees_with_plane_rotation_{numeric,symbolic}`. —
  `2026/07/29/plane-rotation-via-exp.md` (dropped; investigation record)

- **The plane helpers are layered `bivector_from_vectors` → `i`, and `i` returns a
  BIVECTOR, not a rotor (2026-08-14).** `bivector_from_vectors(a, b)` is the raw wedge
  `a ∧ b` (the un-normalized area bivector); `i(a, b)` =
  `bivector_from_vectors(a, b).normalize()`, the plane's *unit* bivector with `i² = −1`.
  Keeping them as two primitives means the raw wedge is reusable and `i` is a one-line
  compose. **`i` is a classmethod on the *full* types (`Gn`/`G`/`Vector`) but `.i()` (no
  args) is an instance method on the *graded* types (`Bivector.i()` = `normalize`,
  `Versor.i()` = `plane_of_rotation`)** — the split avoids a classmethod/instance-method
  name clash, and is sound because the generated types are `@final` siblings (no
  inheritance to conflict); `i(a, b)` must **not** live on the base for the same reason.
  The unit bivector is the natural input to a half-angle rotor
  `R = cos(θ/2) − sin(θ/2) * i` (the shipped `plane_rotation` already builds exactly
  this). Subtask 1 of `2026/08/15/redo-exp-book-referenced.md`; full math (two `i²=−1`
  derivations) + book citations in `tasks/reference/unit-bivector-and-rotors.md`.

- **`bivector_rotation(i)` is the `i`-first sibling of `plane_rotation`, sharing a
  private rotor factory rather than delegating (2026-08-15).** Takes the plane's
  bivector directly (from `Vector.i(a,b)` / a value's `.i()`), **normalizes it
  internally** (grade-2 check + `.normalize()`, so float drift never leaks into the
  angle), and returns *angle → half-angle sandwich* built the **direct** way
  (`cos(θ/2) − sin(θ/2) * i`, never via `exp` — same reason `plane_rotation` avoids exp,
  above: exp's `|A|=sqrt((θ/2)²)` renders `cos(√(θ²)/2)` for a symbolic θ). Two
  decisions worth keeping: **(a)** it returns `InvertibleFunction[MultiVectorBase]`
  (operand-agnostic), NOT generic over `i`'s type — you rotate *vectors* with a
  *bivector* plane, so nothing in `i` alone gives the operand type, and generic-over-`i`
  would wrongly force rotating bivectors; **(b)** `plane_rotation` keeps its precise
  `InvertibleFunction[V]` by **not** delegating to `bivector_rotation` (that would widen
  `V` → a breaking change for mvp) — instead both call a shared private
  `_unit_bivector_rotor_factory(i)` holding the half-angle construction +
  numeric-preservation. Runtime preserves the concrete operand type via the
  grade-preserving sandwich regardless. — subtask 2 of
  `2026/08/15/redo-exp-book-referenced.md`.

- **The grade-r blade-square sign `(-1)^(r(r-1)/2)` is named
  `pseudoscalar_squared_sign(r)` / `pseudoscalar_squared_is_positive(r)` (base.py),
  built "make it correct, then make it fast".** It's the reversion sign = the sign of
  `unit_pseudoscalar_squared(r)`; it reaches `reverse()`, `exp()`, and the generator's
  two `reverse` emitters through the helper, and the generator bakes it as a
  **compile-time constant** into each generated `reverse()`, so only `Gn.reverse()` and
  `exp()` compute it live. **Phase 1** (`2026/08/15/name-blade-square-sign.md`,
  archived) implemented it the SLOW obviously-correct way —
  `int(Gn.unit_pseudoscalar_squared(r).scalar_part())`, *actually squaring* the
  pseudoscalar in `Gn` via a **deferred `from gacalc.gn import Gn`** (only a full
  algebra can build the grade-1 vectors; a graded type silently returns 0). **Phase 2
  (2026-08-16) swapped in the proven closed form `(-1) ** ((r * (r - 1)) // 2)` and
  removed the `Gn` import** (dropping the base→gn coupling), keeping the old squaring
  line as an in-code comment so it reads as a proof. The equivalence is proven by hand
  in **`tasks/reference/pseudoscalar-square-sign.md`** (grades 1–5 move-by-move, then
  the induction and the reversal one-liner) and gated permanently by
  `tests/test_pseudoscalar_square_sign.py`. — William Emerison Six <billsix@gmail.com>,
  2026-08-15/16.

- **`match` is the house favourite, but genuine candidates are few — don't convert every
  conditional.** The code already uses `match` at every structural-dispatch site;
  remaining `if/elif` chains are predicate guards where `match` is churn, not clarity.
  Adopting `requires-python = ">=3.13"` (the floor `typing.TypeIs` forced then; it is
  `>=3.15` today) surfaced a latent bug: a string forward-ref `|`'d with a real type in
  project/reject/reflect that only worked by luck under old semantics. —
  `2026/06/05/use-match-and-modern-python.md`

- **The Python coding standard splits enforced-by-ruff from judgment-calls, and prose is
  spent only on the latter.** Don't re-prose PEP 8 layout / Pyflakes / import sorting /
  naming casing (ruff `N`, enabled with zero suppressions — generated code was already
  clean). Resolved tensions worth knowing: "inline a value used once *unless* the name
  documents an opaque expression"; the Scheme-style inner-fn shape is *preferred, not
  enforced* — don't churn existing early-return code. Hardened `TypeSpec` from an
  untyped `namedtuple` to `typing.NamedTuple` (the untyped version made `spec.blades`
  `Any`, so blade annotations were trusted, not ty-verified). —
  `2026/07/18/python-programming-standard.md`

- **Frames (`gacalc/frame.py`) are representation-agnostic free functions over
  `MultiVectorBase`, NOT generated per-algebra.** A frame is a *sequence* of vectors
  (`a_1 ∧ … ∧ a_k ≠ 0`, Hestenes & Sobczyk p. 27), so
  `is_frame`/`are_linearly_independent`/`make_orthogonal_frame*` take a `Sequence` and
  return a `list` — a control-flow algorithm composing existing primitives
  (`outer_product_of_vectors`, `reject`, `reverse`, `magnitude_squared`), not the
  closed-form per-type arithmetic the generator specializes; one impl serves
  `Gn`/`g2`/`g3`, so generating per-algebra copies would be pure duplication. (Folds
  that start from the scalar 1, such as `prefix_blades`, seed with
  `type(vectors[0]).one()`: every class's `one()` is the scalar 1, and a graded type
  with no scalar slot (`Vector`, `Bivector`, `Trivector`, `Odd`) returns its algebra's
  `Scalar` (`tasks/archive/2026/11/10/class-one-replaces-scalar-one.md`; the earlier
  zero-seed bug is `tasks/archive/2026/11/07/frame-prefix-blades-graded-zero-seed.md`).
  The `Frame` dataclass, added 2026-11-04, follows the same hand-written,
  representation-agnostic rule.) (Frame *type-precision* — `list[Vector3]` in/out — is a
  `TypeVar` follow-up under `precise-typing-remaining-methods`, still not codegen.) —
  `tasks/archive/2026/11/18/define-frame.md`

- **Three orthogonalizations are kept side by side ON PURPOSE, for teaching — the
  opposite of the blade-square-sign decision.** `make_orthogonal_frame` (rejection /
  Gram–Schmidt, the geometric idea), `make_orthogonal_frame_hestenes`
  (`c_k = reverse(A_{k-1}) A_k`, the closed-form blade product, H&S p. 27 eqs 3.1–3.2 —
  a positive-scalar multiple `|A_{k-1}|² * w_k` of the rejection frame), and
  `make_orthogonal_frame_hestenes_inverse` (the same closed form with `inverse` for
  `reverse`; since `inverse(A) = reverse(A)/|A|²` for a blade, the `|A_{k-1}|²` cancels
  and it equals the rejection frame *exactly*). Their docstrings cross-reference, and
  `tests/test_frame.py` asserts the **reverse** variant is *parallel* to the rejection
  frame (`c_k ∥ w_k`, via `is_parallel_to` — scale-independent) and the **inverse**
  variant equals it *exactly* (`c_k == w_k`), symbolically and numerically in 2D/3D.
  Contrast `2026/08/16/prove-blade-square-sign-equals-pseudoscalar-squared.md`, where
  one form was strictly optimal so the other was demoted to a comment+test; here *none
  is better*, so all stay live. Cross-construction symbolic equality (the inverse
  variant's `c_k == w_k`) can be checked with `==`: `Gn.__eq__` simplifies each
  coefficient's difference, as the generated classes do (since 2026-12-26; tests written
  before that check `(c_k − w_k) == zero`, which is equivalent). —
  `tasks/archive/2026/11/18/define-frame.md`,
  `tasks/archive/2026/10/29/hestenes-orthogonalize-via-inverse.md`

- **Named measures (`gacalc/measure.py`): free functions, with a few thin pass-through
  *methods* on the base for discoverability.** `area`/`volume`/`content` (+
  `content_by_rejection`, and the `signed_*` variants) are free functions over
  `MultiVectorBase`, like the frame functions (from Williamson & Trotter, *Multivariable
  Mathematics*, 2nd ed. 1979: "content" p. 308, recursive-height volume p. 146 — see
  `tasks/reference/content-area-volume.md`). `content` = `|wedge|` and
  `content_by_rejection` = `∏|rejected heights|` are kept as a **teaching pair** with an
  equivalence test (like the orthogonalization siblings). **Unsigned** magnitude for any
  k ≤ n; the **signed determinant** (`signed_*`) only for the full-space `k = n` case
  (for `k < n` the orientation is a blade, not a scalar ±; `Gn` has no `DIMENSION`). For
  discoverability the **fixed-arity** ones —
  `area`/`volume`/`signed_area`/`signed_volume` — also exist as **inherited methods on
  `MultiVectorBase`** (`v.area(w)`), delegating to the free functions via a **deferred
  import**; **NOT generated per-algebra** (one inherited method serves `g2`/`g3`/`Gn` —
  the generator specializes closed-form arithmetic, not sugar).
  `content`/`content_by_rejection`/frame functions stay free-function-only (they take a
  sequence). — `tasks/archive/2026/08/24/area-volume-content.md`

- **The cross product (`gacalc/vectorcalc.py`, 2026-08-31): a free function + method
  sugar + one generated closed form — and deliberately NO `dot`/triple-product
  aliases.** `cross(a, b) = (a ∧ b) I₃⁻¹` — the dual of the wedge; since `dual` is
  `A·I⁻¹` and `I₃⁻¹ = −I₃`, the existing `dual` yields the standard right-handed sign
  (`e₁ × e₂ = e₃`, pinned by `tests/test_vectorcalc.py` incl. numpy parity and a
  `Gn`-oracle symbolic identity). **𝒢₃ only** (only there is a bivector's dual a
  vector): fixed types need `DIMENSION == 3` (the generated `dual` is dimension-locked),
  `Gn` operands need basis indices ≤ 3; else `ValueError`. Shape mirrors `measure.py`:
  free function over `MultiVectorBase` + an inherited `MultiVectorBase.cross(other)`
  pass-through (deferred import) — **not** generated per-algebra, EXCEPT one narrowing
  override: 𝒢₃'s generated `Vector.cross` (see
  `tasks/reference/generated-product-typing.md`). The dot of two vectors is
  `a.dot(b).scalar_part()` and the scalar triple product IS `measure.signed_volume`
  (`a · (b × c) = det` — identity gated by test), so no synonyms were added;
  grad/div/curl parked (need multivector fields). A "vector-calculus subclass" was the
  original idea and is **impossible** — the generated types are `@typing.final`. —
  `tasks/archive/2026/08/31/custom-symbols-and-vector-calc.md`,
  `tasks/archive/2026/08/31/generated-vector-cross.md`

- **Vocabulary: *versor* = even, any magnitude; *rotor* = unit versor — and both APIs
  exist (2026-10-05).** `versor_from_vectors` / `versor_rotation` keep the un-normalized
  versor and rotate by the inverse sandwich `R * v * R⁻¹` (scale-invariant, no
  normalization); `rotor_from_vectors` is that versor normalized — a true rotor for the
  textbook reverse sandwich `R * v * R.reverse()` — typed `Versor` on `g2`/`g3`; the
  half-angle `plane_rotation`/`bivector_rotation` rotor and `B.exp()` are rotors too.
  The two sandwiches agree exactly (`(R/|R|) * v * (R/|R|)~ = R * v * R⁻¹`,
  machine-checked in `proofs/GacalcProofs/Rotor.lean`; sympy-checked with the Lagrange
  closed form `|R|² = 2 * |a| * |b| * (|a| * |b| + a·b)`). The book's 2D one-sided
  `cos(θ) + sin(θ) * e₁₂` is the "full-angle rotor" (`Rotation2D.fullAngleRotor`), kept
  for teaching. — `tasks/reference/unit-bivector-and-rotors.md` §6–§8,
  `tasks/archive/2026/10/05/`

- **Symbolic equality has one public home, `symbolically_equal(other, *, subs=None)`
  (2026-10-05):** blade-dict-wise, delegating per blade to `_coef_eq` (the `==` rule),
  representation-agnostic, plain conservative `bool`; `subs` feeds sympy a relation it
  cannot find (`{s**2: 1 - c**2}`). The tests' hand-rolled copies are gone. **Versor
  factors are methods** (`magnitude`/`plane_of_rotation`/`angle`/`conjugate` read `r`,
  `I`, `θ`, `R̄` from `R = r * (cos(θ) + I * sin(θ))`, any scale), restricted to scalar
  \+ bivector values so the Clifford-conjugate/reverse ambiguity never arises. —
  `tasks/archive/2026/10/05/consolidate-symbolic-equality-predicate.md`,
  `rotor-extract-r-i-theta-a-b.md`

## Coefficient views, display & simplify

- **Display (`_repr_latex_`) simplifies; `__repr__` stays raw.** Lazy classes should
  *show* lowest-terms coefficients without mutating stored fields, so `_repr_latex_`
  renders `self.simplified().to_blade_dict()`. `__repr__` is left as the raw dataclass
  repr on purpose — "the honest stored state for debugging." Cheap because display is
  not hot. — `2026/06/12/display-simplify.md`

- **`.simplified()`/`.expanded()` are real `MultiVectorBase` methods (map a sympy op
  over `to_blade_dict()`), chosen over notebook-local helpers.** Small, broadly useful,
  discoverable, and shared across display-simplify / bivector-dual / show-mult. —
  `2026/06/12/graded-bivector-dual-simplify.md`

- **To force a display *form* that survives `Gn`, transform the blade dict directly —
  never rebuild the multivector.** `nbplotutils._expand_numerators_dict` expands
  numerators but keeps denominators factored, working *without* `from_blade_dict`. An
  ABC `expanded_numerators()` was built first and *removed as dead*: rebuilding via
  `from_blade_dict` re-runs `Gn.__post_init__`'s eager `sympy.simplify`, which
  re-factors the just-distributed numerator back. This is why these helpers' tests
  target `[G,G,G]`, not `Gn`. —
  `2026/06/15/show-mult-expand-numerators-not-denominators.md`

- **One unified blade sort key `(len(b), b)` across `__iter__`, `_repr_latex_`,
  `_blade_terms`.** Two keys (`(len(b), str(b))` vs `(len(b), b)`) *happen to agree only
  for single-digit indices* (n\<10) and diverge at n≥10; `_blade_terms` had no sort at
  all. Also declined adding public `blade_terms()`/`coefficients()` iteration API — the
  need was met by extracting `base.blade_dict_latex(d)`. —
  `2026/06/12/show-mult-improvements.md`

- **Basis names (2026-12-26).** `set_basis_names("time", "distance")` fills the same map
  with a product of names for every blade, and `basis_label` / `with_basis_names` give
  those names to figure and grapher axis labels. One setting for the session, by the
  maintainer's choice: a value stores no names. — `tasks/named-basis-vectors.md`

- **Custom blade display symbols are a module-global map over a pure parameter — global
  BECAUSE `_repr_latex_()` takes no arguments (2026-08-31).**
  `set_blade_symbols({(1,): r"\mathbf{i}", …})` (notebook setup cell) makes every later
  LaTeX display render mapped blades under custom names (the calc-3 i/j/k case; input
  side needs only plain aliases `i, j, k = e_1, e_2, e_3`). Jupyter invokes
  `_repr_latex_()` with **no arguments**, so per-call passing cannot affect plain cell
  output — the session map is the only mechanism that can; it is ONE module global (not
  per-class state), kernel-scoped, applying to every algebra at once. Underneath,
  `blade_latex(blade, symbols)` / `blade_dict_latex(d, symbols)` stay pure (tests use
  the parameter and bypass the global). **Rename-only, canonical keys validated** (a
  display map can't express a signed rename like quaternion `j = e₃₁ = −e₁₃` — that
  reading was dropped: i/j/k label the basis *vectors*), display/LaTeX only — `__repr__`
  and the blade-dict interchange never change. Deduping the two renderers moved
  `nbplotutils._blade_latex` into `base.blade_latex` (subscripts now braced; plot labels
  lost their `\,` join — both cosmetic). —
  `tasks/archive/2026/08/31/custom-symbols-and-vector-calc.md`

## Correctness fixes worth remembering

- **`from_blade_dict` raises `ValueError` on a non-canonical blade key — raise, not
  silently canonicalize (2026-07-29).** Keys must be strictly-increasing index tuples
  (`(1,2)`, never `(2,1)`/`(1,1)`); the shared `_require_canonical_blades` (in
  `base.py`, called by every representation's `from_blade_dict`) enforces it. It's an
  interchange/constructor *primitive*, not user sugar, so a malformed key is a caller
  bug worth a loud error — replacing two *different* silent wrong answers (`Gn` stored
  the bad key raw → corrupt; the graded/full classes dropped it). Full contract (this +
  zero-omission + the eager/lazy hidden-zero split + the graded silent-drop "exp()
  trap") lives in `tasks/reference/blade-dict-interchange.md`. —
  `2026/07/29/validate-blade-dict-keys.md`,
  `2026/07/29/blade-dict-tests-and-comments.md`

- **`__rmul__` fall-through returns `NotImplemented`, not
  `-self._geometric_product(lhs)`.** The negation was wrong — the geometric product
  isn't anticommutative in general — and was dead code (scalars handled earlier, MV\*MV
  via `__mul__`); returning `NotImplemented` gives a clean `TypeError`. Same doc:
  `reject`/`reflect` must use `outer_product_of_vectors(*sequence)`, not the 2-arg
  instance `outer_product` (which "works by luck for exactly two elements"). Grade-3+
  rejection/reflection still hits a TODO `raise`. — `2026/06/05/correctness-bugs.md`

- **`|ab| = |a| * |b|` is kept as `|a| * |b|`, not `abs(a*b)` — the cleaner form is
  actively harmful.** `abs(a*b) = √(|a|² * |b|²)` is a nested radical sympy **cannot
  simplify through the sandwich**, regressing the symbolic `R * v * R⁻¹ == rotate`
  identity (residual ~1e-138). Two simple sqrts stay tractable. A formal arbitrary-`n`
  proof was deliberately not pursued (2D/3D demos + "two vectors span one 2-plane"
  judged sufficient). — `2026/06/27/geometric-product-magnitude-proof.md`

## Doc-region markers

- **Marker names are descriptive and prefix-free — SHA1 was proposed then dropped.**
  Sphinx `literalinclude` matches the first line *containing* the anchor, so one name
  being a *prefix* of another silently selects the wrong region (demonstrated:
  `…-magnitude` rendered `…-magnitude-signature`, no warning). SHA1-of-*identity* (not
  content — a content hash rebreaks the book on every edit) was the first fix; the final
  decision is a uniform "one region per class + per method" pass whose trailing
  `class`/`method`/`setter` keyword makes names prefix-free by construction.
  `make check-regions` also checks for *exact* duplicates (invisible to a set-based
  prefix check — nearly missed an `x` getter/setter dup). Markers emit as sentinel
  string-literals rewritten to comments, since a comment can't live in an AST. —
  `2026/07/21/emit-doc-region-markers.md` (proposal),
  `2026/07/21/annotate-generated-doc-regions.md` (final)

## Packaging & dev workflow

- **Push a release tag on its own**: `git push github v<version>`. GitHub starts no
  workflow for a push that carries more than three tags, so a tag pushed with others can
  skip `lean.yml`. Record: `tasks/archive/2026/12/22/release-0.2.0.md`.

- **The changelog entry is part of a finished unit, and `tools/check_changelog.py`
  guards the release.** 0.0.19 shipped with an empty `[Unreleased]` (2026-09-05; the
  entry was written retroactively the next day), so the cross-project convention now
  says: write the `[Unreleased]` entry when the change is made and stage it with the
  unit; reconcile `[Unreleased]` against `<last tag>..HEAD` at the pre-squash harvest,
  the session-end sweep, and every release; promoting `[Unreleased]` to
  `## [version] — date` is part of the version bump. The guard (exit 1 when
  `pyproject.toml`'s version has no `## [version]` heading) catches an unlogged
  *release*, not an unlogged change — the reconciliation does that. It is wired into
  **both** `entrypoint/format.sh` (the real gate, run in-container by `make format`) and
  a host-side `make check-changelog` target, 2026-09-09. Pre-1.0 bump rule applied:
  additive → PATCH (0.0.20), breaking → MINOR. —
  `tasks/archive/2026/09/09/wire-changelog-guard.md`

- **The vendored Emacs `elpa/` tree is the source of truth; the image build is offline
  w.r.t. it.** Removed the build-time MELPA fetch and `.dockerignore`'d `elpa/`;
  `make update-emacs-packages` rebuilds, wipes+reinstalls, strips arch-specific
  `*.elc`/`*.eln`, and `git add -f`s. Note `.dockerignore` ≠ `.gitignore` — the
  "off-limits but tracked" rule is preserved. —
  `2026/06/07/emacs-package-install-strategy.md`

- **The Dockerfile bakes `dev` extras via a targeted source COPY, not `COPY .`.**
  `COPY .` would also copy whatever else sits in the repo. The vendored Emacs tree is
  kept out by the `.dockerignore`, which excludes only
  `entrypoint/dotfiles/.emacs.d/elpa`, so `COPY entrypoint/dotfiles/` still works. The
  targeted COPY + `--no-build-isolation` also gives better layer caching and makes the
  package importable without the mount. — `2026/06/07/dockerfile-bake-dev-tools.md`

- **The container uses a `--system-site-packages` venv (mirroring mvp), fixing ty import
  resolution.** On Fedora, `uv pip install --system` split deps across `/usr/lib` (dnf)
  and `/usr/local/lib` (uv); ty keys off `sys.prefix=/usr` and never saw the
  `/usr/local` half → 3 spurious `unresolved-import`s. A venv makes ty key off
  `VIRTUAL_ENV`. — `2026/06/14/venv-consistency-with-mvp.md`

- **License is `LGPL-2.1-only`, chosen to match mvp's `pgzero_gl`.** mvp's LGPL-2.1-only
  `pgzero_gl` shim builds on `gacalc.g2.Vector` (it subclassed it when the licence was
  chosen; the generated types are final now), so an LGPL gacalc makes the coupling
  license-clean. Unilaterally valid (single author across all 239 commits).
  Already-published PyPI ≤0.0.5 keep their prior GPL grant; the relicense applies from
  the next release — bump version first. — `2026/07/08/relicense-to-lgpl.md`

- **`image-export`/`image-import` gitignore the tar and have no `image` prerequisite.**
  The tars are multi-hundred-MB and must never be committed (mvp's copy omits this
  gitignore — don't inherit the gap). No `image` prereq so it errors clearly if you
  haven't built, rather than silently triggering a long rebuild. `save`/`load` start no
  container, so no `--cgroups=disabled` is needed nested. —
  `2026/06/16/image-export-import-targets.md`

- **`signed_content` works on `Gn` too, via the pseudoscalar dual (2026-08-26).** Was
  fixed-type-only (raised on `Gn` for "no `DIMENSION`"). Reimplemented as
  `wedge.dual(n)`: `dual(a_1∧…∧a_k, n)` is a **scalar iff `k = n`** (the wedge is
  top-grade), so that scalar *is* the signed content and "is it a scalar?" *is* the
  full-space test — subsuming both old guards. `n` = the type's `DIMENSION` for fixed
  types (whose `dual` is locked to it), else the **largest basis index** for `Gn`
  (smallest space containing the vectors). Rule: **exactly `k = n`** —
  right-count-but-degenerate (parallel) → `0`; wrong count (too few OR over-determined)
  → raise (`is_scalar()`, NOT `max_grade()==0`, is the pass check — the latter crashes
  on the zero dual). Also removed the duplicated pseudoscalar-blade construction
  (`tuple(range(1, n+1))` → `unit_pseudoscalar`). —
  `2026/08/26/signed-content-on-gn-via-dual.md`,
  `2026/08/25/pseudoscalar-coefficient-via-unit-pseudoscalar.md`

- **The zero multivector is homogeneous of *every* grade (2026-08-26).** `max_grade()`
  did `max(self.grades())` → **crashed on zero** (`max([])`), cascading into
  `is_r_vector`/`is_vector`/`is_bivector`/`is_trivector` (so `content([Gn.zero()])`, a
  zero-vector frame input, etc. crashed). Fixed to the every-grade convention —
  `max_grade()` → `max(self.grades(), default=0)`, `is_homogeneous_of_grade_r(r)` →
  `True` for zero at any `r` — so `is_vector(0)==is_bivector(0)==is_scalar(0)==True`,
  consistent with the pre-existing `is_scalar(0)==True`. Products with a zero operand
  were already safe (short-circuit before `max_grade`). —
  `2026/08/26/max-grade-on-zero-crashes.md`

- **The package ships the PEP 561 `py.typed` marker (William Emerison Six
  <billsix@gmail.com>, 2026-11-20).** Without it a consumer's mypy skips gacalc
  (`import-untyped`, every value `Any`) and pyright infers types from the source; with
  it both read the generated `@typing.overload` signatures (`3 * e_1` is `g2.Vector`).
  It is package data in `pyproject.toml`, one marker covering every subpackage. Record:
  `tasks/archive/2026/11/20/gacalc-ships-py-typed.md`.

- **ruff skips the generated `g*.py`; ty checks them in full context (harvested from
  CLAUDE.md, 2026-09-13; ty step changed 2026-11-08).** ruff respects `.gitignore`, and
  the generated modules are gitignored, so `ruff check`/`ruff format` in `format.sh`
  cover only hand-written code. That is intended: the *generator itself* runs
  `ruff format` + `ruff check --fix` on each file as it writes it (`ruff_format` in
  `gen_specialized.py`), and the generated code carries *accepted, cosmetic* `E501` long
  lines (auto-generated docstrings such as the `"Spanning the basis blades: …"` line,
  which grows with dimension). The files are deterministic build artifacts (regenerated
  each build, baked into the sdist/wheel, never committed). **ty is different:**
  `format.sh` runs `ty check --no-respect-ignore-files src`, so `make format` (which
  regenerates g1–g3 first) type-checks the generated modules *together with*
  `base.py`/`gn.py`/`functions.py`/`transforms.py`, and `make test-all-dims` runs the
  same command after generating g1–g5. Full context matters: a **single-file**
  `ty check src/gacalc/g3.py` is NOT valid (≈119 isolation false positives; see
  `generated-product-typing.md` › "High-dimension ty findings"). The graded types'
  deliberate return-type overrides carry a generated `incompatible-method-override`
  suppression (named `invalid-method-override` before ty 0.0.107)
  (`generated-product-typing.md` › "Graded overrides of the base's `-> Self`"). —
  harvested from CLAUDE.md "Dev workflow";
  `tasks/archive/2026/11/08/test-all-dims-ty-gate.md`

- **Releasing & PyPI auth — resolution order and the 403 catalogue (harvested from
  CLAUDE.md, 2026-09-13).** `make dist` (build) → `make upload` (PyPI) /
  `make upload-test` (TestPyPI rehearsal) → `make release` (build + upload, then host
  `git tag`). All run in the container; **bump `version` in `pyproject.toml` first** —
  PyPI *and* TestPyPI permanently reject a re-used version, and `release` refuses if a
  `v<version>` tag already exists. Credentials (token auth; username is always
  `__token__`) resolve in order: a **`~/.pypirc`** mounted read-only when present
  (`[pypi]`/`[testpypi]` sections), then **`export TWINE_PASSWORD=pypi-…`** on the host
  (passed via `-e TWINE_PASSWORD`), then the interactive `-it` prompt (`twine` is baked
  into the image via the dev extras; nothing credential-bearing is stored). **A 403 is
  account-side, not a Makefile bug** — most often an **unverified account email**
  (verify it before any upload), a token for the wrong index (`pypi.org` and
  `test.pypi.org` are separate accounts/tokens), or a **project-scoped token for a
  project that doesn't exist yet** (a new project needs an **account-scoped** token; the
  first successful upload *creates* the project — you don't make it on the website). Add
  `VERBOSE=1` (e.g. `make upload-test VERBOSE=1`) for twine's exact reason. — harvested
  from CLAUDE.md "Dev workflow"

- **Verifying a notebook/plot change is behaviour-preserving: call `savefig` INSIDE the
  `with create_graphs(...) as ax:` block (harvested from CLAUDE.md, 2026-09-13).**
  `create_graphs` (`nbplotutils.py`) is a context manager that `display(fig)`s and then
  `plt.close()`s on exit, so saving *after* the block captures a **blank** canvas — and
  blank-vs-blank compares equal, making a "pixel-identical" claim vacuous. Sanity-check
  the baseline is non-blank first, and reconstruct the "before" via
  `git stash`/`git show`, never a hand-edited copy (the cross-project "derive the before
  mechanically" rule). — `2026/07/19/dedup-draw-ndc-plot-helper.md`
