..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

Proof: Rotate
=============

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

This is the precalculus-level derivation of what it means to **rotate a point about
the origin (0, 0)** by an angle :math:`\theta`. It is the foundation the rest of the
book is built on — the bridge from what you already know in high-school math. We reduce
to coordinates here on purpose; later, once we have the geometric product
(:doc:`geometric-product`), we throw the coordinates away.

(Adapted from William Emerison Six's *Model View Projection*, "Rotations".)

The goal
--------

In high school you learned about sine, cosine, and tangent, with angles described on
the unit circle, a rotation starting from the positive x-axis, which this book calls the :math:`\vec{\mathbf{e}}_1` axis.

.. figure:: _static/cc0/Stephan_Kulla/Sinus_und_Kosinus_am_Einheitskreis_1.svg
   :align: center
   :alt: sine and cosine on the unit circle

   Sine and cosine on the unit circle (Stephan Kulla, CC0).

We want to expand on that, so we can rotate **any** point :math:`\vec{\mathbf{x}}`, wherever it
is, about the origin by some angle :math:`\theta`. Call the rotated point
:math:`R_{\theta}(\vec{\mathbf{x}})`.

.. figure:: _static/epix/rotate-goal.*
   :align: center
   :alt: the goal — rotate x by theta

From high school geometry, a point :math:`(x_1, x_2)` can be described by its
length :math:`|\vec{\mathbf{x}}|` and the cosine and sine of its angle. That needs
:math:`\vec{\mathbf{x}}` not to be the zero vector, which has no angle; the derivation
below divides by :math:`|\vec{\mathbf{x}}|`. The zero vector stays where it is under
every rotation, and the formula we arrive at has no division left in it and gives
exactly that.

.. figure:: _static/epix/rotate1.*
   :align: center
   :alt: a point by its length and angle

The change-of-frame trick
-------------------------

Sine and cosine are preserved when a right triangle is scaled up or down (similar
triangles), so we work on the unit circle but **remember** the length of
:math:`\vec{\mathbf{x}}`, :math:`|\vec{\mathbf{x}}|`. Call the angle of :math:`\vec{\mathbf{x}}` itself
:math:`\beta` — and remember, the angle we actually want to rotate *by* is a different
one, :math:`\theta`.

.. figure:: _static/epix/rotate2.*
   :align: center
   :alt: the angle beta of x, and its length

Before we can rotate by :math:`\theta`, we first need to rotate by 90°
(:math:`\pi/2`). Rotating :math:`(\cos(\beta), \sin(\beta))` by :math:`\pi/2` gives
:math:`(\cos(\beta + \pi/2),\ \sin(\beta + \pi/2))`.

.. figure:: _static/epix/rotate3.*
   :align: center
   :alt: rotating the unit direction by 90 degrees

Now give those two directions new names, :math:`\hat{\mathbf{u}}` and :math:`\hat{\mathbf{w}}`, so we
can ignore their details for a moment (just as we set :math:`|\vec{\mathbf{x}}|` aside above).

.. figure:: _static/epix/rotate4.*
   :align: center
   :alt: name the two directions u-hat and w-hat

Now **forget about** :math:`\beta`, and remember our goal is to rotate by
:math:`\theta`. Look at the picture below while tilting your head slightly to the
left: :math:`\hat{\mathbf{u}}` and :math:`\hat{\mathbf{w}}` look just like the ordinary Cartesian
plane and unit circle — this is exactly the high-school picture we already know.

.. figure:: _static/epix/rotate5.*
   :align: center
   :alt: u-hat and w-hat as a familiar frame

So in this new frame we can rotate :math:`\hat{\mathbf{u}}` by :math:`\theta` and read off a
right triangle on the unit circle.

.. figure:: _static/epix/rotate6.*
   :align: center
   :alt: rotate by theta in the new frame

The rotated **direction** is therefore :math:`\cos(\theta) * \hat{\mathbf{u}} +
\sin(\theta) * \hat{\mathbf{w}}`.

.. figure:: _static/epix/rotate7.*
   :align: center
   :alt: the rotated direction

and finally we scale it back to length :math:`|\vec{\mathbf{x}}|`.

.. figure:: _static/epix/rotate8.*
   :align: center
   :alt: re-lengthen to the length of x

Before we turn to the algebra, look at what we just drew. There are **two** right triangles
now: the little one on the unit circle, with legs :math:`\cos(\theta)` and :math:`\sin(\theta)`,
and :math:`\vec{\mathbf{x}}`'s own, with legs :math:`|\vec{\mathbf{x}}| * \cos(\theta)` and :math:`|\vec{\mathbf{x}}| * \sin(\theta)`. They
have the **same angles** — so, by the high-school fact that **similar triangles have proportional
sides**, they are the same shape at two sizes, :math:`\vec{\mathbf{x}}`'s being the unit one with every side
times :math:`|\vec{\mathbf{x}}|`. That is exactly why the last step worked: scaling the unit answer by :math:`|\vec{\mathbf{x}}|`
lands right on the rotated :math:`\vec{\mathbf{x}}`.

.. figure:: _static/epix/rotate9.*
   :align: center
   :alt: x's triangle is the unit triangle scaled by its length — similar triangles

Now the algebra
---------------

Stop thinking about geometry — from here it is only algebra. Do **not** try to draw
these formulas.

Substitute the values of :math:`\hat{\mathbf{u}}` and :math:`\hat{\mathbf{w}}` back in. The angle of
:math:`\vec{\mathbf{x}}` is :math:`\beta`, so :math:`\cos(\beta) = x_1 / |\vec{\mathbf{x}}|` and
:math:`\sin(\beta) = x_2 / |\vec{\mathbf{x}}|`. And by the angle-addition identities,
:math:`\cos(\beta + \pi/2) = -\sin(\beta)` and :math:`\sin(\beta + \pi/2) = \cos(\beta)`
— so we never need :math:`\beta` itself, only the sine and cosine we already have.

.. math::

   \begin{aligned}
   R_{\theta}(\vec{\mathbf{x}})
     &= |\vec{\mathbf{x}}| * \big(\cos(\theta) * \hat{\mathbf{u}} + \sin(\theta) * \hat{\mathbf{w}}\big) \\
     &= |\vec{\mathbf{x}}| * \Big(\cos(\theta) * \begin{bmatrix} \cos(\beta) \\ \sin(\beta) \end{bmatrix}
              + \sin(\theta) * \begin{bmatrix} \cos(\beta + \pi/2) \\ \sin(\beta + \pi/2) \end{bmatrix}\Big) \\
     &= |\vec{\mathbf{x}}| * \Big(\cos(\theta) * \begin{bmatrix} x_1 / |\vec{\mathbf{x}}| \\ x_2 / |\vec{\mathbf{x}}| \end{bmatrix}
              + \sin(\theta) * \begin{bmatrix} -x_2 / |\vec{\mathbf{x}}| \\ x_1 / |\vec{\mathbf{x}}| \end{bmatrix}\Big) \\
     &= \cos(\theta) * \begin{bmatrix} \underbrace{|\vec{\mathbf{x}}|}_{1} * x_1 / \underbrace{|\vec{\mathbf{x}}|}_{1} \\
                                       \underbrace{|\vec{\mathbf{x}}|}_{2} * x_2 / \underbrace{|\vec{\mathbf{x}}|}_{2} \end{bmatrix}
              + \sin(\theta) * \begin{bmatrix} -\underbrace{|\vec{\mathbf{x}}|}_{3} * x_2 / \underbrace{|\vec{\mathbf{x}}|}_{3} \\
                                               \underbrace{|\vec{\mathbf{x}}|}_{4} * x_1 / \underbrace{|\vec{\mathbf{x}}|}_{4} \end{bmatrix} \\
     &= \cos(\theta) * \begin{bmatrix} x_1 \\ x_2 \end{bmatrix}
              + \sin(\theta) * \begin{bmatrix} -x_2 \\ x_1 \end{bmatrix} \\
     &= \cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * \begin{bmatrix} -x_2 \\ x_1 \end{bmatrix}
   \end{aligned}

Multiplying the :math:`|\vec{\mathbf{x}}|` in, each coordinate has an :math:`|\vec{\mathbf{x}}|` above and below; the two
carrying the same number cancel. We are left with the whole point of this chapter:

.. math::
   :label: eq-rotate-formula

   R_{\theta}(\vec{\mathbf{x}}) = \cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}}),
   \qquad R_{\pi/2}(\vec{\mathbf{x}}) = \begin{bmatrix} -x_2 \\ x_1 \end{bmatrix}.

**A rotation is a blend of the point and its 90°-rotated self.** That is worth staring
at. (The Lean proofs state the blend as ``rot_eq_blend`` in ``proofs/GacalcProofs/Rotation2D.lean``, and
``rot_eq_rotPlane`` ties the rotation by an angle to the rotation by a cosine and sine read off
coordinates, ``rotPlane``, that later chapters use.) The next chapter, :doc:`geometric-product`, notices that the 90° rotation
:math:`(-x_2, x_1)` is itself a *product* — and that observation is where
the geometric product comes from.

The companion notebook, :doc:`notebooks/proof-rotate`, runs every step above with the
coordinates of :math:`\vec{\mathbf{x}}` and the angle :math:`\theta` left as symbols.
