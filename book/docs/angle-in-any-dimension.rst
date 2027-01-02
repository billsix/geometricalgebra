..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

The Angle Between Two Vectors, in Any Number of Dimensions
==========================================================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending. The companion
   notebook is runnable, and the Lean theorems cited are machine-checked.

In the plane, :doc:`product-from-projection` read the two parts of the product of two vectors as
lengths. The dot product is :math:`|\vec{\mathbf{a}}|` times how far :math:`\vec{\mathbf{b}}`
reaches along :math:`\vec{\mathbf{a}}`, and the wedge is :math:`|\vec{\mathbf{a}}|` times how far it
reaches across. With :math:`\theta` the angle between the two vectors, :eq:`eq-angle-measure` wrote
those reaches as :math:`|\vec{\mathbf{b}}| * \cos(\theta)` and :math:`|\vec{\mathbf{b}}| * \sin(\theta)`.

That angle was measured by turning, in a plane we could draw. A vector with four coordinates, or
five, has no picture to turn in. So what is "the angle between" two of them? And do the two
formulas still hold? This page gives the angle a meaning that needs no picture and no product,
only lengths. Then it proves both formulas from that meaning, for vectors with any number of
coordinates.

The right triangle
------------------

Drop the perpendicular from the tip of :math:`\vec{\mathbf{b}}` to the line through
:math:`\vec{\mathbf{a}}`. This is the picture of :doc:`projection`, with its
:math:`\vec{\mathbf{x}}` now called :math:`\vec{\mathbf{b}}`:

.. figure:: _static/epix/proj2.*
   :align: center
   :alt: the projection of x along a and the rejection perpendicular to a, meeting at a right angle

It is a right triangle. The hypotenuse is :math:`\vec{\mathbf{b}}`. One leg runs along
:math:`\vec{\mathbf{a}}`, and the other, call it :math:`\vec{\mathbf{r}}`, runs across. A geometry
class reads the angle at the corner off the sides: the leg along is the hypotenuse times
:math:`\cos(\theta)`, and the leg across is the hypotenuse times :math:`\sin(\theta)`. Take that as
the definition. The number :math:`\theta`, with :math:`0 \le \theta \le \pi`, is **the angle between**
:math:`\vec{\mathbf{a}}` **and** :math:`\vec{\mathbf{b}}` when

.. math::
   :label: eq-angle-triangle

   \vec{\mathbf{b}} = \frac{|\vec{\mathbf{b}}| * \cos(\theta)}{|\vec{\mathbf{a}}|} * \vec{\mathbf{a}} + \vec{\mathbf{r}},
   \qquad
   |\vec{\mathbf{r}}| = |\vec{\mathbf{b}}| * \sin(\theta),

for a vector :math:`\vec{\mathbf{r}}` perpendicular to :math:`\vec{\mathbf{a}}`. The first term is
the leg along: :math:`\vec{\mathbf{a}} / |\vec{\mathbf{a}}|` has length 1, so the term has length
:math:`|\vec{\mathbf{b}}| * \cos(\theta)`, and it points backwards when the cosine is negative.

"Perpendicular" has to be said without a picture too. Two legs meet at a right angle exactly when
Pythagoras holds for them:

.. math::
   :label: eq-angle-perpendicular

   |\vec{\mathbf{a}} + \vec{\mathbf{r}}|^2 = |\vec{\mathbf{a}}|^2 + |\vec{\mathbf{r}}|^2.

Nothing in :eq:`eq-angle-triangle` or :eq:`eq-angle-perpendicular` is a dot product or a wedge.
There are lengths, a sum, and a number times a vector, and all of those mean the same thing with
five coordinates as with two.

Is there always such an angle, and only one? Yes, whenever neither vector is zero. The leg along is
:math:`\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})`, the leg across is
:math:`\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})`, and a leg is never longer than the
hypotenuse, so the ratio that has to be :math:`\cos(\theta)` is between :math:`-1` and :math:`1`.
Between :math:`0` and :math:`\pi` exactly one angle has that cosine. (Lean:
``existsUnique_angle`` in ``proofs/GacalcProofs/GnAngle.lean``.)

The dot product is length times length times cosine
---------------------------------------------------

Take the dot product of :math:`\vec{\mathbf{a}}` with both sides of :eq:`eq-angle-triangle`. The
dot product distributes over the sum, and a number comes out in front:

.. math::

   \begin{aligned}
   \vec{\mathbf{a}} \cdot \vec{\mathbf{b}}
     &= \frac{|\vec{\mathbf{b}}| * \cos(\theta)}{|\vec{\mathbf{a}}|} * (\vec{\mathbf{a}} \cdot \vec{\mathbf{a}})
        + \vec{\mathbf{a}} \cdot \vec{\mathbf{r}} \\
     &= \frac{|\vec{\mathbf{b}}| * \cos(\theta)}{|\vec{\mathbf{a}}|} * |\vec{\mathbf{a}}|^2 + 0.
   \end{aligned}

