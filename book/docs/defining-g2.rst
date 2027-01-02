..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

Defining the Algebra: G2
========================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

The chapters so far used the plane's product one piece at a time. This one writes the whole
algebra down: what its elements are, how to add and multiply them, and what kinds of element
there are. Geometry textbooks define their objects first and use them after; we did it the other
way round, so that you had seen the product do something before meeting its rules.

The algebra and its pieces
--------------------------

The algebra of the plane, :math:`\mathcal{G}_2`, is every sum

.. math::

   s + v_1 * \vec{\mathbf{e}}_1 + v_2 * \vec{\mathbf{e}}_2 + b * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2

of plain numbers times the four **basis blades** :math:`1`, :math:`\vec{\mathbf{e}}_1`,
:math:`\vec{\mathbf{e}}_2` and :math:`\mathbf{e}_{12}`. The blades are constants: they never change,
the way the digits of a number system never change. Some elements have only some of the four
parts, and those have names.

.. figure:: _static/epix/g2subsets.*
   :align: center
   :alt: the whole of G2 as a box, containing the vectors, and the versors, which contain the
         scalars and the bivectors

- A **scalar** is a plain number: grade 0.
- A **vector** has only :math:`\vec{\mathbf{e}}_1` and :math:`\vec{\mathbf{e}}_2` parts: grade 1.
- A **bivector** is a multiple of :math:`\mathbf{e}_{12}`, a piece of plane: grade 2.
- A **versor** is a scalar plus a bivector, the kind of element that rotates
  (:doc:`geometric-product`). Every scalar and every bivector is a versor whose other part is zero.

The **grade** of a blade is the number of arrows it is made of. An element such as
:math:`1 + \vec{\mathbf{e}}_1` mixes grades 0 and 1 and is none of the named kinds; it is a general
element of :math:`\mathcal{G}_2`. Zero belongs to every kind. (Some books call any product of
invertible vectors a versor. In the plane, this page's versors are the products of an even number of
vectors: every nonzero scalar-plus-bivector is a product of two vectors, and a product of an odd
number of vectors is a vector.)

Every element is the sum of its three grade parts. Write :math:`\langle A \rangle_r` for the part of
:math:`A` made of the blades of grade :math:`r` (:doc:`dual` used :math:`\langle X \rangle_0`, the
plain-number part). Then

.. twin: GacalcProofs.G2.eq_sum_rVectorPart

.. math::
   :label: eq-g2-grade-parts

   A = \langle A \rangle_0 + \langle A \rangle_1 + \langle A \rangle_2,

a scalar plus a vector plus a bivector. That is the whole element, in three pieces that each have a
name and a picture. (Lean: ``eq_sum_rVectorPart`` in ``proofs/GacalcProofs/G2.lean``.)

Adding and subtracting
----------------------

Add or subtract the numbers in front of the same blade, as you collect like terms in
:math:`2x + 3y + 5x = 7x + 3y`. Unlike blades stay separate: :math:`1 + \vec{\mathbf{e}}_1` does not
simplify, any more than :math:`x + y` does.

Multiplying
-----------

Multiply everything by everything, as with :math:`(x + 2)(x + 3)`. An element of the plane has three
parts by :eq:`eq-g2-grade-parts`, so a product of two of them has nine:

.. twin: GacalcProofs.G2.mul_eq_sum_rVectorPart_mul

.. math::
   :label: eq-g2-product-by-grades

   \begin{aligned}
   A * B
     &= (\langle A \rangle_0 + \langle A \rangle_1 + \langle A \rangle_2)
        * (\langle B \rangle_0 + \langle B \rangle_1 + \langle B \rangle_2) \\
     &= \langle A \rangle_0 * \langle B \rangle_0 + \langle A \rangle_0 * \langle B \rangle_1
        + \langle A \rangle_0 * \langle B \rangle_2 \\
     &\quad + \langle A \rangle_1 * \langle B \rangle_0 + \langle A \rangle_1 * \langle B \rangle_1
        + \langle A \rangle_1 * \langle B \rangle_2 \\
     &\quad + \langle A \rangle_2 * \langle B \rangle_0 + \langle A \rangle_2 * \langle B \rangle_1
        + \langle A \rangle_2 * \langle B \rangle_2.
   \end{aligned}

