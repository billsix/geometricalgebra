# How the book writes functions: `y = f(x; constants)`

**Reference document.** States how a function is written wherever a reader sees math:
book pages, notebook prose, figure labels, reference docs. Set by William Emerison Six
<billsix@gmail.com>, 2026-12-01; the reader's own explanation is
`book/docs/notation.rst`. Not Python library code, Python docstrings or Lean doc
comments, except the labels gacalc's functions print (below). Why and how it was
decided: `tasks/archive/2026/12/01/function-notation-general-input-x.md`.

## The rules

01. **The input is `x`, the output `y`,** bold with an arrow when they are vectors
    (`\vec{\mathbf{x}}`). Coordinates are plain: `x_1`, `x_2`. One name per role, as in
    high school, so a reader is not tracking letters.
02. **Left of the semicolon varies, right of it is held constant:**
    `y = f(x; m, b) = m * x + b`. The same formula may vary something else: `r(x; θ)`
    turns every vector by one angle, `r(θ; x)` would trace a circle.
03. **An argument is one name,** never a sum of basis vectors (`f(x_1 * e_1)`,
    `f(1 * e_1)`). Coordinates go on the right-hand side. Another named vector as the
    input, `proj(b; a)`, and nesting, `f(g(x))`, are fine. A basis vector may be a
    constant: `proj(x; e_1)`.
04. **To evaluate, say what the input is first:** "Let `x = 1 * e_1`. Then
    `f(x; m, b) = …`", never `f(e_1; …)`.
05. **Constants are vectors where the operation is about vectors,** from before to:
    `r(x; a, b)` is the rotation from `a`'s direction to `b`'s. In one dimension `x` and
    `b` are both vectors.
06. **A function named without its input has an empty box** (`\Box`): `proj(□; a)`.
    Compose with `∘`, right to left, and write an undo-step as the inverse of the step
    it undoes: `proj(□; a) = r⁻¹(□; a, e_1) ∘ proj(□; e_1) ∘ r(□; a, e_1)`. Never a
    raised dot for the box; it is the dot product.
07. **A usual spelling that differs is shown once,** on the page that introduces the
    operation, with the sentence "Most mathematics books write … This book writes …
    throughout." `proj(x; a) ≝ proj_a(x)` and `rej` in `projection`,
    `ref(x; a) ≝ ref_a(x)` in `reflection`, `f(x; m, b) ≝ f(x)` in `notation`.
    Everywhere else, only the book's spelling.
08. **`≝` (`\overset{\text{def}}{=}`) joins two names for one thing; `=` is a result.**
09. **Axes are the `e_1` axis, the `e_2` axis;** "first coordinate", "second
    coordinate". The one exception is the school graph of `y = m * x + b` in
    `one-dimension` (`line_scene.graph_paper_scene`). Python's `.x`, `.y` stay.
10. **It stops at functions.** `a * b`, `a · b`, `a ∧ b`, the ends of a segment and the
    corners of a triangle are vectors on equal terms, and keep their letters. The dual,
    the inverse and the reverse are marks on a value (`a^*`, `a⁻¹`), not functions with
    constants.

## The functions

| Written | Is | gacalc |
| -- | -- | -- |
| `s(x; m)` | `m * x` | `uniform_scale(m=m)` |
| `t(x; b)` | `x + b` | `translate(b=b)` |
| `f(x; m, b)` | `m * x + b`, `f(□; m, b) = t(□; b) ∘ s(□; m)` | `translate(b=b) @ uniform_scale(m=m)` |
| `r(x; θ)` | `cos(θ) * x + sin(θ) * r(x; π/2)` | `Vector.rotate(θ)` |
| `r(x; a, b)` | the rotation from `a`'s direction to `b`'s | `rotation_from_to(a, b)` |
| `proj(x; a)`, `rej(x; a)` | base case `proj(x; e_1) = x_1 * e_1` | `x.projected_onto(a)` |
| `ref(x; a)`, `ref(x; B)` | `proj − rej`; base case `ref(x; e_1) = x_1 * e_1 − x_2 * e_2` | `x.reflected_across(a)` |
| `f(x; a_1, …, a_n)` | `x_1 * a_1 + … + x_n * a_n`, the frame's map | `Frame.to_invertible_function()` |
| `p(x; m, b)` | `x + f(x; m, b) * (e_1 * e_2)`, a plotted point |  |

`r` is bold with an arrow (`\vec{\mathbf{r}}`). A rotated input is `x'`, its along and
across lengths `x'_1`, `x'_2`; with the input `b`, they are `b'`, `b'_1`, `b'_2`.

## In notebooks and figures

A companion notebook's input variable is `x`, with coordinates `x_1`, `x_2`, and its
figures label it so. A reference notebook, which has both dimensions, names the plane's
input `x` and space's `x_space` (Python cannot rebind one name to two types); both are
written `x` in the math. A plot point is `P_X`.

## The labels gacalc prints

A function's `latex_repr` / `latex_repr_inv`, shown as a notebook cell's output and in
figure captions, follows these rules too (William Emerison Six <billsix@gmail.com>,
2026-12-01; record:
`tasks/archive/2026/12/01/composition-captions-use-function-notation.md`). Every label
is built by `gacalc.functions.function_label(name, constants, inverse=False)`:
`t(\Box; b)`, `s(\Box; m)`, `\vec{\mathbf{r}}(\Box; a, b)` (`functions.ROTATION_NAME`),
`\operatorname{proj}`, `\operatorname{rej}`, `\operatorname{ref}`, and
`f(\Box; v_1, …, v_n)` for a frame. A constant prints as its value, since gacalc does
not know the name a page gives it; a caption that gets too long is passed by hand. An
inverse is the name raised to `-1` with the same constants, except that `translate` and
the scales print the inverse a reader computes, `t(\Box; -b)` and
`s(\Box; \frac{1}{m})`. `plane_rotation`'s label hooks let a caller print its own.

Lean's theorems keep their own names. Several project `a` onto `b`; a page citing one
says "the input is named `a` and the constant `b`".
