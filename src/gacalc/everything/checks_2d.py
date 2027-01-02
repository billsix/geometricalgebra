# Copyright (c) 2025-2027 William Emerison Six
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

"""The checks of ``notebooks/everything-in-2d.py``: one function for each
equality, which shows its two sides and raises an error if they differ.

Each takes the values it is about, in the plane, so a reader can pass others.
"""

import sympy

from gacalc.base import Real
from gacalc.everything.operations_2d import (
    coordinate_1,
    coordinate_2,
    dot_by_grades,
    frame_map,
    project,
    project_onto_e_1,
    project_onto_e_2,
    ratio,
    read_coordinate,
    reflect,
    reject,
    reject_from_e_1,
    rotate_90_degrees,
    rotation_by,
    rotation_from_e_1,
    rotation_from_to,
    rotation_to_e_1,
    shear,
    wedge_by_grades,
)
from gacalc.frame import Frame, InverseMethod
from gacalc.functions import InvertibleFunction, inverse
from gacalc.g2 import Bivector, G, Vector, Versor, e_1, e_2, e_12
from gacalc.nbdisplay import at_values, show_equal
from gacalc.transforms import compose_intermediate_fns, plane_rotation, translate

__all__: list[str] = [
    "angle_turns_a_onto_b",
    "angles_add",
    "area_dotted_with_a_vector",
    "area_from_the_triangle",
    "area_in_either_order",
    "area_is_base_times_height",
    "areas_match_peeling",
    "bisector_is_equally_far",
    "complex_multiplication",
    "coordinate_along_a",
    "coordinate_along_b",
    "cosine_and_sine_squared",
    "diagonals_share_a_midpoint",
    "dot_and_area_make_the_lengths",
    "dot_by_its_definition",
    "dot_is_half_the_sum_of_both_orders",
    "doubling_the_counts",
    "dual_is_a_quarter_turn_back",
    "dual_of_the_area",
    "e_1_on_both_sides",
    "e_2_on_both_sides",
    "even_stretch_scales_area",
    "exponential_turns_by_the_angle",
    "first_coordinate_as_a_ratio",
    "gacalc_dual",
    "gacalc_first_unit_vector",
    "gacalc_frame_map",
    "gacalc_inverse_by_peeling",
    "gacalc_projection",
    "gacalc_projection_as_a_product",
    "gacalc_projection_onto_e_1",
    "gacalc_quarter_turn",
    "gacalc_rejection",
    "gacalc_rejection_as_a_product",
    "gacalc_rejection_from_e_1",
    "gacalc_rotation_by_an_angle",
    "gacalc_rotation_in_the_plane",
    "gacalc_second_perpendicular_vector",
    "gacalc_signed_area",
    "gacalc_versor",
    "grade_parts_add_back",
    "grade_two_part_is_the_wedge",
    "grouping_does_not_matter",
    "half_angle_on_each_side",
    "halfway_is_the_midpoint",
    "inverse_in_coordinates",
    "inverse_of_a_product",
    "inverse_undoes_the_map",
    "lengths_do_not_matter",
    "map_scales_every_area",
    "midline_is_half_the_third_side",
    "midpoint_splits_the_segment_evenly",
    "multiplying_gives_a_multiple",
    "negative_angle_turns_back",
    "nothing_is_outside_the_plane",
    "output_is_a_line_formula",
    "parallel_vectors_commute",
    "perpendicular",
    "perpendicular_factors_change_sign",
    "perpendicular_vectors_change_sign",
    "plotted_point_in_coordinates",
    "plotted_point_with_the_unit_area",
    "product_built_above",
    "product_distributes",
    "product_in_the_other_order",
    "product_of_unit_vectors",
    "product_on_the_left_turns_back",
    "product_with_the_other_rejection",
    "product_with_the_projection",
    "product_with_the_rejection",
    "projecting_twice",
    "projection_by_turning_onto_e_1",
    "projection_ignores_the_perpendicular_part",
    "projection_of_any_element",
    "projection_onto_e_1_is_linear",
    "quarter_turn_adds_a_right_angle",
    "quarter_turn_is_linear",
    "quarter_turn_keeps_length",
    "reciprocal_from_any_normal",
    "reflecting_twice",
    "reflection_across_the_quarter_turn",
    "reflection_as_a_product",
    "rejection_from_e_1_is_linear",
    "relative_reading_agrees",
    "reverse_flips_the_area",
    "reverse_of_a_product",
    "rotation_from_b_to_a_undoes_it",
    "rotation_is_the_blend",
    "rotation_keeps_area",
    "rotation_through_e_1",
    "sandwich_is_two_reflections",
    "sandwich_with_the_reverse",
    "sandwich_with_the_unit_area",
    "second_coordinate_as_a_ratio",
    "second_coordinate_from_the_triangle",
    "shear_keeps_area",
    "size_of_a_product",
    "stretch_scales_area",
    "stretch_scales_each_part",
    "subtracting_is_adding_the_negative",
    "subtracting_matches_dividing",
    "subtracting_matches_rotating",
    "times_the_unit_area_is_a_quarter_turn",
    "triangle_area_from_its_corners",
    "turning_back_and_there",
    "turning_the_triangle_back",
    "turning_there_and_back",
    "two_projections_add_back",
    "two_reflections",
    "undoing_a_translation",
    "unit_area_squared",
    "vector_dotted_with_an_area",
    "vector_times_anything",
    "wedge_by_its_definition",
    "wedge_is_half_the_difference",
]


def perpendicular(*, u: Vector, v: Vector) -> None:
    """``u`` and ``v`` make a right angle, by Pythagoras and its converse."""
    show_equal(
        r"|\vec{\mathbf{u}} + \vec{\mathbf{v}}|^2",
        (u + v).magnitude_squared(),
        u.magnitude_squared() + v.magnitude_squared(),
        r"|\vec{\mathbf{u}}|^2 + |\vec{\mathbf{v}}|^2",
    )


def doubling_the_counts(
    *, double: InvertibleFunction[Vector], p: Vector, a: Vector, b: Vector
) -> None:
    """Doubling ``p = 2 * a + 1 * b`` doubles both of its counts."""
    show_equal(
        r"f(\vec{\mathbf{p}})",
        double(p),
        4 * a + 2 * b,
        r"4 * \vec{\mathbf{a}} + 2 * \vec{\mathbf{b}}",
    )


def subtracting_is_adding_the_negative(*, a: Vector, b: Vector) -> None:
    """``a - b`` is ``a`` plus the negative of ``b``."""
    show_equal(
        r"\vec{\mathbf{a}} - \vec{\mathbf{b}}",
        a - b,
        a + (-1 * b),
        r"\vec{\mathbf{a}} + (-1 * \vec{\mathbf{b}})",
    )


