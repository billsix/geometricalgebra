..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

Which Result Builds on Which
============================

The graph on the first page has one box per page. This one has one box per result, and the
last line of each box names the page that proves it. A solid arrow from one box to another
means the second result is built from the first: its construction uses it. A dashed arrow means
the second is only checked against the first, the way a page compares its answer with gacalc's.
Every arrow is drawn here, even one that a longer path also implies.

.. graphviz:: proof-dependencies.dot

What each result needs
----------------------

Every result, in the order the book teaches them, with the page that proves it. *Built from*
lists the solid arrows into the result, and *checked against* the dashed ones. Every result is
built only from results above it in this list. *Lean* names the theorems that state the result,
in the repository's ``proofs/GacalcProofs/`` (https://github.com/billsix/geometricalgebra).

.. include:: _generated/proof-dependencies-needs.inc

Proved in Lean, with no box
---------------------------

The Lean proofs also prove results that no page teaches as a result of its own. They have no box,
because the graph follows the book. Each file below is in ``proofs/GacalcProofs/``.

- ``G1.lean``: the algebra of a line, the one-dimensional form of every construction.
- ``Lagrange.lean``: :math:`|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2 = (\vec{\mathbf{a}} \cdot \vec{\mathbf{b}})^2 + |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|^2`.
  The angle page uses its 𝒢ₙ form, ``lagrange`` in ``Gn.lean``.
- ``Trig.lean``, ``TrigEquiv.lean`` and ``StudentTrigForms.lean``: the cosine and sine between
  two vectors defined from the dot and the wedge, shown equal to the angle of a rotation, and
  results restated with them.
- ``Measures.lean``: area and volume as the size of a wedge.
- ``VolumeChange2D.lean``: what the preview page shows with numbers, proved.
- ``Sandwich.lean``: the versor sandwich :math:`R * \vec{\mathbf{x}} * R^{-1}` keeps lengths and angles.
- ``Versor2D.lean``, ``Rotation3D.lean``, ``Rotor.lean`` and ``ProjectionRotation3D.lean``: the
  rotation from one vector to another built as a sandwich, in the plane and in space, with no
  angle.
- ``PlaneRotation3D.lean``: rotation by an angle in a plane in space, by the half-angle rotor.
- ``Exp.lean``: the exponential of a bivector is a rotor.
- ``GradeProjection.lean``, ``Contractions.lean`` and ``GeneralInverse.lean``: the grade
  selector, the contractions and the general inverse.
- ``Predicates3D.lean``: the parallel and perpendicular tests in space.
- ``MathlibBridge.lean``, ``GnMathlibBridge.lean`` and ``GnG2G3.lean``: the from-scratch algebras
  agree with Mathlib's and with each other.
