# Write every function as `f(x; constants)`: one general input vector, one output vector

**Status:** proposed — the notation is settled, no question is open; needs the maintainer's go-ahead to start
**Priority:** 3
**Difficulty:** 7
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>)

## BLUF

Wherever a reader sees math outside Python code, a function takes a general input vector
$\vec{\mathbf{x}}$ and its output is $\vec{\mathbf{y}}$, the $x$ and $y$ of high school. An argument is
never written out in basis vectors (`f(x * e_1)`, `S_m(x * e_1)`). What is held constant goes after a
semicolon, `f(x; m, b) = m * x + b`, explained in a notation chapter at the start of the book and used
throughout. Done = that chapter exists, the rule is in a reference doc and in `CLAUDE.md`, the book's pages,
the companion notebooks, the figure labels and the reference docs follow it, and the gates in the plan pass.

## The request (2026-12-01, the maintainer's words)

> There are places in the book, or reference documents, or anywhere but the python code, that seem to make
> function arguments destructure, and I don't want them to. By that I mean like f(1 * e_1). that's not what I
> want. I want it to be f(x), where x has the vector arrow and bold. I want x to be considered a general
> input vector (like y = f(x) = m*x + b). (Actually, ideally, I want f(x) = m*x + b to be written as
> f(x;m,b) = m*x + b, at the beginning explained, and used throughough, to specify that things after the ";"
> are constants that are bound, but not iterated over). Kind of like how r(theta; a, b) is. perhaps have a, b,
> be parametrized vectors. Or come up with a better scheme. So I want to continue the notion from high school
> that "x" is the input vector, and "y" is the output vector. it's my opinion that multivariate calculus
> courses, or linear algebra courses, give to many variable names that distract the reader from focusing on
> the relevant thing at hand. So, read through the whole book, tell me in your own words what you think, and
> come up with a plan to change it, and to make a reference doc and/or an update to CLAUDE.md, to make sure
> that's how functions are written

## Context

Read first:

- `CLAUDE.md`: "Math notation for readers" (arrow and bold, `*`, named angles, the middle dot is the dot
  product) and "Book: one name per operation".
- `tasks/reference/book-outline.md`: "Notation & prose conventions for proof pages" (from/to labels,
  compose with `∘`, symbols match the figure) and "Pedagogical principles" (`proj_a(b)`, base cases).
- `tasks/reference/reduction-to-standard-position.md`: "Base case, then general case".
- `tasks/one-dimension-teach-plotting-from-scratch.md`: rewrites the page where the rule is introduced.

**What was read (2026-12-01):** every page in `book/docs/*.rst` in full, and the reference docs. The
notebooks (63 files) and figure scripts were searched by pattern, not read; step 2 reads their prose.

**The worklog:** `tasks/adhoc/function-notation-general-input-x/discover.sh` writes the list;
`data/worklog.txt` beside it is the 2026-12-01 snapshot. Each line is a lead to read, and some are fine.

## What the book does today

**Destructured arguments are few, and in the worst place.** The plain cases:

| Where | Written now |
|---|---|
| `book/docs/one-dimension.rst` | `S_m(x * e_1)`, `T_b(x * e_1)`, `f(x * e_1) = (m * x + b) * e_1` |
| `book/docs/proof-reciprocal-frame.rst` | `f` sends `e_i ↦ a_i`; `f(x_1 * e_1 + … + x_n * e_n)` |
| `book/docs/reflection.rst` | `x * e_1 + y * e_2 ↦ x * e_1 − y * e_2` (the easy case, with no function named) |
| `notebooks/frame-qr-2d.py` prose | `f(e_1)`, `f(e_2)` |
| `tasks/reference/frames-qr-and-reciprocal-frames.md`, `CLAUDE.md` (`Frame`) | `e_i ↦ v_i` |

`one-dimension` is the reader's first function in the book.

**The larger problem is the number of names.** The same three roles (input, output, held constant) are
spelled differently on nearly every page:

