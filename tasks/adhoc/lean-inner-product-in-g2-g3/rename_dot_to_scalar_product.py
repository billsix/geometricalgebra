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

"""Rename the Lean ``dot`` (``(mul a b).s``, Python's ``scalar_product``) to
``scalarProduct`` in ``proofs/GacalcProofs/``, with every theorem name that has
``dot`` as one of its underscore-separated parts, and correct the files outside
the proofs that cite a renamed theorem.

Run from anywhere::

    python tasks/adhoc/lean-inner-product-in-g2-g3/rename_dot_to_scalar_product.py

A second run changes nothing. It is written for the tree as it is before a new
``dot`` is defined: run after that, it would rename the new definition too.
"""

import collections
import pathlib
import re
import subprocess

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
PROOFS: pathlib.Path = ROOT / "proofs" / "GacalcProofs"

OLD: str = "dot"
NEW: str = "scalarProduct"

#: The namespaces a qualified Lean name can start with: ``G2.dot``.
NAMESPACES: frozenset[str] = frozenset({"G1", "G2", "G3", "Gn", "GacalcProofs"})

#: Tracked files outside ``proofs/GacalcProofs/`` that are never rewritten:
#: frozen records, the changelog's history, the open tasks (edited by hand,
#: since they describe this rename), and this script's own folder.
SKIPPED_PREFIXES: tuple[str, ...] = (
    "proofs/GacalcProofs/",
    "tasks/archive/",
    "tasks/review/",
    "tasks/adhoc/",
    "entrypoint/.emacs.d/",
    "CHANGELOG.md",
)

#: The documents whose every inline-code ``dot`` is the Lean definition: the
#: bare name is renamed there too, in inline code and fenced blocks only.
LEAN_DOCUMENTS: tuple[str, ...] = (
    "tasks/reference/lean-ga-proof-architecture.md",
    "tasks/reference/lean-one-step-proof-chains.md",
)

# An identifier with no namespace dot in it: "mul_eq_dot_add_wedge", "dot",
# "a'". A letter, digit, underscore or prime on either side is part of it.
IDENTIFIER: re.Pattern[str] = re.compile(r"[A-Za-z_][A-Za-z0-9_']*")

# A span of inline code in a comment, on one line: "`dot a b = 0`".
CODE_SPAN: re.Pattern[str] = re.compile(r"`[^`\n]*`")


def renamed(identifier: str) -> str:
    """``identifier`` with each underscore-separated part that is ``dot``
    replaced.

    >>> renamed("mul_eq_dot_add_wedge")
    'mul_eq_scalarProduct_add_wedge'
    >>> renamed("dot")
    'scalarProduct'
    >>> renamed("dotProduct")
    'dotProduct'
    """
    return "_".join(NEW if part == OLD else part for part in identifier.split("_"))


def split_lean(text: str) -> list[tuple[bool, str]]:
    """``text`` cut into ``(is a comment, piece)`` pairs, in order. Block
    comments nest; a line comment runs to the end of its line.

    >>> split_lean("def a := 1 -- one\\n/- x /- y -/ z -/ b")
    [(False, 'def a := 1 '), (True, '-- one'), (False, '\\n'), \
(True, '/- x /- y -/ z -/'), (False, ' b')]
    """
    pieces: list[tuple[bool, str]] = []
    start: int = 0
    at: int = 0
    while at < len(text):
        two: str = text[at : at + 2]
        end: int
        if two == "--":
            newline: int = text.find("\n", at)
            end = len(text) if newline == -1 else newline
        elif two == "/-":
            depth: int = 1
            end = at + 2
            while depth and end < len(text):
                inner: str = text[end : end + 2]
                if inner == "/-":
                    depth += 1
                    end += 2
                elif inner == "-/":
                    depth -= 1
                    end += 2
                else:
                    end += 1
        else:
            at += 1
            continue
        if at > start:
            pieces.append((False, text[start:at]))
        pieces.append((True, text[at:end]))
        start = end
        at = end
    if start < len(text):
        pieces.append((False, text[start:]))
    return pieces


def rename_in(
    piece: str,
    *,
    bare_too: bool,
    tally: collections.Counter[str],
) -> str:
    """``piece`` with its identifiers renamed. A name with an underscore is
    always renamed; the bare ``dot`` only when ``bare_too``, and never when it
    is part of a path (``contraction-and-dot-definitions.md``), a method call
    on a value (``a.dot(b)``) or a field of something that is not one of
    ``NAMESPACES``."""

    def replace(found: re.Match[str]) -> str:
        identifier: str = found.group(0)
        new: str = renamed(identifier)
        if new == identifier:
            return identifier
        if identifier == OLD:
            if not bare_too:
                return identifier
            before: str = piece[: found.start()]
            after: str = piece[found.end() :]
            # a hyphen or slash that joins it to a word: "and-dot-definitions",
            # never the minus sign of "= -dot a b"
            if re.search(r"[A-Za-z0-9][-/]$", before) or re.match(
                r"[-/][A-Za-z0-9]|\(",
                after,
            ):
                return identifier
            if before.endswith("."):
                # the name the field is read from: "G2" in "G2.dot"
                owner: re.Match[str] | None = re.search(r"([A-Za-z0-9_']+)\.$", before)
                if owner is None or owner.group(1) not in NAMESPACES:
                    return identifier
        tally[identifier] += 1
        return new

    return IDENTIFIER.sub(replace, piece)


