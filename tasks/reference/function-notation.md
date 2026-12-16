# How the book writes functions: constants as subscripts, `T_b(x)`

**Reference document.** States how a function is written wherever a reader sees math:
book pages, notebook prose, figure labels, reference docs, and the labels gacalc's
functions print. Not other Python library code, Python docstrings or Lean doc comments.
The reader's own explanation is `book/docs/notation.rst`. Set by William Emerison Six
<billsix@gmail.com>, 2026-12-01 (`f(x; constants)`), and changed by him on 2026-12-10
back to subscript constants, keeping the rest. Records:
`tasks/archive/2026/12/01/function-notation-general-input-x.md` (the input `x`, no
destructured arguments, the `e_1` axis) and
`tasks/archive/2026/12/10/function-notation-back-to-subscript-constants.md` (the
subscripts).

## The rules

01. **What a function holds constant is a subscript on its name** (a rotation from one
    direction to another adds a superscript): `S_m(x) = m * x`, `T_b(x) = x + b`,
    `R_θ(x)`, `R_a^b(x)` (from `a`'s direction to `b`'s), `proj_a(x)`. The parentheses
    hold what varies.
02. **Compose with `∘`, right to left, on the bare names:** `f = T_b ∘ S_m`,
    `proj_a = (R_a^{e_1})⁻¹ ∘ proj_{e_1} ∘ R_a^{e_1}`. A function named without its
    input is its name and subscripts alone; there is no empty box. An undo-step is the
    inverse of the step it undoes, raised to `-1`: `T_3⁻¹ = T_{-3}`, `(R_a^b)⁻¹`.
03. **The input is `x`, the output `y`,** bold with an arrow when they are vectors
    (`\vec{\mathbf{x}}`). Coordinates are plain: `x_1`, `x_2`. One name per role, as in
    high school, so a reader is not tracking letters.
04. **An argument is one name,** never a sum of basis vectors (`f(x_1 * e_1)`,
    `f(1 * e_1)`). Coordinates go on the right-hand side. Another named vector as the
    input, `proj_a(b)`, and nesting, `T_b(S_m(x))`, are fine. A basis vector may be a
    constant: `proj_{e_1}(x)`.
05. **To evaluate, say what the input is first:** "Let `x = 1 * e_1`. Then `f(x) = …`",
    never `f(e_1)`.
06. **Constants are vectors where the operation is about vectors,** from before to:
    `R_a^b` is the rotation from `a`'s direction to `b`'s. In one dimension `x` and `b`
    are both vectors.
07. **Projection goes one way everywhere:** `x` onto `a`, `proj_a(x)`.
08. **Axes are the `e_1` axis, the `e_2` axis;** "first coordinate", "second
    coordinate". The one exception is the school graph of `y = m * x + b` in
    `one-dimension` (`line_scene.graph_paper_scene`). Python's `.x`, `.y` stay.
09. **The book writes the usual spelling,** so it shows no second one and uses no
    definition sign (`≝`); a plain `=` is a result.
10. **It stops at functions.** `a * b`, `a · b`, `a ∧ b`, the ends of a segment and the
    corners of a triangle are vectors on equal terms, and keep their letters. The dual,
    the inverse and the reverse are marks on a value (`a^*`, `a⁻¹`), not functions with
    constants. The "one-input machine" `□ + b` of `vector-addition`, which turns the
    two-input sum into a function, keeps its box: it is the step before the name `T_b`.

## The functions

| Written | Is | gacalc |
| -- | -- | -- |
| `S_m(x)` | `m * x` | `uniform_scale(m=m)` |
| `T_b(x)` | `x + b` | `translate(b=b)` |
| `S_{m_1, m_2}(x)` | `m_1 * x_1 * e_1 + m_2 * x_2 * e_2`; `S_m = S_{m, m}` | `scale_non_uniform(m_1, m_2)` |
| `H_k(x)` | `x + k * x_2 * e_1`, a shear | none: the preview notebook's own `shear(k)` |
| `f(x)` | `m * x + b`, `f = T_b ∘ S_m` | `translate(b=b) @ uniform_scale(m=m)` |
| `R_θ(x)` | `cos(θ) * x + sin(θ) * R_{π/2}(x)` | `Vector.rotate(θ)` |
| `R_a^b(x)` | the rotation from `a`'s direction to `b`'s | `rotation_from_to(a, b)` |
| `proj_a(x)`, `rej_a(x)` | base case `proj_{e_1}(x) = x_1 * e_1` | `x.projected_onto(a)` |
| `ref_a(x)`, `ref_B(x)` | `proj − rej`; base case `ref_{e_1}(x) = x_1 * e_1 − x_2 * e_2` | `x.reflected_across(a)` |
| `f(x)` (a frame's map) | `x_1 * a_1 + … + x_n * a_n` | `Frame.to_invertible_function()` |
| `p(x)` | `x + f(x) * (e_1 * e_2)`, a plotted point |  |

`R` is plain, like `T` and `S`. A rotated input is `x'`, its along and across lengths
`x'_1`, `x'_2`; with the input `b`, they are `b'`, `b'_1`, `b'_2`.

## In notebooks and figures

A companion notebook's input variable is `x`, with coordinates `x_1`, `x_2`, and its
figures label it so. A reference notebook, which has both dimensions, names the plane's
input `x` and space's `x_space` (Python cannot rebind one name to two types); both are
written `x` in the math. A plot point is `P_X`.

## The labels gacalc prints

A function's `latex_repr` / `latex_repr_inv`, shown as a notebook cell's output and in
figure captions, follows these rules too. Every label is built by
`gacalc.functions.function_label(name, constants, superscript=None, inverse=False)`:
`T_{b}`, `S_{m}`, `R_{\theta}`, `R_{a}^{b}` (`functions.ROTATION_NAME` is `R`),
`\operatorname{proj}_{a}`, `\operatorname{rej}_{a}`, `\operatorname{ref}_{a}`, and
`f_{v_1, …, v_n}` for a frame. A constant prints as its value, since gacalc does not
know the name a page gives it; a caption that gets too long is passed by hand. An
inverse is raised to `-1` with the same constants, `R_{\theta}^{-1}`,
`(R_{a}^{b})^{-1}`, except that `translate` and the scales print the inverse a reader
computes, `T_{-b}` and `S_{\frac{1}{m}}`. `plane_rotation`'s label hooks let a caller
print its own.

Lean's theorems keep their own names. Several project `a` onto `b`; a page citing one
says "the input is named `a` and the constant `b`".
