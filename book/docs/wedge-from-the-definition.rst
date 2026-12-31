..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

The Wedge, from Coordinates to the Definition
=============================================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

Books on geometric algebra define the wedge of any two elements, in any dimension, in one line:

.. math::
   :label: eq-wedge-definition

   A \wedge B = \sum_{r, s} \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{r + s}

(Hestenes and Sobczyk, *Clifford Algebra to Geometric Calculus*, equation 1.22). It says: split each
factor into its grade parts, multiply every part of one by every part of the other, and from each
product keep only the grade that is the two grades added. This page starts at the number you already
know how to compute for two vectors of the plane and climbs to that line, one step at a time.

Multiply the two vectors out
----------------------------

Let :math:`\vec{\mathbf{a}} = a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2` and
:math:`\vec{\mathbf{b}} = b_1 * \vec{\mathbf{e}}_1 + b_2 * \vec{\mathbf{e}}_2`. By
:eq:`eq-g2-vector-times-vector`,

.. twin: GacalcProofs.Gn.Dim2.mul_coords

.. math::
   :label: eq-wedge-chain-product

   \vec{\mathbf{a}} * \vec{\mathbf{b}}
     = (a_1 * b_1 + a_2 * b_2)
       + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2.

The first term is a scalar, grade 0. The second is a bivector, grade 2, and it is the wedge. (Lean:
``mul_coords`` in ``proofs/GacalcProofs/GnG2G3.lean``, in the section for two dimensions.)

Climb to the definition
-----------------------

Start from the wedge in coordinates. Each line says the same thing as the line above it.

.. twin: GacalcProofs.Gn.Dim2.outer_vec_coords

.. math::
   :label: eq-wedge-chain

   \begin{aligned}
   & (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 \\
     &= \langle (a_1 * b_1 + a_2 * b_2)
        + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 \rangle_2
       && \text{keep grade 2} \\
     &= \langle (a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2)
        * (b_1 * \vec{\mathbf{e}}_1 + b_2 * \vec{\mathbf{e}}_2) \rangle_2
       && \text{the product in coordinates} \\
     &= \langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2
       && \text{a vector in coordinates} \\
     &= \langle \langle \vec{\mathbf{a}} \rangle_1
        * \langle \vec{\mathbf{b}} \rangle_1 \rangle_{1 + 1}
       && \text{a vector is its own grade-1 part} \\
     &= \sum_{r, s} \langle \langle \vec{\mathbf{a}} \rangle_r
        * \langle \vec{\mathbf{b}} \rangle_s \rangle_{r + s}
       && \text{the other eight terms are 0} \\
     &= \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}
       && \text{the definition}
   \end{aligned}

The second line up from the bottom is the one that looks like it does the most, and it adds nothing at
all. In the plane :math:`r` and :math:`s` each run over 0, 1 and 2, so the sum has nine terms, the
nine parts of :eq:`eq-g2-product-by-grades`:

.. math::

   \begin{aligned}
   & \langle \langle \vec{\mathbf{a}} \rangle_0 * \langle \vec{\mathbf{b}} \rangle_0 \rangle_0
     + \langle \langle \vec{\mathbf{a}} \rangle_0 * \langle \vec{\mathbf{b}} \rangle_1 \rangle_1
     + \langle \langle \vec{\mathbf{a}} \rangle_0 * \langle \vec{\mathbf{b}} \rangle_2 \rangle_2 \\
   & + \langle \langle \vec{\mathbf{a}} \rangle_1 * \langle \vec{\mathbf{b}} \rangle_0 \rangle_1
     + \langle \langle \vec{\mathbf{a}} \rangle_1 * \langle \vec{\mathbf{b}} \rangle_1 \rangle_2
     + \langle \langle \vec{\mathbf{a}} \rangle_1 * \langle \vec{\mathbf{b}} \rangle_2 \rangle_3 \\
   & + \langle \langle \vec{\mathbf{a}} \rangle_2 * \langle \vec{\mathbf{b}} \rangle_0 \rangle_2
     + \langle \langle \vec{\mathbf{a}} \rangle_2 * \langle \vec{\mathbf{b}} \rangle_1 \rangle_3
     + \langle \langle \vec{\mathbf{a}} \rangle_2 * \langle \vec{\mathbf{b}} \rangle_2 \rangle_4.
   \end{aligned}

A vector has no scalar part and no bivector part, so
:math:`\langle \vec{\mathbf{a}} \rangle_0 = \langle \vec{\mathbf{a}} \rangle_2 = 0`, and the same for
:math:`\vec{\mathbf{b}}`. Every term but the middle one has a factor of 0.

(Lean: ``outer_vec_coords`` in ``proofs/GacalcProofs/GnG2G3.lean`` proves the chain. It runs from the
definition down to coordinates, with the nine terms written out as a step of their own; every step is an
equality, so it reads both ways.)

What the one line is for
------------------------

For two vectors the definition is a long way around to
:math:`\langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2`. What it buys is that nothing in it
mentions two vectors, or the plane. Give it a vector and a bivector, or two general elements, or a
space of ten dimensions, and it still says what to do.

The companion notebook computes every line of the chain with gacalc.

.. toctree::
   :maxdepth: 1

   notebooks/wedge-from-the-definition
