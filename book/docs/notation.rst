..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

How This Book Writes Functions
==============================

.. note::

   Draft. The prose is agent-drafted; the maintainer's voice pass is pending.

A function is a machine: something goes in, something comes out. High school calls the input
:math:`x` and the output :math:`y`, and this book keeps those two names all the way through.

What varies, and what you hold still
------------------------------------

You have written :math:`y = f(x) = m * x + b` many times. The letters on the right are not all alike.
To draw one line you chose :math:`m` and :math:`b`, held them still, and let :math:`x` run along the
axis. :math:`x` is the input; :math:`m` and :math:`b` are constants: chosen once, then held.

This book builds that line from two simpler machines, and writes the constant of each one as a
subscript on its name. The machine "stretch by :math:`m`" is :math:`S_m`, and the machine "slide by
:math:`b`" is :math:`T_b` (T for *translate*):

.. math::
   :label: eq-notation-subscript

   S_m(x) = m * x, \qquad T_b(x) = x + b.

The subscript is held still; what goes in the parentheses varies. Other constants make other
machines: :math:`S_2` doubles, :math:`S_3` triples, :math:`T_1` adds 1. A function written without
its parentheses, :math:`S_2`, is the machine itself, before anything is put in.

In the plane a stretch can hold one constant for each axis: :math:`S_{m_1, m_2}` multiplies the first
coordinate by :math:`m_1` and the second by :math:`m_2`, so :math:`S_m` is :math:`S_{m, m}`. The
preview's sheet stretched to twice its width was :math:`S_{2, 1}`.

One machine after another
-------------------------

Feeding the output of one machine into another is **composition**. Write :math:`\circ` between
them and read right to left: the right-hand machine goes first.

.. math::

   T_3 \circ S_2 \qquad \text{double, then add 3.}

Put :math:`5` in: :math:`S_2(5) = 10`, then :math:`T_3(10) = 13`. The other order is another machine:

.. math::

   S_2 \circ T_3 \qquad \text{add 3, then double,}

and :math:`5` goes to :math:`T_3(5) = 8`, then to :math:`S_2(8) = 16`. Nothing along the way needed a
letter of its own. And :math:`m * x + b` is itself two machines, a stretch and then a slide:

.. math::
   :label: eq-notation-composition

   f = T_b \circ S_m, \qquad f(x) = T_b(S_m(x)) = m * x + b.

The machine that undoes another is its inverse, written with :math:`{}^{-1}` on the name:
"subtract 3" undoes "add 3", so :math:`T_3^{-1} = T_{-3}`, and :math:`S_2^{-1} = S_{1/2}`.

One input at a time
-------------------

To work out one value, say what the input is, then write the function as always:

   Let :math:`x = 4`. Then :math:`f(x) = 2 * 4 + 1 = 9`.

The function keeps its general input, :math:`x`, and the sentence before it says which input you mean.

Vectors
-------

From the next chapter on, most inputs and outputs are vectors. A vector is written bold, with an
arrow: :math:`\vec{\mathbf{x}}` goes in, :math:`\vec{\mathbf{y}}` comes out. A plain letter is an ordinary
number. The numbers that locate a vector are its coordinates, written plain with a subscript,
:math:`x_1` and :math:`x_2`; which direction each one counts along is written with it,
:math:`\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1 + x_2 * \vec{\mathbf{e}}_2`, and
:doc:`vectors-as-number-lines` says what that means.

The input of a function is one name, :math:`\vec{\mathbf{x}}`, never that sum. The sum belongs on the right-hand
side, where the function says what it does with the coordinates.

Two directions get names of their own. What you called the x-axis is **the** :math:`\vec{\mathbf{e}}_1`
**axis**, and what you called the y-axis is **the** :math:`\vec{\mathbf{e}}_2` **axis**. The old names
would mislead here: :math:`\vec{\mathbf{x}}` is the input, and it may point anywhere.

Some things take two vectors on equal terms: a sum :math:`\vec{\mathbf{a}} + \vec{\mathbf{b}}`, a product
:math:`\vec{\mathbf{a}} * \vec{\mathbf{b}}`, the two ends of a segment. Neither one is *the* input, so they keep
their own letters.

Later chapters name more machines the same way, each with its constants in the subscript (and,
for a rotation from one direction to another, the superscript): the rotation by an angle
:math:`R_\theta`, the rotation from :math:`\vec{\mathbf{a}}`'s direction to :math:`\vec{\mathbf{b}}`'s
:math:`R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}`, and the projection onto :math:`\vec{\mathbf{a}}`,
:math:`\operatorname{proj}_{\vec{\mathbf{a}}}`.

The companion notebook runs each machine on this page.

.. toctree::
   :maxdepth: 1

   notebooks/notation
