# Evaluate the plan for the 2D notebook

Done 2026-12-25, by Claude Fable 5.2, which wrote neither the notebook's first version
nor its plan.

The maintainer asked for a fresh reading of
`tasks/archive/2026/12/25/everything-in-2d-notebook.md` (the plan for the second pass of
`notebooks/everything-in-2d.py`) against his request: a plot for most things and a proof
of everything, for a reader who already knows the material. Before the reading started
he added two things (William Emerison Six <billsix@gmail.com>, 2026-12-25): QR and the
reciprocal frame go in, and each claim gets a derivation as well as a symbolic check.

## What was done

- The notebook was read in full, then the plan, then the theorem names of the 2D Lean
  files in `proofs/GacalcProofs/`, the outlines of `notebooks/frame-qr-2d.py`,
  `notebooks/reference-reciprocal-frame.py` and `notebooks/proof-reciprocal-frame.py`,
  and the section headings of the book's 2D pages.
- The plan was corrected in place. Its section "What the evaluation found" lists the
  gaps; "Decisions of the evaluation" records the answers to its three old questions,
  which the maintainer had left to the evaluator; its "Open questions" hold the four
  decisions that are the maintainer's.
- The notebook and its figures were not edited. Nothing was run: the corrections are
  mathematics checked by hand against the notebook's definitions.

## The verdict

The order and most of the proof ideas held. The plan could not have produced a proof of
everything as written, for four reasons: perpendicular and angle were used before
anything defined them; rotation by an angle was missing though three derivations need
it; the split of a vector into a part along `a` and a part across was never shown to be
the only one; and the product of more than two vectors was presented as a consequence
when it is a definition. Seven claims made in passing had no row. QR turned out to cost
little, since its triangle is the frame turned to `e_1`, which the notebook already
computes.
