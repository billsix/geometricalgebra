# Book, Part I: four small additions the 2D notebook showed were missing

**Status:** done 2027-01-02 (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-02)

**Asked for by:** William Emerison Six <billsix@gmail.com>, 2026-12-26

**Source:** `tasks/archive/2026/12/26/everything-in-2d-and-the-book.md`, "Unit 2",
proposals 2, 4, 7 and 8; `tasks/review/2026/12/26/repo-review.md` §3.2 F20

**Commit:** `f9266111`

Comparing `notebooks/everything-in-2d.py` with the book gave four additions to Part I.
Each page's companion notebook checks what the page gained.

- **Rotations add their angles.** `book/docs/proof-rotate-from-a-to-b.rst` already
  derived it; it now names it and labels it `eq-rotations-add`, with the Lean theorem
  `rot_add` and the graph node `rotation_adds_angles`.
- **The plane's angle has a sign.** `book/docs/product-from-projection.rst` reads it
  from the dot product and the wedge's number (`eq-signed-angle`), between `-π` and `π`.
  The angle without a sign stays in `angle-in-any-dimension.rst`.
- **The rotor is an exponential.** `book/docs/geometric-product.rst` names it
  (`eq-rotor-exponential`, Lean `expBivector_eq_fullAngleRotor`), and
  `blade-square-sign.rst` refers to that equation. The notebook's check takes a positive
  angle, because `exp` measures the area's size and sympy keeps `|θ|` for a symbol whose
  sign it does not know.
- **Operations on a general element.** `book/docs/defining-g2.rst` has four short
  sections: one grade at a time, the reverse, the size, and the inverse. The last says
  that reverse over size squared is the inverse of a vector, a bivector or a versor, and
  not of `1 + e_1`.

**Checked:** the format gate, the fast tests, the notebook type check, the proof graph,
the companion notebooks, and the book's web and PDF builds.

## Decision

`rotation_adds_angles` stays on `proof-rotate-from-a-to-b`, where it is derived, and no
page moves (William Emerison Six <billsix@gmail.com>, 2027-01-02).
