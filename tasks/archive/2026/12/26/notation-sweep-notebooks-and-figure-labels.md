# Notation slips and developer text on reader pages

**Completed:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.6, §3.7, §3.8 F22 F23

## What was done

The notation slips the review listed in notebooks and figure labels were fixed by hand,
and the reader pages no longer point at files under `tasks/` or `tests/`. The maintainer
approved the task on 2026-12-26 with "go with your recommendations".

## Notation (§3.6)

- **Parentheses for application:** the product triangle's labels in
  `src/gacalc/epixscene/frame_scene.py` (drawn on three reference pages), and the prose
  of `reference-dot-product.py`, `reference-wedge-product.py`,
  `reference-geometric-product.py` and `displayrotations.py`, where the identity now
  names its angle.
- **A star for every product:** the same three labels, the cross-product components and
  the exponent in `displayrotations.py`, three labels in `displaygraded.py`, one in
  `displayvectorcalc.py`, and `book/figures/epix/rotate_ab_step3.py`.
- **Planes named by their two basis vectors:** "the plane of e_1 and e_2" in
  `displaymv.py` (4), `displayg3.py` (2) and `displaytransforms.py` (1), where two basis
  vectors stood side by side.
- **An argument is one name, and a label carries its constants:** `notation.py` (`f(x)`
  for the vector `x`), `vector-addition.py` (`T_b` and its inverse), and the rotation
  from `a` to `b` in `rotate.py`, `proof-rotate-from-a-to-b.py` and
  `bootstrap-rotation-from-projection.py`.
- **No school names for axes and planes:** `proof-projection-3d.py`'s opening, its
  coordinate `x'_1` (it had `x`, the vector's name), and the rotations `R_12`, `R_13`
  and `R_23` there and in `proof-cross.py`. Neither book page used the old names.
- **Unit vectors take a hat:** `u_1` and `u_2` in the figures of
  `src/gacalc/epixscene/figures/frame_qr_2d.py` and the prose of `frame-qr-2d.py`.
- **The page title** `One Dimension: m * x + b` (`book/docs/one-dimension.rst`), with
  the three places that quote it.

## Developer text (§3.7)

Pointers to `tasks/reference/` and `tests/` were removed from nine notebooks and two
book pages; where the sentence said something the reader needs, it now says it without
the path. The dated note in `displayvectorcalc.py`, the history in `displaygraded.py`
and a developer comment in `displayrotations.py` went too. One pointer stays, in an rst
comment of `book/docs/frames-qr.rst` that is not rendered.

## Method and checks

- `tasks/adhoc/notation-sweep-notebooks-and-figure-labels/discover.sh` listed the
  candidates (`data/sites.txt`, 52 lines); run again after the fixes it lists only the
  rst comment. Its pattern for juxtaposed basis vectors found nothing, so those sites
  were found from the review's list and a second grep.
- The 21 notebooks that changed were each run start to finish in the container.
- `pytest -m "not slow"`, `basedpyright notebooks` and the format gate passed.
- Not looked at: the three reference pages' triangle with its new labels, and the frame
  figures' hats. `make docs` is owed once before the branch is merged.

## Left

Added to `tasks/low-code-cleanups-and-licence-headers.md`: the §3.8 items (code rules in
explorations, notebook against page, stale cross-references, damaged Markdown,
`README.md`) and the book-prose items of §3.6, which the maintainer's voice pass over
the book may rewrite anyway.
