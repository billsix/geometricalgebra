..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

Proof: Projection by Rotating to Standard Position
==================================================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

In :doc:`projection` we met the **projection** of one vector onto another — the part of
:math:`\vec{\mathbf{x}}` that points along :math:`\vec{\mathbf{a}}`. Here is the precalculus-level
derivation of how to *compute* it, using nothing more than the 2D rotation we already
built in :doc:`proof-rotate`. As in that chapter, we reduce to coordinates on purpose.

We stay in two dimensions here: one picture, one rotation. The three-dimensional version
is the same idea done one plane at a time, and it waits for the second half of the book
(:doc:`proof-projection-3d`).

(The change-of-frame idea is adapted from William Emerison Six's *Multivariate Math*,
"Cross Product".)

The goal
--------

We are handed two vectors :math:`\vec{\mathbf{x}}` and :math:`\vec{\mathbf{a}}` in the plane, and we want
the piece of :math:`\vec{\mathbf{x}}` that lies along :math:`\vec{\mathbf{a}}` — its shadow on the line
through :math:`\vec{\mathbf{a}}`.

.. figure:: _static/epix/sp1.*
   :align: center
   :alt: x and a, the line through a, and the shadow of x on it

There is a slick geometric-algebra formula for this, and we will get to it. For now, let's
earn the answer a different way, one that uses **only rotations you already trust**. That
choice pays off in the very next chapter, where we turn everything around and *build* the
geometric product out of projection.

The idea: make it easy by moving the problem
--------------------------------------------

Here is the one trick in this whole chapter. Projecting onto a general vector
:math:`\vec{\mathbf{a}}` is annoying. But projecting onto the :math:`\vec{\mathbf{e}}_1` **axis** is trivial: the shadow
of :math:`\vec{\mathbf{x}}` on the :math:`\vec{\mathbf{e}}_1` axis is just its first coordinate — throw away :math:`x_2`,
keep :math:`x_1`. Nothing to it.

So we cheat. We **rotate the whole picture** until :math:`\vec{\mathbf{a}}` lies flat along the
:math:`\vec{\mathbf{e}}_1` axis, do the trivial projection there, and then rotate back. And whatever rotation we
do to :math:`\vec{\mathbf{a}}`, we do to :math:`\vec{\mathbf{x}}` as well — we are turning the graph paper,
and both vectors ride along with it.

The angle to undo is just the angle :math:`\theta` that :math:`\vec{\mathbf{a}}` makes with the
:math:`\vec{\mathbf{e}}_1` axis:

.. figure:: _static/epix/sp2.*
   :align: center
   :alt: the angle theta that a makes with the e1 axis, the amount to rotate back by

Rotate the whole picture by :math:`-\theta` and :math:`\vec{\mathbf{a}}` lands flat on the :math:`\vec{\mathbf{e}}_1` axis,
carrying :math:`\vec{\mathbf{x}}` along with it:

.. figure:: _static/epix/sp3.*
   :align: center
   :alt: x and a rotated so a lies on the e1 axis, with the faint originals shown dashed

Rotating :math:`\vec{\mathbf{a}}` onto the :math:`\vec{\mathbf{e}}_1` axis
--------------------------------------------------------------------------

We already built this move, in :doc:`proof-rotate-from-a-to-b` — rotating a vector onto the
:math:`\vec{\mathbf{e}}_1` axis is its **step 1**. Applied to :math:`\vec{\mathbf{a}}`, it is the rotation
:math:`\vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)` (from :math:`\vec{\mathbf{a}}`, to :math:`\vec{\mathbf{e}}_1`), whose
cosine and sine we read straight off :math:`\vec{\mathbf{a}}` —

.. math::

   \cos(-\theta) = \frac{a_1}{|\vec{\mathbf{a}}|}, \qquad \sin(-\theta) = -\frac{a_2}{|\vec{\mathbf{a}}|}

— without ever having to find the angle :math:`\theta`. It lays :math:`\vec{\mathbf{a}}` flat on the
:math:`\vec{\mathbf{e}}_1` axis, exactly its own length out:

.. math::

   \vec{\mathbf{r}}(\vec{\mathbf{a}}; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1) = |\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1.

Undoing it just swaps the labels:
:math:`\vec{\mathbf{r}}(\Box; \vec{\mathbf{e}}_1, \vec{\mathbf{a}}) = \vec{\mathbf{r}}^{-1}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)` rotates back, from
:math:`\vec{\mathbf{e}}_1` to :math:`\vec{\mathbf{a}}`.

