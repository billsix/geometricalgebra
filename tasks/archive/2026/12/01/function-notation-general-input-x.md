# Write every function as `f(x; constants)`: one general input vector, one output vector

**Status:** done 2026-12-01

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>)

## What was done

Every function in the book's pages, companion notebooks, figure labels and reference
docs was rewritten as `y = f(x; constants)`: the input is `x`, the output `y`, and what
is held constant follows a semicolon. A new chapter, `book/docs/notation.rst` with
`notebooks/notation.py`, explains it to the reader, after `canonical-form`. The rules,
the table of functions and what is exempt are in `tasks/reference/function-notation.md`,
with a section in `CLAUDE.md`.

- **Pages.** Constants moved after the semicolon by a codemod; the input's letter and
  the prose were changed page by page. `S_m`, `T_b`, `P_b`, `R_a^b` and `proj_a(b)` are
  gone, except where `projection` and `reflection` introduce the usual spelling once.
- **Projection goes one way everywhere:** `x` onto `a`. `product-from-projection` now
  builds `a * b` rather than `b * a`, as Part III does, so its note about the flipped
  sign went away. Two pages that had said "read them with the names exchanged" now say
  which names Lean uses; `product-from-projection` gained one such note, since the Lean
  theorem states `b * a`.
- **Figures.** Labels follow. `boot_nb2` to `boot_nb5` were deleted: they were `nb2` to
  `nb5` with the names exchanged.
- **Notebooks.** The companion notebooks' input variable is `x` (coordinates `x_1`,
  `x_2`). The four reference notebooks about functions use `x` in the plane and
  `x_space` in space, both written `x`.
- **Not changed:** the library (its composition captions still print
  `T_{b} ∘ R_{a}^{b}`), Lean, Python docstrings, and the explorations' Python. The dual,
  inverse and reverse are marks on a value and kept their letters.

Gates, in the image, on the final tree: `make format`'s steps clean, pyright over
`notebooks/` 0 errors, 1440 tests passed (3 skipped, the slow ones deselected), the
doc-region check, and the book built with no equation or table past the margin. Figures
and changed PDF pages were looked at. Not run: the slow tests and `make lean` (no `src/`
or `proofs/` code changed).

## The request (2026-12-01, the maintainer's words)

> There are places in the book, or reference documents, or anywhere but the python code,
> that seem to make function arguments destructure, and I don't want them to. By that I
> mean like f(1 * e_1). that's not what I want. I want it to be f(x), where x has the
> vector arrow and bold. I want x to be considered a general input vector (like y = f(x)
> = m*x + b). (Actually, ideally, I want f(x) = m*x + b to be written as f(x;m,b) = m\*x
> \+ b, at the beginning explained, and used throughough, to specify that things after
> the ";" are constants that are bound, but not iterated over). Kind of like how
> r(theta; a, b) is. perhaps have a, b, be parametrized vectors. Or come up with a
> better scheme. So I want to continue the notion from high school that "x" is the input
> vector, and "y" is the output vector. it's my opinion that multivariate calculus
> courses, or linear algebra courses, give to many variable names that distract the
> reader from focusing on the relevant thing at hand. So, read through the whole book,
> tell me in your own words what you think, and come up with a plan to change it, and to
> make a reference doc and/or an update to CLAUDE.md, to make sure that's how functions
> are written

## What the book did before

**Destructured arguments were few, and in the worst place.** The plain cases:

| Where | Written now |
| -- | -- |
| `book/docs/one-dimension.rst` | `S_m(x * e_1)`, `T_b(x * e_1)`, `f(x * e_1) = (m * x + b) * e_1` |
| `book/docs/proof-reciprocal-frame.rst` | `f` sends `e_i ↦ a_i`; `f(x_1 * e_1 + … + x_n * e_n)` |
| `book/docs/reflection.rst` | `x * e_1 + y * e_2 ↦ x * e_1 − y * e_2` (the easy case, with no function named) |
| `notebooks/frame-qr-2d.py` prose | `f(e_1)`, `f(e_2)` |
| `tasks/reference/frames-qr-and-reciprocal-frames.md`, `CLAUDE.md` (`Frame`) | `e_i ↦ v_i` |

`one-dimension` was the reader's first function in the book.

**The larger problem was the number of names.** The same three roles (input, output,
held constant) were spelled differently on nearly every page:

