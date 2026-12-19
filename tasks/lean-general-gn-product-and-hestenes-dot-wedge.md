# Lean — 𝒢ₙ for every dimension, and the angle formulas for dot and wedge

**Done:** 2026-12-19 (William Emerison Six <billsix@gmail.com>). Created 2026-09-28,
deferred, then approved 2026-12-17 after a prototype. Done together with
`tasks/lean-prove-dot-and-wedge-angle-formulas-any-dimension.md`, which asked for the
two angle formulas.

**Owed until the work is committed:** move both task docs to `tasks/archive/` with
`git mv`, and `git rm tasks/adhoc/lean-general-gn/GnPrototype.lean` in that same commit
(the prototype is a one-shot; the library files replaced it).

## What was asked (2026-12-17, the maintainer's words)

> is it feasible to make a lean data structure to represent an arbitrary dimension
> algebra like in hestenes? can we prove the dot product is equal to the magnitude of
> the two vectors times the cos of the angle between them, and the analogous properties
> for wedge, for arbitrary number of dimensions? if so, I'd like to be able to do that,
> perhaps make a prototype after researching and updating the task, for me to review

## What was built

One Lean type, `Gn n`, for the geometric algebra of every dimension, beside the
hand-written `G2` and `G3`, with the angle between two vectors defined by a right
triangle and both formulas proved from that definition. The design, the reasons, the
limits and the prior work are in `tasks/reference/lean-ga-proof-architecture.md`, "The
general algebra `Gn n` (every dimension)"; each file's theorems are in that document's
Inventory.

| File | Holds |
| -- | -- |
| `proofs/GacalcProofs/Gn.lean` | the algebra: product, ring, `I_sq`, reverse, grade parts, dot and wedge of vectors |
| `proofs/GacalcProofs/GnAngle.lean` | `IsAngleBetween`, `dot_eq_magnitude_mul_cos`, `magnitude_wedge_eq_magnitude_mul_sin`, `existsUnique_angle` |
| `proofs/GacalcProofs/GnWedgeList.lean` | the wedge of `k` vectors, base times height, and that the height exists |
| `proofs/GacalcProofs/GnG2G3.lean` | at `n = 2, 3` it is `G2`/`G3`; `Trig.lean`'s cosine and sine are the triangle angle's |
| `proofs/GacalcProofs/GnMathlibBridge.lean` | the angle is Mathlib's; `Gn n` is Mathlib's `CliffordAlgebra` |
| `tests/test_angle_any_dimension.py` | the triangle and both formulas with gacalc's `Gn`, symbolic, at `n = 4, 5` |
| `notebooks/angle-in-any-dimension.py` | the same, shown step by step |
| `book/docs/angle-in-any-dimension.rst` | the page: the definition and both proofs |

## Decisions (2026-12-17, William Emerison Six <billsix@gmail.com>)

1. The angle is defined by the right triangle, the book's own picture.
2. 𝒢ₙ goes into the library beside `G2` and `G3`, which stay as they are.
3. The 𝒢ₙ files use `+`, `*` and `•`, where the rest of the proofs write `add`, `mul`
   and `smul`.

## What happened, in order (2026-12-19)

1. The prototype's 1,061 lines were split into the five modules. The primed
   `mul_assoc'`, `one_mul'` and `mul_one'` became `Gn.mul_assoc`, `Gn.one_mul` and
   `Gn.mul_one`. `normSq_mul_vec` was restated for any multivector times a vector, which
   the wedge of a list needed anyway.
2. The bridges to `G2` and `G3`, which covered the product only, gained the sum, the
   reverse, the squared length, and the dot and wedge of vectors; then
   `cos_between_toG2`, `sin_between_toG2` and the two for `G3`. The inverse maps `ofG2`
   and `ofG3` were added so that a statement about `G2` vectors can be carried up.
3. The split `b = p + r` that `magnitude_wedgeList_cons` takes as a hypothesis was
   proved to exist for any list of vectors (`exists_span_add_perp`), by induction on the
   list, taking away the part along each new vector. A zero vector in the list needs no
   special case, since Lean's `x / 0 = 0` makes its step do nothing.
4. The test: the two cases at `n = 5` that square a rejection take 45 s and 108 s, and
   the triangle at `n = 4` takes 25 s, so those are marked `slow`.
5. The page went at the end of Part II, after `frames-qr`, whose construction the last
   section points at. Its position was the agent's choice.

## Gates (2026-12-19)

Each ran in the project container through `make shell-exec`, on the final tree.

- `proofs/check.sh`: exit 0. The build with `--wfail`, no `sorry` or `admit`, and the
  axioms gate (1396 declarations on only `propext`, `Classical.choice`, `Quot.sound`).
- `entrypoint/format.sh` after `tools/gen_specialized.py`: exit 0. An earlier run had
  `ty` reject the projection results typed as `Gn`; the methods return
  `MultiVectorBase`.
- `pytest tests/test_angle_any_dimension.py`: exit 0 (its 5D cases are marked `slow`).
- `pytest -m "not slow"`, the command of `make test`: 1494 passed, 3 skipped, 15
  deselected.
- `entrypoint/docs.sh`: exit 0, with 0 equations more than 10pt too wide. The first
  build failed that check on three outputs of the notebook, which were sympy numbers
  970, 634 and 546pt wide. They are scalar multivectors now (a vector times itself is
  its squared length), which gacalc prints in rows.
- `basedpyright notebooks`, the command of `make check-notebooks`: 0 errors.

Not run: `make test-full` (the 27-minute suite) and `make ci-local`.

## Not done

- The general `outer` is bridged to `G3.wedge` for vectors only, and has no
  associativity theorem.
- From the 2026-10-04 `gn.py` coverage scope: `dual(n)` for general `n`, `bases(n)` and
  a bridge to `G1` have no theorem.
- From the angle task's list: "`θ = 0` or `π` exactly when the vectors are parallel" and
  "`θ = π/2` exactly when `a · b = 0`" are not stated as theorems, and the triangle
  angle is not tied to the turning angle `|β − α|` of `Rotation2D.lean`'s `uvec`.
