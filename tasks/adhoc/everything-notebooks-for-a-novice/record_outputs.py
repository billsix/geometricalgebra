# Copyright (c) 2025-2027 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
"""Write down everything a notebook displays, one line per output, in order.

Two records that are the same show that a change to the notebook's code changed nothing
a reader sees. A figure is recorded by the hash of its drawing commands (two PNG files
of one figure differ from run to run), and everything else as it is.

Usage, from the repository root: ``python record_outputs.py NOTEBOOK RECORD``.
"""

import hashlib
import json
import pathlib
import re
import sys

from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output


def lines_of(data: dict[str, object]) -> list[str]:
    """One output's representations, each as one line of text."""
    lines: list[str] = []
    for mime, content in sorted(data.items()):
        # a page shows an output's plain text only when it has nothing better
        if mime == "text/plain" and len(data) > 1:
            continue
        # a default repr, such as "<Math object>" or "<Figure at 0x7f...>"
        if mime == "text/plain" and re.search(r"( object| at 0x\w+)>$", str(content)):
            continue
        if mime.startswith("image/"):
            raw: bytes = content if isinstance(content, bytes) else str(content).encode()
            lines.append(f"{mime} {hashlib.sha256(raw).hexdigest()}")
        else:
            lines.append(f"{mime} {json.dumps(content)}")
    return lines


def main(notebook: str, record: str) -> int:
    """Run the notebook's code cells and write the record; 1 if a cell failed."""
    shell: InteractiveShell = InteractiveShell.instance()
    source: str = pathlib.Path(notebook).read_text()
    # a cell's first line, such as "# %%" or "# %% [markdown]", and then its body
    parts: list[str] = re.split(r"^# %%(.*)$", source, flags=re.MULTILINE)[1:]
    lines: list[str] = []
    failures: int = 0
    for head, body in zip(parts[::2], parts[1::2], strict=True):
        if "[markdown]" in head:
            continue
        with capture_output() as captured:
            result = shell.run_cell(body)
        if not result.success:
            failures += 1
            print("FAILED:", body.strip()[:200], result.error_in_exec)
        for output in captured.outputs:
            lines.extend(lines_of(output.data))
        if captured.stdout and result.result is None:
            lines.append(f"stdout {json.dumps(captured.stdout)}")
        # an ePiX figure's drawing commands, without comments (they may hold a date)
        drawing: str | None = getattr(result.result, "eepic", None)
        if drawing:
            commands: str = re.sub(r"(?m)^%.*$", "", drawing)
            lines.append(f"figure {hashlib.sha256(commands.encode()).hexdigest()}")
        elif result.result is not None:
            lines.extend(lines_of(shell.display_formatter.format(result.result)[0]))
    pathlib.Path(record).write_text("\n".join(lines) + "\n")
    print(notebook, "outputs", len(lines), "failures", failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