| Function | Input is called | How the constants are written |
|---|---|---|
| scale, translate | `x * e_1`; `v`; `□`; a point `P` | `S_m`, `T_b`, `translate(b = b)(v)` |
| rotation by an angle | `a` (`proof-rotate`, `geometric-product`), `v` (`bootstrap-rotation`) | `r(a; θ)`, `r(v; θ)` |
| rotation from a to b | `v` | `R_a^b(v)`, `R_a^{e_1}` |
| projection, rejection | `a` onto `b` (`proof-projection`, `orthogonal`), then `b` onto `a` (end of `projection`, Part III) | `proj_b(a)`, `proj_a(b)`, and `P_b` |
| reflection | `a` across `b` (`reflection`), `v` across `a` (`reflection-3d`) | `ref_b(a)`, `ref_a(v)` |
| frame map | `x_1 * e_1 + …`, inverse takes `y` | bound invisibly inside `f`, `g` |
| plotting a table | the number `x` | `f(x)`, `p(x)`; `m` and `b` invisible |

Letters that already mean something else:

- `x`, `y` are numbers: the along and across lengths (`product-from-projection`, Part III Steps 2 to 4), a
  point `(x, y)`, the names of the axes ("x-axis", 43 lines in 11 pages).
- `r` is the radius in `proof-rotate` and `bootstrap-rotation`, beside the rotation `r( ; )`, and the
  rejection in `dual-3d`.
- `m` is the slope, a midpoint (`geometry-from-vectors`), a length (`proof-projection-3d`, `proof-cross`)
  and a perpendicular (`proof-reciprocal-frame`).
- `x'`, `y'` in `proof-rotate` are two unit directions, not images of an input and an output.
- `R` is a rotation function (`R_a^b`) and a rotor (`R = cos(θ) + …`), sometimes on one page.

## Assessment (the agent's opinion, as asked)

- **The maintainer is right, and the book's own text shows it.** `projection.rst` defines the projection of
  `a` onto `b`, then in its last section splits `b` against `a`, without saying the roles changed. Part III
  carries notes saying "read them with the names exchanged". Those notes exist only because the input has no
  fixed name. With `proj(x; a)`, both disappear.
- **The semicolon is already the book's best notation.** `r(v; θ)` and its base case `r(v; π/2)` say at a
  glance what varies and what does not. The proposal extends a habit the reader already has from the rotation
  page, so it removes notation (`S_m`, `T_b`, `R_a^b`, `P_b`, `proj_a`) rather than adding some.
- **`proof-reciprocal-frame` nearly follows the rule already:** `y` is the output, `x_k` the input's
  coordinates. Only the input vector itself is missing.
- **The rule should stop at functions.** `a * b`, `a · b`, `a ∧ b`, a segment's ends and a triangle's corners
  are several vectors on equal terms; none of them is the input. Calling one `x` there would hide that.
- **What varies is the author's choice, sentence by sentence.** `r(x; θ)` moves every vector by one angle;
  `r(θ; x)` would trace a circle from one vector. Both are legitimate, and the semicolon tells them apart.
  The book's rotation is the first kind: it has `r(x; θ)`, while the request wrote `r(theta; a, b)`.

## The scheme

