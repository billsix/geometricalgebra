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

"""The one-step report finds each kind of fault, and none in the tree's chains."""

import pathlib
import sys

import pytest

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
_TOOLS: pathlib.Path = ROOT / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

import check_one_step_proofs as tool  # noqa: E402 -- after the sys.path line above

CLEAN: str = """\
-- chain
/-- A clean chain. -/
theorem clean (a b : G2) : f a = { s := b.s } := by
  have ha0 : a.s = 0 := foo a (by decide)
  have ha2 : a.c12 = 0 := foo a (by decide)
  calc f a
    -- the definition
    _ = g a := rfl
    -- the two facts above
    _ = h a := by
        rw [ha0, ha2]
    -- one theorem
    _ = k a := foo a b
    -- adding 0 changes nothing
    _ = m a := by
        simp only [_root_.add_zero, _root_.zero_add]
    -- collect (ring: commutative, associative and distributive)
    _ = _ := G2.ext (by ring) rfl (by ring) (by ring)

theorem unmarked : a = b := by
  ext <;> ring
"""


def test_a_clean_chain_has_no_row() -> None:
    assert tool.chain_faults(CLEAN) == []


@pytest.mark.parametrize(
    ("old", "new", "row"),
    [
        ("    -- one theorem\n", "", "clean, step 3: no comment above the step"),
        (
            "rw [ha0, ha2]",
            "rw [ha0, mul_add]",
            "clean, step 2: facts of more than one group: ha0, mul_add",
        ),
        (
            "simp only [_root_.add_zero, _root_.zero_add]",
            "simp only [_root_.add_zero, new_fact]",
            "clean, step 4: facts of more than one group: add_zero, new_fact",
        ),
        ("foo a b", "by module", "clean, step 3: module before the last step"),
        (
            "foo a b",
            "by module",
            "clean, step 3: module without the words: vector-space laws",
        ),
        (
            "commutative, associative and distributive",
            "commutative",
            "clean, step 5: ring without the words: associative, distributive",
        ),
        ("foo a b", "by simp [foo]", "clean: uses simp"),
        ("foo a b", "by ext <;> rfl", "clean: uses ext"),
        ("foo a b", "by ext <;> rfl", "clean: uses <;>"),
        ("foo a b", "by norm_num", "clean: uses norm_num"),
        ("foo a b", "by omega", "clean: uses omega"),
        (
            "foo a b",
            "by exact foo",
            "clean, step 3: not an allowed justification: by exact foo",
        ),
        (
            "  calc f a\n",
            "  unfold f\n  calc f a\n",
            "clean: the proof is not a single calc",
        ),
        (
            "/-- A clean chain. -/\ntheorem",
            "\ntheorem",
            "a '-- chain' line has no theorem directly below it",
        ),
    ],
)
def test_each_fault_has_its_row(old: str, new: str, row: str) -> None:
    assert CLEAN.count(old) == 1
    assert row in tool.chain_faults(CLEAN.replace(old, new))


def test_the_chains_in_the_tree_follow_the_rule() -> None:
    path: pathlib.Path
    for path in sorted((ROOT / "proofs" / "GacalcProofs").glob("*.lean")):
        assert tool.chain_faults(path.read_text()) == [], path.name
