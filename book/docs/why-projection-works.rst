..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

Why Projection and Rejection Work
=================================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

:doc:`projection` split a vector :math:`\vec{\mathbf{x}}` into two parts, one along :math:`\vec{\mathbf{a}}` and one across it, by rotating the
picture. :doc:`product-from-projection` found the same two parts inside the product, as the dot
and the wedge. This page gets the parts back *out* of the product, by multiplying and then undoing
the multiplication. There is no rotation and no angle.

One example, start to finish
----------------------------

Take :math:`\vec{\mathbf{a}} = 2 * \vec{\mathbf{e}}_1 + \vec{\mathbf{e}}_2` and :math:`\vec{\mathbf{x}} = 3 * \vec{\mathbf{e}}_1 + 4 * \vec{\mathbf{e}}_2`. Multiply them:

.. math::

   \begin{aligned}
   \vec{\mathbf{x}} * \vec{\mathbf{a}} &= (3 * 2 + 4 * 1) + (3 * 1 - 4 * 2) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 \\
         &= 10 - 5 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2.
   \end{aligned}

There are two pieces, a number and a piece of plane. Now undo the multiplication by :math:`\vec{\mathbf{a}}`, one piece at a
time. What undoes :math:`\vec{\mathbf{a}}`? Since :math:`\vec{\mathbf{a}} * \vec{\mathbf{a}} = |\vec{\mathbf{a}}|^2` is a number, here 5, dividing :math:`\vec{\mathbf{a}}` by that number
gives a vector that multiplies with :math:`\vec{\mathbf{a}}` to 1. It is the **inverse** of :math:`\vec{\mathbf{a}}`:

.. math::
   :label: eq-vector-inverse

   \vec{\mathbf{a}}^{-1} = \frac{1}{|\vec{\mathbf{a}}|^2} * \vec{\mathbf{a}},
   \qquad
   \vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = \frac{1}{|\vec{\mathbf{a}}|^2} * \vec{\mathbf{a}} * \vec{\mathbf{a}} = 1.

Multiply the number by :math:`\vec{\mathbf{a}}^{-1}`:

.. math::

   10 * \vec{\mathbf{a}}^{-1} = 10 * \tfrac{1}{5} * \vec{\mathbf{a}} = 2 * \vec{\mathbf{a}} = 4 * \vec{\mathbf{e}}_1 + 2 * \vec{\mathbf{e}}_2.

Then the piece of plane, using :math:`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 = -\vec{\mathbf{e}}_2` and :math:`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2 = \vec{\mathbf{e}}_1`:

.. math::

   \begin{aligned}
   (-5 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2) * \vec{\mathbf{a}}^{-1}
     &= (-5 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2) * \tfrac{1}{5} * (2 * \vec{\mathbf{e}}_1 + \vec{\mathbf{e}}_2) \\
     &= -2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 - \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2 \\
     &= 2 * \vec{\mathbf{e}}_2 - \vec{\mathbf{e}}_1.
   \end{aligned}

Look at the two vectors that came out:

- :math:`4 * \vec{\mathbf{e}}_1 + 2 * \vec{\mathbf{e}}_2` is :math:`2 * \vec{\mathbf{a}}`, so it lies **along** :math:`\vec{\mathbf{a}}`;
- :math:`-\vec{\mathbf{e}}_1 + 2 * \vec{\mathbf{e}}_2` is **perpendicular** to :math:`\vec{\mathbf{a}}`, because :math:`(-1) * 2 + 2 * 1 = 0`;
- they add up to :math:`3 * \vec{\mathbf{e}}_1 + 4 * \vec{\mathbf{e}}_2`, which is :math:`\vec{\mathbf{x}}`.

They are the projection and the rejection.

.. figure:: _static/epix/projswap.*
   :align: center
   :alt: a = (2, 1), x = (3, 4), the projection (4, 2) along a and the rejection (-1, 2) across it

So here is the recipe: **multiply by** :math:`\vec{\mathbf{a}}`, **keep one piece, and undo the multiplication.**

.. math::
   :label: eq-project-reject-undo

   \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}}) = (\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1},
   \qquad
   \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}}) = (\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}.

