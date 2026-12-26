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
"""Run every notebook that calls ``show_equal`` and record what each call displays.

Each notebook runs in a process of its own, with ``show_equal`` wrapped to record
the LaTeX it displays and with the notebook figure modules' functions replaced by
no-ops (a figure takes seconds to compile and shows no equality). The records go
to ``output/equality-chains/chains.jsonl``, one JSON object per call::

    {"notebook": "rotate", "line": 120, "match_terms": false,
     "steps": ["name", "value", "value"], "latex": ["..."]}

Run from the repository root, in the container::

    D=tasks/adhoc/equality-chains-readable-layout
    make shell-exec CMD="python $D/collect_chains.py"
"""

import argparse
import importlib
import json
import pathlib
import pkgutil
import runpy
import subprocess
import sys
import types
from collections.abc import Callable
from typing import Any

REPO: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
NOTEBOOKS: pathlib.Path = REPO / "notebooks"
OUTPUT: pathlib.Path = REPO / "output" / "equality-chains"


def record_notebook(notebook: pathlib.Path, records: pathlib.Path) -> None:
    """Run one notebook and append a record per ``show_equal`` call.

    Args:
        notebook: the jupytext ``.py`` file to run.
        records: the JSON-lines file the records are appended to.
    """
    from IPython.display import Math

    from gacalc import nbdisplay
    from gacalc.epixscene import figures

    def no_figure(*_arguments: Any, **_keywords: Any) -> None:
        """Stand in for a figure function: draw nothing."""

    module_info: pkgutil.ModuleInfo
    for module_info in pkgutil.iter_modules(figures.__path__):
        module: types.ModuleType = importlib.import_module(
            f"{figures.__name__}.{module_info.name}",
        )
        name: str
        member: Any
        for name, member in vars(module).items():
            if (
                isinstance(member, types.FunctionType)
                and member.__module__ == module.__name__
                and not name.startswith("_")
            ):
                setattr(module, name, no_figure)

    original: Callable[..., None] = nbdisplay.show_equal

    def recording_show_equal(*steps: Any, match_terms: bool = False) -> None:
        """Call ``show_equal`` and record the LaTeX of each ``Math`` it displays."""
        shown: list[str] = []

        def capture(*values: Any) -> None:
            """Record a displayed ``Math``'s LaTeX, without its ``$$`` fences."""
            shown.extend(
                str(value.data).strip("$")
                for value in values
                if isinstance(value, Math)
            )

        real_display: Callable[..., Any] = nbdisplay.display
        nbdisplay.display = capture
        try:
            original(*steps, match_terms=match_terms)
        finally:
            nbdisplay.display = real_display
        record: dict[str, Any] = {
            "notebook": notebook.stem,
            # the line of the notebook the call is on
            "line": sys._getframe(1).f_lineno,
            "match_terms": match_terms,
            "steps": ["name" if isinstance(step, str) else "value" for step in steps],
            "latex": shown,
        }
        with records.open("a") as file:
            file.write(json.dumps(record) + "\n")

    nbdisplay.show_equal = recording_show_equal
    runpy.run_path(str(notebook), run_name="__main__")


def main() -> None:
    """Record one notebook (``--notebook``), or every one that calls ``show_equal``."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notebook", type=pathlib.Path)
    arguments: argparse.Namespace = parser.parse_args()
    records: pathlib.Path = OUTPUT / "chains.jsonl"
    if arguments.notebook is not None:
        record_notebook(arguments.notebook, records)
        return
    OUTPUT.mkdir(parents=True, exist_ok=True)
    records.unlink(missing_ok=True)
    failed: list[str] = []
    notebook: pathlib.Path
    for notebook in sorted(NOTEBOOKS.glob("*.py")):
        if "show_equal(" not in notebook.read_text():
            continue
        finished: subprocess.CompletedProcess[str] = subprocess.run(
            [sys.executable, __file__, "--notebook", str(notebook)],
            cwd=NOTEBOOKS,
            capture_output=True,
            text=True,
            check=False,
        )
        sys.stdout.write(f"{notebook.name}: exit {finished.returncode}\n")
        if finished.returncode != 0:
            failed.append(notebook.name)
            sys.stdout.write(finished.stderr[-2000:] + "\n")
    count: int = sum(1 for _ in records.open())
    sys.stdout.write(f"{count} calls recorded in {records.relative_to(REPO)}\n")
    if failed:
        sys.exit(f"failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