Why we are allowed to do this
-----------------------------

We just moved the problem. Why is the answer we get back the *real* projection of
:math:`\vec{\mathbf{x}}` onto :math:`\vec{\mathbf{a}}`, and not some distortion?

Because a rotation does not change any length or any angle — and the projection of one
vector onto another depends on **nothing but** their lengths and the angle between them.
So rotating into standard position, projecting there, and rotating back is the *same map*
as projecting in place. The machine "project onto :math:`\vec{\mathbf{a}}`" is :math:`\operatorname{proj}(\Box; \vec{\mathbf{a}})`, and,
since projecting onto :math:`\vec{\mathbf{r}}(\vec{\mathbf{a}}; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1) = |\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1`
is just projecting onto the :math:`\vec{\mathbf{e}}_1` axis, that middle step is :math:`\operatorname{proj}(\Box; \vec{\mathbf{e}}_1)`.
**Compose** the three steps rather than nesting them, and write the last rotation as the
**inverse of the first**, so it is unmistakable that we simply undo the rotation we did:

.. math::

   \operatorname{proj}(\Box; \vec{\mathbf{a}}) = \vec{\mathbf{r}}^{-1}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1) \circ \operatorname{proj}(\Box; \vec{\mathbf{e}}_1) \circ \vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1).

Read right to left, the way :math:`\circ` composes: rotate :math:`\vec{\mathbf{a}}` onto
:math:`\vec{\mathbf{e}}_1`, project onto :math:`\vec{\mathbf{e}}_1` (keep the first coordinate), then run that very
same rotation **backwards**, :math:`\vec{\mathbf{r}}^{-1}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1) = \vec{\mathbf{r}}(\Box; \vec{\mathbf{e}}_1, \vec{\mathbf{a}})`.
The outer map is literally the inner one inverted.

(That is the one fact doing the real work; it is proved once and for all in the library —
``proj_rotPlane_equivariant`` in ``proofs/GacalcProofs/StandardPosition2D.lean`` — and the
whole rotate / keep-the-first-coordinate / rotate-back procedure is proved equal to the
geometric-algebra projection there, as the single theorem ``projectSP_eq_proj``. The rejection
gets the same treatment: ``rejectSP_eq_rotate_keep_rest`` shows that rotate / keep the second coordinate /
rotate back gives the same vector as the original minus its projection.)

Now the algebra
---------------

Stop thinking about geometry — the rest is bookkeeping. Putting the three steps together:

#. **Rotate** both vectors by :math:`\vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)`:
   :math:`\vec{\mathbf{x}}' = \vec{\mathbf{r}}(\vec{\mathbf{x}}; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)`,
   :math:`\vec{\mathbf{a}}' = \vec{\mathbf{r}}(\vec{\mathbf{a}}; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1) = |\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1`.
#. **Project in standard position** — onto the :math:`\vec{\mathbf{e}}_1` axis, which is trivial: keep the
   first coordinate of :math:`\vec{\mathbf{x}}'`, drop the rest, giving :math:`x'_1 * \vec{\mathbf{e}}_1`.
#. **Rotate back** by :math:`\vec{\mathbf{r}}^{-1}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)` — the same rotation
   undone (through :math:`+\theta`, i.e. with the sine negated).

In standard position step 2 is the whole point — the projection is simply the first coordinate,
and the rejection is the second coordinate:

.. figure:: _static/epix/sp4.*
   :align: center
   :alt: in standard position, the projection is the first coordinate of x-prime and the rejection its second coordinate

Undo the rotation and those two pieces land exactly on the projection and rejection of the
original :math:`\vec{\mathbf{x}}` onto :math:`\vec{\mathbf{a}}`:

.. figure:: _static/epix/sp5.*
   :align: center
   :alt: rotated back, the projection along a and the rejection perpendicular to a

That is the entire projection, and it never used anything but the 2D rotation of
:doc:`proof-rotate`. You can run the whole construction — and check, symbolically, that it
lands on the same answer as the geometric-algebra formula from :doc:`projection` — in the
companion calculation notebook.

The payoff
----------

Look at what we did **not** use: no dot product, and no geometric product. We defined
projection using only rotations a precalculus student already owns. That is on purpose.
With projection and its partner, **rejection**, in hand this way, the next chapter,
:doc:`product-from-projection`, turns the whole thing around and *builds* the geometric
product out of them: the part along :math:`\vec{\mathbf{a}}` gives the dot product, the part across gives the
wedge, and together they are a product with :math:`\vec{\mathbf{a}}`.
