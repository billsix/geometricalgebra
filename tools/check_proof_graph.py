#!/usr/bin/env python3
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

"""Check the book's proof dependency graph, and draw its views.

``book/docs/proof-dependencies.dot`` has one node per named result. The last line of a
node's label is the page that proves it, and its ``lean`` attribute names the Lean
theorems that state it. A solid edge ``X -> Y`` says that ``Y``'s construction uses
``X``; a dashed one (``style=dashed``) says ``Y`` is only checked against ``X``. The
rules are in ``tasks/reference/teaching-order-and-dependencies.md``.

With no option the tool checks the graph and exits 1 on a problem:

- every node names a page, ``book/docs/<page>.rst``, that the book's toctrees reach;
- every solid edge runs forward in the teaching order (the toctrees of
  ``book/docs/index.rst``, each page followed by its own toctree's pages, and the
  results of one page in file order): no result is used before it is proved;
- every name in a ``lean`` attribute is a ``theorem``, ``lemma`` or ``def`` in
  ``proofs/GacalcProofs/``.

``--write-views DIR`` writes what the book draws from the graph (``entrypoint/docs.sh``
runs it before Sphinx): ``proof-dependencies-pages.dot``, one box per page titled as
the page is, with only the solid edges between pages left after a transitive reduction
(an edge that a longer path already implies is dropped), and
``proof-dependencies-table.inc``, a table of every result in teaching order with what
it is built from, what it is checked against, and its Lean theorems. Writing does not
run the check.

The tool reads the subset of the DOT language the graph file uses: ``//`` comments,
one node or edge statement per line, and attribute values that are quoted strings or
single words.

Usage: ``python tools/check_proof_graph.py [--write-views DIR]``.
"""

from __future__ import annotations

import argparse
import dataclasses
import functools
import pathlib
import re
import sys
import textwrap
from collections.abc import Mapping, Sequence, Set

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
DOCS: pathlib.Path = ROOT / "book" / "docs"
GRAPH: pathlib.Path = DOCS / "proof-dependencies.dot"
LEAN: pathlib.Path = ROOT / "proofs" / "GacalcProofs"

# One attribute in a [...] list: a key, "=", then a double-quoted string (backslash
# escapes allowed) or a bare word. Groups "key" and "value" (quotes kept).
ATTRIBUTE: re.Pattern[str] = re.compile(
    r'(?P<key>\w+)\s*=\s*(?P<value>"(?:[^"\\]|\\.)*"|[^,\]\s]+)',
)
# A node statement on its own line: a name, then its attribute list. The keywords
# graph, node and edge set defaults and are not nodes.
NODE: re.Pattern[str] = re.compile(
    r"^\s*(?!(?:graph|node|edge)\b)(?P<name>\w+)\s*\[(?P<attributes>.*)\]\s*;?\s*$",
)
# An edge statement on its own line: "tail -> head", then an optional attribute list.
EDGE: re.Pattern[str] = re.compile(
    r"^\s*(?P<tail>\w+)\s*->\s*(?P<head>\w+)\s*(?:\[(?P<attributes>.*)\])?\s*;?\s*$",
)
# The opening line of a cluster subgraph: "subgraph cluster_<name> {".
CLUSTER: re.Pattern[str] = re.compile(r"^\s*subgraph\s+(?P<name>cluster_\w+)\s*\{")
# A graph-level label inside a cluster: label="...";
CLUSTER_LABEL: re.Pattern[str] = re.compile(
    r'^\s*label\s*=\s*(?P<value>"(?:[^"\\]|\\.)*")\s*;',
)
# A toctree directive line, ".. toctree::", at any indent.
TOCTREE: re.Pattern[str] = re.compile(r"^(?P<indent>\s*)\.\.\s+toctree::")
# A page title: a line of text underlined by a line of "=" at least as long.
TITLE: re.Pattern[str] = re.compile(r"^(?P<title>\S.*)\n=+\s*$", re.MULTILINE)
# A Lean declaration: "theorem", "lemma" or a (possibly noncomputable) "def", then
# its name. Group "name".
LEAN_DECLARATION: re.Pattern[str] = re.compile(
    r"^\s*(?:noncomputable\s+)?(?:theorem|lemma|def)\s+(?P<name>[\w'.]+)",
    re.MULTILINE,
)
# A trailing parenthesised remark on a Lean name in a lean= attribute, such as
# "(G3)" or "(a definition)".
LEAN_REMARK: re.Pattern[str] = re.compile(r"\s*\(.*\)\s*$")