(Lean: ``mul_eq_sum_rVectorPart_mul`` in ``proofs/GacalcProofs/G2.lean``.) We have met all nine, and
each is a kind of element we can name:

.. list-table::
   :header-rows: 1
   :stub-columns: 1

   * - times
     - scalar :math:`\langle B \rangle_0`
     - vector :math:`\langle B \rangle_1`
     - bivector :math:`\langle B \rangle_2`
   * - scalar :math:`\langle A \rangle_0`
     - a scalar
     - a vector
     - a bivector
   * - vector :math:`\langle A \rangle_1`
     - a vector
     - a scalar plus a bivector
     - a vector
   * - bivector :math:`\langle A \rangle_2`
     - a bivector
     - a vector
     - a scalar

The first row and the first column only scale. A vector times a vector is the dot product plus the
wedge (:doc:`product-from-projection`). A vector times a bivector is the vector turned a quarter turn
and scaled (:doc:`geometric-product`). A bivector times a bivector is a scalar, since
:math:`(\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2) * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2) = -1`.

The rows and columns also answer what kind a product of versors is. A versor has a scalar and a
bivector and no vector, so a versor times a vector is a vector, which is how a versor rotates, and a
versor times a versor is a versor.

Inside one part: three rules
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To work out one of the nine in numbers, multiply everything by everything again, this time over the
basis blades, and clean up with three rules:

1. A unit arrow times itself is one: :math:`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 = \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2 = 1`.
2. Swapping two different arrows flips the sign:
   :math:`\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 = -\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 = -\mathbf{e}_{12}`.
3. Plain numbers slide to the front and multiply as usual.

The middle one, a vector times a vector, holds four products of blades:

.. math::
   :label: eq-g2-vector-times-vector

   \begin{aligned}
   \vec{\mathbf{a}} * \vec{\mathbf{b}}
     &= (a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2) * (b_1 * \vec{\mathbf{e}}_1 + b_2 * \vec{\mathbf{e}}_2) \\
     &= a_1 * b_1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 + a_1 * b_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 \\
     &\quad + a_2 * b_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 + a_2 * b_2 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2 \\
     &= (a_1 * b_1 + a_2 * b_2) + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2.
   \end{aligned}

A scalar or a bivector is a multiple of one blade and a vector is a sum of two, so the nine parts hold
:math:`1 + 2 + 1 + 2 + 4 + 2 + 1 + 2 + 1 = 16` products of blades: the four blades times the four
blades.

The whole product, blade by blade
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Do the same in the other eight parts and collect like blades. With
:math:`A = \alpha + \vec{\mathbf{a}} + \beta * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2` and
:math:`B = \gamma + \vec{\mathbf{b}} + \delta * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2`,

.. twin: GacalcProofs.G2.mul_table

