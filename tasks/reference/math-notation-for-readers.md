# Math notation for readers: parentheses apply, `*` multiplies, every angle is named

The rules for every place a reader sees math, in full, with their reasons and
exemptions. `CLAUDE.md` holds the short form. The sweep that first applied them is
`tasks/archive/2026/10/09/math-notation-parens-star-named-angles.md`.

Three rules for every place a reader sees math — book prose and figure labels, book and
demo notebooks, Python docstrings (hand-written and the generator's
`CUSTOM_METHOD_DOCS`), Lean doc comments, reference docs, README (William Emerison Six
<billsix@gmail.com>, 2026-10-08/09; the sweep that applied them is
`tasks/archive/2026/10/09/math-notation-parens-star-named-angles.md`):

<!-- notation-rule: begin -->  (the sweep codemod skips this span: it quotes the rejected forms)

- **Parentheses show function application, never multiplication** — `cos(θ)`,
  `\cos(\theta)`, not `cos θ` / `\cos\theta`. A reader from precalculus reads `cos θ` as
  a product.
- **Every multiplication has an explicit `*`, scalar or geometric** —
  `r * (cos(θ), sin(θ))`, `|a| * |b| * sin(θ)`, `\cos(\theta) * \vec{\mathbf{a}}`,
  `\vec{\mathbf{a}} * \mathbf{e}_{12}`, `e_1 * e_2 * e_1`. Juxtaposition never means a
  product where a reader sees math, so the typeset math reads exactly like the code,
  where `*` *is* the geometric product (Operators above). In LaTeX the symbol is a
  **literal `*`** in math mode — not `\ast`, not `\cdot` (the dot product), not `\times`
  (the cross product).
- **Every angle is named** — `sin(θ) = y/r`, `(cos(θ) = c, sin(θ) = s)`, `cos(θ) = 0`;
  never `sin = y/r`, `(cos = c, sin = s)`, `cos = 0`.
- **Typeset LaTeX writes vectors the way gacalc's output does** (`blade_latex` in
  `src/gacalc/base.py`): a vector `\vec{\mathbf{a}}`, a unit vector `\hat{\mathbf{a}}`,
  a basis vector `\vec{\mathbf{e}}_1`. A blade of grade 2 or more that is a **value** is
  written as the product of its basis vectors,
  `y * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2` (`1 * …` when it stands alone, as in
  `I = 1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2`), parenthesized after a vector,
  `\vec{\mathbf{a}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)`, so the reader sees
  what it is (William Emerison Six <billsix@gmail.com>, 2026-11-22). The one bold
  `\mathbf{e}_{12}` stays where it **names** the blade: where a page introduces it
  (`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 = \mathbf{e}_{12}`, "call it"), as a plane's
  name ("the `\mathbf{e}_{12}` plane") or a subscript (`proj_{\mathbf{e}_{12}}`), in a
  figure label, and where the text points at gacalc's printed output. The plane
  `\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_1` is written as that product, since gacalc's
  `e_13` is its negative. Scalars, coordinates (`a_1`), angles, and capital multivectors
  and rotors (`R`, `B`) stay plain. This covers book pages, the Markdown of every
  notebook (the book's and the demo notebooks under `notebooks/` alike) and figure
  labels (William Emerison Six <billsix@gmail.com>, 2026-11-17). Put the accent outside
  the bold, `\vec{\mathbf{a}}`: lualatex draws `\mathbf{\vec{a}}`'s arrow from the bold
  text font, as a garbled glyph. Spell it out: Jupyter does not see Sphinx's MathJax
  macros. Python docstrings and Lean comments are plain text and keep `e_1`.
- **In Lean doc comments the star carries no surrounding spaces** — `|a|*|b|`, `R*v*R̃`,
  `a₁*b₂ − a₂*b₁` — so multiplication visually binds tighter than `+`/`−` (with spaces,
  `a₁ * b₂-a₂ * b₁` reads as if the minus bound tighter; those comments are pure
  monospace prose-math). **Everywhere else keeps the spaced `a * b`**, on purpose: LaTeX
  math (book pages, MathJax notebooks) is *rendered*, so source spacing is ignored and
  `*`/`−` get equal operator spacing however you type it; and Python docstring math
  doubles as copyable code, where `2 * e_1` / `translate(b=3 * e_1)` is correct PEP 8
  and `2*e_1` would read as bad Python. Lean *code* keeps the language's own spacing.

**The middle dot is the dot product, never a multiplication to mark.** `a·b`, `u·v`,
`(v·d / d·d)`, and the Hestenes plane projection `(c·B)B⁻¹` keep the dot. A versor
identity such as `R = b * a + |a| * |b|` or `R * a = |a| * h` takes the star because its
Lean statement is `mul` (the geometric product); written `b·a` it reads as a dot product
one line away from a real one. The `∗` scalar-product symbol in `base.py` docstrings
(`Ã ∗ B`) is a third thing and stays.

**Exempt**, because the form is dictated from outside: Lean *code* (`Real.cos θ` is the
language's application syntax; doc comments are not exempt), Python code
(`sympy.cos(theta)` already applies with parentheses; a Python local named `cos` is a
name, not notation), and doctest lines. Juxtaposition also survives, on purpose, where
it is not a product being written: a **quotation of the reader's prior notation**
(`a i + b j`, `(x + 2)(x + 3)`).

**A doc that quotes a rejected spelling on purpose** — these rule paragraphs do — fences
the span with `<!-- notation-rule: begin -->` / `<!-- notation-rule: end -->` so a
re-sweep skips it.

<!-- notation-rule: end -->
