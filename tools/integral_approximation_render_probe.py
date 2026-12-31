# Copyright (c) 2025-2026 William Emerison Six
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
"""Render one frame of the integral-approximation grapher headless, as a PNG.

Usage (inside the container, with DISPLAY set to an Xvfb)::

    PROBE=tools/integral_approximation_render_probe.py
    python $PROBE shot OUT.png [layer|plain] [scene|imgui] [select=I]
    python $PROBE diff A.png B.png

``shot`` runs the real :func:`gacalc.gl.grapher2d.run` on the runner's functions,
with the integral layer (``layer``, the default) or without it (``plain``), TeX
labels off and no saved window layout, and on frame 6 reads the framebuffer with
``glReadPixels`` (a screenshot of an llvmpipe window is black), writes the PNG
and closes the window.  ``scene`` (the default) reads before Dear ImGui is drawn,
so the picture has no menu bar and no ImGui windows; ``imgui`` reads after it,
just before the buffers swap, so it has them.  ``select=I`` selects term ``I``,
as a click on its row does.

``diff`` prints how many pixels differ between two such pictures and the box that
holds them, in pixels from the top left.
"""

import dataclasses
import pathlib
import sys
import types
import typing

import render_probe_common

from gacalc.gl import grapher2d, integral_approximation


def shot(
    out_path: pathlib.Path,
    with_layer: bool,
    with_imgui: bool,
    selected_term: int | None,
) -> None:
    """Run the grapher and save one frame as ``out_path``."""
    example: types.ModuleType = render_probe_common.load_example(
        "integral_approximation",
    )

    @dataclasses.dataclass
    class ProbeView(grapher2d.View2D):
        """The grapher's view state, with the TeX labels off."""

        show_labels: bool = False

    grapher2d.View2D = ProbeView  # ty: ignore[invalid-assignment]
    render_probe_common.capture_frame(out_path, with_imgui)
    grapher2d.run(
        example.FUNCTIONS,
        title="probe",
        layers=[
            integral_approximation.layer(
                integral_approximation.IntegralState(selected_term=selected_term),
            ),
        ]
        if with_layer
        else [],
    )


def main(arguments: typing.Sequence[str]) -> None:
    """Run the subcommand named by ``arguments[0]``."""
    match arguments:
        case ["shot", out, *modes]:
            shot(
                out_path=pathlib.Path(out),
                with_layer="plain" not in modes,
                with_imgui="imgui" in modes,
                selected_term=render_probe_common.selected_term(modes),
            )
        case ["diff", first, second]:
            render_probe_common.diff(pathlib.Path(first), pathlib.Path(second))
        case _:
            sys.stdout.write(__doc__ or "")
            sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
