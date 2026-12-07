# Remove the `case _:` defaults that exist only because ty could not prove a match exhaustive

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

**Closed:** 2026-12-07, no default removed; the comments now name both checkers.

## What was asked

Three `match` statements ended in an unreachable `case _:` whose comment said ty could
not prove the match exhaustive: `src/gacalc/frame.py`'s `[]` / `[v]` / `[v, *rest]`
split in `make_orthogonal_frame`, its `[]` / `[*earlier, last]` split in the frame's
`peel` inverse, and `src/gacalc/gn.py`'s guarded blade trichotomy in
`BladeDictionaryEntry.reduce_grade`. The maintainer decided to switch the type gate from
ty to basedpyright and then remove each default basedpyright proved unneeded, and that
any default that stayed would name the checker that needs it (William Emerison Six
<billsix@gmail.com>, 2026-12-04).

## What was found

- Neither checker proves any of the three matches exhaustive. Copies of each shape with
  the `case _:` removed (the trichotomy also with its last case unguarded) made
  basedpyright in standard mode report "must return value on all code paths" and ty
  report `invalid-implicit-return`, on all four. Sequence patterns over an unbounded
  `list`, `Sequence` or `tuple[int, ...]` are narrowed to `Never` by neither.
- Switching the gate would have cost 322 basedpyright errors and 12 warnings where ty
  reports none, over the ty gate's scope (`src` with g1–g3, `tests`, `tools`,
  `examples`). 248 were in the generated `g1`–`g3`, 165 of them
  `reportOverlappingOverload` on the product overloads; then
  `reportAttributeAccessIssue` 41, `reportRedeclaration` 28, `reportArgumentType` 27,
  `reportAssignmentType` 17, `reportPrivateImportUsage` 17, `reportReturnType` 15.

## What was done

Since the switch would remove no default, the maintainer accepted the recommendation to
keep ty as the gate and close the task by rewording the three comments to name both
checkers (William Emerison Six <billsix@gmail.com>, 2026-12-07). The finding went into
`tasks/reference/conditional-refactoring-rules.md`. The other `case _:` defaults are
real fallbacks and were not touched.
