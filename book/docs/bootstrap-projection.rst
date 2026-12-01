..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

Step 2: Projection, from Rotation
=================================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

The projection of :math:`\vec{\mathbf{x}}` onto :math:`\vec{\mathbf{a}}` is the part of :math:`\vec{\mathbf{x}}` along
the line through :math:`\vec{\mathbf{a}}`; the rejection is the part across it. Onto the :math:`\vec{\mathbf{e}}_1` axis both
are trivial: keep the first coordinate for the projection, the second coordinate for the rejection.
So rotate :math:`\vec{\mathbf{a}}` onto the :math:`\vec{\mathbf{e}}_1` axis, carrying :math:`\vec{\mathbf{x}}` along, read off the two
coordinates there, and rotate back.

.. figure:: _static/epix/boot-sp2.*
   :align: center
   :alt: the angle theta that a makes with the e1 axis

The rotation onto the :math:`\vec{\mathbf{e}}_1` axis
-----------------------------------------------------

Let :math:`\theta` be the angle of :math:`\vec{\mathbf{a}}` from the :math:`\vec{\mathbf{e}}_1` axis. Rotating by
:math:`-\theta` lays :math:`\vec{\mathbf{a}}` on the :math:`\vec{\mathbf{e}}_1` axis, and its cosine and sine are read off
:math:`\vec{\mathbf{a}}` itself:

.. math::

   \cos(-\theta) = \frac{a_1}{|\vec{\mathbf{a}}|}, \qquad \sin(-\theta) = -\frac{a_2}{|\vec{\mathbf{a}}|}.

Call that rotation :math:`\vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)`, from :math:`\vec{\mathbf{a}}`, to :math:`\vec{\mathbf{e}}_1`. By
:eq:`eq-bootstrap-rotation` it sends :math:`\vec{\mathbf{a}}` to :math:`|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1`, and its
inverse, the same rotation with the sine negated, sends it back.

.. figure:: _static/epix/boot-sp3.*
   :align: center
   :alt: x and a rotated so a lies on the e1 axis

The base case: onto the :math:`\vec{\mathbf{e}}_1` axis
-------------------------------------------------------

Projecting onto :math:`\vec{\mathbf{e}}_1` keeps the first coordinate, and rejecting from :math:`\vec{\mathbf{e}}_1` keeps the
second coordinate:

.. math::
   :label: eq-bootstrap-projection-base

   \operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{e}}_1) = x_1 * \vec{\mathbf{e}}_1, \qquad
   \operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{e}}_1) = x_2 * \vec{\mathbf{e}}_2.

These are the base cases: the general projection below is built from them, the way Step 1
builds the rotation by :math:`\theta` from the quarter turn.

The definition
--------------

The projection of :math:`\vec{\mathbf{x}}` onto :math:`\vec{\mathbf{a}}` and its rejection from
:math:`\vec{\mathbf{a}}` are the base cases :eq:`eq-bootstrap-projection-base`, done in
:math:`\vec{\mathbf{a}}`'s standard position:

.. math::
   :label: eq-bootstrap-projection-definition

   \begin{aligned}
   \operatorname{proj}(\Box; \vec{\mathbf{a}})
     &= \vec{\mathbf{r}}^{-1}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1) \circ \operatorname{proj}(\Box; \vec{\mathbf{e}}_1) \circ \vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1), \\
   \operatorname{rej}(\Box; \vec{\mathbf{a}})
     &= \vec{\mathbf{r}}^{-1}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1) \circ \operatorname{rej}(\Box; \vec{\mathbf{e}}_1) \circ \vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1).
   \end{aligned}

This is a fair definition because a rotation keeps lengths and angles (Step 1), and the part
of :math:`\vec{\mathbf{x}}` along :math:`\vec{\mathbf{a}}` depends on nothing else. When :math:`\vec{\mathbf{a}}` already
lies along :math:`\vec{\mathbf{e}}_1` the rotation does nothing, and
:eq:`eq-bootstrap-projection-definition` gives back the base cases.

.. figure:: _static/epix/boot-sp4.*
   :align: center
   :alt: in standard position, the projection is the first coordinate of x-prime and the rejection its second coordinate

The formula
-----------

