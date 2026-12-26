#!/usr/bin/env python3
"""Rename "standard position" to the natural basis: files, identifiers, set phrases.

What needs a sentence reworded is left for a hand edit and listed at the end.
Idempotent.  Skips the frozen reviews, the released changelog, this task and the
vendored Emacs tree.
"""

import pathlib
import re
import subprocess

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
SKIP: tuple[str, ...] = (
    "entrypoint/dotfiles/.emacs.d/",
    "tasks/review/",
    "tasks/adhoc/rename-standard-position-to-natural-basis/",
    "tasks/rename-standard-position-to-natural-basis.md",
    "CHANGELOG.md",
)
# a line break inside a phrase, with the next line's indent and comment marker
GAP: str = r"(?:[ \t]*\n[ \t]*(?:(?:#:?|--|>)[ \t]*)?|[ \t]+)"
RULES: list[tuple[str, str]] = [
    (r"standardposition", "naturalbasis"),
    (r"StandardPosition", "NaturalBasis"),
    (r"standard_position", "natural_basis"),
    # Lean names: alignSP, unalignSP, projectSP, rejectSP and what extends them
    (r"(align|project|reject)SP", r"\1NB"),
    # Python names: project_sp, test_reject_sp_matches_...
    (r"(project|reject)_sp(?![a-z0-9])", r"\1_nb"),
    # the figures' box constants and the suffix on its own
    (r"(?<![A-Za-z0-9])SP(?![A-Za-z0-9])", "NB"),
    (r"(?<![A-Za-z0-9])_sp(?![A-Za-z0-9_])", "_nb"),
    (r"aligns_xy_SP", "aligns_xy_NB"),
    # the figures sp1 .. sp5 and boot_sp2 .. boot_sp5
    (r"(?<![A-Za-z0-9])(boot_)?sp([1-5])(?![A-Za-z0-9])", r"\1nb\2"),
    # compounds and slugs: standard-position, reduce-to-standard-position
    (r"([Ss])tandard-position", "natural-basis"),
    # "reduction to standard position", "reduces to the standard position"
    (
        rf"\b([Rr]educ(?:tion|e|es|ed|ing))({GAP})to({GAP})(?:the{GAP})?"
        rf"standard({GAP})position",
        r"\1\2to\3the natural\4basis",
    ),
]


def tracked() -> list[str]:
    """The tracked files this rename may touch."""
    listed: str = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout
    return [name for name in listed.splitlines() if not name.startswith(SKIP)]


def renamed(text: str) -> str:
    """``text`` with every rule applied."""
    pattern: str
    replacement: str
    for pattern, replacement in RULES:
        text = re.sub(pattern, replacement, text)
    return text


def main() -> None:
    """Move the files, rewrite their text, and list what is left."""
    name: str
    for name in tracked():
        new_name: str = renamed(name)
        if new_name != name:
            subprocess.run(["git", "mv", name, new_name], cwd=ROOT, check=True)
    changed: int = 0
    left: list[str] = []
    for name in tracked():
        path: pathlib.Path = ROOT / name
        try:
            text: str = path.read_text()
        except UnicodeDecodeError:
            continue
        new_text: str = renamed(text)
        if new_text != text:
            path.write_text(new_text)
            changed += 1
        match: re.Match[str]
        for match in re.finditer(rf"(?i)standard{GAP}position", new_text):
            line: int = new_text.count("\n", 0, match.start()) + 1
            left.append(f"{name}:{line}")
    print(f"{changed} files rewritten, {len(left)} phrases left")
    print("\n".join(left))


if __name__ == "__main__":
    main()
