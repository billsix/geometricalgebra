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

"""Unit tests for :mod:`gacalc.cayley.cayleygraph`.  Pure math, no display."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence

import pytest

from gacalc.base import MultiVectorBase
from gacalc.cayley import cayleygraph
from gacalc.g3 import Vector, e_1, e_2, e_3
from gacalc.transforms import (
    InvertibleFunction,
    compose,
    inverse,
    plane_rotation,
    translate,
)

#: rotation in the y-z plane (about the x axis)
rotate_x: Callable[[float], InvertibleFunction[Vector]] = plane_rotation(
    Vector.e_2,
    Vector.e_3,
)

#: rotation in the z-x plane (about the y axis)
rotate_y: Callable[[float], InvertibleFunction[Vector]] = plane_rotation(
    Vector.e_3,
    Vector.e_1,
)

#: rotation in the x-y plane (about the z axis)
rotate_z: Callable[[float], InvertibleFunction[Vector]] = plane_rotation(
    Vector.e_1,
    Vector.e_2,
)

# --- a small demo-like scene: square -> paddle1 -> world, and camera -> world -

PADDLE1_POS: Vector = -9.0 * e_1 + 1.0 * e_2 + 0.0 * e_3
PADDLE1_ROT: float = math.radians(45.0)
SQUARE_ROT: float = math.radians(90.0)
ROT_AROUND_P1: float = math.radians(30.0)
CAM_POS: Vector = -1.5 * e_1 + 0.0 * e_2 + 8.5 * e_3
CAM_ROT_Y: float = math.radians(25.0)
CAM_ROT_X: float = math.radians(15.0)

SAMPLES: list[Vector] = [
    0.0 * e_1 + 0.0 * e_2 + 0.0 * e_3,
    1.0 * e_1 + 1.0 * e_2 + 0.0 * e_3,
    -1.0 * e_1 - 1.0 * e_2 + 0.0 * e_3,
    0.3 * e_1 - 0.7 * e_2 + 0.2 * e_3,
]


def build_graph() -> cayleygraph.CayleyGraph:
    return cayleygraph.CayleyGraph(
        [
            cayleygraph.Edge(
                src="paddle1",
                dst="world",
                steps=[
                    ("T", translate(b=PADDLE1_POS)),
                    ("R_z", rotate_z(PADDLE1_ROT)),
                ],
            ),
            cayleygraph.Edge(
                src="square",
                dst="paddle1",
                steps=[
                    ("T_-Z", translate(b=0.0 * e_1 + 0.0 * e_2 - 5.0 * e_3)),
                    ("R_Z", rotate_z(ROT_AROUND_P1)),
                    ("T_X", translate(b=1.5 * e_1 + 0.0 * e_2 + 0.0 * e_3)),
                    ("R2_Z", rotate_z(SQUARE_ROT)),
                ],
            ),
            cayleygraph.Edge(
                src="camera",
                dst="world",
                steps=[
                    ("T", translate(b=CAM_POS)),
                    ("R_y", rotate_y(CAM_ROT_Y)),
                    ("R_x", rotate_x(CAM_ROT_X)),
                ],
            ),
        ]
    )


def assert_same_fn(
    fa: Callable[..., MultiVectorBase],
    fb: Callable[..., MultiVectorBase],
) -> None:
    p: Vector
    for p in SAMPLES:
        assert fa(p).isclose(fb(p), rel_tol=1e-5, abs_tol=1e-5)


# --- forward edge ----------------------------------------------------------


def test_forward_single_edge_equals_compose_of_steps() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    got: InvertibleFunction = g.path("paddle1", "world").function()
    want: InvertibleFunction[Vector] = compose(
        [translate(b=PADDLE1_POS), rotate_z(PADDLE1_ROT)]
    )
    assert_same_fn(got.func, want.func)


# --- against-arrow edge auto-inverts ---------------------------------------


def test_backward_single_edge_is_the_inverse() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    cam_to_world: InvertibleFunction = g.path("camera", "world").function()
    world_to_cam: InvertibleFunction = g.path("world", "camera").function()
    # world->camera is exactly the inverse of camera->world
    assert_same_fn(world_to_cam.func, inverse(cam_to_world).func)
    # and they round-trip to the identity
    p: Vector
    for p in SAMPLES:
        assert world_to_cam(cam_to_world(p)).isclose(p, rel_tol=1e-5, abs_tol=1e-5)


def test_round_trip_is_identity_multi_hop() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    there: InvertibleFunction = g.path("square", "camera").function()
    back: InvertibleFunction = g.path("camera", "square").function()
    p: Vector
    for p in SAMPLES:
        assert back(there(p)).isclose(p, rel_tol=1e-5, abs_tol=1e-5)


# --- multi-hop composition (with and without an against-arrow edge) ---------


def test_multi_hop_all_forward() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    got: InvertibleFunction = g.path("square", "world").function()
    # square->paddle1 applied first (innermost), then paddle1->world
    a: InvertibleFunction[Vector] = compose(
        [
            translate(b=0.0 * e_1 + 0.0 * e_2 - 5.0 * e_3),
            rotate_z(ROT_AROUND_P1),
            translate(b=1.5 * e_1 + 0.0 * e_2 + 0.0 * e_3),
            rotate_z(SQUARE_ROT),
        ]
    )
    b: InvertibleFunction[Vector] = compose(
        [translate(b=PADDLE1_POS), rotate_z(PADDLE1_ROT)]
    )
    want: InvertibleFunction[Vector] = compose([b, a])
    assert_same_fn(got.func, want.func)


def test_multi_hop_crosses_root_with_one_inverse() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    # square -> paddle1 -> world -> camera : last hop is against camera->world
    got: InvertibleFunction = g.path("square", "camera").function()
    a: InvertibleFunction[Vector] = compose(
        [
            translate(b=0.0 * e_1 + 0.0 * e_2 - 5.0 * e_3),
            rotate_z(ROT_AROUND_P1),
            translate(b=1.5 * e_1 + 0.0 * e_2 + 0.0 * e_3),
            rotate_z(SQUARE_ROT),
        ]
    )
    b: InvertibleFunction[Vector] = compose(
        [translate(b=PADDLE1_POS), rotate_z(PADDLE1_ROT)]
    )
    cam_to_world: InvertibleFunction[Vector] = compose(
        [translate(b=CAM_POS), rotate_y(CAM_ROT_Y), rotate_x(CAM_ROT_X)]
    )
    want: InvertibleFunction[Vector] = compose(
        [inverse(cam_to_world), b, a]
    )  # world->camera outermost
    assert_same_fn(got.func, want.func)


# --- oriented_steps: labels + orientation + order --------------------------


def test_oriented_steps_forward() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    steps: list[cayleygraph.OrientedStep] = g.path("paddle1", "world").oriented_steps()
    assert [s.label for s in steps] == ["T", "R_z"]
    assert all(s.forward for s in steps)


def test_oriented_steps_backward_inverts_and_relabels_in_reading_order() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    steps: list[cayleygraph.OrientedStep] = g.path("world", "camera").oriented_steps()
    # reading order: T^{-1} first (matches the demo's camera-inverse animation)
    assert [s.label for s in steps] == ["T^{-1}", "R_y^{-1}", "R_x^{-1}"]
    assert all(not s.forward for s in steps)
    # each oriented fn is the inverse of the forward primitive
    fwd: list[InvertibleFunction[Vector]] = [
        translate(b=CAM_POS),
        rotate_y(CAM_ROT_Y),
        rotate_x(CAM_ROT_X),
    ]
    s: cayleygraph.OrientedStep
    f: InvertibleFunction[Vector]
    for s, f in zip(steps, fwd):
        p: Vector
        for p in SAMPLES:
            assert s.fn(p).isclose(inverse(f)(p), rel_tol=1e-5, abs_tol=1e-5)


# --- Phase 1 integration: a path is itself interpolable / iterable ----------


def test_path_function_is_interpolable() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    f: InvertibleFunction = g.path("square", "camera").function()
    # at(0) is identity, at(1) is the full transform
    p: Vector
    for p in SAMPLES:
        assert f.at(0.0)(p).isclose(p, rel_tol=1e-5, abs_tol=1e-5)
        assert f.at(1.0)(p).isclose(f(p), rel_tol=1e-5, abs_tol=1e-5)


def test_path_function_steps_count_matches_total_substeps() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    f: InvertibleFunction = g.path("square", "camera").function()
    # 4 (square->paddle1) + 2 (paddle1->world) + 3 (world->camera) = 9 leaves
    assert len(list(f.steps())) == 9


# --- errors ----------------------------------------------------------------


def test_no_path_raises() -> None:
    g: cayleygraph.CayleyGraph = cayleygraph.CayleyGraph(
        [
            cayleygraph.Edge(
                src="paddle1",
                dst="world",
                steps=[("T", translate(b=PADDLE1_POS))],
            ),
            cayleygraph.Edge(
                src="island",
                dst="island2",
                steps=[("T", translate(b=1 * e_1 + 0 * e_2 + 0 * e_3))],
            ),  # disconnected
        ]
    )
    with pytest.raises(ValueError):
        g.path("world", "island")


def test_cyclic_graph_rejected() -> None:
    with pytest.raises(ValueError):
        cayleygraph.CayleyGraph(
            [
                cayleygraph.Edge(
                    src="a",
                    dst="b",
                    steps=[("T", translate(b=1 * e_1 + 0 * e_2 + 0 * e_3))],
                ),
                cayleygraph.Edge(
                    src="b",
                    dst="a",
                    steps=[("T", translate(b=0 * e_1 + 1 * e_2 + 0 * e_3))],
                ),
            ]
        )


def test_constructed_all_at_once_is_immutable() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    assert not hasattr(g, "add_edge")  # no mutation API
    assert len(g.edges) == 3  # edges is an immutable tuple
    assert isinstance(g.edges, tuple)


def test_enum_node_identifiers() -> None:
    from enum import Enum, auto

    class Space(Enum):
        world = auto()
        paddle = auto()

    g: cayleygraph.CayleyGraph = cayleygraph.CayleyGraph(
        [
            cayleygraph.Edge(
                src=Space.paddle,
                dst=Space.world,
                steps=[("T", translate(b=3.0 * e_1 + 0.0 * e_2 + 0.0 * e_3))],
            ),
        ]
    )
    f: InvertibleFunction = g.path(Space.paddle, Space.world).function()
    assert f(0.0 * e_1 + 0.0 * e_2 + 0.0 * e_3).isclose(
        3.0 * e_1 + 0.0 * e_2 + 0.0 * e_3,
        rel_tol=1e-5,
        abs_tol=1e-5,
    )
    assert cayleygraph.node_label(Space.paddle) == "paddle"
    assert cayleygraph.node_label("world") == "world"  # strings still work too


def test_same_space_is_empty_identity_path() -> None:
    g: cayleygraph.CayleyGraph = build_graph()
    f: InvertibleFunction = g.path("world", "world").function()
    p: Vector
    for p in SAMPLES:
        assert f(p).isclose(p, rel_tol=1e-5, abs_tol=1e-5)


def _edge(src: str, dst: str) -> cayleygraph.Edge:
    """An edge that translates one unit along ``e_1``."""
    return cayleygraph.Edge(
        src=src,
        dst=dst,
        steps=[("T", translate(b=1 * e_1 + 0 * e_2 + 0 * e_3))],
    )


@pytest.mark.parametrize(
    "edges",
    [
        # a diamond: a -> b -> d and a -> c -> d
        [_edge("a", "b"), _edge("b", "d"), _edge("a", "c"), _edge("c", "d")],
        # a shortcut beside a two-edge route
        [_edge("a", "b"), _edge("b", "c"), _edge("a", "c")],
        # the same edge given twice
        [_edge("a", "b"), _edge("a", "b")],
        # an edge from a space to itself
        [_edge("a", "a")],
    ],
)
def test_a_second_route_between_two_spaces_is_rejected(
    edges: Sequence[cayleygraph.Edge],
) -> None:
    with pytest.raises(ValueError, match="two routes|acyclic"):
        cayleygraph.CayleyGraph(edges)


def test_a_tree_with_arrows_both_ways_is_accepted() -> None:
    # one route between every two spaces, whichever way each arrow points
    g: cayleygraph.CayleyGraph = cayleygraph.CayleyGraph(
        [_edge("a", "root"), _edge("root", "b"), _edge("c", "b")],
    )
    assert len(g.path("a", "c").route) == 3
