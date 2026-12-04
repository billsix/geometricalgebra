# Python formatting: arguments stacked under the open bracket, as in the C++ projects

**Status:** ready (decided 2026-12-04)

**Priority:** 5

**Difficulty:** 5

**Created:** 2026-12-04 (William Emerison Six <billsix@gmail.com>)

## BLUF

`ruff format` wraps a long call by moving its arguments onto indented lines of their
own. The maintainer wants instead the shape the C++ projects get from clang-format: a
call that does not fit keeps its first argument after the open parenthesis and stacks
the rest, one per line, aligned under it. Find out whether a Python formatter can
produce that shape, and if one can, switch this repo's format gate to it. Done means the
maintainer has picked a formatter and configuration from real output on this repo's
code, and (if the answer is to switch) `make format` produces the new shape and every
gate passes.

## Context

- **The example** (William Emerison Six <billsix@gmail.com>, 2026-12-04), from
  `src/gacalc/frame.py`. Today's `ruff format` output:

  ```python
  return sum(
      (
          cls.basis_vector(i) * coordinate(y, v=v, m=v_upper)
          for i, (v, v_upper) in enumerate(
              zip(self.vectors, reciprocal_vectors, strict=True), start=1
          )
      ),
      start=cls.zero(),
  )
  ```

  The wanted shape:

  ```python
  return sum(
      (
          cls.basis_vector(i) * coordinate(y, v=v, m=v_upper)
          for i, (v, v_upper) in enumerate(
              zip(self.vectors, reciprocal_vectors, strict=True), start=1
          )
      ),
      start=cls.zero(),
  )
  ```

- **The C++ precedent:** the clang-format settings of the C coding standard
  (github.com/billsix/runClaudeInContainer `tasks/reference/c-coding-standard.md`):
  `AlignAfterOpenBracket: Align`, `BinPackArguments: false`, `BinPackParameters: false`,
  `AllowAllArgumentsOnNextLine: false`. A call that does not fit puts one argument per
  line, aligned after the open bracket.

- **ruff format has no option for this.** It follows Black's style, and its settings are
  quote style, indent style, the magic trailing comma, line endings and the formatting
  of code in docstrings. It always moves arguments to their own indented lines, never
  under the bracket. (The agent's reading of ruff's documented settings; confirm against
  the pinned ruff before deciding.)

- **yapf is out** (William Emerison Six <billsix@gmail.com>, 2026-12-04: "I'm not
  interested in yapf"). The formatter stays ruff; the question is how close ruff gets.

## What ruff can do (measured 2026-12-04, ruff 0.17.4, the repo's pin)

- **It cannot align under the open bracket.** Its formatter settings are line length,
  indent width and style, quote style, line endings, the magic trailing comma, and
  formatting code in docstrings; none moves the first argument onto the bracket's line
  or aligns the rest under it. A wrapped call always takes the hanging indent.
- **It can stack the arguments one per line** (clang-format's `BinPackArguments: false`
  and `BinPackParameters: false`), by the **magic trailing comma**: a call, signature
  or literal that ends in a trailing comma is always split one item per line, even when
  it fits. That works two ways:
  - **By hand, per call:** write the trailing comma where stacking reads better. The
    example with commas added to `coordinate(...)`, `zip(...)` and `enumerate(...)`
    formats as:

    ```python
    return sum(
        (
            cls.basis_vector(i)
            * coordinate(
                y,
                v=v,
                m=v_upper,
            )
            for i, (v, v_upper) in enumerate(
                zip(
                    self.vectors,
                    reciprocal_vectors,
                    strict=True,
                ),
                start=1,
            )
        ),
        start=cls.zero(),
    )
    ```

  - **Everywhere, automatically:** the lint rule `COM812` (missing trailing comma) adds
    the comma to every call or signature that is already split across lines, so every
    wrapped call becomes one argument per line, and one that fits stays on one line. On
    this repo (`src`, `tests`, `tools`, `notebooks`): 891 commas added, 91 of 159 files
    reformatted. Most of the diff is a comma after the last argument of an
    already-stacked call; the visible change is calls like
    `functools.reduce(operator.xor, vectors, type(vectors[0]).one())` that were packed
    on their own indented line and now stack. ruff warns that `COM812` "may cause
    conflicts" with its formatter; in practice it needed `check --fix` and `format` run
    twice to settle (2 more commas on the second pass), then it was stable. `format.sh`
    would run the pair until stable, or run format, check, format.
- **Comprehensions:** ruff already breaks a comprehension that does not fit into the
  element, the `for` clause and the `if` clause, each on its own line, and has no
  setting for it. Commas do not apply there, so neither choice above changes how a
  comprehension breaks.

- **What a switch touches:** `format.sh` runs `ruff check --fix`, then `ruff format`,
  then `ty`. The linter stays ruff; only the `ruff format` step would change. Rules the
  two would disagree on (E501, and the formatter-conflict rules ruff documents) need
  checking. The pins (`constraints.txt`, the `dev` extra), CI's `check-format` job and
  the Emacs setup (format on save, if any) follow the formatter.

- **Every Python file gets reformatted** at the switch: one tree-wide commit, listed in
  `.git-blame-ignore-revs` (the C++ precedent is in the `cpp-build-modernization.md`
  reference doc of github.com/billsix/runClaudeInContainer).

- The generated `g1.py`–`g3.py` are written by `tools/gen_specialized.py` through
  `ast.unparse` and then formatted. Whatever formatter wins formats them too.

## Decisions

1. **ruff stays the formatter; yapf is not wanted** (William Emerison Six
   <billsix@gmail.com>, 2026-12-04).
2. **If the ruff option is good enough: geometricalgebra first, then the other Python
   projects** (William Emerison Six <billsix@gmail.com>, 2026-12-04).

3. **Option (b): no rule; trailing commas by hand**, then format, commit, and archive,
   as part of the overnight batch (William Emerison Six <billsix@gmail.com>,
   2026-12-04). The agent's reading of where: every call, signature or literal that is
   already wrapped and packs two or more items on one hanging line gets a trailing
   comma, so `ruff format` stacks it one item per line; calls that fit on one line are
   left alone. New code follows the same habit by hand; nothing enforces it.

## Plan

1. Find the packed hanging lines (a scan over `ruff format` output: a line inside a
   wrapped bracket holding two or more top-level items), add a trailing comma to each,
   commit.
2. `make format`, commit the reformat, list it in `.git-blame-ignore-revs`; run the
   gates (`make format`, `make test`, `make check-generated`, `make check-notebooks`).
3. Record the habit in `tasks/reference/python-coding-standard-gacalc.md`; archive.
4. Then a task per other Python project (decision 2).
