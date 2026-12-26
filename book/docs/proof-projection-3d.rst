..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

Proof: Projection in Space, One Plane at a Time
================================================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

In :doc:`proof-projection` we projected :math:`\vec{\mathbf{x}}` onto :math:`\vec{\mathbf{a}}` in the plane by rotating
:math:`\vec{\mathbf{a}}` flat onto the :math:`\vec{\mathbf{e}}_1` axis, keeping the first coordinate, and rotating back. The same idea
works for vectors in space. The only new wrinkle is that **one rotation is no longer enough**: a
single turn can bring :math:`\vec{\mathbf{a}}` into a coordinate plane, but not all the way onto the :math:`\vec{\mathbf{e}}_1` axis.
So we do it **one plane at a time**, each a plain 2D rotation that leaves the third coordinate alone.

**First, swing the** :math:`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2` **shadow onto the** :math:`\vec{\mathbf{e}}_1` **axis.** Look at :math:`\vec{\mathbf{a}}`'s shadow on the
:math:`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2` plane, the point :math:`(a_1, a_2)`, of length :math:`k = \sqrt{a_1^{2} + a_2^{2}}`.
(If :math:`\vec{\mathbf{a}}` lies along :math:`\vec{\mathbf{e}}_3`, then :math:`k = 0` and there is no shadow to
swing: skip this step, since :math:`\vec{\mathbf{a}}` is already in the
:math:`\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_1` plane. Everywhere below, :math:`\vec{\mathbf{a}}` is not the zero
vector.)
Rotate the :math:`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2` plane by an angle :math:`\theta_1` with :math:`\cos(\theta_1) = a_1 / k` and
:math:`\sin(\theta_1) = -a_2 / k`, **copying the third coordinate straight down**, and
:math:`\vec{\mathbf{a}}` moves to :math:`(k,\ 0,\ a_3)`.

**Then swing the third coordinate down.** Now :math:`\vec{\mathbf{a}}` is flat in the :math:`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_3` plane.
Rotate *that* plane by an angle :math:`\theta_2` with :math:`\cos(\theta_2) = k / |\vec{\mathbf{a}}|` and
:math:`\sin(\theta_2) = -a_3 / |\vec{\mathbf{a}}|`, leaving the second coordinate alone, and
:math:`\vec{\mathbf{a}}` lands on :math:`(|\vec{\mathbf{a}}|,\ 0,\ 0) = |\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1`. Compose the two rotations and we
are back on the :math:`\vec{\mathbf{e}}_1` axis, where projection is again "keep the first coordinate".

Everything else is the same as in the plane. Each plane rotation preserves lengths and angles, so
projection commutes with it, and the rotate / keep-the-first-coordinate / rotate-back answer is the true projection.
This 3D construction is machine-checked in ``proofs/GacalcProofs/NaturalBasis.lean``
(``proj_rotXY_equivariant`` and ``proj_rotXZ_equivariant``, and the single theorem
``projectNB_eq_proj``), and ``gacalc.naturalbasis.project_nb`` runs it, checked against the
canonical projection by ``tests/test_naturalbasis.py``.

.. toctree::
   :maxdepth: 1

   notebooks/proof-projection-3d
