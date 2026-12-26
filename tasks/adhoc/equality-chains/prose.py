"""Rewrite the notebooks' prose that announced a difference where a cell now shows
an equality. A second run changes nothing."""

import pathlib
import re
import textwrap

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]

CHAIN: str = "Each check is a chain of equalities from one side to the other."

# (pattern, replacement), applied to a paragraph joined into one line
RULES: list[tuple[str, str]] = [
    (r"Each check shows both sides, then their difference\.", CHAIN),
    (
        r"Each check shows the forms, then their difference\.",
        "Each check is a chain of equalities through the forms.",
    ),
    (
        r"Each check shows both formulas, then their difference\. The coordinates "
        r"are symbols, so a difference of \$0\$ holds",
        "Each check is a chain of equalities from one formula to the other. The "
        "coordinates are symbols, so each equality holds",
    ),
    (r"^Their difference\. ", "They are equal. "),
    (r"^Their difference:$", "They are equal:"),
    (r"^and their difference:$", "and they are equal:"),
    # "Its difference from X:" -> "It equals X:", group 1 is X
    (r"^Its difference from (.*):$", r"It equals \1:"),
    (r"^Its difference from \$m \* x \+ b\$ steps:$", "It equals $m * x + b$ steps:"),
    (r"^The difference from the first order:$", "It equals the first order's:"),
    # "... is $B$; the difference:" -> the clause is dropped
    (r"; the difference:$", ":"),
    (r"(?<=same shadow\.) The difference:$", ""),
    (r", so the difference is \$0\$:$", ":"),
    (r"Both sides, then their difference, which is \$0\$:$", "The two sides:"),
    (r"\(their difference is \$0\$\):$", "(the two are equal):"),
    (r"Their difference from the whole product:$", "It equals the whole product:"),
    (
        r"^The sandwich and the one-sided form were shown above\. Their difference:$",
        "The sandwich and the one-sided form were shown above, and they are equal:",
    ),
    (r"Reading right to left, their difference:$", "Reading right to left:"),
    (r"^reading left to right, their difference:$", "reading left to right:"),
    (
        r"Multiply three general elements both ways and subtract\. Every coefficient "
        r"is a symbol, so a zero difference proves",
        "Multiply three general elements both ways. Every coefficient is a symbol, "
        "so their equality proves",
    ),
]


def rewritten(paragraph: list[str]) -> list[str]:
    """The paragraph's comment lines, rewrapped if a rule changed them."""
    old: str = " ".join(line[2:] for line in paragraph)
    new: str = old
    pattern: str
    replacement: str
    for pattern, replacement in RULES:
        new = re.sub(pattern, replacement, new)
    if new == old:
        return paragraph
    return [
        f"# {line}"
        for line in textwrap.wrap(
            new, width=86, break_long_words=False, break_on_hyphens=False
        )
    ]


def main() -> None:
    """Rewrite the markdown paragraphs of every notebook."""
    path: pathlib.Path
    for path in sorted((ROOT / "notebooks").glob("*.py")):
        lines: list[str] = path.read_text().split("\n")
        out: list[str] = []
        paragraph: list[str] = []
        markdown: bool = False
        line: str
        for line in lines:
            if line.startswith("# %%"):
                markdown_next: bool = "[markdown]" in line
            else:
                markdown_next = markdown
            prose: bool = (
                markdown
                and line.startswith("# ")
                and not line.startswith(("# %%", "# #", "# |", "# - "))
            )
            if prose:
                paragraph.append(line)
            else:
                if paragraph:
                    out.extend(rewritten(paragraph))
                    paragraph = []
                out.append(line)
            markdown = markdown_next
        out.extend(rewritten(paragraph) if paragraph else [])
        new: str = "\n".join(out)
        if new != path.read_text():
            path.write_text(new)
            print(path.name)


if __name__ == "__main__":
    main()
