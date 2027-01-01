# Copyright (c) 2025-2026 William Emerison Six
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; version 2.1.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301  USA
"""Print the audit's table: every coordinate definition, its ties and its verdict.

The rows come from ``tools/check_lean_gn_ties.py --tsv``.  The verdict of a row is
``same`` when a tie without a hypothesis exists, ``not in Hestenes`` when the
exemption list names it, and ``no tie`` otherwise, unless ``VERDICTS`` below says
something else for that definition; those entries are the judgments of the audit, each
made by reading the definition against the Python and the book's citation.

Run from the repository root:
``python tasks/adhoc/lean-audit-g1-g2-g3-against-gn/audit_table.py > table.md``
"""

from __future__ import annotations

import collections
import pathlib
import subprocess
import sys

REPO: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]

# (namespace, name) -> (verdict, note): the rows whose verdict is not what the ties alone say
VERDICTS: dict[tuple[str, str], tuple[str, str]] = {
    ("G2", "project"): (
        "narrower",
        "the same formula as `Gn.project`, `(A·B)*B⁻¹`, and both differ from Python's `project` (H&S 2.9a to 2.9c) "
        "on a scalar part and on a grade above the blade's",
    ),
    ("G3", "project"): ("narrower", "as `G2.project`"),
    ("G2", "reject"): ("as Hestenes, for vectors", "H&S p. 18 and Python's `reject` take a vector"),
    ("G3", "reject"): ("as Hestenes, for vectors", "H&S p. 18 and Python's `reject` take a vector"),
    ("G2", "reflect"): ("as Hestenes, for vectors", "Python's `reflect` takes a vector; built on `project` and `reject`"),
    ("G3", "reflect"): ("as Hestenes, for vectors", "Python's `reflect` takes a vector; built on `project` and `reject`"),
    ("G1", "inverse"): ("as Hestenes, for a blade or versor", "the reverse over the squared magnitude, H&S p. 18; Python raises on anything else"),
    ("G2", "inverse"): ("as Hestenes, for a blade or versor", "the reverse over the squared magnitude, H&S p. 18; Python raises on anything else"),
    ("G3", "inverse"): ("as Hestenes, for a blade or versor", "the reverse over the squared magnitude, H&S p. 18; Python raises on anything else"),
    ("G2", "halfwayVector"): ("as Python, for vectors", "each vector times the magnitude of the other, added; Python requires two vectors"),
    ("G3", "halfwayVector"): ("as Python, for vectors", "each vector times the magnitude of the other, added; Python requires two vectors"),
    ("G2", "halfwayVectorNormalized"): ("as Python, for vectors", "the halfway vector, normalized"),
    ("G3", "halfwayVectorNormalized"): ("as Python, for vectors", "the halfway vector, normalized"),
    ("G2", "versorFromVectors"): ("as Python, for vectors", "`b*a` plus the product of the two magnitudes; Python requires two vectors"),
    ("G3", "versorFromVectors"): ("as Python, for vectors", "`b*a` plus the product of the two magnitudes; Python requires two vectors"),
    ("G2", "rotorFromVectors"): ("as Python, for vectors", "the versor, normalized"),
    ("G3", "rotorFromVectors"): ("as Python, for vectors", "the versor, normalized"),
    ("G2", "area"): ("as Python, for vectors", "the magnitude of `a∧b`; Python's `content` requires vectors"),
    ("G3", "area"): ("as Python, for vectors", "the magnitude of `a∧b`; Python's `content` requires vectors"),
    ("G3", "volume"): ("as Python, for vectors", "the magnitude of `a∧b∧c`; Python's `content` requires vectors"),
    ("G2", "signedArea"): (
        "as Python, for vectors",
        "the `e₁₂` coefficient of `a∧b`; Python writes the scalar part of the dual, which is the same number",
    ),
    ("G3", "signedVolume"): (
        "as Python, for vectors",
        "the `e₁₂₃` coefficient of `a∧b∧c`; Python writes the scalar part of the dual, which is the same number",
    ),
    ("G3", "cross"): ("as Python, for vectors", "the dual of `a∧b`; Python requires two vectors"),
    ("G2", "recip1"): ("as Hestenes, for a frame", "H&S eq. 3.7"),
    ("G2", "recip2"): ("as Hestenes, for a frame", "H&S eq. 3.7"),
    ("G3", "recip1"): ("as Hestenes, for a frame", "H&S eq. 3.7"),
    ("G3", "recip2"): ("as Hestenes, for a frame", "H&S eq. 3.7"),
    ("G3", "recip3"): ("as Hestenes, for a frame", "H&S eq. 3.7"),
    ("G2", "expBivector"): ("same", "takes the angle `θ`; the tie is stated for `θ*e₁₂`"),
    ("G3", "expBivectorGeneral"): (
        "same",
        "takes three coefficients; the tie is stated for a bivector, which is what three coefficients are",
    ),
    ("G3", "expBivector12"): ("no tie", "the `e₁₂` case of `expBivectorGeneral`; `Gn.expBlade` of `θ*e₁₂`"),
    ("G3", "inner_vb"): (
        "narrower",
        "the vector part of `a*b`: Hestenes' `inner` only for a vector and a bivector, and typed for every "
        "multivector; `inner` now says the same for that pair",
    ),
    ("G3", "project_plane"): (
        "no tie",
        "the projection onto the plane of two vectors, built from the normal; `project` onto `a∧b` is the "
        "same vector (`project_plane_eq_project`)",
    ),
    ("G2", "projRotation"): (
        "no tie",
        "Python's `transforms.projection_rotation`; written with `v − reject`, where `G3.projRotation` writes `project`",
    ),
    ("G3", "projRotation"): ("no tie", "Python's `transforms.projection_rotation`"),
    ("G3", "planeRotor"): ("no tie", "`cos(θ/2) − sin(θ/2)*i`: `Gn.expBlade` of `−(θ/2)*i`"),
    ("G3", "unitPlane"): ("no tie", "`a∧b` over its magnitude, Python's `i(a, b)`: `Gn.normalize (outer a b)` written out"),
    ("G2", "evenVersor"): ("no tie", "a constructor: the even multivector with given coefficients"),
    ("G3", "evenVersor"): ("no tie", "a constructor: the even multivector with given coefficients"),
    ("G2", "IsEvenVersor"): (
        "no tie",
        "the odd coefficients are 0: `Gn.evenPart R = R`. In 𝒢₂ and 𝒢₃ every even multivector is a versor; "
        "from 𝒢₄ up it is not, so `Gn` needs its own statement",
    ),
    ("G3", "IsEvenVersor"): ("no tie", "as `G2.IsEvenVersor`"),
    ("G2", "IsRotor"): ("no tie", "an even versor of magnitude 1"),
    ("G3", "IsRotor"): ("no tie", "an even versor of magnitude 1"),
    ("G2", "peelLast"): ("no tie", "the peel inverse of a frame's map; `Gn` has no orthogonal frame to build it on"),
    ("G2", "peelFirst"): ("no tie", "as `peelLast`"),
    ("G2", "invPeel"): ("no tie", "as `peelLast`"),
    ("G3", "peelLast"): ("no tie", "as `G2.peelLast`"),
    ("G3", "peelMid"): ("no tie", "as `G2.peelLast`"),
    ("G3", "peelFirst"): ("no tie", "as `G2.peelLast`"),
    ("G3", "invPeel"): ("no tie", "as `G2.peelLast`"),
}