Was that luck?
--------------

No. Split :math:`\vec{\mathbf{x}}` into its two parts before multiplying. The part along :math:`\vec{\mathbf{a}}` is some number :math:`c` times
:math:`\vec{\mathbf{a}}`. Call the part across :math:`\vec{\mathbf{r}}`:

.. math::

   \vec{\mathbf{x}} = c * \vec{\mathbf{a}} + \vec{\mathbf{r}}, \qquad \vec{\mathbf{r}} \cdot \vec{\mathbf{a}} = 0.

The product distributes, so each part can be multiplied by :math:`\vec{\mathbf{a}}` by itself.

**The part along** :math:`\vec{\mathbf{a}}` **becomes a number.** In it :math:`\vec{\mathbf{a}}` meets another :math:`\vec{\mathbf{a}}`, and :math:`\vec{\mathbf{a}} * \vec{\mathbf{a}}` is a number:

.. math::

   (c * \vec{\mathbf{a}}) * \vec{\mathbf{a}} = c * (\vec{\mathbf{a}} * \vec{\mathbf{a}}) = c * |\vec{\mathbf{a}}|^2.

**The part across becomes a piece of plane.** The product of any two vectors is their dot plus their wedge.
Here the dot is 0, so only the wedge is left:

.. math::

   \vec{\mathbf{r}} * \vec{\mathbf{a}} = \vec{\mathbf{r}} \cdot \vec{\mathbf{a}} + \vec{\mathbf{r}} \wedge \vec{\mathbf{a}} = \vec{\mathbf{r}} \wedge \vec{\mathbf{a}}.

Put them together. Everything from the first part is a number and everything from the second is a
piece of plane, so the two parts cannot mix:

.. math::

   \vec{\mathbf{x}} * \vec{\mathbf{a}} = \underbrace{c * |\vec{\mathbf{a}}|^2}_{\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}} + \underbrace{\vec{\mathbf{r}} * \vec{\mathbf{a}}}_{\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}}.

That is why keeping one piece of the product keeps exactly one part of :math:`\vec{\mathbf{x}}`. Undoing the
multiplication then gives that part back, because :math:`\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1`:

.. math::

   \begin{aligned}
   (\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1} &= (c * \vec{\mathbf{a}}) * \vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = c * \vec{\mathbf{a}}, \\
   (\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1} &= \vec{\mathbf{r}} * \vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = \vec{\mathbf{r}}.
   \end{aligned}

In the example :math:`c = 2` and :math:`\vec{\mathbf{r}} = -\vec{\mathbf{e}}_1 + 2 * \vec{\mathbf{e}}_2`. Only one thing was asked of :math:`\vec{\mathbf{a}}`: it cannot be the
zero vector, which has no inverse and points along no line.

(Lean: ``project_line_add`` and ``reject_line_add`` in
``proofs/GacalcProofs/OrthogonalProducts.lean``.)

Swapping two perpendicular vectors
----------------------------------

The next step needs one more fact. Let :math:`\vec{\mathbf{u}}` and :math:`\vec{\mathbf{v}}` be perpendicular. Their dot is 0, so each product
is only a wedge, and a wedge changes sign when its vectors trade places:

.. math::
   :label: eq-swap-perpendicular

   \vec{\mathbf{u}} * \vec{\mathbf{v}} = \vec{\mathbf{u}} \wedge \vec{\mathbf{v}} = -(\vec{\mathbf{v}} \wedge \vec{\mathbf{u}}) = -\vec{\mathbf{v}} * \vec{\mathbf{u}}.

**Two perpendicular vectors side by side in a product can trade places, for a minus sign.** You have
used the simplest case all along: :math:`\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 = -\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2`.

(Lean: ``swap_adjacent``, for a pair anywhere inside a longer product.)

What about the whole plane?
---------------------------

We projected onto a line by multiplying by one vector along it. To project onto a plane, multiply by
two perpendicular vectors in it. Predict the answer first: what is the shadow, on the plane, of a vector
that already lies in the plane?

