# Python: inline argument checks that should be validation guards

**Status:** withdrawn 2026-12-31 — not needed; nothing was done

**Withdrawn:** the maintainer asked for this task remembering a decorator named for
validation guards and wanting inline checks moved to it. That decorator already exists
(`validation_guard` in `src/gacalc/base.py`, on thirteen `require_*` functions) and the
convention is already in `CLAUDE.md` ("Check 'must be a vector' with the shared guard").
Once that was pointed out he withdrew the task as unnecessary (William Emerison Six
<billsix@gmail.com>, 2026-12-31). No code or reference document changed. The survey
below (90 `raise TypeError|ValueError` sites, 13 marked guards) is kept as it was
written, in case the question comes up again; its plan and its open question are void.

**Priority:** 4

**Difficulty:** 4

**Created:** 2026-12-31

## BLUF

gacalc has a mechanism for checking arguments: a `require_*` function marked
`@validation_guard`, which raises `ValueError` naming the function that called it and
the call site. Many functions do not use it: they check inline
(`if …: raise ValueError(…)`), often the same check in several places, with a
hand-written message that names no caller. This task finds every such check, turns the
ones that should be guards into guards, and updates the reference documents so that new
code uses a guard from the start (William Emerison Six <billsix@gmail.com>, 2026-12-31).
Done means the inventory is recorded, the conversions are made and tested, and the rule
is written where an agent reads it before writing a check.

## Context

Read first:

- `src/gacalc/base.py`: `_GUARD_CODES`, `validation_guard`, `describe_caller` (near the
  top), and the guards `require_vector`, `require_vectors`,
  `require_rotation_endpoints`, `require_not_opposite` on `MultiVectorBase`.
- `src/gacalc/frame.py`: `require_frame`, `require_spanning_frame`.
  `src/gacalc/transforms.py`: `require_on_line`, `require_linear_or_affine`,
  `require_dimension`, `require_distinct_params`, `require_params_cover`.
- `tests/test_validation_guard.py`: what the mechanism promises.
- `CLAUDE.md`, the convention 'Check "must be a vector" with the shared guard'. It is
  the only statement of the rule today, and it names two cases (a vector, a frame). The
  rule is mentioned once each in `tasks/reference/design-decisions.md` and
  `tasks/reference/python-coding-standard-gacalc.md`.
- The Python standard: github.com/billsix/runClaudeInContainer
  `tasks/reference/python-coding-standard.md`.

How the mechanism works: `validation_guard(guard)` records the guard's code object and
returns the function unchanged. `describe_caller()`, called by a guard when it is about
to raise, walks up the stack past every frame that is a guard and describes the first
that is not, as `"make_orthogonal_frame (frame.py:226)"`. So a guard takes no context
string, a guard may call a guard, and a check that passes costs nothing extra.

The maintainer's request speaks of "validation guards as decorators". Read here as the
existing mechanism: guard **functions**, marked with the `@validation_guard` decorator
and called in the body of the function they protect. The other reading is a decorator
placed on the protected function itself, such as `@requires_vectors("a", "b")`. See the
open question; the inventory below is needed either way.

## What is there today (read 2026-12-31, at commit `0cd059c2`)

`git grep -n -E 'raise (TypeError|ValueError)' -- src tools/gen_specialized.py` finds 90
sites: `base.py` 21, `transforms.py` 19, `tools/gen_specialized.py` 10 (they are written
into the generated `g*.py`), `frame.py` 6, `gl/matrix_stack.py` 6, `nbdisplay.py` 6,
`cayley/cayleygraph.py` 4, `epixscene/frame_scene.py` 3, two each in `gn.py`,
`measure.py`, `naturalbasis.py`, `vectorcalc.py`, `epixscene/scene3d.py`, and one each
in `functions.py`, `cayley/cayleyscene.py`, `epixscene/line_scene.py` and two figure
modules. Thirteen functions are marked `@validation_guard`.

Line numbers below are from that commit and will move; find each site again by its
message text.

**A. A guard in all but name, with a context string.**
`transforms._require_plane(plane, caller)` (`transforms.py:643`) raises
`f"{caller}: the plane must be a nonzero bivector"`. It is not marked, and its callers
pass their own names as strings, which is what `describe_caller` exists to replace.

**B. One check written out several times.**

- "undefined for the zero vector": four methods of `MultiVectorBase` (`base.py:2571`,
  `2645`, `3017`, `3071`) each test
  `self == type(self).zero() or other == type(other).zero()` and raise with a different
  hand-written prefix ("parallelism", "cosine", "abs_sin").
- A zero vector that spans no line: `transforms.coordinate_along` (`transforms.py:453`),
  `naturalbasis.project_nb` (`naturalbasis.py:221`), and the zero shadow vector in two
  factories (`transforms.py:714`, `793`).
- A zero or non-bivector plane: `transforms.py:1016`–`1019` (two raises in a row),
  `transforms.py:1130`, `gn.py:403`.
- The number of vectors against the dimension: `measure.py:257`; compare what
  `frame.require_spanning_frame` already checks.

**C. Grade checks made inline.** `base.py:3170` (`onto` must be a nonzero r-vector that
is not a scalar), `base.py:4016` (stray grades: only 0 and 2 allowed), `base.py:4369`
(`exp`: an r-vector whose square is a scalar), `measure.py:269`, `base.py:3413` (a
`match` arm for "is a bivector").

**D. Relations between two arguments.** `transforms.py:529` (orthogonal vectors: no
projection line to line), `transforms.py:613` (parallel vectors), `transforms.py:329`
(not the same way), `base.py:4135` (opposite vectors have no halfway vector; compare
`require_not_opposite`).

