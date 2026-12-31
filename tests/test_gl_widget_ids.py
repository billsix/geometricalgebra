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

"""Widgets that take their label from data still get distinct IDs.

Dear ImGui makes a widget's ID from its label and the scope it is in, and of
two widgets with one ID only the first reacts.  ``cayley_gl.render_tree`` draws
a tree node per group with the group's title as its label, and the titles come
from the caller's scene, so two sibling groups may have the same one.

The frame is drawn without a window or a GL context: only the widget IDs are
read, and nothing is rendered.
"""

import typing
from collections.abc import Iterator

import pytest

from gacalc.cayley import cayleyscene

imgui = pytest.importorskip("imgui_bundle.imgui")

import numpy as np  # noqa: E402

from gacalc.gl import (  # noqa: E402  (after the importorskip)
    cayley_gl,
    grapher2d,
    integral_approximation,
)


@pytest.fixture
def frame() -> Iterator[None]:
    """One Dear ImGui frame, with a window open, and no renderer behind it."""
    context: imgui.internal.Context = imgui.create_context()
    io: imgui.IO = imgui.get_io()
    io.display_size = imgui.ImVec2(800, 600)
    io.delta_time = 1.0 / 60.0
    # no settings file: a saved window layout would be read by the next real run
    io.set_ini_filename("")
    # no renderer uploads the font texture, so say one would on request
    io.backend_flags |= imgui.BackendFlags_.renderer_has_textures.value
    imgui.new_frame()
    imgui.begin("graph")
    yield
    imgui.end()
    imgui.end_frame()
    imgui.destroy_context(context)


def tree_node_ids(
    monkeypatch: pytest.MonkeyPatch,
    group: cayleyscene.GuiGroup,
) -> list[int]:
    """The ID of each tree node ``render_tree`` draws for ``group``."""
    ids: list[int] = []
    draw_tree_node = imgui.tree_node

    def watched(label: str) -> bool:
        opened: bool = draw_tree_node(label)
        ids.append(imgui.get_item_id())
        return opened

    with monkeypatch.context() as patch:
        patch.setattr(imgui, "tree_node", watched)
        cayley_gl.render_tree(group, lambda start: None)
    return ids


def test_sibling_groups_with_one_title_get_different_ids(
    frame: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def twin() -> cayleyscene.GuiGroup:
        return cayleyscene.GuiGroup(
            title="paddle",
            buttons=[cayleyscene.GuiButton(label="T", start=0.0, active=False)],
        )

    scene: cayleyscene.GuiGroup = cayleyscene.GuiGroup(
        title="scene",
        buttons=[],
        children=[twin(), twin()],
    )
    ids: list[int] = tree_node_ids(monkeypatch, scene)
    assert len(ids) == 3
    assert len(set(ids)) == 3


def test_a_group_keeps_its_id_from_frame_to_frame(
    frame: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Drawing the same tree twice in one scope gives the same IDs both times,
    so an open node stays open: the ID comes from the group's place, not from
    anything that changes while the window is open."""
    scene: cayleyscene.GuiGroup = cayleyscene.GuiGroup(
        title="scene",
        buttons=[],
        children=[
            cayleyscene.GuiGroup(title="a", buttons=[]),
            cayleyscene.GuiGroup(title="b", buttons=[]),
        ],
    )
    assert tree_node_ids(monkeypatch, scene) == tree_node_ids(monkeypatch, scene)


def integral_layer_for(
    functions: typing.Sequence[grapher2d.PlottedFunction],
) -> grapher2d.Layer:
    """The integral layer, set up with mesh helpers that call no GL."""

    def no_mesh(verts: np.ndarray) -> grapher2d.DynamicLines:
        return grapher2d.DynamicLines(vao=0, vbo=0, count=0)

    layer: grapher2d.Layer = integral_approximation.layer()
    layer.setup(
        grapher2d.LayerTools(
            functions=functions,
            view=grapher2d.View2D(),
            build_mesh=no_mesh,
            update_mesh=lambda mesh, verts: None,
            draw_mesh=lambda mesh, color, mode: None,
            draw_mesh_translucent=lambda mesh, color, alpha: None,
            draw_pinned_labels=lambda lines, w, h: None,
        ),
    )
    return layer


def test_integral_window_functions_with_one_label_get_different_ids(
    frame: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The integral layer's window lists the plotted functions by their labels,
    which the caller writes.  Its window is drawn here with no GL context."""

    def twin(slope: float) -> grapher2d.PlottedFunction:
        return grapher2d.PlottedFunction(
            fn=lambda x: slope * x,
            label="line",
            color=(1.0, 1.0, 1.0),
            latex="x",
        )

    layer: grapher2d.Layer = integral_layer_for([twin(1.0), twin(2.0)])
    ids: list[int] = []
    draw_radio_button: typing.Callable[[str, bool], bool] = imgui.radio_button

    def watched(label: str, active: bool) -> bool:
        pressed: bool = draw_radio_button(label, active)
        ids.append(imgui.get_item_id())
        return pressed

    with monkeypatch.context() as patch:
        patch.setattr(imgui, "radio_button", watched)
        layer.windows()
    assert len(ids) == 2
    assert len(set(ids)) == 2
