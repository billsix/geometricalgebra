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
# License along with this library; if not, see
# <https://www.gnu.org/licenses/>.
"""Typeset recorded displays two ways, to be looked at: lualatex and MathJax.

Reads a JSON-lines file whose objects have ``title`` (a caption) and ``latex`` (a
list of displays), and writes next to it, under the same stem:

- ``<stem>.tex`` and, compiled with lualatex, ``<stem>.pdf``: the displays on
  letter paper with one-inch margins, as the book's PDF sets them;
- ``<stem>.html``: the same displays for MathJax 3, as Jupyter and the book's
  HTML set them (open it in a browser; MathJax comes from its CDN).

``collect_chains.py`` records carry ``notebook`` and ``line`` instead of a title;
those are read too.

Run from the repository root, in the container::

    D=tasks/adhoc/equality-chains-readable-layout
    make shell-exec CMD="python $D/render_chains.py output/equality-chains/chains.jsonl"
"""

import argparse
import html
import json
import pathlib
import subprocess
import sys
from typing import Any

TEX_HEAD: str = r"""\documentclass[10pt]{article}
\usepackage[letterpaper,margin=1in]{geometry}
\usepackage{amsmath,amssymb}
\setlength{\parindent}{0pt}
\begin{document}
"""

HTML_HEAD: str = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<script>
MathJax = {tex: {displayMath: [["\\\\[", "\\\\]"]]}};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml-full.js"></script>
<style>
body { font-family: sans-serif; width: 46em; margin: 1em; }
p { font-size: 80%; color: #555; margin: 1.2em 0 0 0; border-top: 1px solid #ccc; }
</style></head><body>
"""


def title_of(record: dict[str, Any]) -> str:
    """The caption of a record: its ``title``, or its notebook and line."""
    return str(
        record.get("title", f"{record.get('notebook')}:{record.get('line')}"),
    )


def main() -> None:
    """Write the ``.tex`` and ``.html`` of the records, and compile the ``.tex``."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=pathlib.Path)
    arguments: argparse.Namespace = parser.parse_args()
    source: pathlib.Path = arguments.records.resolve()
    records: list[dict[str, Any]] = [
        json.loads(line) for line in source.read_text().splitlines() if line
    ]
    tex: list[str] = [TEX_HEAD]
    page: list[str] = [HTML_HEAD]
    number: int
    record: dict[str, Any]
    for number, record in enumerate(records, start=1):
        title: str = f"{number}. {title_of(record)}"
        tex.append(
            r"\par\medskip\hrule\smallskip{\footnotesize\ttfamily "
            + title.replace("_", r"\_")
            + "}\n",
        )
        page.append(f"<p>{html.escape(title)}</p>\n")
        display: str
        # an empty display is an error in TeX: say that nothing was shown
        for display in [
            text or r"\text{(nothing is displayed)}" for text in record["latex"]
        ]:
            tex.append("\\[\n" + display + "\n\\]\n")
            page.append("<div>\\[" + html.escape(display) + "\\]</div>\n")
    tex.append("\\end{document}\n")
    page.append("</body></html>\n")
    source.with_suffix(".tex").write_text("".join(tex))
    source.with_suffix(".html").write_text("".join(page))
    finished: subprocess.CompletedProcess[str] = subprocess.run(
        [
            "lualatex",
            "-interaction=nonstopmode",
            "-halt-on-error",
            source.with_suffix(".tex").name,
        ],
        cwd=source.parent,
        capture_output=True,
        text=True,
        check=False,
    )
    if finished.returncode != 0:
        sys.exit(finished.stdout[-3000:])
    overfull: int = finished.stdout.count("Overfull \\hbox")
    sys.stdout.write(
        f"{len(records)} records, {overfull} overfull boxes: "
        f"{source.with_suffix('.pdf')}\n",
    )


if __name__ == "__main__":
    main()