def halfway_is_the_midpoint(
    *, on_the_way: Vector, fraction: sympy.Symbol, m: Vector
) -> None:
    """The point halfway from ``a`` to ``b`` is half their sum."""
    show_equal(
        r"\text{halfway}",
        at_values(on_the_way, [(fraction, sympy.Rational(1, 2))]),
        m,
        r"\frac{1}{2} * (\vec{\mathbf{a}} + \vec{\mathbf{b}})",
    )


def midpoint_splits_the_segment_evenly(*, m: Vector, a: Vector, b: Vector) -> None:
    """The midpoint is as far from ``a`` as from ``b``."""
    show_equal(
        r"\vec{\mathbf{m}} - \vec{\mathbf{a}}",
        m - a,
        b - m,
        r"\vec{\mathbf{b}} - \vec{\mathbf{m}}",
    )


def midline_is_half_the_third_side(
    *, midpoint_to_x: Vector, m: Vector, x: Vector, b: Vector
) -> None:
    """The midline of a triangle is half of its third side."""
    show_equal(
        r"\vec{\mathbf{m}}_{ax} - \vec{\mathbf{m}}_{ab}",
        midpoint_to_x - m,
        (x - b) / 2,
        r"\frac{1}{2} * (\vec{\mathbf{x}} - \vec{\mathbf{b}})",
    )


def diagonals_share_a_midpoint(*, a: Vector, x: Vector, b: Vector) -> None:
    """The diagonals of a parallelogram cross at their midpoints."""
    fourth_corner: Vector = a + x - b
    show_equal(
        r"\frac{1}{2} * (\vec{\mathbf{a}} + \vec{\mathbf{x}})",
        (a + x) / 2,
        (b + fourth_corner) / 2,
        r"\frac{1}{2} * (\vec{\mathbf{b}} + \vec{\mathbf{d}})",
    )


def output_is_a_line_formula(
    *,
    f: InvertibleFunction[Vector],
    x_1: sympy.Symbol,
    b_1: sympy.Symbol,
    m: sympy.Symbol,
) -> None:
    """The output's coordinate is ``m * x + b``."""
    x_on_line: Vector = G.from_real(x_1) * e_1
    show_equal(
        r"f(\vec{\mathbf{x}}) \text{ along } \vec{\mathbf{e}}_1",
        f(x_on_line).coefficient(e_1),
        b_1 + x_1 * m,
        r"b_1 + x_1 * m",
    )


def undoing_a_translation(*, shift: Vector, x_on_line: Vector) -> None:
    """Undoing a translation is translating by the negative."""
    show_equal(
        r"T_{b}^{-1}(\vec{\mathbf{x}})",
        inverse(translate(b=shift))(x_on_line),
        translate(b=-1 * shift)(x_on_line),
        r"T_{-b}(\vec{\mathbf{x}})",
    )


def projection_onto_e_1_is_linear(*, k: sympy.Symbol, a: Vector, b: Vector) -> None:
    """Projecting onto ``e_1`` is linear."""
    show_equal(
        r"\operatorname{proj}_{\vec{\mathbf{e}}_1}(k *"
        r" \vec{\mathbf{a}} + \vec{\mathbf{b}})",
        project_onto_e_1(G.from_real(k) * a + b),
        G.from_real(k) * project_onto_e_1(a) + project_onto_e_1(b),
        r"k *"
        r" \operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{a}})"
        r" +"
        r" \operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{b}})",
    )


def rejection_from_e_1_is_linear(*, k: sympy.Symbol, a: Vector, b: Vector) -> None:
    """Rejecting from ``e_1`` is linear."""
    show_equal(
        r"\operatorname{rej}_{\vec{\mathbf{e}}_1}(k * \vec{\mathbf{a}}"
        r" + \vec{\mathbf{b}})",
        reject_from_e_1(G.from_real(k) * a + b),
        G.from_real(k) * reject_from_e_1(a) + reject_from_e_1(b),
        r"k *"
        r" \operatorname{rej}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{a}}) +"
        r" \operatorname{rej}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{b}})",
    )


def gacalc_projection_onto_e_1(*, x: Vector) -> None:
    """gacalc's projection onto ``e_1`` is the one built here."""
    show_equal(
        r"\text{gacalc's projection}",
        Vector.project(onto=e_1)(x),
        project_onto_e_1(x),
        r"\operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}})",
    )


def gacalc_rejection_from_e_1(*, x: Vector) -> None:
    """gacalc's rejection from ``e_1`` is the one built here."""
    show_equal(
        r"\text{gacalc's rejection}",
        Vector.reject(away_from=e_1)(x),
        reject_from_e_1(x),
        r"\operatorname{rej}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}})",
    )


def stretch_scales_each_part(
    *,
    stretch: InvertibleFunction[Vector],
    x: Vector,
    m_1: sympy.Symbol,
    m_2: sympy.Symbol,
) -> None:
    """A stretch scales the two projections, each by its own number."""
    show_equal(
        r"\text{the stretch}",
        stretch(x),
        G.from_real(m_1) * project_onto_e_1(x) + G.from_real(m_2) * project_onto_e_2(x),
        r"m_1 *"
        r" \operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}})"
        r" + m_2 *"
        r" \operatorname{proj}_{\vec{\mathbf{e}}_2}(\vec{\mathbf{x}})",
    )


def quarter_turn_adds_a_right_angle(
    *, at_angle: Vector, at_quarter_further: Vector
) -> None:
    """The quarter turn adds ``pi/2`` to the angle."""
    show_equal(
        r"R_{\pi/2}(\text{at } \beta)",
        rotate_90_degrees()(at_angle),
        at_quarter_further,
        r"\text{at } \beta + \pi/2",
    )


def quarter_turn_is_linear(*, k: sympy.Symbol, a: Vector, b: Vector) -> None:
    """The quarter turn is linear."""
    show_equal(
        r"R_{\pi/2}(k * \vec{\mathbf{a}} + \vec{\mathbf{b}})",
        rotate_90_degrees()(G.from_real(k) * a + b),
        G.from_real(k) * rotate_90_degrees()(a) + rotate_90_degrees()(b),
        r"k * R_{\pi/2}(\vec{\mathbf{a}}) + R_{\pi/2}(\vec{\mathbf{b}})",
    )


def quarter_turn_keeps_length(*, x: Vector) -> None:
    """The quarter turn keeps the length."""
    show_equal(
        r"|R_{\pi/2}(\vec{\mathbf{x}})|^2",
        rotate_90_degrees()(x).magnitude_squared(),
        x.magnitude_squared(),
        r"|\vec{\mathbf{x}}|^2",
    )


