#!/usr/bin/env python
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

"""Fail when OpenGL state is set outside ``gacalc.gl.gl_state``'s managers.

A call that makes a program, vertex array, buffer, texture or framebuffer
current, or that turns a capability on or off, goes through a context manager
of ``src/gacalc/gl/gl_state.py``, so that it is put back when its block ends
(``tasks/reference/gl-toolkit.md``, "GL state is set in context managers").
This lists every direct call found in ``src/gacalc/gl``, ``examples`` and
``tools`` and exits 1 when there is one.

A line that must stay direct says why, in a comment on the line that holds the
call's name: ``# gl-state: <reason>``.

    python tools/check_gl_state_calls.py
"""

import pathlib
import re
import sys

REPO: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
SEARCHED: tuple[str, ...] = ("src/gacalc/gl", "examples", "tools")
MANAGERS: pathlib.Path = REPO / "src/gacalc/gl/gl_state.py"
EXEMPT_MARK: str = "# gl-state:"

# A wrapped OpenGL function called through a module, as in
# "GL.glUseProgram(program)" or "gl.glEnable(GL.GL_BLEND)".  Group 1 is the
# function's name.  "glEnableVertexAttribArray(" does not match: the name must
# end at the parenthesis.
WRAPPED_CALL: re.Pattern[str] = re.compile(
    r"\.(glUseProgram|glBindVertexArray|glBindBuffer|glBindTexture"
    r"|glBindFramebuffer|glActiveTexture|glEnable|glDisable)\(",
)


def direct_calls(source: str) -> list[tuple[int, str]]:
    r"""The ``(line number, function name)`` of each direct call in ``source``
    that carries no exemption comment.

    >>> direct_calls("GL.glUseProgram(p)\nGL.glEnableVertexAttribArray(0)\n")
    [(1, 'glUseProgram')]
    >>> direct_calls("GL.glEnable(GL.GL_DEPTH_TEST)  # gl-state: window default\n")
    []
    """
    return [
        (number, found.group(1))
        for number, line in enumerate(source.splitlines(), start=1)
        if EXEMPT_MARK not in line
        for found in WRAPPED_CALL.finditer(line)
    ]


def main() -> int:
    """Print each direct call; return 1 when there is one, else 0."""
    failures: int = 0
    folder: str
    for folder in SEARCHED:
        path: pathlib.Path
        for path in sorted((REPO / folder).rglob("*.py")):
            if path in (MANAGERS, pathlib.Path(__file__).resolve()):
                continue
            number: int
            name: str
            for number, name in direct_calls(path.read_text()):
                print(
                    f"{path.relative_to(REPO)}:{number}: {name} called directly; "
                    "use a gacalc.gl.gl_state context manager",
                )
                failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