**E. Checks of a Python type** (`raise TypeError`): `base.py:3165` (`onto` is not a
`MultiVectorBase`), `base.py:4598` (a symbolic coefficient where a number is needed),
`frame.py:724` (`Frame.vectors` is not a tuple) and `frame.py:1092`, `functions.py:635`,
`transforms.py:1602` (not a `MatrixBackend`), `transforms.py:1656` (the wrong number of
values, raised as `TypeError`). `CLAUDE.md` keeps `TypeError` for "a genuine
`isinstance` type check". Each of these needs a verdict: a genuine type check that stays
as it is; a type check the type checker already makes impossible for a typed caller (is
it worth keeping for notebook users, who are not type-checked?); or a value check
raising the wrong exception type (`transforms.py:1656` looks like one).

**F. Not argument checks.** `gn.py:142` ("unreachable"), `base.py:358` (unbalanced
braces in LaTeX), `base.py:184` (a basis name), the `transforms.py:1220` and `1312`
inverses that raise when called on a zero scale factor. Listed so the inventory accounts
for every site; expected to stay.

**G. The generator.** The ten sites in `tools/gen_specialized.py` are emitted into every
generated module. A guard there means the generated code imports and calls a guard from
`gacalc.base`; change the generator and regenerate, never the output
(`make check-generated`, `make check-regions`). `g2.rotate_90_degrees`'s `TypeError` is
named in `CLAUDE.md` as a genuine type check.

**H. Outside the algebra.** `cayley/`, `epixscene/`, `gl/matrix_stack.py`,
`nbdisplay.py`: 23 sites not read yet. `gl/matrix_stack.py` raises through its own
helpers (`_stored_top`, `_not_a_stack`; gl-toolkit.md). Decide per module whether
gacalc's guard mechanism belongs there at all: `gacalc.gl` and `gacalc.epixscene` may
import `gacalc.base`, and `functions.py` may not (it is the leaf `base` imports).

## Plan

Each step is a commit when the maintainer has authorized committing; otherwise staged as
a unit.

1. **Inventory.** Save the discovery command as
   `tasks/adhoc/python-inline-checks-to-validation-guards/discover.sh` and its output
   under `data/` there. Read every site and give it one verdict: *use an existing
   guard*; *new shared guard* (name it); *stays inline* (with the reason: a genuine type
   check, an unreachable branch, a parse error, not an argument check); *wrong exception
   type*. Record the table in this document.
2. **The guards to add**, from the table. Likely: `require_nonzero(value)` /
   `require_nonzero_vectors(...)` for group B's first two bullets,
   `require_plane(plane)` replacing `_require_plane` (group A and B's third bullet),
   `require_grades(value, allowed)` or narrower named ones for group C. Put each where
   its callers can import it without breaking the layering (`base.py` for what
   `MultiVectorBase` methods need; `transforms.py` and `frame.py` for their own). Each:
   marked `@validation_guard` (before any `@staticmethod`), no context-string parameter,
   message built from `describe_caller()`, a Google docstring with a doctest of the
   message, raising `ValueError`.
3. **Convert, one group at a time**, tests first: for each converted site there is a
   test that the error names the public function the user called (extend
   `tests/test_validation_guard.py` or the module's own tests). A guard called from a
   helper names the helper, not the public function, unless the helper is itself marked;
   check each message by reading it.
4. **Messages change, exception types do not** (except any group E site judged a wrong
   type). Find the tests and doctests that match the old text
   (`git grep -n 'pytest.raises' -- tests src`, and `Traceback` in doctests) and update
   them. A changed exception type is a breaking change: `CHANGELOG.md` `[Unreleased]`,
   under Changed, marked **Breaking**. Changed message text alone gets one line there.
5. **The generator** (group G), then `make generate`, `make check-generated`,
   `make check-regions`.
6. **The documents, so it does not happen again:**
   - `CLAUDE.md`: widen the convention from "must be a vector" to "every check of an
     argument is a guard": the list of guards that exist, when to add one (the second
     time a check is written, or the first time if a caller's name belongs in the
     message), what stays inline, and that `TypeError` is for Python types only.
   - `tasks/reference/python-coding-standard-gacalc.md`: the rule in full, the table of
     guards with one line each, a before/after pair from this task, and the layering
     note (which module a new guard goes in).
   - `tasks/reference/design-decisions.md`: the rationale (why guards name the caller
     from the stack, why no context string), corrected to cover the new guards.
   - Propose, without wiring it in, a report tool in the style of
     `tools/find_hand_built_symbolic.py`: list each `raise ValueError`/`TypeError` in
     `src/` that is not inside a `@validation_guard` function and has no
     `# guard: inline, <reason>` comment. Whether it becomes a `make format` step is the
     maintainer's decision.
7. **Gates:** `make test`, `make format`, `python tools/check_annotations.py` (no new
   rows), then `make test-all-dims` if the generator changed, since `g4`/`g5` get the
   same code.

## Open questions

1. "Validation guards as decorators": is the wanted form (a) the existing one, a
   `require_*` function marked `@validation_guard` and called inside the function it
   protects, or (b) a decorator on the protected function itself, for example
   `@requires_vectors("a", "b")` above `def project(a, b)`? (Recommended: (a). It is
   what the thirteen existing guards do, a type checker sees through it, and a check
   that depends on two arguments together reads plainly; (b) would be a second
   mechanism, and `describe_caller` would need to learn about wrapper frames.)
