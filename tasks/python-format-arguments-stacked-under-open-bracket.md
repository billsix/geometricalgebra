# Python formatting: arguments stacked under the open bracket, as in the C++ projects

**Status:** proposed — needs go-ahead (open questions below)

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
      (cls.basis_vector(i) * coordinate(y,
                                        v=v,
                                        m=v_upper)
       for i, (v, v_upper) in enumerate(zip(self.vectors,
                                            reciprocal_vectors,
                                            strict=True),
                                        start=1
                                        )),
      start=cls.zero(),
  )
  ```

- **The C++ precedent:** the clang-format settings of the C coding standard
  (github.com/billsix/runClaudeInContainer `tasks/reference/c-coding-standard.md`):
  `AlignAfterOpenBracket: Align`, `BinPackArguments: false`,
  `BinPackParameters: false`, `AllowAllArgumentsOnNextLine: false`. A call that does
  not fit puts one argument per line, aligned after the open bracket.
- **ruff format has no option for this.** It follows Black's style, and its settings
  are quote style, indent style, the magic trailing comma, line endings and the
  formatting of code in docstrings. It always moves arguments to their own indented
  lines, never under the bracket. (The agent's reading of ruff's documented settings;
  confirm against the pinned ruff before deciding.)
- **yapf can align under the bracket.** A first try (yapf 0.43.0, `pep8` base,
  `column_limit = 88`, `split_all_comma_separated_values = true`) on the example gave:

  ```python
  return sum(
      (cls.basis_vector(i) * coordinate(y,
                                        v=v,
                                        m=v_upper) for i, (v, v_upper) in
       enumerate(zip(self.vectors, reciprocal_vectors, strict=True), start=1)),
      start=cls.zero(),
  )
  ```

  That is close but not the wanted shape. The `for` clause is broken mid-line, and the
  `zip` call stays packed because it fits. yapf has more knobs (for example
  `split_before_first_argument`, `split_complex_comprehension`,
  `split_all_top_level_comma_separated_values`,
  `coalesce_brackets`, `dedent_closing_brackets`) that the investigation should try.
- **What a switch touches:** `format.sh` runs `ruff check --fix`, then `ruff format`,
  then `ty`. The linter stays ruff; only the `ruff format` step would change. Rules the
  two would disagree on (E501, and the formatter-conflict rules ruff documents) need
  checking. The pins (`constraints.txt`, the `dev` extra), CI's `check-format` job and
  the Emacs setup (format on save, if any) follow the formatter.
- **Every Python file gets reformatted** at the switch: one tree-wide commit, listed in
  `.git-blame-ignore-revs` (the C++ precedent is in the
  `cpp-build-modernization.md` reference doc of github.com/billsix/runClaudeInContainer).
- The generated `g1.py`–`g3.py` are written by `tools/gen_specialized.py` through
  `ast.unparse` and then formatted. Whatever formatter wins formats them too.

## Open questions

1. Is yapf acceptable as the formatter if it gets close to the wanted shape, or does it
   have to be exact? The wanted example's closing `)` alone under `start=1` is the
   detail least likely to be matched by any tool.
2. Scope: this repo only first (and then the rest of your Python projects if you like
   it), or all of them in one go?
3. Comprehensions and generator expressions, like the `for` clause in the example: is
   it enough that call arguments stack, with the formatter choosing how a
   comprehension breaks?

## Plan

1. Pin yapf in a scratch venv; run candidate configurations over `src/gacalc/frame.py`,
   `transforms.py` and one test file; show the maintainer the diffs.
2. On his pick: replace the `ruff format` step in `format.sh`, pin yapf, check the ruff
   rules that fight it, reformat the tree in one commit, add it to
   `.git-blame-ignore-revs`, and run every gate (`make format`, `make test-full`,
   `make check-generated`, `make check-notebooks`).