@dataclasses.dataclass(frozen=True)
class Node:
    """One named result.

    Attributes:
        name: the DOT node name.
        result: the label without its last line, the lines joined by spaces.
        page: the label's last line, the page that proves the result.
        lean: the Lean theorem names from the ``lean`` attribute, as written.
        cluster: the name of the cluster subgraph the node is in.
    """

    name: str
    result: str
    page: str
    lean: tuple[str, ...]
    cluster: str


@dataclasses.dataclass(frozen=True)
class Edge:
    """One arrow: ``head`` is built from ``tail`` (solid) or checked against it.

    Attributes:
        tail: the node the arrow starts from.
        head: the node the arrow points at.
        solid: ``False`` for a dashed (checked-against) arrow.
    """

    tail: str
    head: str
    solid: bool


@dataclasses.dataclass(frozen=True)
class Graph:
    """The parsed graph file.

    Attributes:
        nodes: every node, in file order, by name.
        edges: every edge, in file order.
        clusters: each cluster's label (DOT-quoted), by cluster name, in file order.
    """

    nodes: Mapping[str, Node]
    edges: tuple[Edge, ...]
    clusters: Mapping[str, str]


def unquote(value: str) -> str:
    r"""A DOT attribute value without its quotes, ``\"`` and ``\\`` undone.

    A ``\n`` stays as the two characters, the line break DOT draws.

    Example:
        >>> unquote('"a \\"b\\"\\nc"')
        'a "b"\\nc'
        >>> unquote("dashed")
        'dashed'
    """
    if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
        return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    else:
        return value


def attributes_of(text: str) -> dict[str, str]:
    """The ``key=value`` pairs of one attribute list, values unquoted.

    Example:
        >>> attributes_of('label="a, b\\\\nc", style=dashed')
        {'label': 'a, b\\\\nc', 'style': 'dashed'}
    """
    return {
        match.group("key"): unquote(match.group("value"))
        for match in ATTRIBUTE.finditer(text)
    }