.. math::
   :label: eq-g2-product-table

   \begin{aligned}
   A * B &= (\alpha * \gamma + a_1 * b_1 + a_2 * b_2 - \beta * \delta) \\
     &\quad + (\alpha * b_1 + a_1 * \gamma - a_2 * \delta + \beta * b_2) * \vec{\mathbf{e}}_1 \\
     &\quad + (\alpha * b_2 + a_2 * \gamma + a_1 * \delta - \beta * b_1) * \vec{\mathbf{e}}_2 \\
     &\quad + (\alpha * \delta + \beta * \gamma + a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2.
   \end{aligned}

(Lean: ``mul_table`` in ``proofs/GacalcProofs/G2.lean``.) This is what gacalc computes. It is not a
formula to remember: the nine parts of :eq:`eq-g2-product-by-grades` say what each term is for.

Grouping does not matter
~~~~~~~~~~~~~~~~~~~~~~~~

The product is associative: how a product of several elements is grouped does not change the
answer, even though the order of factors does. Two consequences we have already used:
a vector times itself is its squared length (the Pythagorean theorem), and
:math:`(\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2) * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2) = -1`.

One grade at a time
-------------------

:math:`\langle A \rangle_r`, **the grade** :math:`r` **part**, is an operation too: keep the blades of
grade :math:`r` and drop the rest. Of :math:`A = \alpha + \vec{\mathbf{a}} + \beta * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2`
it keeps :math:`\alpha`, :math:`\vec{\mathbf{a}}` or
:math:`\beta * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2`, for :math:`r = 0, 1, 2`. The dot and the wedge of
two vectors are the grade 0 and the grade 2 part of their product.
(:doc:`notebooks/reference-grade-projection`.)

The reverse
-----------

**The reverse**, :math:`\tilde{A}`, writes the factors of every blade in the other order. A number and
a single arrow stay as they are, and
:math:`\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 = -\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2`, so only the
bivector changes sign:

.. twin: GacalcProofs.G2.reverse_table

.. math::
   :label: eq-g2-reverse

   \tilde{A} = \alpha + \vec{\mathbf{a}} - \beta * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2.

The reverse of a product is the product of the reverses in the other order, so
:math:`\vec{\mathbf{a}} * \vec{\mathbf{b}}` reversed is :math:`\vec{\mathbf{b}} * \vec{\mathbf{a}}`.
(:doc:`notebooks/reference-reverse`; Lean: ``reverse_table`` and ``reverse_mul`` in
``proofs/GacalcProofs/G2.lean``.)

The size
--------

Pythagoras gives the length of a vector from its two numbers. **The size** :math:`|A|` of any element
is the same with its four:

.. twin: GacalcProofs.G2.magnitudeSquared_eq_sum_sq

.. math::
   :label: eq-g2-size

   |A|^2 = \langle A * \tilde{A} \rangle_0 = \alpha^2 + a_1^2 + a_2^2 + \beta^2.

For a vector it is the length, and for a bivector the area. (:doc:`notebooks/reference-magnitude`; Lean:
``magnitudeSquared_eq_sum_sq`` in ``proofs/GacalcProofs/G2.lean``.)

The inverse
-----------

When :math:`\tilde{A} * A` is a plain number, that number is :math:`|A|^2`, and dividing by it gives
the element that :math:`A` multiplies to 1, **the inverse**:

.. math::
   :label: eq-g2-inverse

   A^{-1} = \frac{\tilde{A}}{|A|^2}, \qquad A^{-1} * A = 1.

That covers every vector, every bivector and every versor, except zero. It does not cover
:math:`1 + \vec{\mathbf{e}}_1`, whose :math:`\tilde{A} * A = 2 + 2 * \vec{\mathbf{e}}_1` is not a plain
number, and gacalc raises an error for such an element. (:doc:`notebooks/reference-inverse`; Lean:
``mul_vec_inverse_self`` and ``inverse_mul_self_of_isEvenVersor`` in
``proofs/GacalcProofs/Sandwich.lean``.)

Resolving the blades to plot
----------------------------

In school, :math:`(3, 2)` meant three to the right and two up, and the directions were hidden in
the notation: the first slot means right, the second means up. Here the directions are part of the
object. :math:`3 * \vec{\mathbf{e}}_1 + 2 * \vec{\mathbf{e}}_2` says three steps of the arrow
:math:`\vec{\mathbf{e}}_1`, then two of :math:`\vec{\mathbf{e}}_2`. To plot it we resolve each blade
to the arrow it names, and :math:`\mathbf{e}_{12}` to the unit square those arrows span. The numbers
say how far; the blades say which way.

The companion notebook works through each rule and each kind of element with gacalc.

.. toctree::
   :maxdepth: 1

   notebooks/defining-g2
