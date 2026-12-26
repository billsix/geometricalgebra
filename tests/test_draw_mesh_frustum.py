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

"""``StandardObjects.draw_mesh`` projects with the scene's own view volume.

The uniforms are recorded instead of sent to OpenGL, so no window is needed.
"""

from collections.abc import Mapping

import pytest

# the GL extra is optional; without it there is nothing to test
pytest.importorskip("glfw")
pytest.importorskip("OpenGL")
pytest.importorskip("imgui_bundle")

from gacalc.gl import _pipeline as _p
from gacalc.gl import cayley_gl

#: uniform locations that name what they hold
FOV: int = 1
ASPECT: int = 2
NEAR: int = 3
FAR: int = 4
PIPELINE: _p.Pipeline = _p.Pipeline(
    program=0,
    attr_position=0,
    u_m=0,
    u_v=0,
    u_p=0,
    u_fov=FOV,
    u_aspect=ASPECT,
    u_near=NEAR,
    u_far=FAR,
)
MESH: cayley_gl.Mesh = (0, 0)


@pytest.mark.parametrize(
    ("volume", "expected"),
    [
        (
            cayley_gl.Frustum(
                field_of_view=70.0,
                aspect_ratio=2.0,
                near_z=-3.0,
                far_z=-40.0,
            ),
            {FOV: 70.0, ASPECT: 2.0, NEAR: -3.0, FAR: -40.0},
        ),
        # an orthographic volume has no field of view or aspect ratio
        (
            cayley_gl.RectangularPrism(half_size=5.0, near_z=-1.0, far_z=-9.0),
            {
                FOV: cayley_gl.PIPELINE_FOV,
                ASPECT: cayley_gl.PIPELINE_ASPECT,
                NEAR: -1.0,
                FAR: -9.0,
            },
        ),
        (
            None,
            {FOV: cayley_gl.PIPELINE_FOV, ASPECT: cayley_gl.PIPELINE_ASPECT},
        ),
    ],
    ids=["frustum", "rectangular prism", "no volume"],
)
def test_draw_mesh_uploads_the_view_volume(
    volume: cayley_gl.Frustum | cayley_gl.RectangularPrism | None,
    expected: Mapping[int, float],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    uploaded: dict[int, float] = {}
    monkeypatch.setattr(cayley_gl.GL, "glUniform1f", uploaded.__setitem__)
    name: str
    for name in ("glUseProgram", "glBindVertexArray", "glDrawArrays"):
        monkeypatch.setattr(cayley_gl.GL, name, lambda *_: None)
    monkeypatch.setattr(cayley_gl._p, "set_uniforms", lambda *_: None)
    cayley_gl.StandardObjects(
        triangle_pipeline=PIPELINE,
        ground_pipeline=PIPELINE,
        axis_pipeline=PIPELINE,
        cube_pipeline=PIPELINE,
        meshes={"paddle1": MESH},
        ground=MESH,
        axis=MESH,
        sphere=MESH,
        cube=MESH,
        frustum=volume if isinstance(volume, cayley_gl.Frustum) else None,
        rect_prism=(volume if isinstance(volume, cayley_gl.RectangularPrism) else None),
    ).draw_mesh("paddle1")
    assert uploaded == expected
