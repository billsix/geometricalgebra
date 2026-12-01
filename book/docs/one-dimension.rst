..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

One Dimension: m·x + b
======================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

You have graphed :math:`y = m * x + b` many times: inputs across, outputs up, a straight line.
This chapter plots it again from nothing, without the habit of putting the output up, so that the
habit can be built back up later as a choice. Then it takes the function apart into two simpler
ones, drawn as number lines that move.

A table
-------

The input is an arrow on a number line, :math:`\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1`: :math:`x_1`
steps along the line's direction :math:`\vec{\mathbf{e}}_1`. Written the way :doc:`notation` says, the
function is

.. math::

   \vec{\mathbf{y}} = f(\vec{\mathbf{x}}; m, \vec{\mathbf{b}}) = m * \vec{\mathbf{x}} + \vec{\mathbf{b}},

with the intercept an arrow on the same line, :math:`\vec{\mathbf{b}} = b_1 * \vec{\mathbf{e}}_1`. Pick
:math:`m = 2` and :math:`\vec{\mathbf{b}} = 1 * \vec{\mathbf{e}}_1` and fill in the table the way a child does:

.. list-table::
   :header-rows: 1

   * - :math:`x_1`
     - :math:`-3`
     - :math:`-2`
     - :math:`-1`
     - :math:`0`
     - :math:`1`
     - :math:`2`
     - :math:`3`
   * - :math:`y_1`
     - :math:`-5`
     - :math:`-3`
     - :math:`-1`
     - :math:`1`
     - :math:`3`
     - :math:`5`
     - :math:`7`

Each row on two number lines
----------------------------

Draw one column of the table at a time. The input goes on a number line, a dot at :math:`x_1`. The
output goes on a second number line pointing the same way, a dot at :math:`y_1`. The picture says
only that this input goes to this output. The companion notebook draws one column, then three, then
all seven, one row each.

Stack the rows, :math:`x_1 = -3` at the top, and tilt your head to the right. The output dots fall
on a straight line. But the dots on their own are no more a graph than the table is: the line
appeared only because the rows were stacked in order, one step apart, in a second direction the
function knows nothing about. On graph paper you put each output up, at a right angle to its input,
and got the same line. Nothing in :math:`f` points up; its input and its output both point along
:math:`\vec{\mathbf{e}}_1`. "Up" was a choice, and :doc:`plotting-a-table` makes it with a
multiplication, once the book has a second direction to point in.

Two steps, counted on relative number lines
-------------------------------------------

Now take the function apart. Two functions act on the input:

- The **uniform scale** stretches it by the factor :math:`m`:
  :math:`s(\vec{\mathbf{x}}; m) = m * \vec{\mathbf{x}}`. A negative :math:`m` also flips it.
- The **translate** slides it along the line by :math:`\vec{\mathbf{b}}`:
  :math:`t(\vec{\mathbf{x}}; \vec{\mathbf{b}}) = \vec{\mathbf{x}} + \vec{\mathbf{b}}`.

Scale first, then translate:

.. math::
   :label: eq-mx-plus-b

   f(\Box; m, \vec{\mathbf{b}}) = t(\Box; \vec{\mathbf{b}}) \circ s(\Box; m),
   \qquad
   \vec{\mathbf{y}} = f(\vec{\mathbf{x}}; m, \vec{\mathbf{b}}) = m * \vec{\mathbf{x}} + \vec{\mathbf{b}}.

In coordinates that is :math:`(m * x_1 + b_1) * \vec{\mathbf{e}}_1`.

Think of each step as moving the number line itself, the way skip counting is taught, with a second
line whose marks are :math:`m` apart. The scale leaves behind a number line with its :math:`0` where it
was and its marks :math:`m` apart. The translate slides that line by :math:`\vec{\mathbf{b}}`, so its
:math:`0` sits at :math:`b_1`. Draw one such relative number line per step, above the input's line.
A point can be counted on any of them: the mark :math:`x_1` on the top line sits at
:math:`b_1 + x_1 * m` on the input's line, which is the output. With the table's numbers, two marks on
the top line sit above :math:`5`.

There are two ways to read it (:doc:`relative-graph-paper` later reads a whole sheet of graph paper the same
two ways). Right to left,
every step is measured on the input's line: stretch :math:`2` to :math:`4`, then slide by :math:`1` to
:math:`5`. Left to right, every step is measured on the line the earlier steps left behind: on the top
line the point is simply two marks from its :math:`0`. The function moved the number line; the point
stayed on its mark.

What is still missing is the second direction that "up" needs. :doc:`plotting-a-table` brings it in,
and turns the tilt of your head into a multiplication.

.. toctree::
   :maxdepth: 1

   notebooks/one-dimension