def gacalc_quarter_turn(*, x: Vector) -> None:
    """gacalc's quarter turn is the one built here."""
    show_equal(
        r"\text{gacalc's quarter turn}",
        x.rotate_90_degrees(),
        rotate_90_degrees()(x),
        r"R_{\pi/2}(\vec{\mathbf{x}})",
    )


def plotted_point_in_coordinates(
    *, plotted: Vector, x_1: sympy.Symbol, m: sympy.Symbol, b_1: sympy.Symbol
) -> None:
    """The plotted point has the input across and the output up."""
    x_on_line: Vector = G.from_real(x_1) * e_1
    show_equal(
        r"\text{the plotted point}",
        plotted,
        x_on_line + G.from_real(m * x_1 + b_1) * e_2,
        r"x_1 * \vec{\mathbf{e}}_1 + (m * x_1 + b_1) * \vec{\mathbf{e}}_2",
    )


def bisector_is_equally_far(*, p: Vector, a: Vector, b: Vector) -> None:
    """A point of the bisector is as far from ``a`` as from ``b``."""
    show_equal(
        r"|\vec{\mathbf{p}} - \vec{\mathbf{a}}|^2",
        (p - a).magnitude_squared(),
        (p - b).magnitude_squared(),
        r"|\vec{\mathbf{p}} - \vec{\mathbf{b}}|^2",
    )


def turning_there_and_back(*, a: Vector, x: Vector) -> None:
    """Turning by ``a``, and then back, changes nothing."""
    show_equal(
        r"(R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}})^{-1}(R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}}(\vec{\mathbf{x}}))",
        inverse(rotation_from_e_1(a))(rotation_from_e_1(a)(x)),
        x,
        r"\vec{\mathbf{x}}",
    )


def turning_back_and_there(*, a: Vector, x: Vector) -> None:
    """Turning back first, and then by ``a``, changes nothing."""
    show_equal(
        r"R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}}((R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}})^{-1}(\vec{\mathbf{x}}))",
        rotation_from_e_1(a)(inverse(rotation_from_e_1(a))(x)),
        x,
        r"\vec{\mathbf{x}}",
    )


def rotation_is_the_blend(*, theta: sympy.Symbol, x: Vector, blend: Vector) -> None:
    """The rotation is a blend of ``x`` and its quarter turn."""
    show_equal(
        r"\text{the rotation from the definition}",
        rotation_by(theta)(x),
        blend,
        r"\text{the blend}",
    )


def gacalc_rotation_by_an_angle(*, x: Vector, theta: sympy.Symbol) -> None:
    """gacalc's rotation by an angle is the one built here."""
    show_equal(
        r"\text{gacalc's rotation}",
        x.rotate(theta),
        rotation_by(theta)(x),
        r"R_\theta(\vec{\mathbf{x}})",
    )


def angles_add(*, theta: sympy.Symbol, x: Vector) -> None:
    """Rotating by one angle and then another adds the angles."""
    phi: sympy.Symbol = sympy.Symbol("phi", real=True)
    show_equal(
        r"R_\phi(R_\theta(\vec{\mathbf{x}}))",
        rotation_by(phi)(rotation_by(theta)(x)),
        rotation_by(theta + phi)(x),
        r"R_{\theta + \phi}(\vec{\mathbf{x}})",
    )


def negative_angle_turns_back(*, theta: sympy.Symbol, x: Vector) -> None:
    """Rotating by the negative angle turns back."""
    show_equal(
        r"R_{-\theta}(R_\theta(\vec{\mathbf{x}}))",
        rotation_by(-theta)(rotation_by(theta)(x)),
        x,
        r"\vec{\mathbf{x}}",
    )


def relative_reading_agrees(
    *,
    slide: InvertibleFunction[Vector],
    theta: sympy.Symbol,
    x: Vector,
    turn_then_slide: InvertibleFunction[Vector],
) -> None:
    """Reading the steps from the left gives the same function."""
    relative_steps: list[InvertibleFunction[Vector]] = list(
        compose_intermediate_fns([slide, rotation_by(theta)], relative_basis=True)
    )
    show_equal(
        r"\text{read from the left}",
        relative_steps[-1](x),
        turn_then_slide(x),
        r"T_{\vec{\mathbf{b}}}(R_\theta(\vec{\mathbf{x}}))",
    )


def rotation_from_b_to_a_undoes_it(
    *, b: Vector, a: Vector, rotated: Vector, x: Vector
) -> None:
    """The rotation from ``b`` to ``a`` undoes ``a`` to ``b``."""
    show_equal(
        r"R_{\vec{\mathbf{b}}}^{\vec{\mathbf{a}}}(R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}}))",
        rotation_from_to(from_vector=b, to_vector=a)(rotated),
        x,
        r"\vec{\mathbf{x}}",
    )


def lengths_do_not_matter(*, a: Vector, b: Vector, x: Vector, rotated: Vector) -> None:
    """The rotation depends on the two directions, not the lengths."""
    mu: sympy.Symbol = sympy.Symbol("mu", positive=True)
    nu: sympy.Symbol = sympy.Symbol("nu", positive=True)
    show_equal(
        r"R_{\mu * \vec{\mathbf{a}}}^{\nu *"
        r" \vec{\mathbf{b}}}(\vec{\mathbf{x}})",
        rotation_from_to(
            from_vector=G.from_real(mu) * a, to_vector=G.from_real(nu) * b
        )(x),
        rotated,
        r"R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}})",
    )


def rotation_through_e_1(*, b: Vector, a: Vector, x: Vector, rotated: Vector) -> None:
    """The rotation is the turn to ``e_1`` and then the turn to ``b``."""
    show_equal(
        r"R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{b}}}(R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}}))",
        rotation_from_e_1(b)(rotation_to_e_1(a)(x)),
        rotated,
        r"R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}})",
    )


def projecting_twice(*, a: Vector, x: Vector) -> None:
    """Projecting a second time changes nothing."""
    show_equal(
        r"\operatorname{proj}_{\vec{\mathbf{a}}}(\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}}))",
        project(onto=a)(project(onto=a)(x)),
        project(onto=a)(x),
        r"\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
    )


def gacalc_projection(*, a: Vector, x: Vector) -> None:
    """gacalc's projection is the one built here."""
    show_equal(
        r"\text{gacalc's projection}",
        Vector.project(onto=a)(x),
        project(onto=a)(x),
        r"\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
    )


def gacalc_rejection(*, a: Vector, x: Vector) -> None:
    """gacalc's rejection is the one built here."""
    show_equal(
        r"\text{gacalc's rejection}",
        Vector.reject(away_from=a)(x),
        reject(away_from=a)(x),
        r"\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
    )


def projection_by_turning_onto_e_1(*, x: Vector) -> None:
    """For ``e_1`` itself, turning changes nothing."""
    show_equal(
        r"\text{by turning}",
        project(onto=1 * e_1)(x),
        project_onto_e_1(x),
        r"\text{by keeping the first coordinate}",
    )