def parse_graph(text: str) -> Graph:
    r"""Read the node and edge statements of a graph file.

    Raises:
        ValueError: a node has no label, or an edge names an undeclared node.

    Example:
        >>> graph: Graph = parse_graph(
        ...     'digraph g {\n'
        ...     '  subgraph cluster_one {\n'
        ...     '    label="One";\n'
        ...     '    a [label="Result A\\npage-a", lean="thm_a, thm_b (G3)"];\n'
        ...     '    b [label="Result\\nB\\npage-b"];\n'
        ...     '    a -> b [style=dashed];  // checked only\n'
        ...     '  }\n'
        ...     '}\n',
        ... )
        >>> graph.nodes["a"]
        Node(name='a', result='Result A', page='page-a', lean=('thm_a', 'thm_b (G3)'), cluster='cluster_one')
        >>> graph.nodes["b"].result
        'Result B'
        >>> graph.edges
        (Edge(tail='a', head='b', solid=False),)
        >>> graph.clusters
        {'cluster_one': '"One"'}
    """  # noqa: E501
    nodes: dict[str, Node] = {}
    edges: list[Edge] = []
    clusters: dict[str, str] = {}
    cluster: str = ""
    for raw_line in text.splitlines():
        line: str = raw_line.split("//", 1)[0]
        cluster_match: re.Match[str] | None = CLUSTER.match(line)
        label_match: re.Match[str] | None = CLUSTER_LABEL.match(line)
        edge_match: re.Match[str] | None = EDGE.match(line)
        node_match: re.Match[str] | None = NODE.match(line)
        if cluster_match is not None:
            cluster = cluster_match.group("name")
        elif label_match is not None and cluster:
            clusters[cluster] = label_match.group("value")
        elif edge_match is not None:
            edges.append(
                Edge(
                    tail=edge_match.group("tail"),
                    head=edge_match.group("head"),
                    solid=attributes_of(edge_match.group("attributes") or "").get(
                        "style",
                    )
                    != "dashed",
                ),
            )
        elif node_match is not None:
            attributes: dict[str, str] = attributes_of(node_match.group("attributes"))
            if "label" not in attributes:
                raise ValueError(f"node {node_match.group('name')} has no label")
            # The label's lines; the last is the page.
            result_lines: list[str]
            page: str
            *result_lines, page = attributes["label"].split("\\n")
            nodes[node_match.group("name")] = Node(
                name=node_match.group("name"),
                result=" ".join(result_lines),
                page=page,
                lean=tuple(
                    name.strip()
                    for name in attributes.get("lean", "").split(",")
                    if name.strip()
                ),
                cluster=cluster,
            )
        else:
            pass  # braces, blank lines, defaults and the digraph line carry no data
    missing: set[str] = {
        name for edge in edges for name in (edge.tail, edge.head) if name not in nodes
    }
    if missing:
        raise ValueError(f"edges name undeclared nodes: {', '.join(sorted(missing))}")
    return Graph(nodes=nodes, edges=tuple(edges), clusters=clusters)


def toctree_entries(text: str) -> list[str]:
    """The pages a ``.rst`` file's toctrees list, in order.

    Example:
        >>> toctree_entries(
        ...     "Title\\n=====\\n\\n.. toctree::\\n   :maxdepth: 1\\n\\n"
        ...     "   first\\n   notebooks/second\\n\\nText.\\n",
        ... )
        ['first', 'notebooks/second']
    """
    entries: list[str] = []
    inside: bool = False
    for line in text.splitlines():
        if TOCTREE.match(line) is not None:
            inside = True
        elif inside and not line.strip():
            pass  # a blank line inside the directive
        elif inside and line.startswith((" ", "\t")):
            entry: str = line.strip()
            if not entry.startswith(":"):
                entries.append(entry)
        else:
            inside = False
    return entries


def teaching_order(docs: pathlib.Path) -> list[str]:
    """Every page the toctrees reach from ``index``, each followed by its own pages.

    A notebook page (``notebooks/...``) is listed but not opened: its source is
    generated at build time.
    """

    def pages_from(page: str) -> list[str]:
        source: pathlib.Path = docs / f"{page}.rst"
        children: list[str] = (
            toctree_entries(source.read_text(encoding="utf-8"))
            if source.is_file()
            else []
        )
        return [
            reached for child in children for reached in [child, *pages_from(child)]
        ]

    return pages_from("index")


def lean_names(lean_dir: pathlib.Path) -> set[str]:
    """Every theorem, lemma and def name declared in the Lean sources."""
    return {
        match.group("name")
        for path in sorted(lean_dir.glob("*.lean"))
        for match in LEAN_DECLARATION.finditer(path.read_text(encoding="utf-8"))
    }


