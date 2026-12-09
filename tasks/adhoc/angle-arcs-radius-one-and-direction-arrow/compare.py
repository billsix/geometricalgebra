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

"""List the figures whose fingerprint differs between two ``figure_fingerprints.py``
runs, one ``name index`` per line, then a count.

Usage: ``python compare.py BEFORE.json AFTER.json``.
"""

import json
import pathlib
import sys


def main() -> None:
    before: dict[str, list[str] | str] = json.loads(pathlib.Path(sys.argv[1]).read_text())
    after: dict[str, list[str] | str] = json.loads(pathlib.Path(sys.argv[2]).read_text())
    changed: list[str] = []
    name: str
    for name in sorted(set(before) | set(after)):
        old: list[str] | str = before.get(name, "missing")
        new: list[str] | str = after.get(name, "missing")
        if isinstance(old, str) or isinstance(new, str) or len(old) != len(new):
            if old != new:
                changed.append(f"{name} WHOLE {old!s:.60} -> {new!s:.60}")
            continue
        index: int
        for index in range(len(old)):
            if old[index] != new[index]:
                changed.append(f"{name} {index}")
    sys.stdout.write("".join(f"{line}\n" for line in changed))
    sys.stdout.write(f"{len(changed)} changed\n")


if __name__ == "__main__":
    main()