def projection_ignores_the_perpendicular_part(
    *, a: Vector, x: Vector, k: sympy.Symbol
) -> None:
    """A perpendicular part does not change the projection."""
    show_equal(
        r"\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}} + k"
        r" * R_{\pi/2}(\vec{\mathbf{a}}))",
        project(onto=a)(x + G.from_real(k) * rotate_90_degrees()(a)),
        project(onto=a)(x),
        r"\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
    )


def reflecting_twice(*, a: Vector, x: Vector) -> None:
    """Reflecting twice changes nothing."""
    show_equal(
        r"\operatorname{ref}_{\vec{\mathbf{a}}}(\operatorname{ref}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}}))",
        reflect(across=a)(reflect(across=a)(x)),
        x,
        r"\vec{\mathbf{x}}",
    )


def reflection_across_the_quarter_turn(
    *, across_quarter_turn: Vector, a: Vector, x: Vector
) -> None:
    """Across the perpendicular line, the reflection is negated."""
    show_equal(
        r"\operatorname{ref}_{R_{\pi/2}(\vec{\mathbf{a}})}(\vec{\mathbf{x}})",
        across_quarter_turn,
        -1 * reflect(across=a)(x),
        r"-1 * \operatorname{ref}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
    )


def dot_and_area_make_the_lengths(*, a: Vector, b: Vector) -> None:
    """The dot and the area, squared, add to the lengths, squared."""
    # twin: GacalcProofs.lagrange_2d
    show_equal(
        r"(\vec{\mathbf{a}} \cdot \vec{\mathbf{b}})^2 + (a_1 * b_2 -"
        r" a_2 * b_1)^2",
        a.dot(b).scalar_part() ** 2
        + (coordinate_1(a) * coordinate_2(b) - coordinate_2(a) * coordinate_1(b)) ** 2,
        a.magnitude_squared() * b.magnitude_squared(),
        r"|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2",
    )


def dot_is_half_the_sum_of_both_orders(*, a: Vector, b: Vector) -> None:
    """The dot is half the sum of the two orders of the product."""
    show_equal(
        r"\frac{1}{2} * (\vec{\mathbf{a}} * \vec{\mathbf{b}} +"
        r" \vec{\mathbf{b}} * \vec{\mathbf{a}})",
        G.from_real(sympy.Rational(1, 2)) * (a * b + b * a),
        a.dot(b),
        r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}",
    )


def wedge_is_half_the_difference(*, a: Vector, b: Vector) -> None:
    """The wedge is half the difference of the two orders."""
    show_equal(
        r"\frac{1}{2} * (\vec{\mathbf{a}} * \vec{\mathbf{b}} -"
        r" \vec{\mathbf{b}} * \vec{\mathbf{a}})",
        G.from_real(sympy.Rational(1, 2)) * (a * b - b * a),
        a ^ b,
        r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
    )


def parallel_vectors_commute(*, a: Vector, k: sympy.Symbol) -> None:
    """Parallel vectors multiply to the same thing in either order."""
    show_equal(
        r"\vec{\mathbf{a}} * (k * \vec{\mathbf{a}})",
        a * (G.from_real(k) * a),
        (G.from_real(k) * a) * a,
        r"(k * \vec{\mathbf{a}}) * \vec{\mathbf{a}}",
    )


def perpendicular_vectors_change_sign(*, a: Vector, k: sympy.Symbol) -> None:
    """Perpendicular vectors change sign when they are swapped."""
    show_equal(
        r"\vec{\mathbf{a}} * (k * R_{\pi/2}(\vec{\mathbf{a}}))",
        a * (G.from_real(k) * rotate_90_degrees()(a)),
        -1 * ((G.from_real(k) * rotate_90_degrees()(a)) * a),
        r"-1 * ((k * R_{\pi/2}(\vec{\mathbf{a}})) * \vec{\mathbf{a}})",
    )


def gacalc_signed_area(*, a: Vector, b: Vector) -> None:
    """gacalc's signed area is the coefficient of the wedge."""
    show_equal(
        r"\text{gacalc's signed area}",
        a.signed_area(b),
        (a ^ b).coefficient(e_12),
        r"\text{the wedge's coefficient}",
    )


def product_with_the_projection(*, a: Vector, b: Vector) -> None:
    """``a`` times the projection onto ``a`` is the dot."""
    show_equal(
        r"\vec{\mathbf{a}} *"
        r" \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})",
        a * project(onto=a)(b),
        a.dot(b),
        r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}",
    )


def product_with_the_rejection(*, a: Vector, b: Vector) -> None:
    """``a`` times the rejection from ``a`` is the wedge."""
    show_equal(
        r"\vec{\mathbf{a}} *"
        r" \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})",
        a * reject(away_from=a)(b),
        a ^ b,
        r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
    )


def product_with_the_other_rejection(*, b: Vector, a: Vector) -> None:
    """``b`` times the rejection from ``b`` is minus the wedge."""
    show_equal(
        r"\vec{\mathbf{b}} *"
        r" \operatorname{rej}_{\vec{\mathbf{b}}}(\vec{\mathbf{a}})",
        b * reject(away_from=b)(a),
        -1 * (a ^ b),
        r"-1 * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})",
    )


def product_of_unit_vectors(*, alpha: sympy.Symbol, beta: sympy.Symbol) -> None:
    """The product of two unit vectors holds the angle between them."""
    unit_at_alpha: Vector = (
        G.from_real(sympy.cos(alpha)) * e_1 + G.from_real(sympy.sin(alpha)) * e_2
    )
    unit_at_beta: Vector = (
        G.from_real(sympy.cos(beta)) * e_1 + G.from_real(sympy.sin(beta)) * e_2
    )
    show_equal(
        r"\hat{\mathbf{u}}_\alpha * \hat{\mathbf{u}}_\beta",
        unit_at_alpha * unit_at_beta,
        G.from_real(sympy.cos(beta - alpha))
        + G.from_real(sympy.sin(beta - alpha)) * (e_1 * e_2),
        r"\cos(\beta - \alpha) + \sin(\beta - \alpha) * I",
    )


def angle_turns_a_onto_b(
    *,
    b: Vector,
    angle_a_to_b: sympy.Expr,
    a: Vector,
    values: list[tuple[sympy.Symbol, Real]],
) -> None:
    """Turning ``a`` by the angle lands on the direction of ``b``."""
    show_equal(
        r"|\vec{\mathbf{b}}| * R_\theta(\vec{\mathbf{a}})",
        at_values(G.from_real(b.magnitude()) * rotation_by(angle_a_to_b)(a), values),
        at_values(G.from_real(a.magnitude()) * b, values),
        r"|\vec{\mathbf{a}}| * \vec{\mathbf{b}}",
    )