The leg across contributes nothing. Multiply :math:`|\vec{\mathbf{a}} + \vec{\mathbf{r}}|^2` out:
it is :math:`|\vec{\mathbf{a}}|^2 + 2 * (\vec{\mathbf{a}} \cdot \vec{\mathbf{r}}) + |\vec{\mathbf{r}}|^2`,
so Pythagoras :eq:`eq-angle-perpendicular` holds exactly when
:math:`\vec{\mathbf{a}} \cdot \vec{\mathbf{r}} = 0`. What is left is

.. math::
   :label: eq-angle-dot

   \vec{\mathbf{a}} \cdot \vec{\mathbf{b}} = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \cos(\theta).

(Lean: ``scalarProduct_eq_magnitude_mul_cos``, and ``perp_iff_dot_eq_zero`` for the step about Pythagoras, in
``proofs/GacalcProofs/GnAngle.lean``.)

The wedge is length times length times sine
-------------------------------------------

Wedge :math:`\vec{\mathbf{a}}` with both sides of :eq:`eq-angle-triangle`. The wedge of a vector
with itself is zero, so the leg along drops out this time:

.. math::

   \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}
     = \frac{|\vec{\mathbf{b}}| * \cos(\theta)}{|\vec{\mathbf{a}}|} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{a}})
       + \vec{\mathbf{a}} \wedge \vec{\mathbf{r}}
     = \vec{\mathbf{a}} \wedge \vec{\mathbf{r}}.

The product of two vectors is its dot part plus its wedge part, and
:math:`\vec{\mathbf{a}} \cdot \vec{\mathbf{r}} = 0`, so
:math:`\vec{\mathbf{a}} \wedge \vec{\mathbf{r}}` is the whole product
:math:`\vec{\mathbf{a}} * \vec{\mathbf{r}}`. Multiplying by a vector multiplies lengths, so its
length is :math:`|\vec{\mathbf{a}}| * |\vec{\mathbf{r}}|`: base times height. With
:math:`|\vec{\mathbf{r}}| = |\vec{\mathbf{b}}| * \sin(\theta)`,

.. math::
   :label: eq-angle-wedge

   |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}| = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta).

(Lean: ``magnitude_wedge_eq_magnitude_mul_sin`` in ``proofs/GacalcProofs/GnAngle.lean``, and
``magnitude_mul_vec`` in ``proofs/GacalcProofs/Gn.lean`` for the length of a product.)

In the plane the wedge also carried a sign, :math:`\sin(\theta)` times
:math:`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2`, because a plane has one unit of area to compare
with. With more coordinates there are many planes and no one unit, so :eq:`eq-angle-wedge` is about
the size of the wedge, and :math:`\theta` stays between :math:`0` and :math:`\pi`, where the sine
is not negative.

The same angle as before
------------------------

With two coordinates these are the cosine and sine the earlier chapters used, and with three they
are the ones the chapters after this one use. The Lean proofs had defined them as :math:`\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)`
and :math:`|\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}| / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)`,
which makes :eq:`eq-angle-dot` and :eq:`eq-angle-wedge` true by definition. Now they are the cosine
and sine of the triangle's angle (``cosine_toG2``, ``absSin_toG2`` and the same two for
``G3``, in ``proofs/GacalcProofs/GnG2G3.lean``). Squared and added, the two formulas give

.. math::

   (\vec{\mathbf{a}} \cdot \vec{\mathbf{b}})^2 + |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|^2
     = |\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2,

which is :math:`\cos(\theta)^2 + \sin(\theta)^2 = 1` times
:math:`|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2` (``lagrange`` in
``proofs/GacalcProofs/Gn.lean``).

More than two vectors: base times height again
----------------------------------------------

The wedge formula is the first of a family. Wedge :math:`k` vectors together and then one more,
:math:`\vec{\mathbf{b}}`. Split :math:`\vec{\mathbf{b}}` into a part that is a combination of the
:math:`k` vectors and a part :math:`\vec{\mathbf{r}}` perpendicular to every one of them, its
height above them. Then

.. math::

   |\vec{\mathbf{a}}_1 \wedge \dots \wedge \vec{\mathbf{a}}_k \wedge \vec{\mathbf{b}}|
     = |\vec{\mathbf{a}}_1 \wedge \dots \wedge \vec{\mathbf{a}}_k| * |\vec{\mathbf{r}}|.

For two vectors that is the area of a parallelogram, for three the volume of a box, and it goes on
the same way. The height always exists: take away the part of :math:`\vec{\mathbf{b}}`
along each vector in turn, each made perpendicular to the ones before it, and what is left is the
height. :doc:`frames-qr`, later in this part, computes it that way. (Lean: ``magnitude_wedgeList_cons`` and
``exists_height_magnitude_wedgeList`` in ``proofs/GacalcProofs/GnWedgeList.lean``.)

The companion notebook builds the triangle for two vectors with four coordinates each, every
coordinate a symbol, and checks both formulas with gacalc's own product, then again with five.

.. toctree::
   :maxdepth: 1

   notebooks/angle-in-any-dimension
