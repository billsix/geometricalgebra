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
"""What the headless render probes share: reading the framebuffer, capturing one
frame of a running grapher with or without Dear ImGui, and comparing two pictures.

A probe runs a real ``run`` function under Xvfb.  :func:`capture_frame` makes that
run save one frame and close the window; :func:`diff` says where two saved frames
differ, so a change is checked by where its pixels are.
"""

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

from gacalc.gl import cayley_gl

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


def load_example(name: str) -> types.ModuleType:
    """The runner ``examples/<name>.py``, imported without running its window."""
    repo_root: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
    spec: importlib.machinery.ModuleSpec | None = (
        importlib.util.spec_from_file_location(
            f"{name}_example",
            repo_root / "examples" / f"{name}.py",
        )
    )
    assert spec is not None and spec.loader is not None
    example: types.ModuleType = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(example)
    return example


def capture_frame(out_path: pathlib.Path, with_imgui: bool) -> None:
    """Arrange for the next ``run`` to save frame ``CAPTURED_FRAME`` as ``out_path``
    and close its window.

    ``with_imgui`` False reads the framebuffer before Dear ImGui is drawn (the
    scene alone); True reads after it and before the buffers swap (the scene, the
    menu bar and every ImGui window).  Call it before ``run``.
    """
    # Dear ImGui reads and writes imgui.ini in the working directory: run in an
    # empty one, so a layout saved by an earlier run does not move the windows.
    saved_to: pathlib.Path = out_path.resolve()
    os.chdir(tempfile.mkdtemp(prefix="render-probe-"))
    frames: list[int] = [0]

    def save(window: typing.Any) -> None:
        image: np.ndarray = read_framebuffer(window)
        Image.fromarray(image).save(saved_to)
        lit_pixels: int = int((image.sum(axis=2) > 60).sum())
        sys.stdout.write(
            f"wrote {saved_to} ({image.shape[1]}x{image.shape[0]}), "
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


def changed_box(
    first: np.ndarray,
    second: np.ndarray,
) -> tuple[int, int, int, int, int] | None:
    """``(count, first column, last column, first row, last row)`` of the pixels
    that differ between two pictures of one size, or None when none do.

    >>> black: np.ndarray = np.zeros((4, 6, 3), dtype=np.uint8)
    >>> changed_box(black, black) is None
    True
    >>> dotted: np.ndarray = black.copy()
    >>> dotted[1, 2] = 255
    >>> dotted[3, 5] = 255
    >>> changed_box(black, dotted)
    (2, 2, 5, 1, 3)
    """
    differs: np.ndarray = np.abs(first.astype(int) - second.astype(int)).sum(axis=2) > 0
    count: int = int(differs.sum())
    if count == 0:
        return None
    rows: np.ndarray = np.flatnonzero(differs.any(axis=1))
    columns: np.ndarray = np.flatnonzero(differs.any(axis=0))
    return (count, int(columns[0]), int(columns[-1]), int(rows[0]), int(rows[-1]))


def diff(first_path: pathlib.Path, second_path: pathlib.Path) -> None:
    """Print the number of pixels that differ and the box that holds them."""
    first: np.ndarray = np.asarray(Image.open(first_path).convert("RGB"))
    second: np.ndarray = np.asarray(Image.open(second_path).convert("RGB"))
    if first.shape != second.shape:
        sys.stdout.write(f"sizes differ: {first.shape} and {second.shape}\n")
        return
    box: tuple[int, int, int, int, int] | None = changed_box(first, second)
    if box is None:
        sys.stdout.write("0 pixels differ\n")
        return
    sys.stdout.write(
        f"{box[0]} pixels differ, in columns {box[1]}..{box[2]} "
        f"and rows {box[3]}..{box[4]} of a "
        f"{first.shape[1]}x{first.shape[0]} picture\n",
    )


def selected_term(modes: typing.Sequence[str]) -> int | None:
    """The ``I`` of a ``select=I`` argument, or None when there is none.

    >>> selected_term(["layer", "select=2"])
    2
    >>> selected_term(["layer"]) is None
    True
    """
    return next(
        (
            int(mode.removeprefix("select="))
            for mode in modes
            if mode.startswith("select=")
        ),
        None,
    )
