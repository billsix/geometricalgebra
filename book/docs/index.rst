..
   Copyright (c) 2026 William Emerison Six

   Permission is granted to copy, distribute and/or modify this document
   under the terms of the GNU Free Documentation License, Version 1.3
   or any later version published by the Free Software Foundation;
   with no Invariant Sections, no Front-Cover Texts, and no Back-Cover Texts.

   A copy of the license is available at
   https://www.gnu.org/licenses/fdl-1.3.html.

Geometry 2
==========

The book's two halves follow the plane first and space second. Part I stays in two dimensions:
rotation, the geometric product, projection, reflection, and the algebra behind them. Part II
starts again from the geometric product in three dimensions. Part IV collects the explorations:
notebooks with no page of their own, which you can run and change yourself.

A reference card comes first: one page that lists every operation with its form in every
dimension and the call that computes it. Each row links to a reference notebook in the appendix,
which shows that operation for the plane and for space, in coordinates and with figures, and links
to the pages that teach it. The card and the appendix are for looking things up; the book itself
starts at Part I.

.. rubric:: Running the notebooks yourself

Each page that calculates has a companion notebook, shown after the page, and Part IV is
notebooks only. Every one of them runs on your own computer, like a graphing calculator: change
the values and run it again to see the new result and the new pictures. In the book's source
repository (https://github.com/billsix/geometricalgebra), ``make jupyter`` starts JupyterLab
in the ``notebooks/`` directory, which holds every notebook. Its ``README.md`` lists each
notebook with its page.

.. rubric:: How the results build on each other

Each page builds only on pages before it. In the graph below each box is a page that proves
something, and an arrow from one box to another means the second page builds on the first. An
arrow is left out when a longer path already shows it, so a page builds on everything that leads
to it. Part III rebuilds the plane from scratch, so it is its own chain. :doc:`proof-dependencies`
draws every result separately, with the comparisons as well, and lists what each one needs.

.. graphviz:: _generated/proof-dependencies-pages.dot

.. toctree::
   :maxdepth: 1
   :caption: Reference card

   reference-card

.. toctree::
   :maxdepth: 2
   :numbered:
   :caption: Part I — The plane

   hook
   notebooks/preview-moving-a-triangle
   canonical-form
   notation
   one-dimension
   multiplication
   trigonometry
   sets
   vectors-as-number-lines
   vector-addition
   geometry-from-vectors
   rotate
   plotting-a-table
   geometric-product
   rotation-graph-paper
   relative-graph-paper
   projection
   product-from-projection
   reflection
   orthogonal
   why-projection-works
   dual
   defining-g2
   levels-of-abstraction
   interactive-calculator

.. toctree::
   :maxdepth: 2
   :numbered:
   :caption: Part II — Space

   three-dimensions
   blade-square-sign
   angle-in-any-dimension
   projection-rejection-3d
   dual-3d
   reflection-3d
   frames-qr

.. toctree::
   :maxdepth: 2
   :numbered:
   :caption: Part III — The 2D Bootstrap

   bootstrap-rotation
   bootstrap-projection
   bootstrap-rotation-from-projection
   bootstrap-product
   bootstrap-projection-from-product
   bootstrap-rotation-from-product

.. toctree::
   :maxdepth: 2
   :numbered:
   :caption: Part IV — Explorations

   notebooks/displaymv
   notebooks/displayg2
   notebooks/displayg2areas
   notebooks/displayg2transforms
   notebooks/displaytransforms
   notebooks/displayrotations
   notebooks/displaygraded
   notebooks/displayg3
   notebooks/displayg3measures
   notebooks/displayvectorcalc
   notebooks/displayproofs

.. toctree::
   :maxdepth: 1
   :caption: Reference

   proof-dependencies
   api

.. Everything after this line is an appendix in the PDF: each reference notebook is a lettered
   chapter. The two headings above are rubrics, not sections, so that every page of the toctrees
   is a chapter of the PDF; under a section they would all be sections of that one chapter.

.. raw:: latex

   \appendix

.. toctree::
   :maxdepth: 2
   :caption: Appendix — From coordinates to the definition

   wedge-from-the-definition

.. toctree::
   :maxdepth: 1
   :caption: Appendix — Reference notebooks

   notebooks/reference-geometric-product
   notebooks/reference-grade-projection
   notebooks/reference-reverse
   notebooks/reference-magnitude
   notebooks/reference-inverse
   notebooks/reference-dot-product
   notebooks/reference-wedge-product
   notebooks/reference-cross-product
   notebooks/reference-angle-area-volume
   notebooks/reference-projection-rejection
   notebooks/reference-reflection
   notebooks/reference-rotation
   notebooks/reference-dual
   notebooks/reference-scaling-translation
   notebooks/reference-reciprocal-frame
   notebooks/reference-scalar-product-contractions
   notebooks/reference-even-odd-parts
   notebooks/reference-exponential
