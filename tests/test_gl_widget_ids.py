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

from collections.abc import Iterator

import pytest

from gacalc.cayley import cayleyscene

imgui = pytest.importorskip("imgui_bundle.imgui")

from gacalc.gl import cayley_gl  # noqa: E402  (after the importorskip)


@pytest.fixture
def frame() -> Iterator[None]:
    """One Dear ImGui frame, with a window open, and no renderer behind it."""
    context: imgui.internal.Context = imgui.create_context()
    io: imgui.IO = imgui.get_io()
    io.display_size = imgui.ImVec2(800, 600)
    io.delta_time = 1.0 / 60.0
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