Apply :eq:`eq-bootstrap-rotation` to :math:`\vec{\mathbf{x}}` with the cosine and sine above. The
rotated input, :math:`\vec{\mathbf{x}}' = \vec{\mathbf{r}}(\vec{\mathbf{x}}; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)`, has coordinates

.. math::
   :label: eq-bootstrap-projection-coordinates

   x'_1 = \frac{a_1 * x_1 + a_2 * x_2}{|\vec{\mathbf{a}}|}, \qquad
   x'_2 = \frac{a_1 * x_2 - a_2 * x_1}{|\vec{\mathbf{a}}|}:

:math:`\vec{\mathbf{x}}`'s coordinates in :math:`\vec{\mathbf{a}}`'s standard position, the signed lengths of
its projection onto :math:`\vec{\mathbf{a}}` and of its rejection. Keep :math:`x'_1 * \vec{\mathbf{e}}_1` and rotate
back. :math:`\vec{\mathbf{r}}^{-1}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)` sends :math:`\vec{\mathbf{e}}_1` to the unit vector
:math:`\vec{\mathbf{a}} / |\vec{\mathbf{a}}|`, so

.. math::
   :label: eq-bootstrap-projection

   \operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{a}}) = x'_1 * \frac{\vec{\mathbf{a}}}{|\vec{\mathbf{a}}|}
     = \frac{a_1 * x_1 + a_2 * x_2}{a_1^2 + a_2^2} * \vec{\mathbf{a}}.

The rejection keeps :math:`x'_2 * \vec{\mathbf{e}}_2` and rotates it back.
:math:`\vec{\mathbf{r}}^{-1}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)` sends :math:`\vec{\mathbf{e}}_2` to the unit vector
:math:`\vec{\mathbf{r}}(\vec{\mathbf{a}}; \pi/2) / |\vec{\mathbf{a}}|`, so

.. math::
   :label: eq-bootstrap-rejection

   \operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{a}}) = x'_2 * \frac{\vec{\mathbf{r}}(\vec{\mathbf{a}}; \pi/2)}{|\vec{\mathbf{a}}|}
     = \frac{a_1 * x_2 - a_2 * x_1}{a_1^2 + a_2^2} * \vec{\mathbf{r}}(\vec{\mathbf{a}}; \pi/2).

The two add back to :math:`\vec{\mathbf{x}}`,
:math:`\operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{a}}) + \operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{a}}) = \vec{\mathbf{x}}`,
because :math:`x'_1 * \vec{\mathbf{e}}_1 + x'_2 * \vec{\mathbf{e}}_2` was the whole rotated :math:`\vec{\mathbf{x}}`.

.. figure:: _static/epix/boot-sp5.*
   :align: center
   :alt: rotated back, the projection of x along a and the rejection across a

No dot product and no geometric product was used: only the rotation of Step 1. The
numbers :math:`a_1 * x_1 + a_2 * x_2` and :math:`a_1 * x_2 - a_2 * x_1` appearing on top
are where Steps 3 and 4 start.

The companion notebook works the construction for a set of vectors and draws each step;
a reader running it can change the vectors and rerun. It checks the base cases
:eq:`eq-bootstrap-projection-base` and the formulas :eq:`eq-bootstrap-projection` and
:eq:`eq-bootstrap-rejection`, for those vectors and with symbolic coordinates, and that
projecting twice changes nothing, that the rejection has no part along :math:`\vec{\mathbf{a}}`, and that the two
parts add back to :math:`\vec{\mathbf{x}}`.

Lean, in ``proofs/GacalcProofs/StandardPosition2D.lean``, where the input is named
``a`` and the constant ``b``:
``projectSP_eq_proj`` and ``rejectSP_eq_reject`` (the construction equals the projection
and rejection), ``proj_onto_x_axis`` and ``reject_onto_x_axis`` (the base cases
:eq:`eq-bootstrap-projection-base`: projecting onto the :math:`\vec{\mathbf{e}}_1` axis keeps the first coordinate,
rejecting from it keeps the second coordinate),
``proj_rotPlane_equivariant`` (rotating, then projecting, equals projecting, then rotating)
and ``unalignSP_alignSP`` (the rotation back undoes the rotation).

.. toctree::
   :maxdepth: 1

   notebooks/bootstrap-projection
