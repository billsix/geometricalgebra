"""Add a trailing comma to every wrapped bracket that packs items on one line.

A call, a function signature, or a list, set or dict display that spans lines, whose
first item starts on a line after the opening bracket (ruff's hanging indent), and
where two of its items start on the same line, gets a comma after its last item, so
that ``ruff format`` stacks the items one per line. A bracket that already ends in a
comma, or fits on one line, is left alone.

Run from anywhere; it edits the tracked ``.py`` files under ``src``, ``tests``,
``tools`` and ``notebooks`` of the repository it lives in, then prints one line per
comma added (``path:line``). Idempotent: a second run, after ``ruff format``, adds
nothing.

    python tasks/adhoc/python-format-arguments-stacked-under-open-bracket/add_trailing_commas.py
"""

import ast
import io
import pathlib
import subprocess
import tokenize

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
FOLDERS: tuple[str, ...] = ("src", "tests", "tools", "notebooks")
# One item of a bracket: an argument, a keyword argument, a parameter, an element.
type Item = ast.expr | ast.keyword | ast.arg
SKIPPED_TOKENS: frozenset[int] = frozenset(
    {tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT}
)


def comma_positions(source: str) -> list[tuple[int, int]]:
    """Where to insert a comma in `source`: (line, column) of each insertion.

    Args:
        source: the text of one Python file.

    Returns:
        list[tuple[int, int]]: 1-based line and 0-based column positions, each just
        after the last item of a packed wrapped bracket.

    Example:
        >>> comma_positions("f(\\n    a, b\\n)\\n")
        [(2, 8)]
        >>> comma_positions("f(\\n    a,\\n    b,\\n)\\n")
        []
        >>> comma_positions("f(a, b)\\n")
        []
        >>> comma_positions("θ = g(\\n    [θ, 1], {θ: 2}\\n)\\n")
        [(2, 18)]
    """
    tokens: list[tokenize.TokenInfo] = list(
        tokenize.generate_tokens(io.StringIO(source).readline)
    )
    index_by_start: dict[tuple[int, int], int] = {
        token.start: i for i, token in enumerate(tokens)
    }
    index_by_end: dict[tuple[int, int], int] = {
        token.end: i for i, token in enumerate(tokens)
    }
    source_lines: list[str] = source.splitlines()

    def at(line: int, byte_column: int) -> tuple[int, int]:
        """An ast position (a UTF-8 byte column) as a tokenize one (a character)."""
        encoded: bytes = source_lines[line - 1].encode()
        return (line, len(encoded[:byte_column].decode()))

    def closing_index(open_index: int) -> int:
        """The index of the bracket token matching the one at `open_index`."""
        depth: int = 0
        for i in range(open_index, len(tokens)):
            # Only operator tokens count: an f-string's literal text can be "(".
            match tokens[i].string if tokens[i].type == tokenize.OP else "":
                case "(" | "[" | "{":
                    depth += 1
                case ")" | "]" | "}":
                    depth -= 1
                    if depth == 0:
                        return i
                case _:
                    # Any other token leaves the depth alone.
                    pass
        raise ValueError(f"unbalanced bracket at {tokens[open_index].start}")

    def bracket_and_items(
        node: ast.AST,
    ) -> tuple[int, list[Item]] | None:
        """The opening bracket's token index and the items, for a bracketed node."""
        match node:
            case ast.Call(func=func, args=args, keywords=keywords):
                assert func.end_lineno is not None and func.end_col_offset is not None
                after_func: int = index_by_end[at(func.end_lineno, func.end_col_offset)]
                # The '(' follows the callee, perhaps after a closing paren of its own.
                open_index: int = next(
                    i
                    for i in range(after_func + 1, len(tokens))
                    if tokens[i].type == tokenize.OP and tokens[i].string == "("
                )
                items: list[Item] = [*args, *keywords]
                return (open_index, items)
            case ast.FunctionDef(args=arguments) | ast.AsyncFunctionDef(
                args=arguments
            ):
                name_index: int = next(
                    i
                    for i in range(
                        index_by_start[at(node.lineno, node.col_offset)], len(tokens)
                    )
                    if tokens[i].type == tokenize.OP and tokens[i].string == "("
                )
                parameters: list[Item] = [
                    *arguments.posonlyargs,
                    *arguments.args,
                    *([arguments.vararg] if arguments.vararg else []),
                    *arguments.kwonlyargs,
                    *([arguments.kwarg] if arguments.kwarg else []),
                ]
                return (name_index, parameters)
            case ast.List(elts=elements) | ast.Set(elts=elements):
                return (index_by_start[at(node.lineno, node.col_offset)], [*elements])
            case ast.Dict(keys=keys, values=values):
                # A `**mapping` entry has no key; its value stands for the item.
                entries: list[Item] = [
                    key if key is not None else value
                    for key, value in zip(keys, values, strict=True)
                ]
                return (index_by_start[at(node.lineno, node.col_offset)], entries)
            case _:
                return None

    positions: list[tuple[int, int]] = []
    for node in ast.walk(ast.parse(source)):
        found: tuple[int, list[Item]] | None = bracket_and_items(node)
        if found is None or len(found[1]) < 2:
            continue
        open_index, items = found
        close_index: int = closing_index(open_index)
        open_line: int = tokens[open_index].start[0]
        close_line: int = tokens[close_index].start[0]
        item_lines: list[int] = [item.lineno for item in items]
        hanging: bool = close_line > open_line and min(item_lines) > open_line
        packed: bool = len(set(item_lines)) < len(item_lines)
        if not (hanging and packed):
            continue
        last: int = next(
            i
            for i in range(close_index - 1, open_index, -1)
            if tokens[i].type not in SKIPPED_TOKENS
        )
        if tokens[last].string != ",":
            positions.append(tokens[last].end)
    return positions


def add_commas(path: pathlib.Path) -> list[int]:
    """Insert the commas `comma_positions` finds into `path`, bottom-up.

    Args:
        path: a Python file, rewritten in place when a comma is added.

    Returns:
        list[int]: the line of each comma added.
    """
    source: str = path.read_text()
    positions: list[tuple[int, int]] = comma_positions(source)
    lines: list[str] = source.splitlines(keepends=True)
    for line, column in sorted(positions, reverse=True):
        text: str = lines[line - 1]
        lines[line - 1] = text[:column] + "," + text[column:]
    if positions:
        path.write_text("".join(lines))
    return sorted(line for line, _ in positions)


def main() -> None:
    """Add the commas across the repository's tracked Python files."""
    tracked: list[str] = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--", *(f"{d}/*.py" for d in FOLDERS)],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    total: int = 0
    for name in tracked:
        for line in add_commas(ROOT / name):
            print(f"{name}:{line}")
            total += 1
    print(f"{total} commas added")


if __name__ == "__main__":
    main()
