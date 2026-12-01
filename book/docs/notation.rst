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
axis. This book says so in the notation:

.. math::
   :label: eq-notation-semicolon

   y = f(x; m, b) = m * x + b.

What is left of the semicolon varies. What is right of it is a constant: chosen once, then held.
Other constants make another machine: :math:`f(x; 2, 1)` is the line :math:`2 * x + 1`, and
:math:`f(x; 3, 1)` the steeper line :math:`3 * x + 1`.

Most mathematics books write only :math:`f(x)` and leave :math:`m` and :math:`b` to be understood.
When this book's way of writing something differs from the usual one, the page that introduces it
shows both, joined by a special equals sign:

.. math::

   f(x; m, b) \overset{\text{def}}{=} f(x).

The sign :math:`\overset{\text{def}}{=}` is read "is defined to be". It joins two names for one thing,
and there is nothing to prove. A plain :math:`=` joins two things worked out to be the same, and you
may ask why.

An unnamed input
----------------

Take the machine "add 3". It adds 3 to whatever comes in, so write an empty box where the input goes:

.. math::

   \Box + 3.

The box needs no name, because only one thing goes in. Put :math:`5` in the box and out comes
:math:`8`. The machine "double it" is :math:`2 * \Box`. With the constants filled in and the input
left open, :eq:`eq-notation-semicolon` is the machine :math:`f(\Box; m, b)`.

Why leave the input unnamed? For **composition**, one machine after another. Write
:math:`\circ` between them and read right to left: the right-hand machine goes first, and its output
drops into the box of the left-hand one.

.. math::

   (\Box + 3) \circ (2 * \Box) \qquad \text{double, then add 3.}

Put :math:`5` in: :math:`2 * 5 = 10`, then :math:`10 + 3 = 13`. The other order is another machine:

.. math::

   (2 * \Box) \circ (\Box + 3) \qquad \text{add 3, then double,}

and :math:`5` goes to :math:`5 + 3 = 8`, then to :math:`2 * 8 = 16`. Nothing along the way needed a
letter of its own. And :math:`m * x + b` is itself two machines, a stretch and then a slide:

.. math::
   :label: eq-notation-composition

   f(\Box; m, b) = (\Box + b) \circ (m * \Box).

The machine that undoes another is its inverse, written with :math:`{}^{-1}` on the name: "subtract
3" undoes "add 3", so :math:`(\Box + 3)^{-1} = \Box - 3`.

One input at a time
-------------------

To work out one value, say what the input is, then write the function as always:

   Let :math:`x = 4`. Then :math:`f(x; 2, 1) = 2 * 4 + 1 = 9`.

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

The companion notebook runs each machine on this page.

.. toctree::
   :maxdepth: 1

   notebooks/notation
