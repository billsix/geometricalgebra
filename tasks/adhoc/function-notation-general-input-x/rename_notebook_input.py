"""Rename a companion notebook's input variable, in its code, strings and prose.

Run once per notebook (a map such as ``a=x,b=a`` is not idempotent).

Usage: rename_notebook_input.py a=x,b=a NOTEBOOK...
       rename_notebook_input.py --variables NOTEBOOK...   (list variables named x or y)
"""

import io
import pathlib
import re
import sys
import tokenize

from rewrite_notation import letters, syntax


def is_variable(tokens: list[tokenize.TokenInfo], i: int) -> bool:
    """Say whether a name token is a variable, not an attribute or a keyword argument."""
    depth: int = sum(
        (t.string in "([{") - (t.string in ")]}")
        for t in tokens[:i]
        if t.type == tokenize.OP and t.string in "()[]{}"
    )
    keyword: bool = depth > 0 and tokens[i + 1].string == "="
    return tokens[i].type == tokenize.NAME and tokens[i - 1].string != "." and not keyword


def rename(text: str, names: dict[str, str]) -> str:
    """Rename variables by exact name or ``name_`` prefix, and letters elsewhere."""
    old: str = "".join(names)
    tokens: list[tokenize.TokenInfo] = list(
        tokenize.generate_tokens(io.StringIO(text).readline)
    )
    lines: list[str] = text.splitlines(keepends=True)
    for i in reversed(range(len(tokens))):
        token: tokenize.TokenInfo = tokens[i]
        new: str = token.string
        if is_variable(tokens, i):
            new = re.sub(rf"^([{old}])(?=$|_)", lambda m: names[m[1]], new)
        elif token.type == tokenize.COMMENT:
            new = syntax(letters(new, names))
            new = re.sub(
                rf"`([{old}])(_\d)?`", lambda m: f"`{names[m[1]]}{m[2] or ''}`", new
            )
        elif token.type in (tokenize.STRING, tokenize.FSTRING_MIDDLE):
            new = syntax(letters(new, names))
            new = re.sub(
                rf'^(")([{old}])(")$', lambda m: m[1] + names[m[2]] + m[3], new
            )
        if new != token.string and token.start[0] == token.end[0]:
            row: int = token.start[0] - 1
            line: str = lines[row]
            lines[row] = line[: token.start[1]] + new + line[token.end[1] :]
    return "".join(lines)


def main() -> None:
    match sys.argv[1:]:
        case ["--variables", *files]:
            for name in files:
                text: str = pathlib.Path(name).read_text()
                tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
                for i, token in enumerate(tokens):
                    if token.string in ("x", "y") and is_variable(tokens, i):
                        print(f"{name}:{token.start[0]}: {token.line.strip()[:90]}")
        case [spec, *files]:
            names: dict[str, str] = dict(pair.split("=") for pair in spec.split(","))
            for name in files:
                path: pathlib.Path = pathlib.Path(name)
                path.write_text(rename(path.read_text(), names))
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