| Function | Input is called | How the constants are written |
| -- | -- | -- |
| scale, translate | `x * e_1`; `v`; `□`; a point `P` | `S_m`, `T_b`, `translate(b = b)(v)` |
| rotation by an angle | `a` (`proof-rotate`, `geometric-product`), `v` (`bootstrap-rotation`) | `r(a; θ)`, `r(v; θ)` |
| rotation from a to b | `v` | `R_a^b(v)`, `R_a^{e_1}` |
| projection, rejection | `a` onto `b` (`proof-projection`, `orthogonal`), then `b` onto `a` (end of `projection`, Part III) | `proj_b(a)`, `proj_a(b)`, and `P_b` |
| reflection | `a` across `b` (`reflection`), `v` across `a` (`reflection-3d`) | `ref_b(a)`, `ref_a(v)` |
| frame map | `x_1 * e_1 + …`, inverse takes `y` | bound invisibly inside `f`, `g` |
| plotting a table | the number `x` | `f(x)`, `p(x)`; `m` and `b` invisible |

Letters that already meant something else:

- `x`, `y` are numbers: the along and across lengths (`product-from-projection`, Part
  III Steps 2 to 4), a point `(x, y)`, the names of the axes ("x-axis", 43 lines in 11
  pages).
- `r` is the radius in `proof-rotate` and `bootstrap-rotation`, beside the rotation
  `r( ; )`, and the rejection in `dual-3d`.
- `m` is the slope, a midpoint (`geometry-from-vectors`), a length
  (`proof-projection-3d`, `proof-cross`) and a perpendicular (`proof-reciprocal-frame`).
- `x'`, `y'` in `proof-rotate` are two unit directions, not images of an input and an
  output.
- `R` is a rotation function (`R_a^b`) and a rotor (`R = cos(θ) + …`), sometimes on one
  page.

## History

All on 2026-12-01, in discussion with the maintainer (William Emerison Six
<billsix@gmail.com>).

1. **The request** (quoted above). The maintainer asked for a task, an opinion after
   reading the whole book, a plan, and a reference doc or `CLAUDE.md` rule. The agent
   read every page and searched the notebooks and figure scripts by pattern, and listed
   every place by pattern (the discovery script and the codemods are in git history
   under `tasks/adhoc/function-notation-general-input-x/`). It found that destructured
   arguments were few but began at the reader's first function, and that the larger
   problem was the number of names for one role ("What the book did before"). It
   proposed the semicolon scheme and asked seven questions. One point differed from the
   request: the request wrote `r(theta; a, b)`, with the angle varying, while the book's
   rotation varies the vector, `r(x; θ)`. The scheme kept the book's, since either can
   be written and the semicolon says which.

2. **First answers.** The maintainer:

   - accepted `proj(x; a)`, but wanted `proj_a(x)` beside it wherever it is used,
     "because that's how most other books write it", and asked whether mathematics has a
     sign for two things defined to be the same;
   - chose vectors "from the start" in one dimension;
   - accepted the box "absolutely, unless there's some other way to do it better", and
     asked for a beginning chapter that explains the notation, why the input goes
     unnamed, and easy examples;
   - liked stating the input first, "let x = 1 * e_1 in, and then the expression", and
     asked if high-school books say that;
   - wanted the `e_1` axis "absolutely, everywhere", explained at the beginning too;
   - left Lean comments and docstrings alone.

   The agent compared the definition signs and recommended `≝`, found no better mark
   than the box, and drafted the notation chapter. On the wording, OpenStax's algebra
   books (searched in github.com/billsix/impo's checkouts) say "Evaluate … when"; "let …
   in" is the form of functional programming languages, so "Let … . Then …" was
   proposed. The answer about renaming the input in notebook Python ran into the
   evaluation answer, so it was asked again, with seven new questions.

3. **"your recommendation to all".** This settled `≝`, the evaluation wording, `x` in
   the notebooks' Python and the figure labels, the one school graph kept, the chapter's
   place, a second spelling for reflection but not for the rotation, and `x'_1`, `x'_2`.
   It also settled that both spellings appear at first use on each page, in each
   labelled equation and on the reference card; showing both on every line was rejected
   because it would double Part III's derivations.

4. **Both spellings once only.** The maintainer replaced that last point: show both
   where the operation is first introduced, say that `proj_a(x)` is the standard in
   mathematics books and that this book uses `proj(x; a)` throughout, and do the same
   for anything defined this way (rule 7 of `tasks/reference/function-notation.md`). The
   agent's two readings, that Part III and the reference card do not repeat it, were
   reported and not objected to.

5. **Two other tasks were given a pointer here,**
   `tasks/archive/2026/12/01/one-dimension-teach-plotting-from-scratch.md` (it names
   `S_m` and `T_b`) and `tasks/archive/2026/12/10/bare-2d-bootstrap-pages.md` (its six
   pages are rewritten by step 8).
