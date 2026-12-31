"""``gacalc.gl.gl_state``: each manager sets, and puts back, in the right order.

No window is opened: the module's ``GL`` is replaced by a recorder that lists
the calls made and answers ``glIsEnabled`` from a set of capabilities.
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

import typing

import pytest

from gacalc.gl import gl_state

DEPTH: int = 1
BLEND: int = 2
ARRAY_BUFFER: int = 30
TEXTURE_2D: int = 40
FRAMEBUFFER: int = 50
TEXTURE0: int = 100
TEXTURE3: int = 103


class Recorder:
    """Stands in for ``OpenGL.GL``: records calls, keeps which capabilities
    are on."""

    GL_TEXTURE0: int = TEXTURE0

    def __init__(self, on: set[int]) -> None:
        self.calls: list[tuple[typing.Any, ...]] = []
        self.on: set[int] = set(on)

    def glIsEnabled(self, capability: int) -> bool:  # noqa: N802  (OpenGL's name)
        return capability in self.on

    def glEnable(self, capability: int) -> None:  # noqa: N802  (OpenGL's name)
        self.on.add(capability)
        self.calls.append(("glEnable", capability))

    def glDisable(self, capability: int) -> None:  # noqa: N802  (OpenGL's name)
        self.on.discard(capability)
        self.calls.append(("glDisable", capability))

    def glGenVertexArrays(self, count: int) -> int:  # noqa: N802  (OpenGL's name)
        self.calls.append(("glGenVertexArrays", count))
        return 9

    def __getattr__(self, name: str) -> typing.Callable[..., None]:
        def call(*arguments: typing.Any) -> None:
            self.calls.append((name, *arguments))

        return call


@pytest.fixture
def gl(monkeypatch: pytest.MonkeyPatch) -> Recorder:
    recorder: Recorder = Recorder(on={DEPTH})
    monkeypatch.setattr(gl_state, "GL", recorder)
    monkeypatch.setattr(gl_state, "_default_vertex_array", 0)
    return recorder


def test_use_program_ends_with_no_program(gl: Recorder) -> None:
    with gl_state.use_program(5):
        gl.calls.append(("draw",))
    assert gl.calls == [("glUseProgram", 5), ("draw",), ("glUseProgram", 0)]


def test_a_block_that_raises_still_puts_the_state_back(gl: Recorder) -> None:
    with pytest.raises(ZeroDivisionError), gl_state.use_program(5):
        1 / 0  # noqa: B018  (the failing draw)
    assert gl.calls == [("glUseProgram", 5), ("glUseProgram", 0)]


def test_vertex_array_goes_back_to_the_default_one(gl: Recorder) -> None:
    assert gl_state.make_default_vertex_array() == 9
    with gl_state.bound_vertex_array(4):
        pass
    assert gl.calls == [
        ("glGenVertexArrays", 1),
        ("glBindVertexArray", 9),
        ("glBindVertexArray", 4),
        ("glBindVertexArray", 9),
    ]


def test_set_default_vertex_array_binds_it(gl: Recorder) -> None:
    assert gl_state.set_default_vertex_array(7) == 7
    with gl_state.bound_vertex_array(4):
        pass
    assert gl.calls[-1] == ("glBindVertexArray", 7)


def test_buffer_and_framebuffer_go_back_to_zero(gl: Recorder) -> None:
    with (
        gl_state.bound_buffer(ARRAY_BUFFER, 6),
        gl_state.bound_framebuffer(FRAMEBUFFER, 8),
    ):
        pass
    assert gl.calls == [
        ("glBindBuffer", ARRAY_BUFFER, 6),
        ("glBindFramebuffer", FRAMEBUFFER, 8),
        ("glBindFramebuffer", FRAMEBUFFER, 0),
        ("glBindBuffer", ARRAY_BUFFER, 0),
    ]


def test_texture_is_unbound_on_its_unit_and_unit_zero_is_active(gl: Recorder) -> None:
    with gl_state.bound_texture(TEXTURE_2D, 11, unit=TEXTURE3):
        pass
    assert gl.calls == [
        ("glActiveTexture", TEXTURE3),
        ("glBindTexture", TEXTURE_2D, 11),
        ("glActiveTexture", TEXTURE3),
        ("glBindTexture", TEXTURE_2D, 0),
        ("glActiveTexture", TEXTURE0),
    ]


def test_enabled_turns_off_only_what_was_off(gl: Recorder) -> None:
    with gl_state.enabled(DEPTH, BLEND):
        assert gl.on == {DEPTH, BLEND}
    assert gl.on == {DEPTH}
    assert gl.calls[-1] == ("glDisable", BLEND)
    assert ("glDisable", DEPTH) not in gl.calls


def test_disabled_turns_on_only_what_was_on(gl: Recorder) -> None:
    with gl_state.disabled(DEPTH, BLEND):
        assert gl.on == set()
    assert gl.on == {DEPTH}
    assert ("glEnable", BLEND) not in gl.calls


def test_capabilities_are_put_back_when_the_block_raises(gl: Recorder) -> None:
    with pytest.raises(ZeroDivisionError), gl_state.disabled(DEPTH):
        1 / 0  # noqa: B018  (the failing draw)
    assert gl.on == {DEPTH}