def problems_in(
    graph: Graph,
    order: Sequence[str],
    pages: Set[str],
    declared: Set[str],
) -> list[str]:
    """Each way the graph disagrees with the book and the proofs, one line each.

    Args:
        graph: the parsed graph.
        order: the teaching order, from :func:`teaching_order`.
        pages: the page names that have a ``.rst`` source.
        declared: the Lean declaration names, from :func:`lean_names`.

    Returns:
        list[str]: the problems; empty when the graph is consistent.

    Example:
        >>> graph: Graph = parse_graph(
        ...     'a [label="A\\\\nlate", lean="real, gone (G3)"];\\n'
        ...     'b [label="B\\\\nearly"];\\n'
        ...     'c [label="C\\\\nnowhere"];\\n'
        ...     'd [label="D\\\\nearly"];\\n'
        ...     "a -> b;\\n"
        ...     "b -> a [style=dashed];\\n"
        ...     "d -> b;\\n",
        ... )
        >>> for problem in problems_in(
        ...     graph,
        ...     order=["early", "late"],
        ...     pages={"early", "late"},
        ...     declared={"real"},
        ... ):
        ...     print(problem)
        a: lean name gone is not declared in proofs/GacalcProofs
        c: page nowhere.rst does not exist
        c: page nowhere is in no toctree
        a -> b: B (early) is built from A (late), which comes after it
        d -> b: B (early) is built from D (early), which comes after it
    """
    position: dict[str, int] = {page: index for index, page in enumerate(order)}
    node_problems: list[str] = [
        problem
        for node in graph.nodes.values()
        for problem in [
            *(
                [f"{node.name}: page {node.page}.rst does not exist"]
                if node.page not in pages
                else []
            ),
            *(
                [f"{node.name}: page {node.page} is in no toctree"]
                if node.page not in position
                else []
            ),
            *(
                f"{node.name}: lean name {name} is not declared in proofs/GacalcProofs"
                for name in (LEAN_REMARK.sub("", lean) for lean in node.lean)
                if name not in declared
            ),
        ]
    ]
    # Where a result is taught: its page's place in the order, then its place in the
    # file among the results of the same page.
    file_order: dict[str, int] = {name: index for index, name in enumerate(graph.nodes)}

    def taught_at(name: str) -> tuple[int, int]:
        return (position[graph.nodes[name].page], file_order[name])

    edge_problems: list[str] = [
        f"{edge.tail} -> {edge.head}: {graph.nodes[edge.head].result} "
        f"({graph.nodes[edge.head].page}) is built from "
        f"{graph.nodes[edge.tail].result} ({graph.nodes[edge.tail].page}), "
        "which comes after it"
        for edge in graph.edges
        if edge.solid
        and graph.nodes[edge.tail].page in position
        and graph.nodes[edge.head].page in position
        and taught_at(edge.tail) > taught_at(edge.head)
    ]
    return node_problems + edge_problems


def transitive_reduction(
    edges: Set[tuple[str, str]],
) -> set[tuple[str, str]]:
    """The edges of a DAG that no longer path implies.

    Example:
        >>> sorted(transitive_reduction({("a", "b"), ("b", "c"), ("a", "c")}))
        [('a', 'b'), ('b', 'c')]
        >>> sorted(transitive_reduction({("a", "b"), ("a", "c")}))
        [('a', 'b'), ('a', 'c')]
    """
    successors: dict[str, set[str]] = {}
    for tail, head in edges:
        successors.setdefault(tail, set()).add(head)

    @functools.cache
    def descendants(node: str) -> frozenset[str]:
        return frozenset(
            reached
            for child in successors.get(node, set())
            for reached in {child} | descendants(child)
        )

    return {
        (tail, head)
        for tail, head in edges
        if not any(
            head in descendants(other) for other in successors[tail] if other != head
        )
    }


def page_title(docs: pathlib.Path, page: str) -> str:
    """The first ``=``-underlined title of a page, or the page name if it has none."""
    match: re.Match[str] | None = TITLE.search(
        (docs / f"{page}.rst").read_text(encoding="utf-8"),
    )
    return match.group("title").strip() if match is not None else page