def triangle_area_from_its_corners(
    *, sides_wedge: Bivector, a: Vector, b: Vector, x: Vector
) -> None:
    """The wedge of two sides is a sum over the three corners."""
    show_equal(
        r"(\vec{\mathbf{b}} - \vec{\mathbf{a}}) \wedge"
        r" (\vec{\mathbf{x}} - \vec{\mathbf{a}})",
        sides_wedge,
        (a ^ b) + (b ^ x) + (x ^ a),
        r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} + \vec{\mathbf{b}}"
        r" \wedge \vec{\mathbf{x}} + \vec{\mathbf{x}} \wedge"
        r" \vec{\mathbf{a}}",
    )


def cosine_and_sine_squared(*, a: Vector, b: Vector) -> None:
    """The squares of the cosine and the sine add to one."""
    show_equal(
        r"\cos(\theta)^2 + \sin(\theta)^2",
        sympy.sympify(a.cosine(b)) ** 2 + sympy.sympify(a.sine(b)) ** 2,
        1,
        r"1",
    )


def area_in_either_order(*, a: Vector, b: Vector) -> None:
    """The area is the same in either order."""
    show_equal(
        r"\text{the area of } \vec{\mathbf{a}}, \vec{\mathbf{b}}",
        a.area(b),
        b.area(a),
        r"\text{the area of } \vec{\mathbf{b}}, \vec{\mathbf{a}}",
    )


def product_built_above(*, product: Versor, a: Vector, b: Vector) -> None:
    """The product built by turning is the product."""
    show_equal(
        r"\text{the product built above}",
        product,
        a * b,
        r"\vec{\mathbf{a}} * \vec{\mathbf{b}}",
    )


def times_the_unit_area_is_a_quarter_turn(*, x: Vector) -> None:
    """Times ``I`` on the right is the quarter turn."""
    show_equal(
        r"\vec{\mathbf{x}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)",
        x * (e_1 * e_2),
        rotate_90_degrees()(x),
        r"R_{\pi/2}(\vec{\mathbf{x}})",
    )


def unit_area_squared() -> None:
    """``I`` times itself is ``-1``."""
    show_equal(
        r"I * I",
        r"\vec{\mathbf{e}}_1 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1)"
        r" * \vec{\mathbf{e}}_2",
        r"-1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1)"
        r" * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2)",
        r"-1 * 1 * 1",
        (e_1 * e_2) * (e_1 * e_2),
    )


def complex_multiplication(*, z: Versor, w: Versor) -> None:
    """Numbers plus areas multiply as complex numbers do."""
    p_1: Real = z.scalar_part()
    q_1: Real = w.scalar_part()
    p_2: Real = z.coefficient(e_12)
    q_2: Real = w.coefficient(e_12)
    show_equal(
        r"(p_1 + p_2 * I) * (q_1 + q_2 * I)",
        z * w,
        G.from_real(p_1 * q_1 - p_2 * q_2)
        + G.from_real(p_1 * q_2 + p_2 * q_1) * (e_1 * e_2),
        r"(p_1 * q_1 - p_2 * q_2) + (p_1 * q_2 + p_2 * q_1) * I",
    )


def plotted_point_with_the_unit_area(
    *, x_on_line: Vector, f: InvertibleFunction[Vector], plotted: Vector
) -> None:
    """The plotted point, with ``I`` doing the quarter turn."""
    show_equal(
        r"\vec{\mathbf{x}} + f(\vec{\mathbf{x}}) * I",
        x_on_line + f(x_on_line) * (e_1 * e_2),
        plotted,
        r"\text{the plotted point}",
    )


def e_1_on_both_sides() -> None:
    """``e_2`` between two ``e_1``."""
    show_equal(
        r"\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1",
        r"-1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1) *"
        r" \vec{\mathbf{e}}_2",
        e_1 * e_2 * e_1,
    )


def e_2_on_both_sides() -> None:
    """A pair in the middle goes first."""
    show_equal(
        r"\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1"
        r" * \vec{\mathbf{e}}_2",
        r"\vec{\mathbf{e}}_2 * 1 * \vec{\mathbf{e}}_2",
        e_2 * e_1 * e_1 * e_2,
    )


def grouping_does_not_matter(*, C: G, D: G, L: G) -> None:
    """The product may be grouped either way."""
    # twin: GacalcProofs.G2.mul_assoc
    show_equal("(C * D) * L", (C * D) * L, C * (D * L), "C * (D * L)")


def product_distributes(*, C: G, D: G, L: G) -> None:
    """The product distributes over a sum."""
    # twin: GacalcProofs.G2.mul_add
    show_equal("C * (D + L)", C * (D + L), C * D + C * L, "C * D + C * L")


def grade_parts_add_back(*, C: G) -> None:
    """The grade parts add back to the whole."""
    show_equal(
        r"\langle C \rangle_0 + \langle C \rangle_1 + \langle C \rangle_2",
        C.r_vector_part(0) + C.r_vector_part(1) + C.r_vector_part(2),
        C,
        "C",
    )


def grade_two_part_is_the_wedge(*, a: Vector, b: Vector) -> None:
    """The grade 2 part of the product is the wedge."""
    show_equal(
        r"\langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2",
        (a * b).r_vector_part(2),
        a ^ b,
        r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
    )


def reverse_of_a_product(*, a: Vector, b: Vector) -> None:
    """Reversing a product reverses the order of its factors."""
    show_equal(
        r"\widetilde{\vec{\mathbf{a}} * \vec{\mathbf{b}}}",
        (a * b).reverse(),
        b * a,
        r"\vec{\mathbf{b}} * \vec{\mathbf{a}}",
    )


def size_of_a_product(*, a: Vector, b: Vector) -> None:
    """The size of a product is the product of the sizes."""
    show_equal(
        r"|\vec{\mathbf{a}} * \vec{\mathbf{b}}|^2",
        (a * b).magnitude_squared(),
        a.magnitude_squared() * b.magnitude_squared(),
        r"|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2",
    )


def inverse_of_a_product(*, a: Vector, b: Vector) -> None:
    """The inverse is the reverse over the size squared."""
    show_equal(
        r"(\vec{\mathbf{a}} * \vec{\mathbf{b}})^{-1}",
        (a * b).inverse(),
        G.from_real(1 / (a * b).magnitude_squared()) * (a * b).reverse(),
        r"\widetilde{\vec{\mathbf{a}} * \vec{\mathbf{b}}} /"
        r" |\vec{\mathbf{a}} * \vec{\mathbf{b}}|^2",
    )


