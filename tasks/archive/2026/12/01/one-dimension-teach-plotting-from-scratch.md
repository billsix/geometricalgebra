# One Dimension: teach plotting from scratch, then scale and translate on relative number lines

**Status:** done 2026-12-01 (overnight batch, branch `overnight-2026-12-01`)

**Created:** 2026-11-22 (William Emerison Six <billsix@gmail.com>)

## The request (2026-11-22, the maintainer's words)

> add a new task to talk about that one dimension part of the book. I don't understand
> what the blue arrows are. I just literally want it to be like teaching someone how to
> plot, so they can unlearn plotting perpendicularly, to build it up again. I thought
> the part about the rotation by multiplying by e_1 * e_2 would have gone at the end of
> this section, to bring it all home. Also, if the blue arrows are supposed to be about
> a translate/scale, it should be done afterwards, and more like the other composition
> thing we do, where the origin moves, and the relative number lines scale, so you can
> count on either number line.

## What was done

`book/docs/one-dimension.rst` and `notebooks/one-dimension.py` were rewritten in this
order:

1. **A table** for `y = f(x; m, b) = m * x + b` with `m = 2`, `b = 1 * e_1`, inputs
   `-3..3`, filled in "the way a child does". No axes and no split of the formula yet.
2. **Each row on two number lines:** the input as a black dot on one line, the output as
   a purple dot on a second line pointing the same way. One row, then three, then all
   seven. The green (scale) and blue (translate) step arrows are gone.
3. **The stack and the tilt:** tilted, the dots make a line, but they are not a graph
   until they are stacked in a second direction the function knows nothing about. One
   graph-paper figure shows that habit ("up" at a right angle) as a choice;
   `plotting-a-table` makes it with a multiplication. The slope and intercept families
   of the old chapter were dropped.
4. **Scale and translate on relative number lines**, after the plot: the input's line
   (black), the line the scale leaves behind (green, marks `m` apart), and the line the
   translate leaves behind (blue, its `0` at `b_1`), one line per step, stacked like
   skip counting. A dashed purple line counts the input `x_1 = 2` as mark 2 on the top
   line and `5` on the input's line; both readings of a composition (right to left on
   the input's line, left to right on the line the earlier steps left) are explained.
   The notebook checks with symbols that the mark `x_1` on the top line sits at
   `b_1 + x_1 * m`, `f`'s output (`show_difference`).
5. **The forward pointer** to `plotting-a-table` for the missing second direction ends
   the chapter.

`eq-mx-plus-b` stays on the page, so `notebooks/reference-scaling-translation.py` keeps
its citation. New `gacalc.epixscene.line_scene` helpers, all by keyword:
`relative_lines_scene`, `relative_number_line`, `count_across`.
`tasks/reference/book-outline.md` (section B) and
`tasks/reference/book-and-docs-pipeline.md` (the `line_scene` helpers) describe the new
shape. No Lean theorem was added: the relative-number-line content is the definition of
`t ∘ s`, and the maintainer did not ask for one.

Gates, in the image: `make format`'s steps clean, pyright over `notebooks/` 0 errors,
the ePiX scene tests passed, and the notebook executed from source with its five figures
looked at (the stacked rows and the relative lines). The book build ran at the end of
the batch's geometricalgebra work (see the branch's last done-record).

## Decisions

1. **The turn by `e_1 * e_2` stays on `plotting-a-table`** (William Emerison Six
   <billsix@gmail.com>, 2026-11-25), and this chapter ends by naming the missing second
   direction and pointing to it. This keeps the rule that a construction uses only
   results taught before it.
2. **The scale and translate section is relative number lines** drawn above the other
   number lines, like skip counting plus a translation, one line per operation (William
   Emerison Six <billsix@gmail.com>, 2026-11-25).
3. **That section stays on `one-dimension`,** after the stacked number lines and before
   the forward pointer (William Emerison Six <billsix@gmail.com>, 2026-12-01, "your
   recommendation to all").
