#!/usr/bin/env bash
# List the candidate notation slips and developer pointers on reader pages:
# notebooks, figure modules and scripts, and book pages. Run from anywhere in the
# repository; the output is the worklog saved as data/sites.txt.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 1
paths=(notebooks src/gacalc/epixscene book/figures/epix book/docs)

echo "== function application without parentheses"
# \cos\theta, \sin \theta, \cos^2 with no argument: a trig name followed by a
# backslash, a space and a letter, or a power, where "\cos(" is the rule.
git grep -n -E '\\(cos|sin|tan)(\^[0-9{]| *\\[a-z]| +[a-z])' -- "${paths[@]}"

echo "== developer pointers in reader text"
# A path under tasks/ or tests/, or a dated note, inside a notebook's Markdown
# (lines that start with "# ") or an rst page.
git grep -n -E '^# .*(tasks/|tests/|maintainer|sanctioned)' -- notebooks
git grep -n -E '(tasks/reference|tests/)' -- 'book/docs/*.rst'

echo "== planes and products written by juxtaposition"
# e_1 e_2 or \mathbf{e}_1\mathbf{e}_2 with nothing between: two basis vectors in
# a row with only spaces, braces or a thin space between them.
git grep -n -E '(e_[0-9]|\\mathbf\{e\}_[0-9])[} ]*(\\,)? *(e_[0-9]\b|\\vec\{\\mathbf\{e\}\}_[0-9]|\\mathbf\{e\}_[0-9])' -- "${paths[@]}" | grep -v -E '^[^:]*:[0-9]+:[^#]*$'

echo "== an argument that is not one name"
# f(x * e_1), R(a + b): a one-letter function name applied to a product or sum.
git grep -n -E '\b[fRSTP](_\{?[^ (]*\}?)?\([^()]*( \* | \+ )[^()]*\)' -- notebooks | grep -E '^[^:]*:[0-9]+:# '

echo "== unit vectors labelled with an arrow"
git grep -n -E 'vec\{\\mathbf\{(u|q|n)\}\}|\\vec\{\\mathbf\{[a-z]\}\}_?\{?hat' -- src/gacalc/epixscene book/figures/epix
