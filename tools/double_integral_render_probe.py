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

"""Render one frame of the double integral grapher's split panes headless.

Usage (inside the container, with DISPLAY set to an Xvfb):
    python tools/double_integral_render_probe.py OUT.png [INTEGRAND_INDEX]

Runs the real :func:`gacalc.gl.double_integral.run`, with the prisms on
and the TeX labels off.  After a few frames it reads the framebuffer with
``glReadPixels`` (a screenshot of an llvmpipe window is black), writes the
PNG and closes the window.
"""

import dataclasses
import importlib.machinery
import importlib.util
import pathlib
import sys
import types
import typing

import glfw
import numpy as np
import OpenGL.GL as GL
from PIL import Image

from gacalc.gl import cayley_gl, double_integral


def main(out_path: pathlib.Path, integrand_index: int) -> None:
    """Run the grapher with the prisms on, and save frame 6 as ``out_path``."""
    repo_root: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
    example_spec: importlib.machinery.ModuleSpec | None = (
        importlib.util.spec_from_file_location(
            "double_integral_example",
            repo_root / "examples" / "double_integral.py",
        )
    )
    assert example_spec is not None and example_spec.loader is not None
    example: types.ModuleType = importlib.util.module_from_spec(example_spec)
    example_spec.loader.exec_module(example)

    @dataclasses.dataclass
    class ProbeView(double_integral.View):
        """The grapher's view state, starting with the prisms on."""

        current: int = integrand_index
        show_prisms: bool = True
        show_surface: bool = False
        show_labels: bool = False
        nx: int = 4
        ny: int = 4

    double_integral.View = ProbeView  # ty: ignore[invalid-assignment]
    real_end_frame: typing.Callable[..., None] = cayley_gl.end_frame
    frames: list[int] = [0]

    def end_frame(window: typing.Any, impl: typing.Any) -> None:
        frames[0] += 1
        if frames[0] == 6:
            width: int
            height: int
            width, height = glfw.get_framebuffer_size(window)
            GL.glPixelStorei(GL.GL_PACK_ALIGNMENT, 1)
            raw: bytes = GL.glReadPixels(
                0,
                0,
                width,
                height,
                GL.GL_RGB,
                GL.GL_UNSIGNED_BYTE,
            )
            image: np.ndarray = np.frombuffer(raw, dtype=np.uint8).reshape(
                height,
                width,
                3,
            )
            Image.fromarray(np.flipud(image)).save(out_path)
            lit_pixels: int = int((image.sum(axis=2) > 60).sum())
            sys.stdout.write(
                f"wrote {out_path} ({width}x{height}), {lit_pixels} non-dark pixels\n"
            )
            glfw.set_window_should_close(window, True)
        real_end_frame(window, impl)

    cayley_gl.end_frame = end_frame  # ty: ignore[invalid-assignment]
    double_integral.run(example.INTEGRANDS, title="probe")


if __name__ == "__main__":
    main(
        out_path=pathlib.Path(sys.argv[1]),
        integrand_index=int(sys.argv[2]) if len(sys.argv) > 2 else 0,
    )
