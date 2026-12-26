# Show equalities the way a written proof does

**Status:** in progress

**Priority:** 2

**Difficulty:** 7

## BLUF

Asked for by William Emerison Six <billsix@gmail.com> (2026-12-26): the book and the
notebooks showed that two things are equal by `show_difference`, a difference with
numbered terms under braces. Show it as a written proof does instead, a chain
`left = … = right`, and write that rule down. Done means no notebook calls
`show_difference` or `show_cancellation`, the book's hand-written braces are gone,
`make docs` passes and the rule docs say so.

## What was wrong with the old display

- It showed `left − right = 0`, not `left = right`.
- It simplified each side first, so a reader saw neither the form each side was built in
  nor the terms that cancel between them.
- Numbered braces are no notation a reader meets elsewhere.

## Plan

1. `nbdisplay.show_equal(*steps)`: each step a LaTeX string (a name, or a step written
   by hand) or a value; every value is checked equal to the first; a value shows as it
   was built and, where different, expanded.
2. Convert every call; give names where both sides print alike.
3. Check that the braces in `book/docs/*.rst` sit inside chains.
4. Update `CLAUDE.md`, `tasks/reference/book-notebook-teaching-style.md` and
   `tasks/reference/book-outline.md`; changelog; `make docs`.

## Decisions

- `show_difference` and `show_cancellation` stay in `nbdisplay`, unused by this
  repository: they are released names that outside code may call.
- The numbered braces stay, as a step of the chain: the value multiplied out term by
  term, each cancelling pair numbered alike (the maintainer, 2026-12-26: they help the
  proofs). The hand-written ones in `book/docs/*.rst` already sit inside chains.
