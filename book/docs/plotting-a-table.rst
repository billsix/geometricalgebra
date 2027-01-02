..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.


Plotting a Table
================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

Long before this book you plotted functions from a table. You wrote the inputs in one row, worked
out each output beneath it, and marked a point for each column on graph paper.
:doc:`one-dimension` drew each column of that table on one line: the input :math:`\vec{\mathbf{x}}` and the
output :math:`\vec{\mathbf{y}}`, both pointing along :math:`\vec{\mathbf{e}}_1`, and ended by asking you to tilt your head
to see the graph. This chapter replaces the tilt with the quarter turn of :doc:`proof-rotate`.

The table
---------

Take :math:`\vec{\mathbf{y}} = f(\vec{\mathbf{x}}) = m * \vec{\mathbf{x}} + \vec{\mathbf{b}}`, the function of :doc:`one-dimension`, with
:math:`m = 1` and :math:`\vec{\mathbf{b}} = 2 * \vec{\mathbf{e}}_1`. The table a child fills in holds the coordinates along
:math:`\vec{\mathbf{e}}_1`, for :math:`x_1 = -5, \ldots, 5`:

.. list-table::
   :header-rows: 1

   * - :math:`x_1`
     - :math:`-5`
     - :math:`-4`
     - :math:`\ldots`
     - :math:`0`
     - :math:`1`
     - :math:`2`
     - :math:`\ldots`
     - :math:`5`
   * - :math:`y_1`
     - :math:`-3`
     - :math:`-2`
     - :math:`\ldots`
     - :math:`2`
     - :math:`3`
     - :math:`4`
     - :math:`\ldots`
     - :math:`7`

Each column is two arrows on one line. The input is :math:`\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1`. The output is
:math:`\vec{\mathbf{y}} = y_1 * \vec{\mathbf{e}}_1`. Nothing so far points up.

Turn the output
---------------

:doc:`proof-rotate` turned a vector a quarter turn counterclockwise by trading its two coordinates
and changing one sign (beside equation :eq:`eq-rotate-formula`): :math:`R_{\pi/2}` sends
:math:`x_1 * \vec{\mathbf{e}}_1 + x_2 * \vec{\mathbf{e}}_2` to
:math:`-x_2 * \vec{\mathbf{e}}_1 + x_1 * \vec{\mathbf{e}}_2`. The output has no
:math:`\vec{\mathbf{e}}_2` part, so turning it gives

.. math::
   :label: eq-turned-output

   R_{\pi/2}(\vec{\mathbf{y}})
   = R_{\pi/2}(y_1 * \vec{\mathbf{e}}_1)
   = y_1 * \vec{\mathbf{e}}_2.

The output has the same number :math:`y_1` and the same length, but it now points along
:math:`\vec{\mathbf{e}}_2`, a quarter turn counterclockwise from where it was.

Plot
----

Vector addition puts one arrow at the tip of another. Put the turned output at the tip of its
input:

.. math::
   :label: eq-plotted-point

   p(\vec{\mathbf{x}}) = \vec{\mathbf{x}} + R_{\pi/2}(f(\vec{\mathbf{x}}))
        = x_1 * \vec{\mathbf{e}}_1 + y_1 * \vec{\mathbf{e}}_2.

That is the point you marked on graph paper: :math:`x_1` steps along :math:`\vec{\mathbf{e}}_1`,
then :math:`y_1` steps along :math:`\vec{\mathbf{e}}_2`. Do it for every column of the table and
the dots fall on the line :math:`y_1 = m * x_1 + b_1`, the same line :doc:`one-dimension` asked you to
find by tilting your head. The quarter turn did the tilt. (The Lean proofs state equation
:eq:`eq-plotted-point` as ``plotted_point_eq_rot90`` in ``proofs/GacalcProofs/NaturalBasis2D.lean``.)

The other way
-------------

The direction of the turn matters. Turn the output clockwise instead, to
:math:`-R_{\pi/2}(\vec{\mathbf{y}}) = -y_1 * \vec{\mathbf{e}}_2`, and every dot with a positive output
lands below the axis: the graph comes out upside down. Counterclockwise is the turn that carries
:math:`\vec{\mathbf{e}}_1` to :math:`\vec{\mathbf{e}}_2`, and it is the one this book uses.

A table that is not a line
--------------------------

Nothing above used :math:`m * \vec{\mathbf{x}} + \vec{\mathbf{b}}`. Take :math:`f(\vec{\mathbf{x}}) = x_1 * \vec{\mathbf{x}}`, the parabola you
plotted next, which needs no constants. The output :math:`x_1 * x_1 * \vec{\mathbf{e}}_1` turns to
:math:`x_1 * x_1 * \vec{\mathbf{e}}_2`, and the point
:math:`p(\vec{\mathbf{x}}) = x_1 * \vec{\mathbf{e}}_1 + x_1 * x_1 * \vec{\mathbf{e}}_2` traces the curve. Any
function whose outputs point along :math:`\vec{\mathbf{e}}_1` can be plotted this way.

The same turn, as a product
---------------------------

The next page, :doc:`geometric-product`, writes the quarter turn as a multiplication, on the right by
:math:`\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2`. In that form the plotted point is

.. math::
   :label: eq-plotted-point-product

   p(\vec{\mathbf{x}}) = \vec{\mathbf{x}} + f(\vec{\mathbf{x}}) * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2),

the same point (``plotted_point_eq`` in the same Lean file). Nothing before that page needs it.

The companion notebook computes each step with symbols, checks :eq:`eq-plotted-point` against the
point written out directly, and draws the table, the turn and the plot.

.. toctree::
   :maxdepth: 1

   notebooks/plotting-a-table