Let :math:`\vec{\mathbf{w}}` be perpendicular to :math:`\vec{\mathbf{a}}`, neither of them zero, and let :math:`B = \vec{\mathbf{a}} * \vec{\mathbf{w}}`. Every vector of the plane
is a number of each, :math:`\vec{\mathbf{x}} = c_1 * \vec{\mathbf{a}} + c_2 * \vec{\mathbf{w}}` (:doc:`orthogonal`). Multiply each part by :math:`B`.

In the first part, :math:`\vec{\mathbf{a}}` is already next to its equal:

.. math::

   \vec{\mathbf{a}} * B = \vec{\mathbf{a}} * \vec{\mathbf{a}} * \vec{\mathbf{w}} = |\vec{\mathbf{a}}|^2 * \vec{\mathbf{w}}.

In the second, :math:`\vec{\mathbf{w}}` has to get past :math:`\vec{\mathbf{a}}` first. That takes one swap, so one minus sign:

.. math::

   \vec{\mathbf{w}} * B = \underbrace{\vec{\mathbf{w}} * \vec{\mathbf{a}}}_{\text{swap}} * \vec{\mathbf{w}} = -\vec{\mathbf{a}} * \vec{\mathbf{w}} * \vec{\mathbf{w}} = -|\vec{\mathbf{w}}|^2 * \vec{\mathbf{a}}.

Both times a vector met its equal and the pair became a number, which leaves one vector. So :math:`\vec{\mathbf{x}} * B` is
all vector, and no part of it is left out. Undoing the multiplication returns all of :math:`\vec{\mathbf{x}}`:

.. math::

   \operatorname{proj}_{B}(\vec{\mathbf{x}}) = \vec{\mathbf{x}} * B * B^{-1} = \vec{\mathbf{x}},
   \qquad
   \operatorname{rej}_{B}(\vec{\mathbf{x}}) = 0.

That was the prediction: a vector in the plane is its own shadow, and nothing sticks out. Two
dimensions have no room for anything else. Space does. There, a part perpendicular to *both* vectors
meets no equal, and it is the rejection (:doc:`projection-rejection-3d`).

(Lean: ``project_bivector_eq_self`` and ``reject_bivector_eq_zero``, in the same file.)

Try it
------

#. Let :math:`\vec{\mathbf{a}} = \vec{\mathbf{e}}_1 + \vec{\mathbf{e}}_2` and :math:`\vec{\mathbf{x}} = \vec{\mathbf{e}}_1 + 3 * \vec{\mathbf{e}}_2`. Find :math:`\vec{\mathbf{x}} * \vec{\mathbf{a}}`, then both parts of :math:`\vec{\mathbf{x}}`. Check that they
   add up to :math:`\vec{\mathbf{x}}` and that their dot product is 0.
#. What does the recipe give when :math:`\vec{\mathbf{x}}` is perpendicular to :math:`\vec{\mathbf{a}}`? Say which piece of :math:`\vec{\mathbf{x}} * \vec{\mathbf{a}}` is missing
   before you calculate.
#. Multiply on the other side: compare :math:`\vec{\mathbf{a}} * \vec{\mathbf{r}}` with :math:`\vec{\mathbf{r}} * \vec{\mathbf{a}}`. Which of the two parts of :math:`\vec{\mathbf{x}}` cares
   about the side?

**Answers.**

#. :math:`\vec{\mathbf{x}} * \vec{\mathbf{a}} = 4 - 2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2` and :math:`\vec{\mathbf{a}}^{-1} = \tfrac{1}{2} * (\vec{\mathbf{e}}_1 + \vec{\mathbf{e}}_2)`. The projection is
   :math:`2 * \vec{\mathbf{e}}_1 + 2 * \vec{\mathbf{e}}_2` and the rejection is :math:`-\vec{\mathbf{e}}_1 + \vec{\mathbf{e}}_2`.
#. The number is missing, so the projection is 0 and the rejection is all of :math:`\vec{\mathbf{x}}`.
#. The part across: :math:`\vec{\mathbf{a}} * \vec{\mathbf{r}} = -\vec{\mathbf{r}} * \vec{\mathbf{a}}`, by the swap. The part along gives the same number on
   either side.

To check an answer with gacalc, use ``Vector.project(onto=a)(x)`` and
``Vector.reject(away_from=a)(x)``.
