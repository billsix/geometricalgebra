# Temporary debug probe for the blank left pane. Delete after use.
import dataclasses
import importlib.machinery
import importlib.util
import pathlib
import sys
import types
import typing

import glfw
import OpenGL.GL as GL
import numpy as np
from PIL import Image

from gacalc.gl import cayley_gl, double_integral
from gacalc.gl import _pipeline as _p
from gacalc.gl import matrix_stack as ms

state: dict[str, typing.Any] = {"draws": 0, "uniform_calls": 0}

real_set_uniforms = _p.set_uniforms
real_draw = GL.glDrawArrays
real_viewport = GL.glViewport
real_clear = GL.glClear


def logged_set_uniforms(u_m: int, u_v: int, u_p: int) -> None:
    state["uniform_calls"] += 1
    if state["uniform_calls"] <= 6:
        print("SET_UNIFORMS", state["uniform_calls"], "u_m/v/p", u_m, u_v, u_p)
        print("  m=", ms.get_current_matrix(ms.MatrixStack.model).tolist())
        print("  v=", ms.get_current_matrix(ms.MatrixStack.view).tolist())
        print("  p=", ms.get_current_matrix(ms.MatrixStack.projection).tolist())
        print("  viewport=", GL.glGetIntegerv(GL.GL_VIEWPORT).tolist(),
              "depth_test=", GL.glIsEnabled(GL.GL_DEPTH_TEST),
              "depth_func=", GL.glGetIntegerv(GL.GL_DEPTH_FUNC))
    real_set_uniforms(u_m, u_v, u_p)


def logged_draw(mode: int, first: int, count: int) -> None:
    state["draws"] += 1
    err_before: int = GL.glGetError()
    vp_now: list[int] = GL.glGetIntegerv(GL.GL_VIEWPORT).tolist()
    print("DRAW", state["draws"], "mode", mode, "first", first, "count", count,
          "err_before", err_before,
          "viewport=", vp_now,
          "program=", GL.glGetIntegerv(GL.GL_CURRENT_PROGRAM),
          "vao=", GL.glGetIntegerv(GL.GL_VERTEX_ARRAY_BINDING))
    real_draw(mode, first, count)
    print("   err_after", GL.glGetError())
    if vp_now[0] == 0 and count in (4, 24, 65):
        GL.glPixelStorei(GL.GL_PACK_ALIGNMENT, 1)
        raw = GL.glReadPixels(
            vp_now[0], vp_now[1], vp_now[2], vp_now[3], GL.GL_RGB, GL.GL_UNSIGNED_BYTE
        )
        img = np.frombuffer(raw, dtype=np.uint8).reshape(vp_now[3], vp_now[2], 3)
        print(
            "   MID-FRAME readback viewport", vp_now,
            "lit", int((img.sum(axis=2) > 60).sum()),
            "max", img.reshape(-1, 3).max(axis=0).tolist(),
        )


def logged_viewport(x: int, y: int, w: int, h: int) -> None:
    print("VIEWPORT", x, y, w, h)
    real_viewport(x, y, w, h)


def logged_clear(mask: int) -> None:
    print("CLEAR mask", mask, "viewport=", GL.glGetIntegerv(GL.GL_VIEWPORT).tolist())
    real_clear(mask)


def main(out_path: pathlib.Path) -> None:
    repo_root: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "double_integral_example", repo_root / "examples" / "double_integral.py"
    )
    assert spec is not None and spec.loader is not None
    example: types.ModuleType = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(example)

    @dataclasses.dataclass
    class ProbeView(double_integral.View):
        current: int = 0
        show_prisms: bool = True
        show_surface: bool = False
        show_labels: bool = False
        nx: int = 4
        ny: int = 4

    double_integral.View = ProbeView  # ty: ignore[invalid-assignment]
    print("VIEW DEFAULTS:", ProbeView())
    _p.set_uniforms = logged_set_uniforms  # ty: ignore[invalid-assignment]
    GL.glDrawArrays = logged_draw  # type: ignore[assignment]
    GL.glViewport = logged_viewport  # type: ignore[assignment]
    GL.glClear = logged_clear  # type: ignore[assignment]

    real_end_frame = cayley_gl.end_frame
    frames: list[int] = [0]

    def end_frame(window: typing.Any, impl: typing.Any) -> None:
        frames[0] += 1
        if frames[0] == 6:
            width, height = glfw.get_framebuffer_size(window)
            GL.glPixelStorei(GL.GL_PACK_ALIGNMENT, 1)
            raw: bytes = real_draw and GL.glReadPixels(  # type: ignore[attr-defined]
                0, 0, width, height, GL.GL_RGB, GL.GL_UNSIGNED_BYTE
            )
            image: np.ndarray = np.frombuffer(raw, dtype=np.uint8).reshape(
                height, width, 3
            )
            Image.fromarray(np.flipud(image)).save(out_path)
            left: np.ndarray = image[:, : int(width * 0.4)]
            right: np.ndarray = image[:, int(width * 0.4) :]
            print(
                "LEFT lit", int((left.sum(axis=2) > 60).sum()),
                "max", left.reshape(-1, 3).max(axis=0).tolist(),
                "RIGHT lit", int((right.sum(axis=2) > 60).sum()),
                "max", right.reshape(-1, 3).max(axis=0).tolist(),
            )
            glfw.set_window_should_close(window, True)
        real_end_frame(window, impl)

    cayley_gl.end_frame = end_frame  # ty: ignore[invalid-assignment]
    double_integral.run(example.INTEGRANDS, title="probe-debug")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
