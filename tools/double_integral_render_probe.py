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
"""Render one frame of the double-integral grapher's parts headless, as a PNG.

Usage (inside the container, with DISPLAY set to an Xvfb)::

    PROBE=tools/double_integral_render_probe.py
    python $PROBE shot OUT.png [prisms|plain] [scene|imgui] [surface=K]
    python $PROBE diff A.png B.png

``shot`` runs the real :func:`gacalc.gl.grapher3d.run` on the runner's
integrands, with the prism layer (``prisms``, the default) or without it
(``plain``), TeX labels off and no saved window layout, and saves frame 6.
``scene`` (the default) leaves Dear ImGui out of the picture, ``imgui`` has it.
``surface=K`` shows integrand ``K``.

``diff`` prints how many pixels differ between two such pictures and the box that
holds them, in pixels from the top left.
"""

import dataclasses
import pathlib
import sys
import types
import typing

import render_probe_common

from gacalc.gl import double_integral, grapher3d


def shot(
    out_path: pathlib.Path,
    with_prisms: bool,
    with_imgui: bool,
    surface_index: int,
) -> None:
    """Run the 3D grapher on the runner's integrands and save one frame."""
    example: types.ModuleType = render_probe_common.load_example("double_integral")

    @dataclasses.dataclass
    class ProbeView(grapher3d.View3D):
        """The grapher's view state, on the chosen surface, TeX labels off."""

        current: int = surface_index
        show_labels: bool = False

    grapher3d.View3D = ProbeView  # ty: ignore[invalid-assignment]
    render_probe_common.capture_frame(out_path, with_imgui)
    grapher3d.run(
        [
            grapher3d.Surface(
                fn=integrand.fn,
                label=integrand.label,
                color=integrand.color,
                latex=integrand.latex,
            )
            for integrand in example.INTEGRANDS
        ],
        title="probe",
        layers=[double_integral.prism_layer()] if with_prisms else [],
    )


def main(arguments: typing.Sequence[str]) -> None:
    """Run the subcommand named by ``arguments[0]``."""
    match arguments:
        case ["shot", out, *modes]:
            shot(
                out_path=pathlib.Path(out),
                with_prisms="plain" not in modes,
                with_imgui="imgui" in modes,
                surface_index=next(
                    (
                        int(mode.removeprefix("surface="))
                        for mode in modes
                        if mode.startswith("surface=")
                    ),
                    0,
                ),
            )
        case ["diff", first, second]:
            render_probe_common.diff(pathlib.Path(first), pathlib.Path(second))
        case _:
            sys.stdout.write(__doc__ or "")
            sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