def wedge_by_its_definition(*, C: G, D: G) -> None:
    """Hestenes' sum over grades is the wedge, for any elements."""
    # twin: GacalcProofs.G2.wedge_table
    show_equal(r"\text{nine terms}", wedge_by_grades(C, D), C ^ D, r"C \wedge D")


def dot_by_its_definition(*, C: G, D: G) -> None:
    """Hestenes' sum over grades is the dot, for any elements."""
    # twin: GacalcProofs.G2.inner_table
    show_equal(r"\text{four terms}", dot_by_grades(C, D), C.dot(D), r"C \cdot D")


def vector_times_anything(*, a: Vector, C: G) -> None:
    """A vector times any element is its dot plus its wedge."""
    show_equal(
        r"\vec{\mathbf{a}} * C",
        a * C,
        a.dot(C) + (a ^ C),
        r"\vec{\mathbf{a}} \cdot C + \vec{\mathbf{a}} \wedge C",
    )


def reverse_flips_the_area(*, C: G) -> None:
    """The reverse changes the sign of the area and nothing else."""
    # twin: GacalcProofs.G2.reverse_table
    show_equal(
        r"\tilde{C}",
        C.reverse(),
        C.r_vector_part(0) + C.r_vector_part(1) - C.r_vector_part(2),
        r"\langle C \rangle_0 + \langle C \rangle_1 - \langle C \rangle_2",
    )


def inverse_in_coordinates(*, a: Vector) -> None:
    """The inverse of a vector, in coordinates."""
    a_1: Real = coordinate_1(a)
    a_2: Real = coordinate_2(a)
    show_equal(
        r"\vec{\mathbf{a}}^{-1}",
        a.inverse(),
        G.from_real(a_1 / (a_1**2 + a_2**2)) * e_1
        + G.from_real(a_2 / (a_1**2 + a_2**2)) * e_2,
    )


def gacalc_projection_as_a_product(*, projection: Vector, a: Vector, x: Vector) -> None:
    """gacalc's projection is the dot times the inverse."""
    show_equal(
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        projection,
        a.project(onto=a)(x),
        r"\text{gacalc's projection}",
    )


def gacalc_rejection_as_a_product(*, rejection: Vector, a: Vector, x: Vector) -> None:
    """gacalc's rejection is the wedge times the inverse."""
    show_equal(
        r"(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) *"
        r" \vec{\mathbf{a}}^{-1}",
        rejection,
        a.reject(away_from=a)(x),
        r"\text{gacalc's rejection}",
    )


def nothing_is_outside_the_plane(*, x: Vector, B: Bivector) -> None:
    """The rejection from the whole plane is zero."""
    # twin: GacalcProofs.G2.reject_bivector_eq_zero
    show_equal(r"(\vec{\mathbf{x}} \wedge B) * B^{-1}", (x ^ B) * B.inverse(), 0)


def projection_of_any_element(*, C: G, a: Vector) -> None:
    """Projection works on each grade part by itself."""
    # twin: GacalcProofs.G2.project
    show_equal(
        r"\text{gacalc's projection of } C",
        C.project(onto=a)(C),
        C.r_vector_part(0) + project(onto=a)(C.r_vector_part(1)),
        r"\langle C \rangle_0 +"
        r" \operatorname{proj}_{\vec{\mathbf{a}}}(\langle C \rangle_1)",
    )


def reflection_as_a_product(*, reflection: Vector, a: Vector, x: Vector) -> None:
    """The reflection is ``a * x`` times the inverse of ``a``."""
    show_equal(
        r"\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}",
        reflection,
        reflect(across=a)(x),
        r"\operatorname{ref}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
    )


def two_reflections(
    *, reflected_twice: Vector, a: Vector, b: Vector, x: Vector
) -> None:
    """Two reflections are the product ``a * b``, used twice."""
    show_equal(
        r"\text{the two reflections}",
        reflected_twice,
        G.from_real(1 / (a.magnitude_squared() * b.magnitude_squared()))
        * (x * (a * b) * (a * b)),
        r"\text{the right side}",
    )


def sandwich_with_the_reverse(
    *, R: Versor, x: Vector, h: Vector, rotation: Vector
) -> None:
    """With the reverse, the sandwich also scales."""
    show_equal(
        r"R * \vec{\mathbf{x}} * \tilde{R}",
        R * x * R.reverse(),
        G.from_real(h.magnitude_squared()) * rotation,
        r"|\vec{\mathbf{h}}|^2 * R_{\theta}(\vec{\mathbf{x}})",
    )


def sandwich_is_two_reflections(
    *, h: Vector, reflection: Vector, sandwich: Vector
) -> None:
    """The sandwich is a reflection across ``a``, then ``h``."""
    show_equal(
        r"\vec{\mathbf{h}} * (\vec{\mathbf{a}} * \vec{\mathbf{x}} *"
        r" \vec{\mathbf{a}}^{-1}) * \vec{\mathbf{h}}^{-1}",
        (h * reflection * h.inverse()).simplified(),
        sandwich,
        r"R * \vec{\mathbf{x}} * R^{-1}",
    )


def gacalc_versor(*, a: Vector, b: Vector, R: Versor) -> None:
    """gacalc's versor is the one built here."""
    show_equal(
        r"\text{gacalc's versor}",
        G.versor_from_vectors(from_vector=a, to_vector=b),
        R,
        r"R",
    )


def product_on_the_left_turns_back(*, a: Vector, b: Vector, x: Vector) -> None:
    """``a * b`` on the left turns from ``b`` to ``a``."""
    show_equal(
        r"\vec{\mathbf{a}} * \vec{\mathbf{b}} * \vec{\mathbf{x}} /"
        r" (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)",
        G.from_real(1 / (a.magnitude() * b.magnitude())) * ((a * b) * x),
        rotation_from_to(from_vector=b, to_vector=a)(x).simplified(),
        r"R_{\vec{\mathbf{b}}}^{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
    )


def exponential_turns_by_the_angle(
    *, x: Vector, turn_versor: Versor, turn_angle: sympy.Symbol
) -> None:
    """The exponential of an area turns by that angle."""
    show_equal(
        r"\vec{\mathbf{x}} * e^{\theta * I}",
        x * turn_versor,
        rotation_by(turn_angle)(x),
        r"R_\theta(\vec{\mathbf{x}})",
    )


def half_angle_on_each_side(
    *, half_rotor: Versor, x: Vector, turn_angle: sympy.Symbol
) -> None:
    """Half the angle on each side makes the whole turn."""
    show_equal(
        r"e^{-(\theta/2) * I} * \vec{\mathbf{x}} * e^{(\theta/2) * I}",
        half_rotor * x * half_rotor.reverse(),
        rotation_by(turn_angle)(x),
        r"R_\theta(\vec{\mathbf{x}})",
    )