def pages_view(graph: Graph, titles: Mapping[str, str]) -> str:
    r"""The one-box-per-page graph as DOT text.

    A page's box is in the cluster of its first node. An edge joins two pages when a
    solid edge joins a result of one to a result of the other; the transitive
    reduction then drops each edge a longer path implies.

    Example:
        >>> graph: Graph = parse_graph(
        ...     'subgraph cluster_one {\n'
        ...     '  label="One";\n'
        ...     '  a [label="A\\np"];\n'
        ...     '  b [label="B\\np"];\n'
        ...     '  c [label="C\\nq"];\n'
        ...     '  d [label="D\\nr"];\n'
        ...     '  a -> b;\n'
        ...     '  b -> c;\n'
        ...     '  a -> d;\n'
        ...     '  c -> d;\n'
        ...     '  a -> c [style=dashed];\n'
        ...     '}\n',
        ... )
        >>> print(pages_view(graph, {"p": "Page P", "q": "Page Q", "r": "Page R"}))
        // Generated by tools/check_proof_graph.py from book/docs/proof-dependencies.dot.
        digraph proof_dependencies_by_page {
            graph [rankdir=TB, fontname="Helvetica", fontsize=11, nodesep=0.25, ranksep=0.35];
            node [shape=box, style="rounded", fontname="Helvetica", fontsize=10];
            edge [color="#555555"];
        <BLANKLINE>
            subgraph cluster_one {
                label="One";
                page_p [label="Page P"];
                page_q [label="Page Q"];
                page_r [label="Page R"];
                page_p -> page_q;
                page_q -> page_r;
            }
        }
    """  # noqa: E501
    # Each page, with the cluster of its first node, in file order.
    cluster_of_page: dict[str, str] = {}
    for node in graph.nodes.values():
        cluster_of_page.setdefault(node.page, node.cluster)
    edges: set[tuple[str, str]] = transitive_reduction(
        {
            (graph.nodes[edge.tail].page, graph.nodes[edge.head].page)
            for edge in graph.edges
            if edge.solid and graph.nodes[edge.tail].page != graph.nodes[edge.head].page
        },
    )
    # The page's position in file order, to print each cluster's edges in that order.
    position: dict[str, int] = {
        page: index for index, page in enumerate(cluster_of_page)
    }

    def node_id(page: str) -> str:
        return "page_" + re.sub(r"\W", "_", page)

    def wrapped(title: str) -> str:
        return "\\n".join(textwrap.wrap(title.replace('"', '\\"'), width=26))

    def cluster_lines(cluster: str, label: str) -> list[str]:
        members: list[str] = [
            page for page, owner in cluster_of_page.items() if owner == cluster
        ]
        return [
            f"    subgraph {cluster} {{",
            f"        label={label};",
            *(
                f'        {node_id(page)} [label="{wrapped(titles[page])}"];'
                for page in members
            ),
            *(
                f"        {node_id(tail)} -> {node_id(head)};"
                for tail, head in sorted(
                    edges,
                    key=lambda edge: (position[edge[0]], position[edge[1]]),
                )
                if tail in members
            ),
            "    }",
        ]

    return "\n".join(
        [
            "// Generated by tools/check_proof_graph.py from"
            " book/docs/proof-dependencies.dot.",
            "digraph proof_dependencies_by_page {",
            '    graph [rankdir=TB, fontname="Helvetica", fontsize=11,'
            " nodesep=0.25, ranksep=0.35];",
            '    node [shape=box, style="rounded", fontname="Helvetica", fontsize=10];',
            '    edge [color="#555555"];',
            "",
            *(
                line
                for cluster, label in graph.clusters.items()
                for line in cluster_lines(cluster, label)
            ),
            "}",
        ],
    )


def rst_escape(text: str) -> str:
    r"""Text with the characters reStructuredText reads as markup backslash-escaped.

    Example:
        >>> print(rst_escape("|a| * b_1 `x` \\ y"))
        \|a\| \* b\_1 \`x\` \\ y
    """
    return re.sub(r"([\\*_|`])", r"\\\1", text)


