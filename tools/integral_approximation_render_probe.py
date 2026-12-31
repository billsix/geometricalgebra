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
import importlib.machinery
import importlib.util
import os
import pathlib
import sys
import tempfile
import types
import typing

import glfw
import numpy as np
import OpenGL.GL as GL
from PIL import Image

from gacalc.gl import cayley_gl, grapher2d, integral_approximation

#: The frame that is captured: the first few frames of an ImGui program are not
#: settled (windows take their first size on the second).
CAPTURED_FRAME: int = 6


def read_framebuffer(window: typing.Any) -> np.ndarray:
    """The back buffer as rows of RGB pixels, top row first."""
    width: int
    height: int
    width, height = glfw.get_framebuffer_size(window)
    # rows are packed with no padding, whatever the width
    GL.glPixelStorei(GL.GL_PACK_ALIGNMENT, 1)
    raw: bytes = GL.glReadPixels(
        0,
        0,
        width,
        height,
        GL.GL_RGB,
        GL.GL_UNSIGNED_BYTE,
    )
    bottom_up: np.ndarray = np.frombuffer(raw, dtype=np.uint8).reshape(
        height,
        width,
        3,
    )
    return np.flipud(bottom_up)


def shot(
    out_path: pathlib.Path,
    with_layer: bool,
    with_imgui: bool,
    selected_term: int | None,
) -> None:
    """Run the grapher and save frame ``CAPTURED_FRAME`` as ``out_path``."""
    repo_root: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
    example_spec: importlib.machinery.ModuleSpec | None = (
        importlib.util.spec_from_file_location(
            "integral_approximation_example",
            repo_root / "examples" / "integral_approximation.py",
        )
    )
    assert example_spec is not None and example_spec.loader is not None
    example: types.ModuleType = importlib.util.module_from_spec(example_spec)
    example_spec.loader.exec_module(example)
    # Dear ImGui reads and writes imgui.ini in the working directory: run in an
    # empty one, so a layout saved by an earlier run does not move the windows.
    out_path = out_path.resolve()
    os.chdir(tempfile.mkdtemp(prefix="integral-probe-"))

    @dataclasses.dataclass
    class ProbeView(grapher2d.View2D):
        """The grapher's view state, with the TeX labels off."""

        show_labels: bool = False

    grapher2d.View2D = ProbeView  # ty: ignore[invalid-assignment]
    frames: list[int] = [0]

    def save(window: typing.Any) -> None:
        image: np.ndarray = read_framebuffer(window)
        Image.fromarray(image).save(out_path)
        lit_pixels: int = int((image.sum(axis=2) > 60).sum())
        sys.stdout.write(
            f"wrote {out_path} ({image.shape[1]}x{image.shape[0]}), "
            f"{lit_pixels} non-dark pixels\n",
        )
        glfw.set_window_should_close(window, True)

    def end_frame(window: typing.Any, impl: typing.Any) -> None:
        """``cayley_gl.end_frame``, with the capture before or after ImGui is drawn."""
        frames[0] += 1
        capture: bool = frames[0] == CAPTURED_FRAME
        if capture and not with_imgui:
            save(window)
        cayley_gl.imgui.render()
        impl.render(cayley_gl.imgui.get_draw_data())
        if capture and with_imgui:
            save(window)
        glfw.swap_buffers(window)

    cayley_gl.end_frame = end_frame  # ty: ignore[invalid-assignment]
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


def diff(first_path: pathlib.Path, second_path: pathlib.Path) -> None:
    """Print the number of pixels that differ and the box that holds them."""
    first: np.ndarray = np.asarray(Image.open(first_path).convert("RGB")).astype(int)
    second: np.ndarray = np.asarray(Image.open(second_path).convert("RGB")).astype(int)
    if first.shape != second.shape:
        sys.stdout.write(f"sizes differ: {first.shape} and {second.shape}\n")
        return
    differs: np.ndarray = np.abs(first - second).sum(axis=2) > 0
    count: int = int(differs.sum())
    if count == 0:
        sys.stdout.write("0 pixels differ\n")
        return
    rows: np.ndarray = np.flatnonzero(differs.any(axis=1))
    columns: np.ndarray = np.flatnonzero(differs.any(axis=0))
    sys.stdout.write(
        f"{count} pixels differ, in columns {columns[0]}..{columns[-1]} "
        f"and rows {rows[0]}..{rows[-1]} of a "
        f"{first.shape[1]}x{first.shape[0]} picture\n",
    )


def main(arguments: typing.Sequence[str]) -> None:
    """Run the subcommand named by ``arguments[0]``."""
    match arguments:
        case ["shot", out, *modes]:
            shot(
                out_path=pathlib.Path(out),
                with_layer="plain" not in modes,
                with_imgui="imgui" in modes,
                selected_term=next(
                    (
                        int(mode.removeprefix("select="))
                        for mode in modes
                        if mode.startswith("select=")
                    ),
                    None,
                ),
            )
        case ["diff", first, second]:
            diff(pathlib.Path(first), pathlib.Path(second))
        case _:
            sys.stdout.write(__doc__ or "")
            sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