def gacalc_rotation_in_the_plane(*, turn_angle: sympy.Symbol, x: Vector) -> None:
    """gacalc's rotation in a plane is the one built here."""
    show_equal(
        r"\text{gacalc's rotation in the plane}",
        plane_rotation(e_1, e_2)(turn_angle)(x),
        rotation_by(turn_angle)(x),
        r"R_\theta(\vec{\mathbf{x}})",
    )


def sandwich_with_the_unit_area(*, x: Vector) -> None:
    """Between ``I`` and its inverse, a vector is negated."""
    show_equal(
        r"I * \vec{\mathbf{x}} * I^{-1}",
        (e_1 * e_2) * x * e_12.inverse(),
        -1 * x,
        r"-1 * \vec{\mathbf{x}}",
    )


def subtracting_matches_rotating(
    *, by_subtracting: Vector, by_rotating: Vector
) -> None:
    """Subtracting the projection is the rejection by rotating."""
    show_equal(
        r"\text{by subtracting}", by_subtracting, by_rotating, r"\text{by rotating}"
    )


def subtracting_matches_dividing(
    *, by_subtracting: Vector, by_dividing: Vector
) -> None:
    """Subtracting the projection is dividing the area by ``a``."""
    show_equal(
        r"\text{by subtracting}", by_subtracting, by_dividing, r"\text{by dividing}"
    )


def multiplying_gives_a_multiple(
    *, by_multiplying: Vector, a: Vector, by_subtracting: Vector
) -> None:
    """Multiplying the area by ``a`` gives a multiple of it."""
    show_equal(
        r"\text{by multiplying}",
        by_multiplying,
        G.from_real(a.magnitude_squared()) * by_subtracting,
        r"|\vec{\mathbf{a}}|^2 * (\text{by subtracting})",
    )


def gacalc_second_perpendicular_vector(*, frame: Frame, by_subtracting: Vector) -> None:
    """gacalc's second perpendicular vector is the rejection."""
    show_equal(
        r"\text{gacalc's second perpendicular vector}",
        frame.orthogonal_vectors()[1],
        by_subtracting,
        r"\text{the rejection}",
    )


def area_is_base_times_height(*, a: Vector, b: Vector, by_subtracting: Vector) -> None:
    """The area is the base times the height."""
    show_equal(
        r"|\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|^2",
        (a ^ b).magnitude_squared(),
        a.magnitude_squared() * by_subtracting.magnitude_squared(),
        r"|\vec{\mathbf{a}}|^2 *"
        r" |\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})|^2",
    )


def two_projections_add_back(*, a: Vector, x: Vector, by_subtracting: Vector) -> None:
    """The projections onto two perpendicular vectors add back."""
    show_equal(
        r"\operatorname{proj}_{\vec{\mathbf{w}}_1}(\vec{\mathbf{x}}) +"
        r" \operatorname{proj}_{\vec{\mathbf{w}}_2}(\vec{\mathbf{x}})",
        Vector.project(onto=a)(x) + Vector.project(onto=by_subtracting)(x),
        x,
        r"\vec{\mathbf{x}}",
    )


def turning_the_triangle_back(
    *, a: Vector, a_turned: Vector, b_turned: Vector, x: Vector, b: Vector
) -> None:
    """``Q`` after ``R`` is the frame's map."""
    show_equal(
        r"Q(R(\vec{\mathbf{x}}))",
        rotation_from_e_1(a)(frame_map(a_turned, b_turned)(x)),
        frame_map(a, b)(x),
        r"f(\vec{\mathbf{x}})",
    )


def area_from_the_triangle(
    *, a_turned: Vector, b_turned: Vector, a: Vector, b: Vector
) -> None:
    """The area is the product of the triangle's two diagonal entries."""
    show_equal(
        r"a'_1 * b'_2",
        coordinate_1(a_turned) * coordinate_2(b_turned),
        (a ^ b).coefficient(e_12),
        r"\text{the coefficient of } \vec{\mathbf{a}} \wedge"
        r" \vec{\mathbf{b}}",
    )


def gacalc_first_unit_vector(*, frame: Frame, u_1: Vector) -> None:
    """gacalc's first unit vector is the one built here."""
    show_equal(
        r"\text{gacalc's first unit vector}",
        frame.orthonormal_vectors()[0],
        u_1,
        r"\hat{\mathbf{u}}_1",
    )


def map_scales_every_area(*, a: Vector, b: Vector, x: Vector, p: Vector) -> None:
    """The frame's map multiplies every area by one number."""
    show_equal(
        r"f(\vec{\mathbf{x}}) \wedge f(\vec{\mathbf{p}})",
        frame_map(a, b)(x) ^ frame_map(a, b)(p),
        G.from_real((a ^ b).coefficient(e_12)) * (x ^ p),
        r"(a_1 * b_2 - a_2 * b_1) * (\vec{\mathbf{x}} \wedge"
        r" \vec{\mathbf{p}})",
    )


def even_stretch_scales_area(*, k: sympy.Symbol, a: Vector, b: Vector) -> None:
    """Scaling by ``k`` multiplies areas by ``k`` squared."""
    show_equal(
        r"(k * \vec{\mathbf{a}}) \wedge (k * \vec{\mathbf{b}})",
        (G.from_real(k) * a) ^ (G.from_real(k) * b),
        G.from_real(k**2) * (a ^ b),
        r"k^2 * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})",
    )


def stretch_scales_area(
    *,
    stretch: InvertibleFunction[Vector],
    a: Vector,
    b: Vector,
    m_1: sympy.Symbol,
    m_2: sympy.Symbol,
) -> None:
    """A stretch multiplies areas by both of its numbers."""
    show_equal(
        r"S(\vec{\mathbf{a}}) \wedge S(\vec{\mathbf{b}})",
        stretch(a) ^ stretch(b),
        G.from_real(m_1 * m_2) * (a ^ b),
        r"m_1 * m_2 * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})",
    )


def shear_keeps_area(*, k: sympy.Symbol, a: Vector, b: Vector) -> None:
    """A shear keeps areas."""
    show_equal(
        r"H_k(\vec{\mathbf{a}}) \wedge H_k(\vec{\mathbf{b}})",
        shear(k)(a) ^ shear(k)(b),
        a ^ b,
        r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
    )


def rotation_keeps_area(*, theta: sympy.Symbol, a: Vector, b: Vector) -> None:
    """A rotation keeps areas."""
    show_equal(
        r"R_\theta(\vec{\mathbf{a}}) \wedge R_\theta(\vec{\mathbf{b}})",
        rotation_by(theta)(a) ^ rotation_by(theta)(b),
        a ^ b,
        r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
    )


