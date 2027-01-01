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
"""List each coordinate definition of the Lean proofs with its ties to ``Gn``.

``Gn`` states the formulas of Hestenes and Sobczyk; ``G1``, ``G2`` and ``G3`` are their
coordinate forms.  A coordinate definition is tied to ``Gn`` when a theorem of the
``Gn`` files says that it is the ``Gn`` definition carried across by ``toG1``, ``toG2``
or ``toG3``.  A definition with no tie can hold a formula that is right only for
vectors, and nothing would say so (that is how ``cos_between`` went unnoticed).

This reads ``proofs/GacalcProofs/*.lean`` and prints, for every ``def`` of the ``G1``,
``G2`` and ``G3`` namespaces, the theorems of the ``Gn`` namespace whose statement names
it, and whether such a theorem carries a hypothesis.  A definition with no tie is
reported unless ``tools/lean_gn_tie_exemptions.toml`` lists it with a reason.

It is a report: it prints and exits 0.

Usage: ``python tools/check_lean_gn_ties.py [--all] [--tsv]``

``--all`` prints every definition, tied or not; ``--tsv`` prints tab-separated rows
(namespace, name, file, ties, hypotheses, exemption) in place of the text.
"""

from __future__ import annotations

import dataclasses
import pathlib
import re
import sys
import tomllib

REPO: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
PROOFS: pathlib.Path = REPO / "proofs" / "GacalcProofs"
EXEMPTIONS: pathlib.Path = REPO / "tools" / "lean_gn_tie_exemptions.toml"
COORDINATE_NAMESPACES: tuple[str, ...] = ("G1", "G2", "G3")

# a comment: a block `/- ... -/` (doc comments included) or `--` to the end of the line
COMMENT: re.Pattern[str] = re.compile(r"/-.*?-/|--[^\n]*", flags=re.S)
# `namespace GacalcProofs.G2` or `end G2`, alone on a line; group 1 says which,
# group 2 the name
NAMESPACE: re.Pattern[str] = re.compile(r"^(namespace|end)\s+([A-Za-z0-9_.]+)\s*$")
# a definition at the start of a line: `noncomputable def project (a b : G3) ...`;
# group 1 is its name
DEFINITION: re.Pattern[str] = re.compile(
    r"^(?:noncomputable\s+)?def\s+([A-Za-z0-9_']+)"
)
# a theorem with its statement, up to the `:=` that starts its proof; group 1 is its
# name, group 2 the statement
THEOREM: re.Pattern[str] = re.compile(
    r"^theorem\s+([A-Za-z0-9_'.]+)(.*?):=", flags=re.S | re.M
)
# a hypothesis binder of a theorem statement: `(ha : IsVector a)`,
# `(h : magnitudeSquared a ≠ 0)`; the binder's type has a predicate (`Is...`), a
# relation, or a quantifier
HYPOTHESIS: re.Pattern[str] = re.compile(
    r"[({][^(){}:]*:\s*[^(){}]*(?:\bIs[A-Z]|≠|≤|<|=|∀|∃|Perp)[^(){}]*[)}]"
)


@dataclasses.dataclass(frozen=True)
class Definition:
    """A ``def`` of a coordinate namespace.

    Attributes:
        namespace: ``G1``, ``G2`` or ``G3``.
        name: The definition's name, without its namespace.
        file: The Lean file's name.
    """

    namespace: str
    name: str
    file: str


@dataclasses.dataclass(frozen=True)
class Tie:
    """A theorem of the ``Gn`` namespace whose statement names a coordinate definition.

    Attributes:
        theorem: The theorem's name.
        has_hypothesis: Whether its statement has a hypothesis binder.
    """

    theorem: str
    has_hypothesis: bool


def without_comments(text: str) -> str:
    """``text`` with every Lean comment replaced by spaces, line breaks kept.

    >>> without_comments("def a := 1 -- one\\n/-- doc\\n-/\\ndef b := 2")
    'def a := 1       \\n       \\n  \\ndef b := 2'
    """
    return COMMENT.sub(lambda match: re.sub(r"[^\n]", " ", match[0]), text)


