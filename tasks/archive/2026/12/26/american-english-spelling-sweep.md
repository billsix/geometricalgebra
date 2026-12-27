# Replace British English spellings with American English ones

**Completed:** 2026-12-26

**Source:** conversation, 2026-12-26

## What was done

The British spellings in this project's own prose were replaced with the American ones
of github.com/billsix/runClaudeInContainer
`tasks/reference/american-english-spelling.md`. The maintainer asked for the task in
every project and then for it to be done (William Emerison Six <billsix@gmail.com>,
2026-12-26).

- **Changed:** 67 files, 133 words. By top-level folder: `tasks` 84, top level 14,
  `notebooks` 10, `src` 9, `book` 8, `tests` 3, `tools` 3, `entrypoint` 1, `proofs` 1.
- **Most frequent:** colour 28, labelled 19, behaviour 15, neighbours 11, cancelling 8,
  licence 8, analogue 5.
- **Searched:** the whole tree, except `tasks/archive/`, `tasks/review/` (records), the
  vendored Emacs packages and the license texts. The generated `g1.py` to `g3.py` are
  not tracked and were not read.

## What counts as prose

Markdown and reStructuredText outside code spans and code blocks, and the comment lines
of source files, a notebook's Markdown cells among them. A word was left alone when it
touched a character that joins the parts of a name, a path, a flag or a call, when it
was in mixed case, or when it sat in a link or a slug.

## Left as it was

- **Identifiers and code** (open question 1, decided as recommended: prose only), such
  as `labelled_triangle` in `gacalc.epixscene` and the task slug
  `figure-helpers-degenerate-values-and-label-colour`. Renaming a public helper is a
  breaking change.
- **Docstrings and trailing comments.** Only whole comment lines were read.
- **Anchors.** A heading that changed has a new anchor; links to the old one were not
  looked for.

## Method and checks

- `tasks/adhoc/american-english-spelling-sweep/fix.py`, removed with this record's
  archive commit. Its second run changed no file. Every changed file has as many lines
  added as removed before the Markdown was rewrapped.
- The format gate passed (`ruff`, `ty`, the prose-width and notation checks,
  `mdformat`).
- Not run for this change alone: the tests and the Lean build. One Lean comment line
  changed; the branch's `make ci-local` covers both.
