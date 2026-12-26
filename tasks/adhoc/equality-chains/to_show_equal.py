"""Turn every ``show_difference`` and ``show_cancellation`` call of the notebooks into
``show_equal``. Running it again changes nothing."""

import ast
import pathlib
import re

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]


def converted(source: str) -> str:
    """``source`` with its calls and its import rewritten."""
    data: bytes = source.encode()
    offsets: list[int] = [0]
    line: bytes
    for line in data.splitlines(keepends=True):
        offsets.append(offsets[-1] + len(line))

    def segment(node: ast.expr) -> str:
        assert node.end_lineno is not None and node.end_col_offset is not None
        return data[
            offsets[node.lineno - 1] + node.col_offset : offsets[node.end_lineno - 1]
            + node.end_col_offset
        ].decode()

    edits: list[tuple[int, int, str]] = []
    node: ast.AST
    for node in ast.walk(ast.parse(source)):
        match node:
            case ast.Call(func=ast.Name(id="show_difference" | "show_cancellation")):
                assert isinstance(node.func, ast.Name)
                assert node.end_lineno is not None and node.end_col_offset is not None
                begin: int = offsets[node.lineno - 1] + node.col_offset
                end: int = offsets[node.end_lineno - 1] + node.end_col_offset
                if node.func.id == "show_difference":
                    name_end: int = begin + len("show_difference")
                    edits.append((begin, name_end, "show_equal"))
                else:
                    given: dict[str | None, ast.expr] = {
                        keyword.arg: keyword.value for keyword in node.keywords
                    }
                    order: tuple[str, ...] = (
                        "left",
                        "right",
                        "left_name",
                        "right_name",
                    )
                    given.update(zip(order, node.args, strict=False))
                    steps: str = ", ".join(
                        segment(given[key])
                        for key in ("left_name", "left", "right", "right_name")
                    )
                    edits.append((begin, end, f"show_equal({steps},)"))
            case _:
                pass  # every other node stays
    new: bytes = data
    for begin, end, text in sorted(edits, reverse=True):
        new = new[:begin] + text.encode() + new[end:]
    result: str = new.decode()

    # the names imported from gacalc.nbdisplay, on one line or in parentheses
    def imports(found: re.Match[str]) -> str:
        names: list[str] = [
            name.strip()
            for name in found.group(1).strip("()\n ").split(",")
            if name.strip()
        ]
        renamed: list[str] = sorted(
            {
                "show_equal"
                if name in ("show_difference", "show_cancellation")
                else name
                for name in names
            }
        )
        return "from gacalc.nbdisplay import (" + ", ".join(renamed) + ",)"

    # "from gacalc.nbdisplay import a, b" or "... import (\n    a,\n    b,\n)"
    return re.sub(
        r"from gacalc\.nbdisplay import (\([^)]*\)|[^\n(]+)",
        imports,
        result,
    )


def main() -> None:
    """Rewrite every notebook that needs it and say which."""
    path: pathlib.Path
    for path in sorted((ROOT / "notebooks").glob("*.py")):
        old: str = path.read_text()
        if "show_difference" not in old and "show_cancellation" not in old:
            continue
        new: str = converted(old)
        if new != old:
            path.write_text(new)
            print(path.name)


if __name__ == "__main__":
    main()