Points 1 and 2 are the maintainer's request; 4, 5, 7 to 10, 12 and 14 are the maintainer's answers (William Emerison Six
<billsix@gmail.com>, 2026-12-01), as is the main form of point 6 and `x'_1`, `x'_2` in point 11. The rest (points 3 and
13, the other rows of 6, the radius, `proof-rotate`'s directions and `R` in 11) is the agent's proposal, seen by the
maintainer and not asked about separately. "History" says how each was reached.

1. **Input `x`, output `y`**, both bold with an arrow, for every function of a vector; coordinates `x_1`, `x_2`,
   plain. `y = f(x; m, b)`. *Why:* it is the high-school habit, and one name per role leaves the reader's
   attention on the function.
2. **Left of the semicolon varies; right of it is held constant.** *Why:* the book's `r(v; θ)` already showed this,
   and it replaces four other ways of writing a constant (`S_m`, `R_a^b`, `P_b`, `proj_a`).
3. **An argument is a bare name**, never an expression in basis vectors. Coordinates go on the right-hand side,
   after `x = x_1 * e_1 + x_2 * e_2` is stated. Applying a function to another named vector, `proj(b; a)`, and
   nesting, `f(g(x))`, are fine. A basis vector may be a constant: `proj(x; e_1)`.
4. **No evaluation is written `f(e_1; …)`.** The wording is "Let `x = 1 * e_1`. Then `f(x; m, b) = …`". *Why:* the
   function stays written with its general input, and the sentence is ordinary mathematical prose.
5. **Constants are vectors where the operation is about vectors,** `a`, `b`, with from before to: `r(x; a, b)` is the
   rotation from `a`'s direction to `b`'s. **In one dimension `x` and `b` are both vectors from the start.** *Why:*
   a number plus a vector has no meaning in this book, and `m * x + b` then holds in every dimension.
6. **One name per operation, told apart by its constants:**

| Now | Becomes |
|---|---|
| `S_m(x * e_1)` | `s(x; m) = m * x` |
| `T_b(x * e_1)`, `translate(b = b)(v)` | `t(x; b) = x + b` |
| `f = T_b ∘ S_m` | `f(x; m, b) = t(s(x; m); b) = m * x + b` |
| `r(a; θ)`, `r(v; θ)` | `r(x; θ) = cos(θ) * x + sin(θ) * r(x; π/2)` |
| `R_a^b(v)` | `r(x; a, b)` |
| `proj_a(b)`, `proj_b(a)`, `P_b` | `proj(x; a)`; base case `proj(x; e_1) = x_1 * e_1` |
| `rej_a(b)`, `ref_b(a)`, plane forms | `rej(x; a)`, `ref(x; a)`, `ref(x; B)` |
| `x * e_1 + y * e_2 ↦ …` (reflection) | `ref(x; e_1) = x_1 * e_1 − x_2 * e_2` |
| `v ↦ R * v * R⁻¹` | `r(x; a, b) = R * x * R⁻¹` |
| `f(x_1 * e_1 + …)`, `e_i ↦ a_i` | `y = f(x; a_1, …, a_n) = x_1 * a_1 + … + x_n * a_n` |
| `f(x)`, `p(x)` (table) | `f(x; m, b)`, `p(x; m, b)` |
| segment `a + t * (b − a)` | unchanged; as a function, `t` varies and `a`, `b` are bound |

7. **Composition keeps `∘`, with an empty box in the input's place:**
   `proj(□; a) = r⁻¹(□; a, e_1) ∘ proj(□; e_1) ∘ r(□; a, e_1)`. *Why:* a function being composed takes one input, so
   the input needs no name, and `vector-addition` already introduces the box. Rejected: a raised dot (here it is
   the dot product), `x ↦ f(x; a)` (names the input again), `f(; a)` (looks like a misprint), `f_a` (the usual
   spelling the book is leaving), nesting everywhere.
8. **A usual spelling that differs is shown once.** The page that introduces an operation shows both, says which is
   standard in mathematics books, and says this book uses the other: "`proj(x; a) ≝ proj_a(x)`. Most mathematics
   books write `proj_a(x)`. This book writes `proj(x; a)` throughout." Everywhere else, only `proj(x; a)`.
   - The same for `rej(x; a) ≝ rej_a(x)`, `ref(x; a) ≝ ref_a(x)`, and `f(x; m, b)`, which other books write `f(x)`.
     `r(x; a, b)` has no standard counterpart, so nothing is shown beside it.
   - "Introduces" follows the teaching order: `projection`, `reflection`, and the notation chapter for `f`. Part III
     and the reference card do not repeat it (the agent's reading, reported to the maintainer).
9. **`≝` (LaTeX `\overset{\text{def}}{=}`) joins two spellings of one thing; `=` is for results,** such as
   `proj(x; a) = (x · a) * a⁻¹`. *Why:* a reader can tell a name from a claim that needs a proof, and `≝` explains
   itself in either direction. Rejected: plain `=` (hides which kind it is), `:=` (needs explaining, and is Lean's
   and Python's assignment), `≡` (also identity and congruence).
10. **"x-axis" becomes "the `e_1` axis", everywhere, explained at the beginning of the book.** *Why:* `x` is now the
    input and may point anywhere. Read as covering the family: y- and z-axis, "x-coordinate" (the coordinate along
    `e_1`), the xy-plane (the `e_1 * e_2` plane), in pages, notebook prose, figures and reference docs. **One
    exception:** the school graph of `y = m * x + b` in `one-dimension` (`line_scene.graph_paper_scene`) keeps its axis
    labels, because it shows the reader's own graph paper before the book departs from it.
11. **The freed letters:** the "along" and "across" lengths, now bare `x` and `y`, become `x'_1` and `x'_2`, the
    coordinates of the rotated input; the radius becomes `|x|`; `proof-rotate`'s two directions get new names; `R` is
    left for rotors.
12. **Where it applies:** pages, notebook prose, the companion notebooks' Python (the input variable is `x`), figure
    labels and reference docs. **Unchanged:** the library, Lean doc comments, Python docstrings, `.x` and `.y`. *Why
    the notebooks' Python:* otherwise the prose says `x` above a cell and a picture that say `a`.
13. **It stops at functions.** `a * b`, `a · b`, `a ∧ b`, a segment's ends and a triangle's corners are vectors on
    equal terms; none is the input.
14. **The notation chapter** goes after `canonical-form` and before `one-dimension`, and explains all of this first.

This replaces the `R_{from}^{to}` form in `book-outline.md` (the from-to reading survives as the order of the
constants) and the `proj_a(b)` examples in `CLAUDE.md`.

## What the notation chapter says (draft)

A new page near the front of Part I, for a reader who knows only high-school functions. Numbers first, vectors
where the first one appears.

1. **`y = f(x; m, b)`.** The machine from high school. `x` goes in, `y` comes out. `m` and `b` were always
   there; you picked them and held them still while `x` ran along the axis. The semicolon says that out loud.
   The same formula with other constants is another machine: `f(x; 2, 1)` and `f(x; 3, 1)`.
2. **The empty box.** `□ + 3` is "add 3 to whatever comes in". The box needs no name because only one thing
   comes in. Name it when a formula uses the input more than once, as in `x * x + x`.
3. **Composing, which is what the box is for.** `(□ + 3) ∘ (2 * □)`: the output of the right-hand machine drops
   into the box of the left-hand one. Put in 5: `2 * 5 = 10`, then `10 + 3 = 13`. The other order,
   `(2 * □) ∘ (□ + 3)`, gives `5 + 3 = 8`, then `2 * 8 = 16`. Order matters, and nothing had to be called `u` or
   `v` along the way. Then `f(□; m, b) = (□ + b) ∘ (m * □)`.
4. **Undoing.** `(□ + 3)⁻¹ = □ − 3`.
5. **Evaluating at one input:** "Let `x = 1 * e_1`. Then `f(x; m, b) = …`".
6. **Arrow and bold:** a vector; coordinates are plain. `x = x_1 * e_1 + x_2 * e_2`.
7. **Axes are named for their directions:** your x-axis is the `e_1` axis, because `x` is now the input and may
   point anywhere.
8. **When this book's spelling differs from the usual one,** the page that introduces an operation shows both, names
   the usual one as the standard in mathematics books, and then keeps to the book's (scheme point 8). `≝` is explained
   here. The first case is this chapter's own `f(x; m, b)`, usually written `f(x)`.
9. **What is not a function of `x`:** `a * b`, `a · b`, `a ∧ b` take two vectors on equal terms.

Items 6 to 9 may be better said where they first matter; the chapter then points forward.

## Plan

1. [x] The notation was settled (2026-12-01).
2. [ ] Read the Markdown of all 63 notebooks and the labels of the figure scripts against the scheme; mark
   each worklog line change or keep.
3. [ ] Write the notation chapter (`book/docs/notation.rst` and its notebook), from the draft above, and show it to
   the maintainer. Update `proof-dependencies.dot`, `teaching-order-and-dependencies.md` and `notebooks/README.md`.
   Then write `tasks/reference/function-notation.md`: the rule, the table, what is exempt, the letters.
   Replace the conflicting text in `CLAUDE.md` (a short section pointing to it, the `proj_a(b)` examples in
   "Book: one name per operation", `Frame`'s `e_i ↦ v_i`), `book-outline.md` and
   `reduction-to-standard-position.md`.
4. [ ] `one-dimension`, then `vector-addition`, `plotting-a-table`,
   `relative-graph-paper`. Do only the notation; the page's rewrite stays in
   `tasks/one-dimension-teach-plotting-from-scratch.md`. Show the maintainer these pages before going on.
5. [ ] Rotation: `rotate`, `proof-rotate`, `proof-rotate-from-a-to-b`, `geometric-product`,
   `rotation-from-vectors`.
6. [ ] Projection and reflection: `projection`, `proof-projection`, `product-from-projection`, `orthogonal`,
   `reflection`.
7. [ ] Part II: `projection-rejection-3d`, `proof-projection-3d`, `proof-cross`, `reflection-3d`,
   `frames-qr`, `proof-reciprocal-frame`.
8. [ ] Part III, all six pages. Delete the "names exchanged" notes where the input's name made them needed.
9. [ ] `reference-card`, the reference notebooks, Part IV prose, `proof-dependencies.dot`,
   `geometry-from-vectors` and `product-from-projection`'s `r(b − a; π/2)`, the remaining reference docs.
10. [ ] Re-run `discover.sh`; every remaining line is a recorded keep.

Each of steps 4 to 9 changes a page with its notebook (prose and input variable) and its figures together, since a page's symbols
must match its figure, and ends with `make format`, `make check-notebooks`, `make test` and `make docs`,
looking at the changed PDF pages. Equation labels keep their names. Lean theorem names do not change. No
`CHANGELOG.md` entry: no consumer-facing change.

## Open questions

None.

## History

All on 2026-12-01, in discussion with the maintainer (William Emerison Six <billsix@gmail.com>). Nothing in the book had
been changed.

1. **The request** (quoted above). The maintainer asked for a task, an opinion after reading the whole book, a plan, and
   a reference doc or `CLAUDE.md` rule. The agent read every page and searched the notebooks and figure scripts by
   pattern, and wrote `discover.sh` for the worklog. It found that destructured arguments were few but began at the
   reader's first function, and that the larger problem was the number of names for one role ("What the book does
   today"). It proposed the semicolon scheme and asked seven questions. One point differed from the request: the
   request wrote `r(theta; a, b)`, with the angle varying, while the book's rotation varies the vector, `r(x; θ)`. The
   scheme kept the book's, since either can be written and the semicolon says which.
2. **First answers.** The maintainer:
   - accepted `proj(x; a)`, but wanted `proj_a(x)` beside it wherever it is used, "because that's how most other books
     write it", and asked whether mathematics has a sign for two things defined to be the same;
   - chose vectors "from the start" in one dimension;
   - accepted the box "absolutely, unless there's some other way to do it better", and asked for a beginning chapter
     that explains the notation, why the input goes unnamed, and easy examples;
   - liked stating the input first, "let x = 1 * e_1 in, and then the expression", and asked if high-school books say
     that;
   - wanted the `e_1` axis "absolutely, everywhere", explained at the beginning too;
   - left Lean comments and docstrings alone.

   The agent compared the definition signs and recommended `≝`, found no better mark than the box, and drafted the
   notation chapter. On the wording, OpenStax's algebra books (searched in github.com/billsix/impo's checkouts) say
   "Evaluate … when"; "let … in" is the form of functional programming languages, so "Let … . Then …" was proposed. The
   answer about renaming the input in notebook Python ran into the evaluation answer, so it was asked again, with seven
   new questions.
3. **"your recommendation to all".** This settled `≝`, the evaluation wording, `x` in the notebooks' Python and the
   figure labels, the one school graph kept, the chapter's place, a second spelling for reflection but not for the
   rotation, and `x'_1`, `x'_2`. It also settled that both spellings appear at first use on each page, in each labelled
   equation and on the reference card; showing both on every line was rejected because it would double Part III's
   derivations.
4. **Both spellings once only.** The maintainer replaced that last point: show both where the operation is first
   introduced, say that `proj_a(x)` is the standard in mathematics books and that this book uses `proj(x; a)`
   throughout, and do the same for anything defined this way (scheme point 8). The agent's two readings, that Part III
   and the reference card do not repeat it, were reported and not objected to.
5. **Two other tasks were given a pointer here,** `tasks/one-dimension-teach-plotting-from-scratch.md` (it names `S_m` and
   `T_b`) and `tasks/bare-2d-bootstrap-pages.md` (its six pages are rewritten by step 8).
