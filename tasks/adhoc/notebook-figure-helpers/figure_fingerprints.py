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

"""Fingerprint every ePiX figure each notebook draws, in drawing order.

Runs each ``notebooks/*.py`` given (default: all) with ``display`` stubbed out,
records the eepic source of every figure ``epix.figure()`` renders, and writes
``{notebook: [sha256 of eepic, ...]}`` as JSON. Two runs, before and after moving
figure code out of the notebooks, must write the same file.

Usage (in the image, from the repository root):
``python tasks/adhoc/notebook-figure-helpers/figure_fingerprints.py OUT.json [NB ...]``.
Set ``NOTEBOOK_DIR`` to read the notebooks from another directory, such as an
extracted copy of the unchanged ``notebooks/`` (``git archive HEAD notebooks``).
"""

import hashlib
import json
import os
import pathlib
import runpy
import sys
import traceback
import types
import typing

import epix
import IPython.display

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
NOTEBOOKS: pathlib.Path = pathlib.Path(
    os.environ.get("NOTEBOOK_DIR", str(ROOT / "notebooks"))
).resolve()


class _Recorder:
    """Collects every figure placeholder ``epix.figure`` hands out (each has an
    ``eepic`` attribute, ``None`` until its figure is rendered)."""

    pending: list[typing.Any] = []


def _no_display(*_objects: object, **_options: object) -> None:
    """Stands in for ``IPython.display.display``: a script run shows nothing."""


def main() -> None:
    out: pathlib.Path = pathlib.Path(sys.argv[1]).resolve()
    names: list[str] = sys.argv[2:] or sorted(p.name for p in NOTEBOOKS.glob("*.py"))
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
    for name in names:
        _Recorder.pending = []
        try:
            runpy.run_path(str(NOTEBOOKS / name), run_name="__main__")
            result[name] = [
                hashlib.sha256((pending.eepic or "").encode()).hexdigest()[:16]
                for pending in _Recorder.pending
            ]
        except Exception:  # noqa: BLE001 -- record and go on to the next notebook
            result[name] = "ERROR: " + traceback.format_exc().splitlines()[-1]
        outcome: list[str] | str = result[name]
        count: str = outcome if isinstance(outcome, str) else str(len(outcome))
        sys.stdout.write(f"{name} {count}\n")
        sys.stdout.flush()
    out.write_text(json.dumps(result, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