def main() -> None:
    """Print the table and the counts by verdict."""
    rows: list[list[str]] = [
        line.split("\t")
        for line in subprocess.run(
            [sys.executable, str(REPO / "tools" / "check_lean_gn_ties.py"), "--tsv"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.splitlines()
    ]
    counts: collections.Counter[str] = collections.Counter()
    print("| Definition | File | Ties | Verdict | Note |")
    print("| -- | -- | -- | -- | -- |")
    namespace: str
    name: str
    file: str
    ties: str
    guarded: str
    reason: str
    for namespace, name, file, ties, guarded, reason in rows:
        unguarded: list[str] = [tie for tie in ties.split() if tie not in guarded.split()]
        verdict: str
        note: str
        match (VERDICTS.get((namespace, name)), bool(unguarded), bool(ties), bool(reason)):
            case ((verdict, note), _, _, _):
                pass
            case (None, True, _, _):
                verdict, note = "same", ""
            case (None, False, True, _):
                verdict, note = "same", "a predicate or a constructor: its tie is an `iff` or carries the shape as a hypothesis"
            case (None, False, False, True):
                verdict, note = "not in Hestenes", reason
            case _:
                verdict, note = "no tie", ""
        counts[verdict] += 1
        shown: str = ", ".join(f"`{tie}`" for tie in ties.split()) or "none"
        print(f"| `{namespace}.{name}` | `{file}` | {shown} | {verdict} | {note} |")
    print()
    verdict_name: str
    count: int
    for verdict_name, count in counts.most_common():
        print(f"- {verdict_name}: {count}")
    print(f"- in all: {sum(counts.values())}")


if __name__ == "__main__":
    main()
