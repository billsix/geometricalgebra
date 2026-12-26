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

"""Each project check fails on the fault it exists to catch.

A check that reports success without having examined anything is worse than no check,
so each test here plants one fault in a temporary tree and asserts a nonzero exit.
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys

import pytest

_TOOLS: pathlib.Path = pathlib.Path(__file__).resolve().parents[1] / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

import check_doc_regions  # noqa: E402 -- after the sys.path line above
import find_hand_built_symbolic  # noqa: E402 -- after the sys.path line above
import render_epix_figures  # noqa: E402 -- after the sys.path line above


def test_hand_built_check_reads_the_repository_from_any_directory(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> None:
    monkeypatch.chdir(tmp_path)
    assert (
        "tools/find_hand_built_symbolic.py" in find_hand_built_symbolic.source_files()
    )


def test_hand_built_check_fails_on_a_file_that_does_not_parse(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> None:
    (tmp_path / "notebooks").mkdir()
    (tmp_path / "notebooks" / "broken.py").write_text("def (:\n")
    monkeypatch.setattr(find_hand_built_symbolic, "REPOSITORY", tmp_path)
    monkeypatch.setattr(sys, "argv", ["find_hand_built_symbolic.py"])
    assert find_hand_built_symbolic.main() == 1


def test_hand_built_check_fails_when_it_finds_no_file(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> None:
    monkeypatch.setattr(find_hand_built_symbolic, "REPOSITORY", tmp_path)
    monkeypatch.setattr(sys, "argv", ["find_hand_built_symbolic.py"])
    assert find_hand_built_symbolic.main() == 1


def test_doc_region_check_reads_subpackages(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pathlib.Path,
) -> None:
    package: pathlib.Path = tmp_path / "src" / "gacalc"
    (package / "sub").mkdir(parents=True)
    marker: str = "# doc-region-begin twice\n# doc-region-end twice\n"
    (package / "sub" / "module.py").write_text(marker + marker)
    monkeypatch.setattr(check_doc_regions, "_SRC", package)
    assert check_doc_regions.main() == 1


def test_figure_renderer_rejects_an_unknown_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    if shutil.which("elaps") is None:
        pytest.skip("ePiX is not installed in this image")
    monkeypatch.setattr(sys, "argv", ["render_epix_figures.py", "no_such_figure"])
    assert render_epix_figures.main() == 2  # noqa: PLR2004 -- the usage-error status


def test_lean_options_gate_allows_only_the_two_limits(tmp_path: pathlib.Path) -> None:
    """The two greps of ``proofs/check.sh``'s options gate, run on planted lines."""
    proofs: pathlib.Path = tmp_path / "GacalcProofs"
    proofs.mkdir()
    (proofs / "Allowed.lean").write_text("set_option maxHeartbeats 8000000 in\n")
    (proofs / "Planted.lean").write_text("set_option linter.unusedVariables false\n")
    script: str = (
        pathlib.Path(__file__).resolve().parents[1] / "proofs" / "check.sh"
    ).read_text()
    start: int = script.index("if grep -rnE '^[[:space:]]*set_option")
    end: int = script.index("; then", start)
    pipeline: str = script[start + len("if ") : end].replace("\\\n", " ")
    found: subprocess.CompletedProcess[str] = subprocess.run(  # noqa: S603 -- the repo's own gate
        ["/bin/bash", "-c", pipeline],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert "Planted.lean" in found.stdout
    assert "Allowed.lean" not in found.stdout
