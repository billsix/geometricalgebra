# Write functions with subscript constants again (`T_b`, `S_m`), not `f(x; constants)`

**Status:** ready — questions answered 2026-12-10; needs go-ahead to implement

**Priority:** 3

**Difficulty:** 6

**Created:** 2026-12-10 (William Emerison Six <billsix@gmail.com>)

## BLUF

Undo the `f(x; constants)` notation that
`tasks/archive/2026/12/01/function-notation-general-input-x.md` put through the book,
notebooks, figure labels, reference docs and gacalc's printed labels, and go back to
writing the held-constant parameters as subscripts and superscripts on the function's
name: `T_b`, `S_m`, `f = T_b ∘ S_m`, `R_a^b`, `proj_a`, `ref_a`. The maintainer prefers
that spelling and composing functions with it (William Emerison Six
<billsix@gmail.com>, 2026-12-10). Done means: no page, notebook, figure label, gacalc
label or reference doc uses the semicolon form; `tasks/reference/function-notation.md`
states the subscript rules instead; the gates pass.

## Context (read first)

- **What is being undone:** `tasks/archive/2026/12/01/function-notation-general-input-x.md`
  (its request, decisions and "What the book did before" tables) and the rules it wrote,
  `tasks/reference/function-notation.md`, plus the `CLAUDE.md` section that points
  there.
- **The commits, all 2026-12-01:**
  - `1ca928d4` notebooks and reference docs (57 files, +1653/−1323): the bulk.
  - `39c63044` book pages, `CLAUDE.md` (15 files).
  - `57f13d0b` archive move and `git rm` of the codemods.
  - `66644626` gacalc's labels (`gacalc.functions.function_label`, `latex_repr`,
    `ROTATION_NAME`) print `t(\Box; b)` rather than `T_{b}`; record
    `tasks/archive/2026/12/01/composition-captions-use-function-notation.md`.
  - Later work built on the notation: `f2711cc1` (one-dimension plotting from a table),
    `afa828a5` (explorations' titles draw the box as □), `b7c00fd6` (explorations on
    ePiX).
- **Why not `git revert`:** 125 commits sit on top. A trial revert in a scratch
  worktree (2026-12-10) conflicted in 6 files for `66644626`, 9 for `39c63044`, and 40
  for `1ca928d4` (29 notebooks, `CLAUDE.md`, 8 reference docs), and a clean revert
  would also throw away things worth keeping (see question 1) and the later plotting
  page. So this is a forward rewrite: the pre-change text (`git show 1ca928d4^:<path>`)
  is the guide for each page, not something to restore wholesale.
- **The old spelling, from the pre-change tree:** `notebooks/one-dimension.py` had "the
  composition `f = T_{b} \circ S_{m}`, read right to left"; `notebooks/projection.py`
  had `\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})`; the library printed
  `T_{b} ∘ R_{a}^{b}`.
- **Scale today:** 65 notebooks contain `; `-style arguments; 24 notebook lines use
  `\Box`.

## What the 2026-12-01 task changed, and what happens to each

It bundled separate decisions. Each row's fate was decided 2026-12-10 ("Decisions"
below).

| # | Change | Decision |
| -- | -- | -- |
| A | Constants after a semicolon, `t(x; b)`, rather than subscripts, `T_b(x)` | Undo |
| B | Lowercase names (`s`, `t`, `r`) rather than `S`, `T`, `R` | Undo: uppercase |
| C | Composition with an empty box, `t(□; b) ∘ s(□; m)`, rather than `T_b ∘ S_m` | Undo |
| D | The input is always `x`, the output `y`, bold with an arrow | Keep |
| E | No destructured arguments (`f(1 * e_1)` banned; "Let `x = 1 * e_1`. Then …") | Keep |
| F | Axes called "the `e_1` axis", not "the x-axis" | Keep |
| G | Projection always goes "`x` onto `a`"; `product-from-projection` builds `a * b` | Keep |
| H | `≝` for "two names for one thing" and the "Most books write … This book writes …" sentence | Undo |
| I | The `notation` chapter (`book/docs/notation.rst`, `notebooks/notation.py`) | Rewrite |
| J | gacalc's `latex_repr` labels | Undo: subscripts |

## Decisions

All 2026-12-10, William Emerison Six <billsix@gmail.com>, who took the agent's
recommendation on each question ("your recommendations to all").

1. **Rows D–G stay:** the input `x` and output `y`, no destructured arguments, the
   `e_1` axis names, and projection "`x` onto `a`". They do not depend on how constants
   are written: `T_b(x)` still has `x` as its input.
2. **Uppercase names, as before 2026-12-01:** `S_m`, `T_b`, `R_a^b`. `proj_a`, `rej_a`,
   `ref_a` keep their operator names.
3. **Drop the "Most mathematics books write … This book writes …" sentence and `≝`**:
   with subscripts the book writes the usual spelling, so there is nothing to translate.
   If a page uses `≝` for something other than the two spellings, keep it there.
4. **Rewrite the `notation` chapter** (`book/docs/notation.rst`,
   `notebooks/notation.py`) to explain subscript constants: the subscript is held fixed,
   the argument varies, `∘` reads right to left (`f = T_b ∘ S_m`), plus the kept rules
   (input `x`, "Let `x = …`. Then …", the `e_1` axis).
5. **gacalc's printed labels go back to subscripts:** `T_{b}`, `S_{m}`, `R_{a}^{b}`,
   and the inverses as a reader computes them (`T_{-b}`, `S_{\frac{1}{m}}`) or with
   `^{-1}`, matching the prose. This is a consumer-visible change, so it gets a
   `CHANGELOG.md` entry.
6. **Rotation by an angle is `R_θ(x)`**, matching `R_a^b`.

## Plan

1. Rewrite `tasks/reference/function-notation.md` to the subscript rules and the table
   of functions (`S_m`, `T_b`, `R_θ`, `R_a^b`, `proj_a`, `rej_a`, `ref_a`, the frame
   map), keeping rules D–G and dropping the `≝` and the box rules; fix `CLAUDE.md` to
   match (the "Functions: `y = f(x; constants)`" section, and the examples in "Book: one
   name per operation", which write `proj(x; a)` and `r(x; π/2)`).
2. Discover every semicolon argument, `\Box` and `≝` with `git grep` over `book/`,
   `notebooks/`, `src/gacalc/epixscene/`, `tasks/reference/`, `CLAUDE.md`; save it as
   `tasks/adhoc/function-notation-back-to-subscript-constants/discover.sh` with its
   worklog under `data/`.
3. Codemod the mechanical part (`t(x; b)` → `T_{b}(x)`, `t(\Box; b) \circ s(\Box; m)`
   → `T_{b} \circ S_{m}`, `r(x; θ)` → `R_{\theta}(x)`), idempotent and proved;
   hand-edit prose page by page against the pre-change text
   (`git show 1ca928d4^:<path>`), and rewrite the `notation` chapter.
4. gacalc labels: `function_label` prints the subscript form; update its doctests and
   tests, and the explorations' titles; `CHANGELOG.md` `[Unreleased]` entry.
5. Gates in the image via `make shell-exec`: the format steps, pyright over
   `notebooks/`, the tests, the doc-region check, a book build with no overfull
   equations; look at the changed figures and PDF pages.
6. Done-record; harvest into `tasks/reference/function-notation.md`; archive.