def definitions_of(file: str, text: str) -> list[Definition]:
    """The definitions of the coordinate namespaces in one file's text.

    >>> source = "namespace G2\\nnoncomputable def project (a : G2) : G2 := a\\nend G2"
    >>> definitions_of("Projection2D.lean", source)
    [Definition(namespace='G2', name='project', file='Projection2D.lean')]
    >>> definitions_of("Gn.lean", "namespace Gn\\ndef e := 1\\nend Gn")
    []
    """
    found: list[Definition] = []
    stack: list[str] = []
    line: str
    for line in without_comments(text).splitlines():
        namespace: re.Match[str] | None = NAMESPACE.match(line)
        if namespace is not None:
            parts: list[str] = namespace[2].split(".")
            match namespace[1]:
                case "namespace":
                    stack.extend(parts)
                case "end":
                    # `end Name` closes a namespace only when it names the
                    # innermost ones
                    if stack[-len(parts) :] == parts:
                        del stack[-len(parts) :]
                case _:
                    raise ValueError(namespace[1])
            continue
        definition: re.Match[str] | None = DEFINITION.match(line)
        if definition is not None and stack and stack[-1] in COORDINATE_NAMESPACES:
            found.append(Definition(namespace=stack[-1], name=definition[1], file=file))
    return found


def ties_in(text: str, definition: Definition) -> list[Tie]:
    """The theorems in ``text`` (a ``Gn`` file) whose statement names ``definition``.

    >>> source = "theorem toG2_f (a : Gn 2) :\\n    toG2 (f a) = G2.f (toG2 a) := rfl"
    >>> ties_in(source, Definition(namespace="G2", name="f", file="F.lean"))
    [Tie(theorem='toG2_f', has_hypothesis=False)]
    >>> guarded = "theorem toG2_x {a : Gn 2} (h : IsVector a) : toG2 a = G2.x a := rfl"
    >>> ties_in(guarded, Definition(namespace="G2", name="x", file="X.lean"))
    [Tie(theorem='toG2_x', has_hypothesis=True)]
    """
    # the qualified name as a whole identifier: `G2.project`, not `G2.project_plane`
    named: re.Pattern[str] = re.compile(
        rf"\b{definition.namespace}\.{re.escape(definition.name)}(?![A-Za-z0-9_'])"
    )
    return [
        Tie(
            theorem=theorem[1], has_hypothesis=HYPOTHESIS.search(theorem[2]) is not None
        )
        for theorem in THEOREM.finditer(without_comments(text))
        if named.search(theorem[2])
    ]


def exemptions() -> dict[str, dict[str, str]]:
    """The definitions that need no tie, by namespace, each with its reason."""
    if not EXEMPTIONS.exists():
        return {}
    with EXEMPTIONS.open("rb") as handle:
        return tomllib.load(handle)


def main() -> None:
    """Print the report."""
    show_all: bool = "--all" in sys.argv[1:]
    tsv: bool = "--tsv" in sys.argv[1:]
    files: list[pathlib.Path] = sorted(PROOFS.glob("*.lean"))
    gn_texts: list[str] = [
        path.read_text() for path in files if path.name.startswith("Gn")
    ]
    exempt: dict[str, dict[str, str]] = exemptions()
    untied: int = 0
    total: int = 0
    path: pathlib.Path
    for path in files:
        if path.name.startswith("Gn"):
            continue
        definition: Definition
        for definition in definitions_of(path.name, path.read_text()):
            total += 1
            ties: list[Tie] = [
                tie for text in gn_texts for tie in ties_in(text, definition)
            ]
            reason: str = exempt.get(definition.namespace, {}).get(definition.name, "")
            if not ties and not reason:
                untied += 1
            if tsv:
                print(
                    definition.namespace,
                    definition.name,
                    definition.file,
                    " ".join(tie.theorem for tie in ties),
                    " ".join(tie.theorem for tie in ties if tie.has_hypothesis),
                    reason,
                    sep="\t",
                )
            elif show_all or (not ties and not reason):
                state: str = ", ".join(
                    tie.theorem + (" (with a hypothesis)" if tie.has_hypothesis else "")
                    for tie in ties
                ) or (f"exempt: {reason}" if reason else "NO TIE")
                name: str = f"{definition.namespace}.{definition.name}"
                print(f"{name} ({definition.file}): {state}")
    if not tsv:
        print(f"{total} definitions read, {untied} with no tie and no exemption")


if __name__ == "__main__":
    main()
