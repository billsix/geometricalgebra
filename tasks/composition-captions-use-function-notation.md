# Function captions printed by gacalc follow the book's notation

**Status:** ready — the three questions were answered 2026-12-01 (see "Decisions"); not started
**Priority:** 4
**Difficulty:** 4
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task for the composition captions")
**Source:** `tasks/archive/2026/12/01/function-notation-general-input-x.md` ("Not changed: the library")

## BLUF

The book writes `t(□; b)`, `r(□; a, b)` and `proj(□; a)`, but a gacalc function prints itself the old way: `T_{b}`,
`R_{a}^{b}`, `P_{a}`. The book's notebooks display those strings, as a cell's output and as a figure's caption, so a
reader of `relative-graph-paper` sees `T_{…} ∘ R_{…}^{…}` under prose that says `t(□; b) ∘ r(□; θ)`. Done = the open
questions are answered, every label gacalc builds follows `tasks/reference/function-notation.md`, the tests that pin
labels are updated, and the book shows one notation.

## Context

Read first: `tasks/reference/function-notation.md`; `src/gacalc/functions.py` (`latex_repr`, `latex_repr_inv`, `compose`,
which joins the labels with `\circ`); `tasks/reference/design-decisions.md`, "`plane_rotation` keeps callable label
hooks".

**The earlier decision.** The notation task left the library alone (William Emerison Six <billsix@gmail.com>,
2026-12-01). That was about library code and docstrings; these labels are strings a reader sees. This task asks whether
they are an exception (question 1).

**Where the labels are built** (2026-12-01):

| Function | File | Label | Inverse's label | Would become |
|---|---|---|---|---|
| `translate` | `transforms.py` | `T_{b}` | `T_{-b}` | `t(□; b)` |
| `uniform_scale` | `transforms.py` | `S_{m}` | `S_{1/m}` | `s(□; m)` |
| `scale_non_uniform` | `transforms.py` | `S_{m_1,m_2}` | reciprocals | `s(□; m_1, m_2)` |
| `plane_rotation`, `bivector_rotation` | `transforms.py` | `R_{θ}`, or the caller's hook | hook | `r(□; θ)` |
| `versor_rotation` | `transforms.py` | `R` | `R^{-1}` | `r(□; a, b)` |
| `rotation_from_to` | `standardposition.py` | `R_{a}^{b}` | `R_{b}^{a}` | `r(□; a, b)` |
| `rotate_90_degrees` | `tools/gen_specialized.py` | `R_{\pi/2}` | `R_{-\pi/2}` | `r(□; π/2)` |
| `project` | `base.py` | `P_{a}` | | `proj(□; a)` |
| `reject` | `base.py` | `P^{\perp}_{a}` | | `rej(□; a)` |
| `reflect` | `base.py` | `\mathrm{refl}_{a}` | same | `ref(□; a)` |
| the line and plane projections | `transforms.py` | `P_{a}` | `P_{a}^{-1}` | `proj(□; a)` |
| the line and plane rejections | `transforms.py` | `R_{a}` | `R_{a}^{-1}` | `rej(□; a)` |
| `Frame.to_invertible_function` | `frame.py` | `F` | `F^{-1}` | `f(□; v_1, …, v_n)` |
| `identity` | `base.py`, `functions.py` | `I` | `I` | unchanged |

`R` is used for both a rotation and a rejection today, so the two print alike apart from the subscript.

**Who sees them:** `notebooks/one-dimension.py`, `plotting-a-table.py`, `proof-projection.py`, `product-from-projection.py`
and `relative-graph-paper.py` display a function as a cell's output (the last also passes `_repr_latex_()` as a figure
caption). So do the explorations `displaytransforms.py`, `displayg2transforms.py` and
`displaygraded.py` (figure titles). `displaygraded.py` passes its own label, already `proj(□; B)`.

**Tests that pin a label:** `tests/test_rotate_90_degrees.py`, `tests/test_transforms.py` (`P_{B}`, `S_{\frac{1}{2}}`).
`tests/test_plane_rotation.py` pins the hooks, which stay.

**Consumers:** `latex_repr` is a public field. modelviewprojection overrides `plane_rotation`'s labels through the hooks
(`design-decisions.md`); whether it shows any default label was not checked, since it is not mounted here.

## Plan

1. [x] Answer the open questions; record them here (Decisions).
2. [ ] Change the labels in `transforms.py`, `standardposition.py`, `base.py`, `frame.py` and the generator. One small helper
   that joins a name and its constants, if it removes repetition.
3. [ ] Update the pinned tests, and the docstring examples that print a label. `CHANGELOG.md`, `[Unreleased]`, "Changed".
4. [ ] Look at the captions: the longer labels must fit the figures of `relative-graph-paper`, where a symbolic `b` prints
   as a sum, and the matplotlib titles of the explorations.
5. [ ] `make format`, `make check-generated`, `make check-regions`, `make check-notebooks`, `make test`, `make docs`.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-01: "your recommendation to all")

1. **The labels gacalc prints change,** as an exception to "the library stays as it is": a reader sees them, and only
   strings change. Library code and docstrings otherwise stay as they are.
2. **A label prints its constants' values,** as now (`t(□; b_1 e_1 + b_2 e_2)`). gacalc builds the label from the value
   and does not know the name `b`; a caption that gets too long is passed by hand.
3. **A rotation's undo prints as the inverse,** `r⁻¹(□; a, b)`, not with its constants exchanged (rule 6 of
   `tasks/reference/function-notation.md`). `t(□; −b)` and `s(□; 1/m)` stay as they are, since those are the inverses a
   reader computes.

## Open questions

None open.
