# Copyright (c) 2025-2027 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
#
# This library is free software; you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License, version
# 2.1, as published by the Free Software Foundation.
#
# This library is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License (the LICENSE file in this repository)
# for more details.

"""What the two "everything" notebooks compute and show, one short name for each step.

``operations_2d`` and ``operations_3d`` hold the functions a notebook builds,
``checks_2d`` and ``checks_3d`` its equalities, and ``proofs_2d`` and ``proofs_3d`` its
proofs. A notebook's cell names one and passes the values it is about, so a reader meets
``proofs.dot_keeps_the_part_along(x=x, a=a)`` and not the LaTeX of its seven lines. The
checks and proofs need IPython (``gacalc.nbdisplay``).
"""
