..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

Reference Card
==============

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

This card is for looking things up, not for learning them. Each row names an operation, gives
its form in every dimension :math:`\mathcal{G}_n`, and gives the call that computes it in gacalc.
The name links to the operation's reference notebook in the appendix, which shows it for each kind
of argument in the plane and in space: the formula, the call, the coordinates the call computes,
and a figure. Each notebook ends with links to the pages that teach the operation, most of which
come later in the book.

The names used in the middle column:

.. math::

   A, B &: \text{any multivectors}, \qquad \langle A \rangle_r = \text{the part of } A
   \text{ of grade } r, \qquad \tilde{A} = \text{the reverse of } A, \\
   \vec{\mathbf{a}}, \vec{\mathbf{b}}, \vec{\mathbf{x}} &: \text{vectors}, \qquad
   m, \theta : \text{plain numbers}, \qquad i : \text{a unit bivector}, \ i * i = -1, \\
   I &= 1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \cdots * \vec{\mathbf{e}}_n
   \quad \text{(the unit of area in the plane, of volume in space)}.

.. list-table::
   :header-rows: 1
   :widths: 24 46 30
   :class: longtable

   * - Operation
     - In every dimension
     - In gacalc
   * - :doc:`The geometric product <notebooks/reference-geometric-product>`
     - :math:`\vec{\mathbf{e}}_i * \vec{\mathbf{e}}_i = 1`,
       :math:`\vec{\mathbf{e}}_i * \vec{\mathbf{e}}_j = -\vec{\mathbf{e}}_j * \vec{\mathbf{e}}_i`
     - ``A * B``
   * - :doc:`Grade projection <notebooks/reference-grade-projection>`
     - :math:`\langle A \rangle_r`
     - ``A.r_vector_part(r)``
   * - :doc:`The reverse <notebooks/reference-reverse>`
     - :math:`\langle \tilde{A} \rangle_r = (-1)^{r * (r - 1) / 2} * \langle A \rangle_r`
     - ``A.reverse()``
   * - :doc:`Magnitude <notebooks/reference-magnitude>`
     - :math:`|A| = \sqrt{\langle \tilde{A} * A \rangle_0}`
     - ``A.magnitude()``
   * - :doc:`The inverse <notebooks/reference-inverse>`
     - :math:`A^{-1} = \tilde{A} / |A|^2` (a vector, a blade, a versor)
     - ``A.inverse()``
   * - :doc:`The dot product <notebooks/reference-dot-product>`
     - :math:`A \cdot B = \sum_{r, s \geq 1} \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{|r - s|}`
     - ``A.dot(B)``
   * - :doc:`The wedge product <notebooks/reference-wedge-product>`
     - :math:`A \wedge B = \sum_{r, s} \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{r + s}`
     - ``A ^ B``
   * - :doc:`The cross product <notebooks/reference-cross-product>` (space only)
     - :math:`\vec{\mathbf{a}} \times \vec{\mathbf{b}} = (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}) * I^{-1}`
     - ``a.cross(b)``
   * - :doc:`Angle, area, volume and the unit bivector <notebooks/reference-angle-area-volume>`
     - :math:`\cos(\theta) = \frac{\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}}{|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|}`,
       :math:`\text{area} = |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|`
     - ``a.cosine(b)``, ``a.area(b)``
   * - :doc:`Projection and rejection <notebooks/reference-projection-rejection>`
     - :math:`\operatorname{proj}(A; B) = (A \cdot B) * B^{-1}`,
       :math:`\operatorname{rej}(A; B) = (A \wedge B) * B^{-1}`
     - ``A.projected_onto(B)``, ``A.rejected_away_from(B)``
   * - :doc:`Reflection <notebooks/reference-reflection>`
     - :math:`\operatorname{ref}(A; B) = \operatorname{proj}(A; B) - \operatorname{rej}(A; B)`
     - ``A.reflected_across(B)``
   * - :doc:`Rotation <notebooks/reference-rotation>`
     - :math:`\vec{\mathbf{r}}(\vec{\mathbf{x}}; \theta) = R * \vec{\mathbf{x}} * \tilde{R}`,
       :math:`R = \cos(\theta / 2) - \sin(\theta / 2) * i`
     - ``plane_rotation(a, b)(θ)``
   * - :doc:`The dual <notebooks/reference-dual>`
     - :math:`A^{*} = A * I^{-1}`
     - ``A.dual()``
   * - :doc:`Scaling and translation <notebooks/reference-scaling-translation>`
     - :math:`s(\vec{\mathbf{x}}; m) = m * \vec{\mathbf{x}}`, :math:`t(\vec{\mathbf{x}}; \vec{\mathbf{b}}) = \vec{\mathbf{x}} + \vec{\mathbf{b}}`
     - ``uniform_scale(m=m)``, ``translate(b=b)``
   * - :doc:`The reciprocal frame <notebooks/reference-reciprocal-frame>`
     - :math:`\vec{\mathbf{a}}^1 \cdot \vec{\mathbf{a}} = 1`, :math:`\vec{\mathbf{a}}^1 \cdot \vec{\mathbf{b}} = 0`
     - ``reciprocal_frame([a, b])``
   * - :doc:`The scalar product and the contractions <notebooks/reference-scalar-product-contractions>`
     - :math:`\langle A * B \rangle_0`
     - ``A.scalar_product(B)``, ``A < B``, ``A > B``
   * - :doc:`Even and odd parts <notebooks/reference-even-odd-parts>`
     - :math:`A^{+} = \langle A \rangle_0 + \langle A \rangle_2 + \cdots`
     - ``A.even_part()``, ``A.odd_part()``
   * - :doc:`The exponential <notebooks/reference-exponential>`
     - :math:`e^{\theta * i} = \cos(\theta) + \sin(\theta) * i`
     - ``A.exp()``