def dual_is_a_quarter_turn_back(*, a: Vector) -> None:
    """The dual of a vector is a quarter turn the other way."""
    I_inverse: Bivector = e_12.inverse()
    a_dual: Vector = a * I_inverse
    show_equal(
        r"\vec{\mathbf{a}} * I^{-1}",
        a_dual,
        -1 * rotate_90_degrees()(a),
        r"-1 * R_{\pi/2}(\vec{\mathbf{a}})",
    )


def gacalc_dual(*, a: Vector) -> None:
    """gacalc's dual is the one built here."""
    I_inverse: Bivector = e_12.inverse()
    a_dual: Vector = a * I_inverse
    show_equal(r"\text{gacalc's dual}", a.dual(), a_dual, r"\vec{\mathbf{a}} * I^{-1}")


def dual_of_the_area(*, a: Vector, b: Vector) -> None:
    """The dual of the wedge is the signed area."""
    show_equal(
        r"(\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}) * I^{-1}",
        (a ^ b).dual(),
        a.signed_area(b),
        r"\text{the signed area}",
    )


def reciprocal_from_any_normal(
    *, k: sympy.Symbol, b: Vector, a: Vector, a_reciprocal: Vector
) -> None:
    """Any normal to ``b``, scaled, is the reciprocal of ``a``."""
    I_inverse: Bivector = e_12.inverse()
    normal_to_b: Vector = G.from_real(k) * (b * I_inverse)
    show_equal(
        r"\vec{\mathbf{n}} / (\vec{\mathbf{n}} \cdot \vec{\mathbf{a}})",
        G.from_real(1 / normal_to_b.dot(a).scalar_part()) * normal_to_b,
        a_reciprocal,
        r"\vec{\mathbf{a}}^1",
    )


def coordinate_along_a(
    *, built: Vector, a: Vector, k: sympy.Symbol, b: Vector, sigma: sympy.Symbol
) -> None:
    """The rule reads the coordinate along ``a``."""
    I_inverse: Bivector = e_12.inverse()
    show_equal(
        r"\text{the coordinate read}",
        read_coordinate(built, along=a, normal=G.from_real(k) * (b * I_inverse)),
        sigma,
        r"\sigma",
    )


def coordinate_along_b(
    *, built: Vector, b: Vector, k: sympy.Symbol, a: Vector, tau: sympy.Symbol
) -> None:
    """The rule reads the coordinate along ``b``."""
    I_inverse: Bivector = e_12.inverse()
    a_dual: Vector = a * I_inverse
    show_equal(
        r"\text{the coordinate read}",
        read_coordinate(built, along=b, normal=G.from_real(k) * a_dual),
        tau,
        r"\tau",
    )


def first_coordinate_as_a_ratio(*, x: Vector, b: Vector, a: Vector, s: Real) -> None:
    """The coordinate along ``a`` is a ratio of two areas."""
    show_equal(
        r"\frac{\vec{\mathbf{x}} \wedge"
        r" \vec{\mathbf{b}}}{\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}}",
        ratio(x ^ b, a ^ b),
        s,
        r"s",
    )


def second_coordinate_as_a_ratio(*, a: Vector, x: Vector, b: Vector, t: Real) -> None:
    """The coordinate along ``b`` is a ratio of two areas."""
    show_equal(
        r"\frac{\vec{\mathbf{a}} \wedge"
        r" \vec{\mathbf{x}}}{\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}}",
        ratio(a ^ x, a ^ b),
        t,
        r"t",
    )


def second_coordinate_from_the_triangle(*, t_from_triangle: Real, t: Real) -> None:
    """The turned triangle gives the same second coordinate."""
    show_equal(r"t \text{ from the triangle}", t_from_triangle, t, r"t")


def inverse_undoes_the_map(*, f: InvertibleFunction[Vector], x: Vector) -> None:
    """The inverse undoes the map."""
    show_equal(r"f^{-1}(f(\vec{\mathbf{x}}))", inverse(f)(f(x)), x, r"\vec{\mathbf{x}}")


def areas_match_peeling(
    *,
    f_areas: InvertibleFunction[Vector],
    x: Vector,
    f_peel: InvertibleFunction[Vector],
) -> None:
    """The ratios of areas and the peel give the same inverse."""
    show_equal(
        r"f^{-1}(\vec{\mathbf{x}}) \text{ by areas}",
        inverse(f_areas)(x),
        inverse(f_peel)(x),
        r"f^{-1}(\vec{\mathbf{x}}) \text{ by peeling}",
    )


def gacalc_frame_map(*, frame: Frame, x: Vector, a: Vector, b: Vector) -> None:
    """gacalc's map of a frame is the one built here."""
    show_equal(
        r"\text{gacalc's map}",
        frame.to_invertible_function()(x),
        frame_map(a, b)(x),
        r"f(\vec{\mathbf{x}})",
    )


def gacalc_inverse_by_peeling(
    *, frame: Frame, x: Vector, f: InvertibleFunction[Vector]
) -> None:
    """gacalc's inverse by peeling is the one built here."""
    show_equal(
        r"\text{gacalc's inverse by peeling}",
        inverse(frame.to_invertible_function(inverse_method=InverseMethod.PEEL))(x),
        inverse(f)(x),
        r"\text{the peel above}",
    )


def perpendicular_factors_change_sign(*, a: Vector, k: sympy.Symbol) -> None:
    """Two perpendicular vectors change sign when swapped."""
    a_perpendicular: Vector = G.from_real(k) * rotate_90_degrees()(a)
    show_equal(
        r"\vec{\mathbf{a}} * \vec{\mathbf{p}}",
        a * a_perpendicular,
        -1 * (a_perpendicular * a),
        r"-1 * (\vec{\mathbf{p}} * \vec{\mathbf{a}})",
    )


def product_in_the_other_order(*, b: Vector, a: Vector) -> None:
    """In the other order, the wedge changes sign."""
    show_equal(
        r"\vec{\mathbf{b}} * \vec{\mathbf{a}}",
        b * a,
        a.dot(b) - (a ^ b),
        r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} - \vec{\mathbf{a}}"
        r" \wedge \vec{\mathbf{b}}",
    )


def vector_dotted_with_an_area(*, x: Vector, A: Bivector) -> None:
    """A vector dotted with an area is scaled and turned."""
    show_equal(
        r"\vec{\mathbf{x}} \cdot A",
        x.dot(A),
        G.from_real(A.coefficient(e_12)) * rotate_90_degrees()(x),
        r"(a_1 * b_2 - a_2 * b_1) * R_{\pi/2}(\vec{\mathbf{x}})",
    )


def area_dotted_with_a_vector(*, A: Bivector, x: Vector) -> None:
    """In the other order, the dot with an area changes sign."""
    show_equal(
        r"A \cdot \vec{\mathbf{x}}",
        A.dot(x),
        -1 * x.dot(A),
        r"-1 * (\vec{\mathbf{x}} \cdot A)",
    )
