"""The per-program pipeline classes of ``gacalc.gl.shader_pipelines`` and ``labels``.

No window is opened.  What can be checked without one: each class is frozen,
has no default (so no location can be the silent ``-1`` of "this program has no
such uniform"), and holds exactly the program and the locations of names its
own shader sources declare.
"""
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

import dataclasses
import pathlib
import re

import pytest

from gacalc.gl import SHADER_DIR, labels, shader_pipelines

type PipelineClass = (
    type[shader_pipelines.UniformColorPipeline]
    | type[shader_pipelines.PerVertexColorPipeline]
    | type[shader_pipelines.LitSurfacePipeline]
    | type[labels.BillboardPipeline]
)
#: A pipeline class, its shader files, and the GLSL name behind each field.
type Case = tuple[PipelineClass, tuple[str, ...], dict[str, str]]

MATRICES: dict[str, str] = {"u_m": "mMatrix", "u_v": "vMatrix", "u_p": "pMatrix"}

CASES: list[Case] = [
    (
        shader_pipelines.UniformColorPipeline,
        ("uniform_color.vert", "passthrough.frag"),
        MATRICES | {"u_color": "color", "attr_position": "position"},
    ),
    (
        shader_pipelines.PerVertexColorPipeline,
        ("per_vertex_color.vert", "passthrough.frag"),
        MATRICES | {"attr_position": "position", "attr_color": "color_in"},
    ),
    (
        shader_pipelines.LitSurfacePipeline,
        ("lit_surface.vert", "lit_surface.frag"),
        MATRICES
        | {
            "u_light_direction": "light_direction",
            "u_material_color": "material_color",
            "u_shininess": "shininess",
            "attr_position": "position",
            "attr_normal": "normal_in",
        },
    ),
    (
        labels.BillboardPipeline,
        ("billboard.vert", "billboard.frag"),
        {
            "u_v": "vMatrix",
            "u_p": "pMatrix",
            "u_tex": "tex",
            "attr_center": "center",
            "attr_offset": "offset",
            "attr_uv": "uv",
        },
    ),
]


def declared(files: tuple[str, ...], keyword: str) -> set[str]:
    """The names ``files`` declare with ``keyword`` (``uniform`` or ``in``)."""
    source: str = "\n".join(
        (pathlib.Path(SHADER_DIR) / name).read_text() for name in files
    )
    # A declaration at the start of a line, with an optional layout qualifier:
    # "layout (location = 1) in vec3 normal_in;" or "uniform mat4 mMatrix;".
    # Group 1 is the declared name.
    declaration: re.Pattern[str] = re.compile(
        rf"^\s*(?:layout\s*\([^)]*\)\s*)?{keyword}\s+\w+\s+(\w+)\s*;",
        re.MULTILINE,
    )
    return set(declaration.findall(source))


@pytest.mark.parametrize("case", CASES, ids=lambda case: case[0].__name__)
def test_fields_are_the_program_and_its_own_locations(case: Case) -> None:
    cls: PipelineClass
    files: tuple[str, ...]
    names: dict[str, str]
    cls, files, names = case
    fields: tuple[dataclasses.Field[int], ...] = dataclasses.fields(cls)
    assert {field.name for field in fields} == {"program", *names}
    assert all(field.default is dataclasses.MISSING for field in fields)
    uniforms: set[str] = declared(files, "uniform")
    # only the vertex shader's inputs are attributes
    attributes: set[str] = declared(files[:1], "in")
    field: str
    name: str
    for field, name in names.items():
        assert name in (uniforms if field.startswith("u_") else attributes), field


@pytest.mark.parametrize("case", CASES, ids=lambda case: case[0].__name__)
def test_a_pipeline_is_frozen(case: Case) -> None:
    cls: PipelineClass = case[0]
    pipeline: object = cls(*range(len(dataclasses.fields(cls))))
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(pipeline, "program", 7)  # noqa: B010  (a plain assignment does not type-check)