def rename_lean(text: str, tally: collections.Counter[str]) -> str:
    """A Lean file's text renamed: everywhere in code, and in a comment the
    names with an underscore anywhere and the bare ``dot`` inside inline code
    only, so that "the dot product" in a sentence stays."""
    pieces: list[str] = []
    is_comment: bool
    piece: str
    for is_comment, piece in split_lean(text):
        if not is_comment:
            pieces.append(rename_in(piece, bare_too=True, tally=tally))
            continue

        def in_span(found: re.Match[str]) -> str:
            return rename_in(found.group(0), bare_too=True, tally=tally)

        # the spans first, then what is left of the names with an underscore
        pieces.append(
            rename_in(CODE_SPAN.sub(in_span, piece), bare_too=False, tally=tally),
        )
    return "".join(pieces)


def rename_markdown(text: str, tally: collections.Counter[str]) -> str:
    """A Markdown document about the proofs renamed: the bare ``dot`` in
    inline code (a span may wrap onto the next line) and in fenced blocks,
    never in a sentence."""

    def in_span(found: re.Match[str]) -> str:
        return rename_in(found.group(0), bare_too=True, tally=tally)

    # the text between fences is at the even indices, a fenced block at the odd
    pieces: list[str] = text.split("```")
    return "```".join(
        rename_in(piece, bare_too=True, tally=tally)
        if index % 2
        # a span of inline code, over one line or two: "`dot a b`"
        else re.sub(r"`[^`]*`", in_span, piece)
        for index, piece in enumerate(pieces)
    )


def declared_names(lean_text: str) -> set[str]:
    """The names of the theorems and definitions a Lean file declares."""
    # a declaration at the start of a line: "theorem dot_comm", "noncomputable
    # def dot"; group 1 is the name
    return set(
        re.findall(
            r"^(?:theorem|lemma|def|noncomputable def|abbrev) +([A-Za-z0-9_']+)",
            lean_text,
            flags=re.MULTILINE,
        ),
    )


def tracked_files() -> list[pathlib.Path]:
    """The tracked text files outside ``SKIPPED_PREFIXES`` and outside the
    open tasks."""
    listing: str = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return [
        ROOT / name
        for name in listing.splitlines()
        if not name.startswith(SKIPPED_PREFIXES)
        # an open task: "tasks/lean-chain-shared-links.md"
        and not re.fullmatch(r"tasks/[^/]+\.md", name)
        and name.endswith((".py", ".md", ".rst", ".dot", ".lean", ".toml", ".sh"))
    ]


def main() -> None:
    """Rename in the proofs, then in the files that cite the renamed
    theorems."""
    tally: collections.Counter[str] = collections.Counter()
    new_names: set[str] = set()
    path: pathlib.Path
    for path in sorted(PROOFS.glob("*.lean")):
        text: str = path.read_text()
        new_text: str = rename_lean(text, tally)
        if new_text != text:
            path.write_text(new_text)
        new_names |= {name for name in declared_names(new_text) if NEW in name}
    # old name -> new name, for every declared name the rename touched; the
    # bare `dot` is left out, since outside the proofs it is also Python's
    citations: dict[str, str] = {
        "_".join(OLD if part == NEW else part for part in name.split("_")): name
        for name in new_names
        if name != NEW
    }
    cited: collections.Counter[str] = collections.Counter()
    for path in tracked_files():
        text = path.read_text()

        def cite(found: re.Match[str]) -> str:
            identifier: str = found.group(0)
            if identifier not in citations:
                return identifier
            cited[identifier] += 1
            return citations[identifier]

        new_text = IDENTIFIER.sub(cite, text)
        # the qualified bare name is Lean's wherever it is written: "G2.dot"
        new_text, qualified = re.subn(
            r"\b(G1|G2|G3|Gn)\.dot\b",
            rf"\1.{NEW}",
            new_text,
        )
        cited["<qualified dot>"] += qualified
        if path.relative_to(ROOT).as_posix() in LEAN_DOCUMENTS:
            new_text = rename_markdown(new_text, cited)
        if new_text != text:
            path.write_text(new_text)
    print(f"proofs: {sum(tally.values())} occurrences of {len(tally)} names")
    name: str
    count: int
    for name, count in sorted(tally.items()):
        print(f"  {count:4d} {name} -> {renamed(name)}")
    print(f"declared names renamed: {len(new_names)}")
    for name in sorted(new_names):
        print(f"  {name}")
    print(f"citations outside the proofs: {sum(cited.values())}")
    for name, count in sorted(cited.items()):
        print(f"  {count:4d} {name}")


if __name__ == "__main__":
    main()
