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

"""Fingerprint every ePiX figure: each notebook's, in drawing order, and each book
figure file's.

Runs every ``notebooks/*.py`` in one process with ``display`` stubbed out, then every
``book/figures/epix/*.py`` (not the ``_``-prefixed scene modules) in a fresh process
each, and writes ``{name: [sha256 of eepic, ...]}`` as JSON. Two runs, before and after
the arc change, are compared by ``compare.py``.

With a baseline JSON as the second argument, every figure whose hash is not the
baseline's at the same position is also written as a PNG under ``PNG_DIR`` (default
``output/arcs``), for looking at.

Usage (in the image, from the repository root):
``python tasks/adhoc/angle-arcs-radius-one-and-direction-arrow/figure_fingerprints.py
OUT.json [BASELINE.json]``.
"""

import hashlib
import json
import os
import pathlib
import runpy
import subprocess
import sys
import traceback
import types
import typing

import epix
import IPython.display

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
NOTEBOOKS: pathlib.Path = ROOT / "notebooks"
BOOK_FIGURES: pathlib.Path = ROOT / "book" / "figures" / "epix"
PNG_DIR: pathlib.Path = ROOT / os.environ.get("PNG_DIR", "output/arcs")

# Runs one book figure file in a fresh interpreter; prints its eepic hash, and writes
# its PNG to the path given when that path is not empty.
_CHILD: str = r"""
import hashlib, runpy, sys
fig = runpy.run_path(sys.argv[1])["fig"]
print(hashlib.sha256(fig.eepic.encode()).hexdigest()[:16])
if sys.argv[2]:
    with open(sys.argv[2], "wb") as f:
        f.write(fig.png)
"""


class _Recorder:
    """Collects every figure placeholder ``epix.figure`` hands out (each has an
    ``eepic`` attribute, ``None`` until its figure is rendered)."""

    pending: typing.ClassVar[list[typing.Any]] = []


def _no_display(*_objects: object, **_options: object) -> None:
    """Stands in for ``IPython.display.display``: a script run shows nothing."""


def _digest(text: str) -> str:
    """The short sha256 of one figure's eepic."""
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def main() -> None:
    out: pathlib.Path = pathlib.Path(sys.argv[1]).resolve()
    baseline: dict[str, list[str] | str] = (
        json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
    )

    def changed(name: str, index: int, digest: str) -> bool:
        """Whether figure ``index`` of ``name`` differs from the baseline's."""
        before: list[str] | str = baseline.get(name, [])
        return bool(baseline) and (
            isinstance(before, str) or index >= len(before) or before[index] != digest
        )

    PNG_DIR.mkdir(parents=True, exist_ok=True)
    # figure() is a contextmanager; the function it wraps names the defining module
    module: types.ModuleType = sys.modules[
        epix.figure.__wrapped__.__module__  # ty: ignore[missing-attribute]
    ]
    original: typing.Any = vars(module)["_Pending"]

    class Recording(original):
        def __init__(self) -> None:
            _Recorder.pending.append(self)

    vars(module)["_Pending"] = Recording
    IPython.display.display = _no_display  # ty: ignore[invalid-assignment]
    result: dict[str, list[str] | str] = {}
    os.chdir(NOTEBOOKS)
    name: str
    for name in sorted(p.name for p in NOTEBOOKS.glob("*.py")):
        _Recorder.pending = []
        try:
            runpy.run_path(str(NOTEBOOKS / name), run_name="__main__")
            digests: list[str] = []
            index: int
            pending: typing.Any
            for index, pending in enumerate(_Recorder.pending):
                digest: str = _digest(text=pending.eepic or "")
                digests.append(digest)
                if changed(name=name, index=index, digest=digest):
                    (PNG_DIR / f"nb-{name[:-3]}-{index}.png").write_bytes(pending.png)
            result[name] = digests
        except Exception:  # noqa: BLE001 -- record and go on to the next notebook
            result[name] = "ERROR: " + traceback.format_exc().splitlines()[-1]
        sys.stdout.write(f"{name}\n")
        sys.stdout.flush()
    source: pathlib.Path
    for source in sorted(BOOK_FIGURES.glob("[!_]*.py")):
        key: str = "book/" + source.name
        png: pathlib.Path = PNG_DIR / f"book-{source.stem}.png"
        first: str = subprocess.run(
            [sys.executable, "-c", _CHILD, str(source), ""],
            check=True,
            cwd=BOOK_FIGURES,
            capture_output=True,
            text=True,
        ).stdout.strip()
        if changed(name=key, index=0, digest=first):
            subprocess.run(
                [sys.executable, "-c", _CHILD, str(source), str(png)],
                check=True,
                cwd=BOOK_FIGURES,
                capture_output=True,
                text=True,
            )
        result[key] = [first]
        sys.stdout.write(f"{key}\n")
        sys.stdout.flush()
    out.write_text(json.dumps(result, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
