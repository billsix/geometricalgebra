# Function captions printed by gacalc follow the book's notation

**Status:** done 2026-12-01

**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task for the
composition captions")

**Source:** `tasks/archive/2026/12/01/function-notation-general-input-x.md` ("Not
changed: the library")

## What was done

Every label a gacalc function prints (`latex_repr`, `latex_repr_inv`, so
`_repr_latex_()` and composed captions) now follows
`tasks/reference/function-notation.md`. A new helper,
`gacalc.functions.function_label(name, constants, inverse=False)`, builds
`name(\Box; c_1, …)`, or `name^{-1}(\Box; …)` for the inverse; `functions.ROTATION_NAME`
is `\vec{\mathbf{r}}`. The rules for printed labels are now a section of that reference
doc, "The labels gacalc prints".

| Function | Was | Is |
| -- | -- | -- |
| `translate` | `T_{b}`, `T_{-b}` | `t(\Box; b)`, `t(\Box; -b)` |
| `uniform_scale`, `scale_non_uniform` | `S_{m}`, `S_{\frac{1}{m}}` | `s(\Box; m)`, `s(\Box; \frac{1}{m})` |
| `rotation_from_to` | `R_{a}^{b}`, inverse `R_{b}^{a}` | `\vec{\mathbf{r}}(\Box; a, b)`, `\vec{\mathbf{r}}^{-1}(\Box; a, b)` |
| `versor_rotation` | `R`, `R^{-1}` | as `rotation_from_to` |
| `plane_rotation`, `bivector_rotation` (default) | `R_{theta}`, `R_{-(theta)}` | `\vec{\mathbf{r}}(\Box; \theta)`, its inverse (`sympy.latex` of the angle) |
| `g2.rotate_90_degrees()` (generator) | `R_{\pi/2}`, `R_{-\pi/2}` | `\vec{\mathbf{r}}(\Box; \pi/2)`, its inverse |
| `project`, `reject`, `reflect` | `P_{a}`, `P^{\perp}_{a}`, `\mathrm{refl}_{a}` | `\operatorname{proj}`, `\operatorname{rej}`, `\operatorname{ref}` `(\Box; a)` |
| the line and plane maps (`transforms` and the generated `Vector` methods) | `P_{a}`, `R_{a}`, with `^{-1}` | `\operatorname{proj}`, `\operatorname{rej}`, inverse raised |
| `Frame.to_invertible_function` | `F`, `F^{-1}` | `f(\Box; v_1, …, v_n)`, its inverse |

`identity` keeps `I`; `plane_rotation`'s label hooks are unchanged. Also changed: the
two tests that pin a label, the `displayrotations` exploration's hand-made labels, the
`rotation_from_to` and `plane_rotation` docstrings that state the label, `CHANGELOG.md`
(`[Unreleased]`, "Changed", marked breaking), and the notation sections of `CLAUDE.md`
and the reference doc.

**matplotlib.** `make docs` then failed in `displayg2transforms`: matplotlib's mathtext
has no `\Box` (nor `\square`). The labels kept `\Box`, as the book writes it, and
`nbplotutils.mathtext_title` swaps in the Unicode `□` for the 11 plot titles of
`displaytransforms` and `displayg2transforms`. ePiX captions go through LaTeX and take
the label as it is (checked in `relative-graph-paper`). The maintainer then asked for
`tasks/archive/2026/12/01/port-explorations-to-epix.md`, which moves those plots to ePiX
and removes the helper.

Gates, in the image: `make format`'s steps clean; 1441 tests passed (3 skipped, slow
ones deselected); the generator deterministic; doc-region markers OK; pyright over
`notebooks/` 0 errors; `make docs` built HTML and PDF with no equation or table past the
margin. A `relative-graph-paper` caption and a `displaytransforms` title were looked at.
The PDF log has 151 "Missing character U+007F in FreeSerif/B" warnings from bold
small-caps headings; the change does not touch headings, so they are most likely older,
but they were not compared against a build of `master`.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-01: "your recommendation to all")

1. **The labels gacalc prints change,** as an exception to "the library stays as it is":
   a reader sees them, and only strings change.
2. **A label prints its constants' values** (`t(□; b_1 e_1 + b_2 e_2)`): gacalc does not
   know the name `b`; a caption that gets too long is passed by hand.
3. **A rotation's undo prints as the inverse,** `r⁻¹(□; a, b)`, not with its constants
   exchanged. `t(□; −b)` and `s(□; 1/m)` stay, since those are the inverses a reader
   computes.
