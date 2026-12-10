# Write functions with subscript constants again (`T_b`, `S_m`), not `f(x; constants)`

**Status:** proposed — needs go-ahead (open questions below)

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

## What the 2026-12-01 task changed — one change or several

It bundled separate decisions. The maintainer's 2026-12-10 request settles only the
first; the rest are questions below.

| # | Change | Settled? |
| -- | -- | -- |
| A | Constants after a semicolon, `t(x; b)`, rather than subscripts, `T_b(x)` | Undo |
| B | Lowercase names (`s`, `t`, `r`) rather than `S`, `T`, `R` | Goes with A? (q2) |
| C | Composition with an empty box, `t(□; b) ∘ s(□; m)`, rather than `T_b ∘ S_m` | Undo, by the request |
| D | The input is always `x`, the output `y`, bold with an arrow | q1 |
| E | No destructured arguments (`f(1 * e_1)` banned; "Let `x = 1 * e_1`. Then …") | q1 |
| F | Axes called "the `e_1` axis", not "the x-axis" | q1 |
| G | Projection always goes "`x` onto `a`"; `product-from-projection` builds `a * b` | q1 |
| H | `≝` for "two names for one thing" and the "Most books write … This book writes …" sentence | q3 |
| I | The `notation` chapter (`book/docs/notation.rst`, `notebooks/notation.py`) | q4 |
| J | gacalc's `latex_repr` labels | q5 |

## Plan (after the questions are answered)

1. Rewrite `tasks/reference/function-notation.md` to the subscript rules and the table
   of functions (`S_m`, `T_b`, `R_θ` or `R(θ)`, `R_a^b`, `proj_a`, `rej_a`, `ref_a`,
   frame map), keeping the rules for whatever of D–H stays; fix `CLAUDE.md` to match
   (the "Functions: `y = f(x; constants)`" section, and the examples in "Book: one name
   per operation", which write `proj(x; a)` and `r(x; π/2)`).
2. Discover every semicolon argument and `\Box` with `git grep` over `book/`,
   `notebooks/`, `figures/`, `tasks/reference/`, `CLAUDE.md`; save it as
   `tasks/adhoc/function-notation-back-to-subscript-constants/discover.sh` with its
   worklog under `data/`.
3. Codemod the mechanical part (`t(x; b)` → `T_{b}(x)`, `t(\Box; b) \circ s(\Box; m)`
   → `T_{b} \circ S_{m}`), idempotent and proved; hand-edit prose page by page against
   the pre-change text.
4. gacalc labels (if q5 says so): `function_label` prints the subscript form; update
   its doctests and tests, and the explorations' titles; `CHANGELOG.md` entry, since
   the printed labels are consumer-visible.
5. Gates in the image via `make shell-exec`: the format steps, pyright over
   `notebooks/`, the tests, the doc-region check, a book build with no overfull
   equations; look at the changed figures and PDF pages.
6. Done-record; harvest into `tasks/reference/function-notation.md`; archive.

## Open questions

1. Of the other changes the 2026-12-01 task made (rows D–G above: input always `x`, no
   destructured arguments, `e_1` axis names, projection always "`x` onto `a`"), which
   do you want undone along with the semicolon? Recommendation: keep all four; they
   are independent of how constants are written (`T_b(x)` still has `x` as its input).
2. Uppercase names again (`S_m`, `T_b`, `R_a^b`), as before 2026-12-01, rather than
   lowercase `s_m`, `t_b`? Recommendation: uppercase, as before.
3. Keep the "Most mathematics books write … This book writes …" sentence and `≝` (row
   H)? With subscripts the book matches the usual spelling, so recommendation: drop the
   sentence; keep `≝` only if another page still uses it.
4. The `notation` chapter (row I): rewrite it to explain subscript constants and
   composition, or remove it? Recommendation: rewrite it; a page that says "the
   subscript is held fixed, the argument varies, `∘` reads right to left" still helps.
5. Change gacalc's printed labels back to `T_{b}`, `S_{m}`, `R_{a}^{b}` too (row J,
   `66644626`)? Recommendation: yes, so a notebook's output matches its prose.
6. The rotation by an angle was `r(x; θ)`; before 2026-12-01 pages wrote `r(a; θ)` and
   `r(v; θ)`. Write it `R_θ(x)`? Recommendation: `R_θ`, matching `R_a^b`.