def table_view(graph: Graph, order: Sequence[str]) -> str:
    r"""The what-each-result-needs table as reStructuredText.

    One row per result, in teaching order (file order within a page): the result, its
    page, the results it is built from, the results it is checked against, and its
    Lean theorems.

    Example:
        >>> graph: Graph = parse_graph(
        ...     'a [label="A\\nlate", lean="thm_a"];\n'
        ...     'b [label="B\\nearly"];\n'
        ...     'c [label="C\\nearly"];\n'
        ...     "b -> a;\n"
        ...     "c -> a [style=dashed];\n",
        ... )
        >>> print(table_view(graph, ["early", "late"]))
        .. list-table::
           :header-rows: 1
           :widths: 28 18 28 26
           :class: longtable
        <BLANKLINE>
           * - Result
             - Page
             - Built from (checked against)
             - Lean
           * - B
             - :doc:`early`
             - (none)
             - (none)
           * - C
             - :doc:`early`
             - (none)
             - (none)
           * - A
             - :doc:`late`
             - B (checked against C)
             - ``thm_a``
    """
    position: dict[str, int] = {page: index for index, page in enumerate(order)}
    file_order: dict[str, int] = {name: index for index, name in enumerate(graph.nodes)}

    def lean_cell(lean: str) -> str:
        # The Lean name as code, then its remark, such as "(G3)", as text.
        name: str = LEAN_REMARK.sub("", lean)
        return " ".join([f"``{name}``", lean[len(name) :].strip()]).strip()

    def needs(node: Node) -> str:
        built_from: list[str] = [
            rst_escape(graph.nodes[edge.tail].result)
            for edge in graph.edges
            if edge.head == node.name and edge.solid
        ]
        checked_against: list[str] = [
            rst_escape(graph.nodes[edge.tail].result)
            for edge in graph.edges
            if edge.head == node.name and not edge.solid
        ]
        return " ".join(
            [
                "; ".join(built_from) or "(none)",
                *(
                    [f"(checked against {'; '.join(checked_against)})"]
                    if checked_against
                    else []
                ),
            ],
        )

    rows: list[str] = [
        line
        for node in sorted(
            graph.nodes.values(),
            key=lambda node: (
                position.get(node.page, len(order)),
                file_order[node.name],
            ),
        )
        for line in [
            f"   * - {rst_escape(node.result)}",
            f"     - :doc:`{node.page}`",
            f"     - {needs(node)}",
            "     - " + (", ".join(lean_cell(lean) for lean in node.lean) or "(none)"),
        ]
    ]
    return "\n".join(
        [
            ".. list-table::",
            "   :header-rows: 1",
            "   :widths: 28 18 28 26",
            "   :class: longtable",
            "",
            "   * - Result",
            "     - Page",
            "     - Built from (checked against)",
            "     - Lean",
            *rows,
        ],
    )


def main() -> int:
    """Check the graph, or write its views; return the exit status."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0] if __doc__ else None,
    )
    parser.add_argument(
        "--write-views",
        type=pathlib.Path,
        metavar="DIR",
        help="write the by-page graph and the table into DIR instead of checking",
    )
    arguments: argparse.Namespace = parser.parse_args()
    graph: Graph = parse_graph(GRAPH.read_text(encoding="utf-8"))
    order: list[str] = teaching_order(DOCS)
    if arguments.write_views is not None:
        arguments.write_views.mkdir(parents=True, exist_ok=True)
        (arguments.write_views / "proof-dependencies-pages.dot").write_text(
            pages_view(
                graph,
                {
                    node.page: page_title(DOCS, node.page)
                    for node in graph.nodes.values()
                },
            )
            + "\n",
            encoding="utf-8",
        )
        (arguments.write_views / "proof-dependencies-table.inc").write_text(
            table_view(graph, order) + "\n",
            encoding="utf-8",
        )
        return 0
    else:
        problems: list[str] = problems_in(
            graph,
            order=order,
            pages={path.stem for path in DOCS.glob("*.rst")},
            declared=lean_names(LEAN),
        )
        for problem in problems:
            print(problem)
        print(
            f"{len(graph.nodes)} results, "
            f"{sum(1 for edge in graph.edges if edge.solid)} solid and "
            f"{sum(1 for edge in graph.edges if not edge.solid)} dashed edges: "
            + (f"{len(problems)} problems" if problems else "consistent"),
        )
        return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
