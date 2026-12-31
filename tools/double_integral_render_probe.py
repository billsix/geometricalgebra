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
"""Render one frame of the double-integral grapher headless, as a PNG.

Usage (inside the container, with DISPLAY set to an Xvfb)::

    PROBE=tools/double_integral_render_probe.py
    python $PROBE shot OUT.png [scene|imgui] [surface=K] [select=I[,J]] \\
        [no-prisms] [no-rectangles] [region=K[x]] [regions]
    python $PROBE diff A.png B.png

``shot`` runs the real :func:`gacalc.gl.double_integral.run` on the runner's
integrands, TeX labels off and no saved window layout, and saves frame 6.
``scene`` (the default) leaves Dear ImGui out of the picture, ``imgui`` has it.
``surface=K`` shows integrand ``K``; ``select=I`` selects outer part ``I``, as a
click on its row of "Outer sum" does, and ``select=I,J`` the prism at inner part
``J`` of it, as a click in "Prisms" does; ``no-prisms`` and ``no-rectangles``
leave out the right pane's prisms and the left pane's rectangles; ``labels``
turns the TeX labels on (an image with ``texExpToPng``), which draws the
continuous case's formulas on the left pane.  ``region=K`` integrates over the
runner's region ``K`` in place of the rectangle, and ``region=Kx`` over that
region's description for the other order of integration; ``regions`` offers
the runner's regions while integrating over the rectangle.  Either one adds
the third pane, the region from above, between the other two.

``diff`` prints how many pixels differ between two such pictures and the box that
holds them, in pixels from the top left.  A picture with and one without a
pane's layer must differ only inside that pane: the left pane is the left 40%
of the columns.
"""

import dataclasses
import pathlib
import sys
import types
import typing

import render_probe_common

from gacalc.gl import double_integral, grapher2d, grapher3d, integral_approximation


def shot(
    out_path: pathlib.Path,
    with_imgui: bool,
    surface_index: int,
    selected: tuple[int | None, int | None],
    with_prisms: bool,
    with_rectangles: bool,
    with_labels: bool = False,
    region: str = "",
    with_regions: bool = False,
) -> None:
    """Run the double-integral grapher and save one frame."""
    example: types.ModuleType = render_probe_common.load_example("double_integral")

    @dataclasses.dataclass
    class ProbeView3D(grapher3d.View3D):
        """The 3D pane's view state, on the chosen surface."""

        current: int = surface_index
        show_labels: bool = with_labels

    @dataclasses.dataclass
    class ProbeView2D(grapher2d.View2D):
        """The 2D pane's view state."""

        show_labels: bool = with_labels

    grapher3d.View3D = ProbeView3D  # ty: ignore[invalid-assignment]
    grapher2d.View2D = ProbeView2D  # ty: ignore[invalid-assignment]
    state: double_integral.DoubleIntegralState = double_integral.DoubleIntegralState(
        show_prisms=with_prisms,
    )
    if region:
        chosen: double_integral.Region = example.REGIONS[int(region.removesuffix("x"))]
        double_integral.choose_region(
            state,
            chosen.other_order if region.endswith("x") else chosen,
        )
    render_probe_common.capture_frame(out_path, with_imgui)
    double_integral.run(
        example.INTEGRANDS,
        title="probe",
        state=state,
        outer_state=integral_approximation.IntegralState(
            show_rectangles=with_rectangles,
        ),
        selection=double_integral.Selection(outer=selected[0], inner=selected[1]),
        regions=example.REGIONS if with_regions else (),
    )


def selected_parts(modes: typing.Sequence[str]) -> tuple[int | None, int | None]:
    """The ``(outer, inner)`` parts a ``select=I`` or ``select=I,J`` mode names.

    >>> selected_parts(["imgui", "select=2"])
    (2, None)
    >>> selected_parts(["select=2,1"])
    (2, 1)
    >>> selected_parts(["imgui"])
    (None, None)
    """
    mode: str
    for mode in modes:
        if mode.startswith("select="):
            parts: list[str] = mode.removeprefix("select=").split(",")
            return (int(parts[0]), int(parts[1]) if len(parts) > 1 else None)
    return (None, None)


def main(arguments: typing.Sequence[str]) -> None:
    """Run the subcommand named by ``arguments[0]``."""
    match arguments:
        case ["shot", out, *modes]:
            shot(
                out_path=pathlib.Path(out),
                with_imgui="imgui" in modes,
                surface_index=next(
                    (
                        int(mode.removeprefix("surface="))
                        for mode in modes
                        if mode.startswith("surface=")
                    ),
                    0,
                ),
                selected=selected_parts(modes),
                with_prisms="no-prisms" not in modes,
                with_rectangles="no-rectangles" not in modes,
                with_labels="labels" in modes,
                with_regions="regions" in modes
                or any(mode.startswith("region=") for mode in modes),
                region=next(
                    (
                        mode.removeprefix("region=")
                        for mode in modes
                        if mode.startswith("region=")
                    ),
                    "",
                ),
            )
        case ["diff", first, second]:
            render_probe_common.diff(pathlib.Path(first), pathlib.Path(second))
        case _:
            sys.stdout.write(__doc__ or "")
            sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
