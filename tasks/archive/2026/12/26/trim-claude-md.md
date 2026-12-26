# Trimmed `CLAUDE.md` and corrected the claims the tree contradicted

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §1.2, §2.2 F18

`CLAUDE.md` is read every session. It repeated three reference docs, kept resolved items
and held several claims the tree contradicted. It went from 1,005 lines to 917; the
three sections that moved lost about 150 lines between them, and the module layout
gained a few.

## Moved, not deleted

- **ePiX in the image.** The bullet under "Dev workflow" is now the rules for a figure
  file and a pointer. Its full text is the new section "ePiX in the image" of
  `tasks/reference/book-and-docs-pipeline.md`.
- **Math notation for readers.** `CLAUDE.md` keeps each rule in a line or two. The full
  text, with the reasons and worked cases, is the new
  `tasks/reference/math-notation-for-readers.md`.
- **Coordinates only when needed.** `CLAUDE.md` keeps the rule in three paragraphs. The
  full statement is "Coordinates only when needed: the rule in full" in
  `tasks/reference/lean-ga-proof-architecture.md`.

## Corrected

- "~1,600 tests", twice: the number is gone (2,111 passed in `make test` today, and it
  will keep moving).
- "~27 min" for `make test-full` is "about 32 min", as the `ci-local` paragraph says.
- "a 7 GB image" is "the full image" (17.1 GB is stated beside it).
- Every proof page has a companion notebook, except `proof-dependencies.rst`.
- "git is absent from the base image": `entrypoint/install-mdformat.sh` installs
  `git-core`. The sentence now says no gate inside the image runs `git`.
- The module layout names `MatrixBackend`, `function_label` and `ROTATION_NAME` in
  `functions.py`, and `require_spanning_frame`, `kronecker_delta`,
  `all_wedged_except_the_kth` and `InverseMethod` in `frame.py`.
- Known issue 2 lost its resolved parenthetical about `is_parallel_to` and points at
  `tasks/general-inverse-in-python-decision.md`. The "Future directions" bullet marked
  built is gone. The malformed bold on "License headers" is fixed.
- `magnitude`'s "float-in, float-out" needed no exception: `Gn` conforms since
  `tasks/archive/2026/12/26/gn-equality-floats-and-frozen-constants.md`.

## Docs that cited `CLAUDE.md` sections

`README.md` called `CLAUDE.md` the canonical coding standard, and
`tasks/reference/conditional-refactoring-rules.md` and `type-annotation-exemptions.md`
cited its "(a)" and "(b) Judgment calls" subsections, which no longer exist. All three
now name the shared `python-coding-standard.md` of
github.com/billsix/runClaudeInContainer and
`tasks/reference/python-coding-standard-gacalc.md`.

## Not done

`CLAUDE.md` is still long. The module layout (about 190 lines) and "Dev workflow" (about
200\) are the bulk, and both are what a session needs before it touches code, so they
were corrected and left in place (the agent's judgment). The stale row count in
`type-annotation-exemptions.md` belongs to
`tasks/archive/2026/12/26/refresh-stale-reference-docs.md`.
